"""One Workbench server per data directory, even when ports differ."""
from contextlib import contextmanager
import errno
import os


class WorkspaceAlreadyRunning(RuntimeError):
    def __init__(self, port=None):
        super().__init__('PAGenT is already running for this workspace.')
        self.port = port


def _running_port(handle):
    try:
        handle.seek(1)
        port = int(handle.read(16).strip())
        return port if 1 <= port <= 65535 else None
    except (OSError, ValueError):
        return None


def announce_port(handle, port):
    # The first byte is reserved as the Windows locking region.
    handle.seek(1)
    handle.truncate()
    handle.write(str(port).encode('ascii') + b'\n')


@contextmanager
def workspace_instance(directory):
    """Hold a kernel-managed lease; leave the file in place after exit."""
    path = directory / '.workbench.lock'
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    with os.fdopen(fd, 'r+b', buffering=0) as handle:
        if os.fstat(handle.fileno()).st_size < 1:
            handle.write(b'\0')
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                    raise WorkspaceAlreadyRunning(_running_port(handle)) from None
                raise
            def release():
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise WorkspaceAlreadyRunning(_running_port(handle)) from None
            def release():
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        try:
            # A stale file cannot tell a new invocation to open an old port.
            handle.seek(1)
            handle.truncate()
            yield handle
        finally:
            release()
