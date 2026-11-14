"""Parent-owned Windows Job Object with kernel-enforced commit limits.

The object is unnamed, its handle is non-inheritable, and neither breakaway
flag is enabled.  Closing its last handle kills its assigned process tree.
This guards committed bytes, not RSS or the machine-wide commit reserve.

Assignment accepts only a live direct child of this process.  The caller must
keep that child behind its own start gate until :meth:`assign` succeeds, and
must terminate an unassigned child if assignment fails or the owner crashes
before assignment.  Windows can reject allocations instead of killing a
process when a commit limit is reached.
"""
from __future__ import annotations

import ctypes
import mmap
import os

_DWORD = ctypes.c_uint32
_SIZE_T = ctypes.c_size_t
_LARGE_INTEGER = ctypes.c_int64
_HANDLE = ctypes.c_void_p
_BOOL = ctypes.c_int
_VOID_P = ctypes.c_void_p

JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x00000200
JOB_OBJECT_LIMIT_BREAKAWAY_OK = 0x00000800
JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK = 0x00001000
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
JOB_OBJECT_EXTENDED_LIMIT_INFORMATION_CLASS = 9
JOB_OBJECT_BASIC_ACCOUNTING_INFORMATION_CLASS = 1
JOB_OBJECT_MEMORY_USAGE_INFORMATION_CLASS = 28
PROCESS_TERMINATE = 0x0001
PROCESS_SET_QUOTA = 0x0100
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
HANDLE_FLAG_INHERIT = 0x00000001


class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('PerProcessUserTimeLimit', _LARGE_INTEGER),
        ('PerJobUserTimeLimit', _LARGE_INTEGER),
        ('LimitFlags', _DWORD),
        ('MinimumWorkingSetSize', _SIZE_T),
        ('MaximumWorkingSetSize', _SIZE_T),
        ('ActiveProcessLimit', _DWORD),
        ('Affinity', _SIZE_T),
        ('PriorityClass', _DWORD),
        ('SchedulingClass', _DWORD),
    ]


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint64) for name in (
        'ReadOperationCount', 'WriteOperationCount', 'OtherOperationCount',
        'ReadTransferCount', 'WriteTransferCount', 'OtherTransferCount')]


class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('BasicLimitInformation', JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ('IoInfo', IO_COUNTERS),
        ('ProcessMemoryLimit', _SIZE_T),
        ('JobMemoryLimit', _SIZE_T),
        ('PeakProcessMemoryUsed', _SIZE_T),
        ('PeakJobMemoryUsed', _SIZE_T),
    ]


class JOBOBJECT_BASIC_ACCOUNTING_INFORMATION(ctypes.Structure):
    _fields_ = [
        ('TotalUserTime', _LARGE_INTEGER),
        ('TotalKernelTime', _LARGE_INTEGER),
        ('ThisPeriodTotalUserTime', _LARGE_INTEGER),
        ('ThisPeriodTotalKernelTime', _LARGE_INTEGER),
        ('TotalPageFaultCount', _DWORD),
        ('TotalProcesses', _DWORD),
        ('ActiveProcesses', _DWORD),
        ('TotalTerminatedProcesses', _DWORD),
    ]


class JOBOBJECT_MEMORY_USAGE_INFORMATION(ctypes.Structure):
    _fields_ = [('JobMemory', ctypes.c_uint64), ('PeakJobMemoryUsed', ctypes.c_uint64)]


def _windows_api():
    if os.name != 'nt':
        raise NotImplementedError('Windows Job Object hard protection is unavailable on this platform')
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateJobObjectW.argtypes = [_VOID_P, ctypes.c_wchar_p]
    kernel.CreateJobObjectW.restype = _HANDLE
    kernel.SetInformationJobObject.argtypes = [_HANDLE, ctypes.c_int, _VOID_P, _DWORD]
    kernel.SetInformationJobObject.restype = _BOOL
    kernel.QueryInformationJobObject.argtypes = [_HANDLE, ctypes.c_int, _VOID_P, _DWORD,
                                                  ctypes.POINTER(_DWORD)]
    kernel.QueryInformationJobObject.restype = _BOOL
    kernel.AssignProcessToJobObject.argtypes = [_HANDLE, _HANDLE]
    kernel.AssignProcessToJobObject.restype = _BOOL
    kernel.SetHandleInformation.argtypes = [_HANDLE, _DWORD, _DWORD]
    kernel.SetHandleInformation.restype = _BOOL
    kernel.OpenProcess.argtypes = [_DWORD, _BOOL, _DWORD]
    kernel.OpenProcess.restype = _HANDLE
    kernel.CloseHandle.argtypes = [_HANDLE]
    kernel.CloseHandle.restype = _BOOL
    return kernel


