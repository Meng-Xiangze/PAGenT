"""Memory-budgeted independent task processes; no chemistry imports in parent.

Each task owns a database. Intra-network scheduling and atom-map allocation
remain in its single worker. Receipts report execution, not chemical validity
or successful target discovery.
"""
import ctypes
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
import keyword
import os
from pathlib import Path
import re
import sys
import subprocess
import time
import uuid

import psutil

from mechanism_leases import DatabaseLease, DatabaseBusyError, database_family, family_identities
from source_snapshot import snapshot_entry, import_snapshot, verify_snapshot
from windows_job import WindowsJob

MIB = 1024**2
MAX_RECEIPT_BYTES = MIB

if os.name == 'nt':
    from ctypes import wintypes

    class _PerformanceInformation(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in (
                'CommitTotal', 'CommitLimit', 'CommitPeak', 'PhysicalTotal',
                'PhysicalAvailable', 'SystemCache', 'KernelTotal', 'KernelPaged',
                'KernelNonpaged', 'PageSize')] + [
            (name, wintypes.DWORD) for name in ('HandleCount', 'ProcessCount', 'ThreadCount')]


def _atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    with temporary.open('w', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def _small_receipt(value):
    """Reject large graphs before a receipt reaches the light coordinator."""
    stack, active, nodes = [(value, False)], set(), 0
    while stack:
        item, leaving = stack.pop()
        if leaving:
            active.remove(id(item))
            continue
        nodes += 1
        if nodes > 16384:
            raise ValueError('Worker receipt contains too many fields')
        if isinstance(item, str):
            if len(item) > 65536:
                raise ValueError('Worker receipt contains an oversized string')
        elif isinstance(item, dict):
            if id(item) in active:
                raise ValueError('Worker receipt must be an acyclic JSON tree')
            active.add(id(item)); stack.append((item, True))
            if len(item) > 4096 or any(not isinstance(key, str) for key in item):
                raise ValueError('Worker receipt has invalid object keys or too many fields')
            stack.extend((x, False) for x in item.keys())
            stack.extend((x, False) for x in item.values())
        elif isinstance(item, (list, tuple)):
            if id(item) in active or len(item) > 4096:
                raise ValueError('Worker receipt contains an oversized or cyclic array')
            active.add(id(item)); stack.append((item, True))
            stack.extend((x, False) for x in item)
        elif item is not None and type(item) not in (bool, int, float):
            raise ValueError('Worker receipt is not plain JSON data')
    encoder, total = json.JSONEncoder(ensure_ascii=True, allow_nan=False), 0
    for chunk in encoder.iterencode(value):
        total += len(chunk)
        if total > MAX_RECEIPT_BYTES:
            raise ValueError('Worker receipt exceeds the byte budget')
    return value


def _sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def system_headroom():
    available = psutil.virtual_memory().available
    if os.name != 'nt':
        return {'physical_available': available, 'commit_available': None}
    value = _PerformanceInformation()
    value.cb = ctypes.sizeof(value)
    if not ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(value), value.cb):
        raise ctypes.WinError()
    return {'physical_available': value.PhysicalAvailable * value.PageSize,
            'commit_available': (value.CommitLimit - value.CommitTotal) * value.PageSize}


def _process_memory(pid):
    info = psutil.Process(pid).memory_info()
    private = getattr(info, 'private', info.rss)
    return {'rss': info.rss, 'private': private,
            'peak_private': getattr(info, 'peak_pagefile', private),
            'peak_rss': getattr(info, 'peak_wset', info.rss)}


@dataclass(frozen=True)
class Limits:
    workers: int = 2
    memory_budget_mib: int = 4096
    worker_private_mib: int = 1536
    rss_overhead_mib: int = 256
    physical_reserve_mib: int = 2048
    commit_reserve_mib: int = 1024
    poll_seconds: float = 0.05

    def validate(self):
        for key in ('workers', 'memory_budget_mib', 'worker_private_mib'):
            if type(getattr(self, key)) is not int or getattr(self, key) < 1:
                raise ValueError(key + ' must be a positive integer')
        for key in ('rss_overhead_mib', 'physical_reserve_mib', 'commit_reserve_mib'):
            if type(getattr(self, key)) is not int or getattr(self, key) < 0:
                raise ValueError(key + ' must be a nonnegative integer')
        if not 0.005 <= self.poll_seconds <= 1.0:
            raise ValueError('poll_seconds must be between .005 and 1')


def admission(headroom, active_memory, limits):
    """Reserve each active worker's remaining allowance before another starts."""
    private_cap = limits.worker_private_mib * MIB
    rss_cap = private_cap + limits.rss_overhead_mib * MIB
    if len(active_memory) >= limits.workers:
        return False, 'worker_count'
    if (len(active_memory) + 1) * private_cap > limits.memory_budget_mib * MIB:
        return False, 'task_memory_budget'
    physical_needed = rss_cap + sum(max(0, rss_cap - x['rss']) for x in active_memory)
    if headroom['physical_available'] - limits.physical_reserve_mib * MIB < physical_needed:
        return False, 'physical_memory'
    commit = headroom['commit_available']
    commit_needed = private_cap + sum(max(0, private_cap - x['private']) for x in active_memory)
    if commit is not None and commit - limits.commit_reserve_mib * MIB < commit_needed:
        return False, 'commit_memory'
    return True, None


def _worker(spec, receipt_path, run_id, snapshot, engine_sha256,
            gate, parent_identity, launcher_sources):
    started = time.time()
    record = {'schema_version': 'mechanism-worker-receipt-v1', 'run_id': run_id,
              'task_id': spec['id'], 'db_path': spec['db_path'], 'pid': os.getpid(),
              'started_unix': started, 'engine_sha256': engine_sha256,
              'job_file': spec['job_file'], 'job_sha256': spec['job_sha256'],
              'resume': spec.get('resume', False),
              'requested_cache_bytes': spec.get('cache_bytes'),
              'source_snapshot': snapshot,
              'slice': {key: spec.get(key) for key in ('stop_after', 'stop_after_combinations')}}
    try:
        # No engine import or database write is allowed until the parent has
        # assigned this process to its OS-enforced memory/kill-on-close job.
        deadline = time.monotonic() + 30
        while not gate.wait(0.05):
            try:
                parent = psutil.Process(parent_identity['pid'])
                alive = parent.create_time() == parent_identity['created']
            except psutil.NoSuchProcess:
                alive = False
            if not alive or time.monotonic() >= deadline:
                raise RuntimeError('Coordinator exited or failed to authorize worker startup')
        # Hash exactly the bytes being parsed; path A->B->A cannot relabel B.
        content = Path(spec['job_file']).read_bytes()
        if hashlib.sha256(content).hexdigest() != spec['job_sha256']:
            raise ValueError('Task input bytes differ from their assigned SHA-256')
        job = json.loads(content)
        del content
        if not isinstance(job, dict):
            raise ValueError('Each task configuration must be an object')
        with DatabaseLease(spec['db_path']):
            engine = import_snapshot(snapshot['manifest_path'], snapshot['manifest_sha256'],
                                     allowed_loaded=launcher_sources)
            options = {key: spec[key] for key in ('stop_after', 'stop_after_combinations')
                       if spec.get(key) is not None}
            if spec.get('resume', False):
                if 'cache_bytes' in spec:
                    options['cache_bytes'] = spec['cache_bytes']
                result = engine.resume_disk_job(spec['db_path'], expected_job=job, **options)
            else:
                result = engine.run_disk_job(job, spec['db_path'],
                    cache_bytes=spec.get('cache_bytes', 8 * MIB), **options)
            verify_snapshot(snapshot['manifest_path'], snapshot['manifest_sha256'])
            _small_receipt(result)
            record.update(status='execution_finished', result=result)
    except DatabaseBusyError as exc:
        record.update(status='database_busy', reason=str(exc))
    except MemoryError:
        record.update(status='resource_stop', reason='worker_memory_allocation_refused',
                      interpretation='Keep the last committed transaction; no chemical exclusion follows.')
    except Exception as exc:
        record.update(status='execution_error',
                      error={'type': type(exc).__name__, 'message': str(exc)[:2000]})
    record['finished_unix'] = time.time()
    record['os_memory_at_finish'] = _process_memory(os.getpid())
    _small_receipt(record)
    _atomic_json(receipt_path, record)