def _positive_size(value, name):
    maximum = (1 << (ctypes.sizeof(_SIZE_T) * 8)) - 1
    if type(value) is not int or not mmap.PAGESIZE <= value <= maximum:
        raise ValueError(name + ' must be an integer between one OS page and SIZE_T maximum')
    # Windows rounds commit limits down to pages; perform it explicitly so the
    # effective hard limit never exceeds the caller's requested allowance.
    return value - value % mmap.PAGESIZE


class WindowsJob:
    """An unnamed, non-inheritable Job handle owned by the creating process."""

    def __init__(self, process_memory_bytes: int, job_memory_bytes: int):
        self._handle = None
        self._kernel = None
        self._owner_pid = os.getpid()
        # Fail closed even when a caller supplies plausible limits elsewhere.
        if os.name != 'nt':
            raise NotImplementedError('Windows Job Object hard protection is unavailable on this platform')
        process_limit = _positive_size(process_memory_bytes, 'process_memory_bytes')
        job_limit = _positive_size(job_memory_bytes, 'job_memory_bytes')
        self._effective_process_limit = process_limit
        self._effective_job_limit = job_limit
        self._requested_process_memory_bytes = process_memory_bytes
        self._requested_job_memory_bytes = job_memory_bytes
        kernel = _windows_api()
        self._kernel = kernel
        handle = kernel.CreateJobObjectW(None, None)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        self._handle = handle
        try:
            if not kernel.SetHandleInformation(handle, HANDLE_FLAG_INHERIT, 0):
                raise ctypes.WinError(ctypes.get_last_error())
            information = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
            information.BasicLimitInformation.LimitFlags = (
                JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE |
                JOB_OBJECT_LIMIT_PROCESS_MEMORY |
                JOB_OBJECT_LIMIT_JOB_MEMORY)
            information.ProcessMemoryLimit = process_limit
            information.JobMemoryLimit = job_limit
            if not kernel.SetInformationJobObject(handle, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION_CLASS,
                                                   ctypes.byref(information), ctypes.sizeof(information)):
                raise ctypes.WinError(ctypes.get_last_error())
            current = self.metrics()
            required = (JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_PROCESS_MEMORY |
                        JOB_OBJECT_LIMIT_JOB_MEMORY)
            forbidden = JOB_OBJECT_LIMIT_BREAKAWAY_OK | JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK
            if (current['limit_flags'] & required != required or current['limit_flags'] & forbidden or
                    current['process_memory_limit_bytes'] != process_limit or
                    current['job_memory_limit_bytes'] != job_limit):
                raise RuntimeError('Windows did not preserve the requested non-breakaway job limits')
        except BaseException:
            self.close()
            raise

    def _owned_handle(self):
        if os.getpid() != self._owner_pid:
            raise RuntimeError('A Windows Job handle may be used only by its creating process')
        if self._handle is None:
            raise RuntimeError('Windows Job is closed')
        return self._handle

    def assign(self, pid: int):
        """Assign one live direct child; any failure closes this job fail-safe.

        The caller retains responsibility for terminating a child that never
        entered the job.  Parent/creation checks avoid deliberately assigning
        an unrelated process, while the Win32 handle pins the target process.
        """
        handle = self._owned_handle()
        process_handle = None
        try:
            if type(pid) is not int or pid <= 0 or pid == self._owner_pid:
                raise ValueError('Only a positive, distinct direct-child PID may be assigned')
            import psutil
            candidate = psutil.Process(pid)
            created = candidate.create_time()
            if candidate.ppid() != self._owner_pid or not candidate.is_running():
                raise PermissionError('Only a live direct child of the job owner may be assigned')
            private_before = getattr(candidate.memory_info(), 'private', None)
            if private_before is None:
                raise RuntimeError('Cannot verify the child private commit before assignment')
            job_before = self.metrics()['current_job_memory_bytes']
            if (private_before > self._effective_process_limit or
                    job_before + private_before > self._effective_job_limit):
                raise MemoryError('Pre-existing child commit exceeds the process or remaining job limit')
            rights = PROCESS_SET_QUOTA | PROCESS_TERMINATE | PROCESS_QUERY_LIMITED_INFORMATION
            process_handle = self._kernel.OpenProcess(rights, False, pid)
            if not process_handle:
                raise ctypes.WinError(ctypes.get_last_error())
            if (not candidate.is_running() or candidate.create_time() != created or
                    candidate.ppid() != self._owner_pid):
                raise ProcessLookupError('Child process identity changed during job assignment')
            if not self._kernel.AssignProcessToJobObject(handle, process_handle):
                raise ctypes.WinError(ctypes.get_last_error())
            private_after = getattr(candidate.memory_info(), 'private', None)
            job_after = self.metrics()['current_job_memory_bytes']
            if private_after is None or private_after > self._effective_process_limit or job_after > self._effective_job_limit:
                raise MemoryError('Assigned child or current job commit exceeds its limit before release')
            return {'pid': pid, 'create_time': created,'private_before_bytes':private_before,
                    'private_after_bytes':private_after,'job_current_after_bytes':job_after}
        except BaseException:
            # If earlier children exist, closing the job stops all of them.
            self.close()
            raise
        finally:
            if process_handle:
                self._kernel.CloseHandle(process_handle)

    def metrics(self):
        """Query OS lifetime committed-memory peaks and job membership counts."""
        handle = self._owned_handle()
        extended = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        accounting = JOBOBJECT_BASIC_ACCOUNTING_INFORMATION()
        usage = JOBOBJECT_MEMORY_USAGE_INFORMATION()
        returned = _DWORD()
        if not self._kernel.QueryInformationJobObject(handle, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION_CLASS,
                ctypes.byref(extended), ctypes.sizeof(extended), ctypes.byref(returned)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not self._kernel.QueryInformationJobObject(handle, JOB_OBJECT_BASIC_ACCOUNTING_INFORMATION_CLASS,
                ctypes.byref(accounting), ctypes.sizeof(accounting), ctypes.byref(returned)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not self._kernel.QueryInformationJobObject(handle, JOB_OBJECT_MEMORY_USAGE_INFORMATION_CLASS,
                ctypes.byref(usage), ctypes.sizeof(usage), ctypes.byref(returned)):
            raise ctypes.WinError(ctypes.get_last_error())
        return {'limit_flags': int(extended.BasicLimitInformation.LimitFlags),
                'requested_process_memory_bytes': self._requested_process_memory_bytes,
                'requested_job_memory_bytes': self._requested_job_memory_bytes,
                'page_size_bytes': mmap.PAGESIZE,
                'process_memory_limit_bytes': int(extended.ProcessMemoryLimit),
                'job_memory_limit_bytes': int(extended.JobMemoryLimit),
                'peak_process_memory_bytes': int(extended.PeakProcessMemoryUsed),
                'peak_job_memory_bytes': int(extended.PeakJobMemoryUsed),
                'current_job_memory_bytes': int(usage.JobMemory),
                'active_processes': int(accounting.ActiveProcesses),
                'total_processes': int(accounting.TotalProcesses),
                'terminated_processes': int(accounting.TotalTerminatedProcesses),
                'peak_semantics': ('Windows lifetime counters can include an attempted allocation '
                                   'that was rejected; an over-limit peak alone does not establish '
                                   'a successful over-limit commitment.'),
                'limit_semantics': ('Committed-memory allocations can be rejected; limits do not '
                                    'measure RSS or guarantee process termination.')}

    def close(self):
        """Close the sole owner handle; Windows then terminates all job members."""
        if os.getpid() != self._owner_pid:
            raise RuntimeError('A Windows Job handle may be closed only by its creating process')
        if self._handle is None:
            return
        if not self._kernel.CloseHandle(self._handle):
            raise ctypes.WinError(ctypes.get_last_error())
        self._handle = None

    def __enter__(self):
        self._owned_handle()
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
        return False

    def __getstate__(self):
        raise TypeError('A parent-owned Windows Job handle must not be serialized or inherited')

    def __del__(self):
        try:
            if getattr(self, '_handle', None) is not None and os.getpid() == self._owner_pid:
                self.close()
        except Exception:
            pass