def _read_receipt(path, run_id, task_id, engine_sha256):
    path = Path(path)
    if not path.is_file():
        return None
    with path.open('rb') as stream:
        data = stream.read(MAX_RECEIPT_BYTES + 1)
    if len(data) > MAX_RECEIPT_BYTES:
        raise ValueError('Worker receipt exceeds the coordinator read budget')
    receipt = json.loads(data)
    _small_receipt(receipt)
    if (receipt.get('run_id'), receipt.get('task_id'), receipt.get('engine_sha256')) != (
            run_id, task_id, engine_sha256):
        raise ValueError('Worker receipt identity differs from its assigned task')
    if receipt.get('status') not in ('execution_finished', 'execution_error', 'database_busy', 'resource_stop'):
        raise ValueError('Unsupported worker receipt status')
    return receipt


def _receipt_header(receipt, receipt_path):
    header = {key: receipt[key] for key in ('task_id', 'db_path', 'pid', 'status',
              'started_unix', 'finished_unix', 'error', 'reason') if key in receipt}
    header.update(receipt_path=str(receipt_path), receipt_sha256=_sha(receipt_path))
    return header


def _launcher_sources(worker_file):
    names = ('mechanism_batch', 'mechanism_leases', 'source_snapshot', 'windows_job')
    result = {}
    for name in names:
        module = sys.modules.get(name)
        filename = getattr(module, '__file__', None)
        if filename and Path(filename).is_file():
            result[name] = _sha(filename)
    result['__main__'] = _sha(worker_file)
    return result


class _OwnedProcess:
    def __init__(self, process, log_path):
        self.process, self.log_path = process, log_path
        self.pid = process.pid
    def is_alive(self):
        return self.process.poll() is None
    @property
    def exitcode(self):
        return self.process.poll()
    def join(self, timeout=None):
        try:
            return self.process.wait(timeout)
        except subprocess.TimeoutExpired:
            return None
    def terminate(self):
        self.process.terminate()
    def kill(self):
        self.process.kill()
    def authorize(self):
        self.process.stdin.write(b'GO\n')
        self.process.stdin.flush()
        self.process.stdin.close()
    def close_input(self):
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()


def _runtime_sites():
    paths = {str(Path(entry).resolve()) for entry in sys.path if entry and
        Path(entry).is_dir() and Path(entry).name in ('site-packages', 'dist-packages')}
    paths.add(str(Path(psutil.__file__).resolve().parent.parent))
    return sorted(paths)


def _start_worker(spec, receipt_path, run_id, snapshot, engine_sha256,
                  receipt_dir, launcher_sources, parent_identity):
    worker_file = Path(__file__).resolve().with_name('mechanism_worker.py')
    bootstrap_path = receipt_dir/(run_id + '.' + spec['id'] + '.bootstrap.json')
    bootstrap = {'task': spec, 'receipt_path': str(receipt_path), 'run_id': run_id,
        'snapshot': snapshot, 'engine_sha256': engine_sha256,
        'launcher_sources': launcher_sources, 'parent_identity': parent_identity,
        'runtime_site_dirs': _runtime_sites()}
    _atomic_json(bootstrap_path, bootstrap)
    worker_sha256 = launcher_sources['__main__']
    # Compile exactly the verified worker bytes. -I -S avoids importing caller
    # __main__, sitecustomize or wheel startup code before Job assignment.
    code = ('import sys,hashlib,pathlib;'
            'p=sys.argv.pop(1);h=sys.argv.pop(1);f=open(p,"rb");b=f.read(8388609);f.close();'
            'assert len(b)<=8388608 and hashlib.sha256(b).hexdigest()==h,"Worker source changed";'
            'm=sys.modules["__main__"];m.__file__=p;'
            'exec(compile(b,p,"exec"),m.__dict__)')
    log_path = receipt_dir/(run_id + '.' + spec['id'] + '.worker.log')
    with log_path.open('wb') as log:
        process = subprocess.Popen([sys.executable, '-I', '-S', '-u', '-c', code,
            str(worker_file), worker_sha256, str(bootstrap_path), _sha(bootstrap_path)],
            stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return _OwnedProcess(process, str(log_path))


def _terminate(process):
    if process.is_alive():
        process.terminate()
    process.join(timeout=3)
    if process.is_alive():
        process.kill()
        process.join(timeout=3)
    if process.is_alive():
        raise RuntimeError('Owned worker did not exit after termination; refusing to report a safe handoff')


def run_tasks(tasks, *, receipt_dir, engine_dir=None, engine_module='disk_backend.disk_search',
              limits=None):
    """Run independent databases with bounded process reservations.

    A task requires id, job_file and db_path. `resume` is explicit. A resource
    stop preserves the database's last committed transaction, and is never
    reported as absence of a chemical route. No unrelated process is touched.
    """
    limits = limits or Limits()
    limits.validate()
    if os.name != 'nt':
        raise NotImplementedError('Hard-protected parallel execution currently requires Windows Job Objects')
    parts = engine_module.split('.') if isinstance(engine_module, str) else []
    if not parts or any(not name.isidentifier() or keyword.iskeyword(name) for name in parts):
        raise ValueError('engine_module must be a dotted Python identifier')
    engine_dir = Path(engine_dir or Path(__file__).resolve().parent).resolve()
    engine_file = engine_dir.joinpath(*parts).with_suffix('.py')
    if not engine_file.is_file():
        engine_file = engine_dir.joinpath(*parts)/'__init__.py'
    engine_sha256 = _sha(engine_file)
    receipt_dir = Path(receipt_dir).resolve()
    receipt_dir.mkdir(parents=True, exist_ok=True)
    pending, ids, dbs, file_ids, reserved_names = [], set(), set(), set(), set()
    for raw in tasks:
        spec = dict(raw)
        task_id = spec.get('id')
        if not isinstance(task_id, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', task_id):
            raise ValueError('Task id must contain only letters, digits, dot, dash and underscore')
        if task_id in ids:
            raise ValueError('Task ids must be unique')
        ids.add(task_id)
        spec['job_file'] = str(Path(spec['job_file']).resolve())
        spec['job_sha256'] = _sha(spec['job_file'])
        spec['db_path'] = str(Path(spec['db_path']).resolve())
        # Resolve case-insensitive aliases on Windows before accepting writers.
        canonical_db = os.path.normcase(os.path.realpath(spec['db_path']))
        if canonical_db in dbs:
            raise ValueError('Independent workers cannot write the same database')
        dbs.add(canonical_db)
        family, identities = database_family(spec['db_path']), family_identities(spec['db_path'])
        if family & reserved_names:
            raise ValueError('Independent databases overlap reserved SQLite sidecar paths')
        if identities & file_ids:
            raise ValueError('Independent workers cannot write hard-linked database aliases or sidecars')
        reserved_names.update(family); file_ids.update(identities)
        if type(spec.get('resume', False)) is not bool:
            raise ValueError('resume must be a boolean')
        if 'cache_bytes' in spec and (type(spec['cache_bytes']) is not int or spec['cache_bytes'] < 0):
            raise ValueError('cache_bytes must be a nonnegative integer')
        for name in ('stop_after', 'stop_after_combinations'):
            if spec.get(name) is not None and (type(spec[name]) is not int or spec[name] < 1):
                raise ValueError(name + ' must be a positive integer')
        pending.append(spec)
    run_id = uuid.uuid4().hex
    snapshot = snapshot_entry(engine_dir, engine_module, receipt_dir/(run_id+'.sources'))
    verify_snapshot(snapshot['manifest_path'], snapshot['manifest_sha256'])
    worker_file = Path(__file__).resolve().with_name('mechanism_worker.py')
    launcher_sources = _launcher_sources(worker_file)
    parent_identity = {'pid': os.getpid(), 'created': psutil.Process().create_time()}
    active, completed, order = {}, {}, [x['id'] for x in pending]
    samples = {'peak_parent_private': 0, 'peak_worker_private': {},
               'peak_worker_rss': {}, 'maximum_active_workers': 0, 'job_assignments': {}}
    blocked = None
    job_guard = WindowsJob(limits.worker_private_mib*MIB, limits.memory_budget_mib*MIB)
    try:
        while pending or active:
            memory = {}
            for task_id, item in list(active.items()):
                process, spec, receipt_path = item
                if not process.is_alive():
                    process.join()
                    receipt = _read_receipt(receipt_path, run_id, task_id, engine_sha256)
                    if receipt is not None:
                        observed_final = receipt.get('os_memory_at_finish', {})
                        samples['peak_worker_private'][task_id] = max(
                            samples['peak_worker_private'].get(task_id, 0), observed_final.get('peak_private', 0))
                        samples['peak_worker_rss'][task_id] = max(
                            samples['peak_worker_rss'].get(task_id, 0), observed_final.get('peak_rss', 0))
                    process.close_input()
                    completed[task_id] = _receipt_header(receipt, receipt_path) if receipt else {
                        'task_id': task_id, 'db_path': spec['db_path'],
                        'status': 'worker_crashed', 'exitcode': process.exitcode,
                        'interpretation': 'Execution stopped; inspect the last committed checkpoint.'}
                    completed[task_id]['exitcode'] = process.exitcode
                    if process.exitcode != 0:
                        completed[task_id]['receipt_status'] = completed[task_id].get('status')
                        completed[task_id]['status'] = 'worker_crashed'
                        completed[task_id]['interpretation'] = (
                            'Nonzero worker exit; a written receipt does not establish completed execution.')
                    del active[task_id]
                    continue
                try:
                    observed = _process_memory(process.pid)
                except psutil.NoSuchProcess:
                    continue
                memory[task_id] = observed
                samples['peak_worker_private'][task_id] = max(
                    samples['peak_worker_private'].get(task_id, 0), observed['peak_private'])
                samples['peak_worker_rss'][task_id] = max(
                    samples['peak_worker_rss'].get(task_id, 0), observed['peak_rss'])
            headroom = system_headroom()
            cause, victim = None, None
            for task_id, observed in memory.items():
                if observed['private'] > limits.worker_private_mib * MIB:
                    cause, victim = 'worker_private_limit', task_id
                    break
                if observed['rss'] > (limits.worker_private_mib + limits.rss_overhead_mib) * MIB:
                    cause, victim = 'worker_rss_limit', task_id
                    break
            if victim is None and memory and (
                    headroom['physical_available'] < limits.physical_reserve_mib * MIB or
                    headroom['commit_available'] is not None and
                    headroom['commit_available'] < limits.commit_reserve_mib * MIB):
                victim = max(memory, key=lambda key: memory[key]['private'])
                cause = 'system_memory_reserve'
            if victim is not None:
                process, spec, receipt_path = active.pop(victim)
                _terminate(process)
                final = _read_receipt(receipt_path, run_id, victim, engine_sha256)
                process.close_input()
                completed[victim] = _receipt_header(final, receipt_path) if final else {
                    'task_id': victim, 'db_path': spec['db_path'], 'status': 'resource_stop',
                    'reason': cause, 'observed': memory[victim], 'system': headroom,
                    'interpretation': 'Keep the last committed checkpoint; no chemical exclusion follows.'}
                completed[victim]['exitcode'] = process.exitcode
                if process.exitcode != 0:
                    completed[victim]['receipt_status'] = completed[victim].get('status')
                    completed[victim].update(status='resource_stop', reason=cause,
                                            observed=memory[victim], system=headroom)
                continue
            parent = _process_memory(os.getpid())
            samples['peak_parent_private'] = max(samples['peak_parent_private'], parent['private'])
            if pending:
                # Sampled active processes reserve their whole remaining cap;
                # a process racing to exit retains the conservative full cap.
                observed = [memory.get(key, {'private': 0, 'rss': 0}) for key in active]
                allowed, blocked = admission(headroom, observed, limits)
                if allowed:
                    spec = pending.pop(0)
                    receipt_path = receipt_dir / (run_id + '.' + spec['id'] + '.json')
                    process = _start_worker(spec, receipt_path, run_id, snapshot,
                        engine_sha256, receipt_dir, launcher_sources, parent_identity)
                    active[spec['id']] = (process, spec, receipt_path)
                    try:
                        samples['job_assignments'][spec['id']] = job_guard.assign(process.pid)
                        process.authorize()
                    except BaseException:
                        process.close_input()
                        _terminate(process)
                        raise
                    samples['maximum_active_workers'] = max(
                        samples['maximum_active_workers'], len(active))
                    continue
                if not active:
                    break
            if active:
                time.sleep(limits.poll_seconds)
        job_metrics = job_guard.metrics()
    except BaseException:
        job_guard.close()
        for process, _, _ in active.values():
            _terminate(process)
            process.close_input()
        raise
    finally:
        job_guard.close()
    summary = {'schema_version': 'mechanism-batch-execution-v1', 'run_id': run_id,
        'status': 'resource_wait' if pending else 'executions_finished',
        'results': [completed[key] for key in order if key in completed],
        'pending_task_ids': [spec['id'] for spec in pending],
        'resource_wait_reason': blocked if pending else None,
        'limits': vars(limits), 'resources': samples,
        'engine_file': str(engine_file), 'engine_sha256': engine_sha256,
        'coordinator_sha256': _sha(__file__),
        'source_snapshot': snapshot, 'launcher_sources': launcher_sources,
        'os_job': job_metrics,
        'enforcement': {'process_private_commit': 'Windows Job Object',
                        'batch_private_commit': 'Windows Job Object',
                        'rss_and_global_reserves': 'best-effort polling',
                        'startup': 'isolated minimal worker; no caller main/site setup before assignment',
                        'platform': 'Windows'},
        'parallel_scope': 'independent databases; single coordinator per reaction network',
        'interpretation': 'Execution receipts do not establish target discovery or chemical validity.'}
    summary['worker_outcomes'] = dict(Counter(x['status'] for x in completed.values()))
    summary['all_workers_completed_execution'] = (not pending and
        all(x['status'] == 'execution_finished' and x.get('exitcode') == 0
            for x in completed.values()))
    _atomic_json(receipt_dir / (run_id + '.summary.json'), summary)
    return summary


def batch_capabilities():
    return {'supported_here': os.name == 'nt', 'hard_limit_platforms': ['Windows'],
        'worker_start': 'isolated -I -S subprocess; no caller main re-import',
        'private_commit_limits': 'OS Job Object process and aggregate limits',
        'rss_and_global_reserves': 'best-effort polling',
        'coordinator_exit': 'assigned process tree killed on final Job handle close',
        'database_ownership': 'cross-process worker lease, including SQLite sidecar aliases',
        'source': 'byte-verified private source snapshot with package imports',
        'scope': 'independent tasks; one coordinator per reaction network'}
