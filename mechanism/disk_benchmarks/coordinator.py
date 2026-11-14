"""Bounded parallel slices for the frozen polymer mechanism benchmark."""
import hashlib
import json
import os
from pathlib import Path
import sys

from .bundle import (INTEGRATION, capture_bundle, file_sha256, require_source_root, verify_bundle,
                     write_json_exclusive)
from .frozen_jobs import canonical_bytes, load_manifest
from .records import TERMINAL, append_record, progress, read_records

if str(INTEGRATION) not in sys.path:
    sys.path.insert(0, str(INTEGRATION))
from mechanism_batch import Limits, run_tasks
from source_snapshot import verify_snapshot

MIB = 1024 ** 2
DEFAULT_EXECUTION = {'workers': 2, 'memory_budget_mib': 3072, 'worker_private_mib': 1536,
                     'rss_overhead_mib': 256, 'physical_reserve_mib': 5120,
                     'commit_reserve_mib': 1536, 'poll_seconds': 0.05,
                     'cache_bytes': 128 * MIB, 'stop_after': 16,
                     'stop_after_combinations': 128}


class RunLock:
    """Process-lifetime lock; never touches unrelated databases or processes."""
    def __init__(self, directory):
        self.path = Path(directory) / '.benchmark.lock'
        self.file = None

    def __enter__(self):
        self.file = self.path.open('a+b')
        self.file.seek(0)
        if self.file.read(1) == b'':
            self.file.write(b'0'); self.file.flush()
        self.file.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.file.close(); self.file = None
            raise RuntimeError('Another coordinator owns this benchmark run') from None
        return self

    def __exit__(self, *unused):
        self.file.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(self.file.fileno(), fcntl.LOCK_UN)
        self.file.close()


def prepare(run_dir, software_summary, software_verification, *, source_root=None):
    require_source_root(source_root)
    run_dir = Path(run_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=False)
    lock = capture_bundle(run_dir, software_summary, software_verification)
    lock['execution'] = dict(DEFAULT_EXECUTION)
    lock['run_id'] = hashlib.sha256(canonical_bytes(lock)).hexdigest()[:16]
    write_json_exclusive(run_dir / 'source_lock.json', lock)
    return {'run_dir': str(run_dir), 'run_id': lock['run_id'],
            'source_lock_sha256': file_sha256(run_dir / 'source_lock.json'),
            'source_manifest_sha256': lock['sealed']['manifest_sha256'],
            'status': 'prepared', 'chemical_cases_started': 0}


def _load_lock(run_dir):
    run_dir = Path(run_dir).resolve(strict=True)
    path = run_dir / 'source_lock.json'
    lock = json.loads(path.read_bytes())
    expected_id = hashlib.sha256(canonical_bytes({k: v for k, v in lock.items() if k != 'run_id'})).hexdigest()[:16]
    if lock.get('run_id') != expected_id or lock.get('execution') != DEFAULT_EXECUTION:
        raise ValueError('Benchmark source or execution settings differ from the frozen run')
    if Path(lock['sealed']['snapshot_root']).resolve().parent != (run_dir / 'sealed').resolve():
        raise ValueError('Sealed source directory is outside the benchmark run')
    for item in lock['jobs'].values():
        if Path(item['path']).resolve().parent != (run_dir / 'jobs').resolve():
            raise ValueError('A frozen task is outside the benchmark run')
    verify_bundle(lock)
    return run_dir, lock, file_sha256(path)


def _runtime_matches(actual, software):
    versions, native = software['runtime'], software['native_runtime']
    required = {'python', 'rdkit', 'sqlite', 'psutil', 'package_versions',
                'native_files', 'tested_binary_sha256'}
    if not isinstance(actual, dict) or set(actual) != required:
        raise ValueError('Worker runtime fingerprint is missing or has unexpected fields')
    for key in ('python', 'rdkit', 'sqlite', 'psutil'):
        if actual.get(key) != versions.get(key):
            raise ValueError('Worker runtime version differs from the 43-check suite: ' + key)
    packages = actual['package_versions']
    if not isinstance(packages, dict) or set(packages) != {'networkx', 'numpy', 'yaml'}:
        raise ValueError('Worker package-version fingerprint is incomplete')
    for key, value in packages.items():
        if native.get(key) != value:
            raise ValueError('Worker package version differs from the 43-check suite: ' + key)
    tested = {os.path.normcase(os.path.realpath(path)): digest
              for path, digest in native['binary_sha256'].items()}
    observed = actual['tested_binary_sha256']
    if (not isinstance(observed, dict) or len(observed) != len(tested) or
            {os.path.normcase(os.path.realpath(path)): digest for path, digest in observed.items()} != tested):
        raise ValueError('Worker full tested-native binary fingerprint is incomplete or differs')
    roles = {'python_executable': os.path.normcase(os.path.realpath(sys.executable)),
             'rdkit_rdBase': '/rdkit/rdbase.pyd', 'rdkit_rdchem': '/rdkit/chem/rdchem.pyd',
             'sqlite_module': '/dlls/_sqlite3.pyd', 'psutil_native': '/psutil/_psutil_windows.pyd'}
    files = actual['native_files']
    if not isinstance(files, dict) or set(files) != set(roles):
        raise ValueError('Worker loaded-native fingerprint is incomplete')
    for name, item in actual['native_files'].items():
        if not isinstance(item, dict) or set(item) != {'path', 'sha256'}:
            raise ValueError('Malformed worker native-runtime identity: ' + name)
        path = os.path.normcase(os.path.realpath(item['path']))
        expected = roles[name]
        path_matches = (path == expected if name == 'python_executable'
                        else path.replace('\\', '/').lower().endswith(expected))
        if not path_matches or tested.get(path) != item['sha256']:
            raise ValueError('Worker native runtime differs from the 43-check suite: ' + name)


def _receipt(summary, row, lock, task):
    if row.get('exitcode') != 0:
        raise ValueError('Worker did not exit successfully')
    path = Path(row['receipt_path'])
    if file_sha256(path) != row['receipt_sha256']:
        raise ValueError('Worker receipt SHA-256 differs')
    if path.stat().st_size > MIB:
        raise ValueError('Worker receipt exceeds the batch bound')
    data = json.loads(path.read_bytes())
    if (data.get('run_id') != summary['run_id'] or data.get('task_id') != row['task_id'] or
            data.get('job_sha256') != lock['jobs'][row['task_id']]['sha256'] or
            Path(data['db_path']).resolve() != Path(task['db_path']).resolve() or
            data.get('engine_sha256') != summary['engine_sha256'] or
            data.get('source_snapshot') != summary['source_snapshot'] or
            data.get('resume') is not task['resume'] or
            data.get('requested_cache_bytes') != task['cache_bytes'] or
            data.get('slice') != {key: task[key] for key in ('stop_after', 'stop_after_combinations')} or
            data.get('status') != 'execution_finished'):
        raise ValueError('Worker receipt identity or job differs from its assignment')
    result = data['result']
    _runtime_matches(result['runtime'], lock['software'])
    assessment = result.get('assessment')
    if isinstance(assessment, dict) and assessment.get('status') != 'error':
        evaluator = assessment.get('evaluator', {})
        case = next(case for case in load_manifest()['cases'] if case['id'] == row['task_id'])
        case_sha = hashlib.sha256(json.dumps(case, sort_keys=True, ensure_ascii=True,
                                             separators=(',', ':')).encode()).hexdigest()
        if (assessment.get('case_id') != row['task_id'] or
                assessment.get('case_sha256') != case_sha or
                evaluator.get('sha256') != lock['sources']['disk_photo_assessment.py'] or
                evaluator.get('original_v2_sha256') != lock['photo_v2_original']['sha256'] or
                assessment.get('generation_source_sha256') != lock['software']['private_source_sha256'] or
                assessment.get('backend_source_sha256') != lock['software']['backend_source_sha256'] or
                assessment.get('validation_source_sha256') != {
                    'disk_validation.py': lock['sources']['disk_validation.py'],
                    'validation_network.py': lock['sources']['validation_network.py']}):
            raise ValueError('Evaluation source, validator or frozen case provenance differs')
    final_statuses = ('passed', 'exhausted_verified', 'evaluation_pending_verified')
    if result.get('status') in final_statuses and result.get('operation') in ('assessment', 'reverification'):
        snapshot = result.get('snapshot', {})
        snapshot_path = Path(snapshot.get('path', '')).resolve(strict=True)
        expected_parent = Path(lock['jobs'][row['task_id']]['path']).resolve().parent.parent / 'cases' / row['task_id'] / 'snapshots'
        if (snapshot_path.parent != expected_parent.resolve() or
                file_sha256(snapshot_path) != snapshot.get('sha256') or
                snapshot_path.stat().st_size != snapshot.get('size_bytes') or
                result.get('verification', {}).get('status') != 'passed'):
            raise ValueError('Full snapshot verification evidence differs')
        if result.get('operation') == 'assessment':
            expected_assessment = {'passed': 'matched', 'exhausted_verified': 'not_matched',
                                   'evaluation_pending_verified': 'pending'}[result['status']]
            if (assessment.get('status') != expected_assessment or
                    (result['status'] == 'passed') != (assessment.get('accepted_count', 0) > 0)):
                raise ValueError('Final status differs from the strict path assessment')
        if result.get('operation') == 'assessment':
            cursor = result.get('cursor', {})
            logical = snapshot.get('source_cursor', {})
            if any(cursor.get(key) != value for key, value in logical.items()):
                raise ValueError('Snapshot provenance differs from the evaluated source cursor')
            detail = result.get('assessment_detail', {})
            detail_path = Path(detail.get('path', '')).resolve(strict=True)
            if (detail_path.parent != snapshot_path.parent or file_sha256(detail_path) != detail.get('sha256') or
                    detail_path.stat().st_size != detail.get('size_bytes')):
                raise ValueError('Per-path assessment evidence differs')
        counts = result.get('cursor', {}).get('counts', {})
        check = result['verification']
        if (check.get('events_verified') != counts.get('events') or
                check.get('transitions_verified') != counts.get('transitions') or
                check.get('paths_replayed') != counts.get('paths')):
            raise ValueError('Full verifier did not cover every saved event, transition and path')
    return result


def _batch(run_dir, lock, lock_sha, case_ids, operation, *, snapshots=None):
    if not case_ids:
        return True
    workers = {'search': 'search_worker', 'assessment': 'assessment_worker',
               'topology': 'topology_worker', 'reverification': 'reverification_worker'}
    worker = workers[operation]
    execution = lock['execution']
    limits = Limits(**{key: execution[key] for key in (
        'workers', 'memory_budget_mib', 'worker_private_mib', 'rss_overhead_mib',
        'physical_reserve_mib', 'commit_reserve_mib', 'poll_seconds')})
    tasks = []
    for case_id in case_ids:
        case_dir = run_dir / 'cases' / case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        db = Path(snapshots[case_id]).resolve(strict=True) if operation == 'reverification' else case_dir / 'checkpoint.sqlite'
        if operation == 'reverification' and db.parent != (case_dir / 'snapshots').resolve():
            raise ValueError('Fixed snapshot is outside its frozen case directory')
        tasks.append({'id': case_id, 'job_file': lock['jobs'][case_id]['path'],
                      'db_path': str(db), 'resume': db.exists(),
                      'cache_bytes': execution['cache_bytes'],
                      'stop_after': execution['stop_after'],
                      'stop_after_combinations': execution['stop_after_combinations']})
    receipts = run_dir / 'receipts' / operation
    summary = run_tasks(tasks, receipt_dir=receipts,
                        engine_dir=lock['sealed']['snapshot_root'],
                        engine_module='disk_benchmarks.' + worker, limits=limits)
    verify_bundle(lock)
    captured = verify_snapshot(summary['source_snapshot']['manifest_path'],
                               summary['source_snapshot']['manifest_sha256'])
    if ({x['path']: x['sha256'] for x in captured['files']} != lock['sources'] or
            Path(captured['source_root']).resolve() != Path(lock['sealed']['snapshot_root']).resolve() or
            captured['engine_module'] != 'disk_benchmarks.' + worker):
        raise ValueError('Batch worker source snapshot differs from the sealed run')
    if summary['engine_sha256'] != lock['sources']['disk_benchmarks/' + worker + '.py']:
        raise ValueError('Batch worker entry differs from the sealed run')
    expected_launchers = {name[:-3]: lock['launchers'][name] for name in
                          ('mechanism_batch.py', 'mechanism_leases.py', 'source_snapshot.py', 'windows_job.py')}
    expected_launchers['__main__'] = lock['launchers']['mechanism_worker.py']
    if summary['launcher_sources'] != expected_launchers:
        raise ValueError('Batch launcher sources differ from the run lock')
    if summary['limits'] != vars(limits):
        raise ValueError('Batch resource guard differs from the run lock')
    summary_path = receipts / (summary['run_id'] + '.summary.json')
    summary_ref = {'path': str(summary_path), 'sha256': file_sha256(summary_path)}
    okay = True
    rows = {row['task_id']: row for row in summary['results']}
    if (len(rows) != len(summary['results']) or set(rows) & set(summary['pending_task_ids']) or
            set(rows) | set(summary['pending_task_ids']) != set(case_ids)):
        raise ValueError('Batch did not account for every assigned case exactly once')
    for task in tasks:
        case_id = task['id']
        row = rows.get(case_id)
        if row is None or row.get('status') != 'execution_finished':
            append_record(run_dir, lock['run_id'], lock_sha, 'execution_stop', case_id,
                          {'operation': operation, 'summary': summary_ref,
                           'worker': row, 'pending': case_id in summary['pending_task_ids'],
                           'reason': summary.get('resource_wait_reason')})
            okay = False
            continue
        if Path(row['receipt_path']).resolve().parent != receipts.resolve():
            raise ValueError('Worker receipt is outside its assigned receipt directory')
        result = _receipt(summary, row, lock, task)
        if result.get('operation') != {'search': 'search_slice', 'assessment': 'assessment',
                                       'topology': 'topology',
                                       'reverification': 'reverification'}[operation]:
            raise ValueError('Worker returned an unexpected operation')
        append_record(run_dir, lock['run_id'], lock_sha, operation, case_id,
                      {'summary': summary_ref, 'receipt': {'path': row['receipt_path'],
                       'sha256': row['receipt_sha256']}, 'worker_exitcode': row['exitcode'],
                       'worker_result': result})
        if result.get('status') in ('verification_failed', 'assessment_failed'):
            okay = False
    return okay


def status(run_dir):
    run_dir, lock, lock_sha = _load_lock(run_dir)
    report = progress(read_records(run_dir, lock['run_id'], lock_sha))
    report.update(run_id=lock['run_id'], source_lock_sha256=lock_sha,
                  run_dir=str(run_dir), source_manifest_sha256=lock['sealed']['manifest_sha256'])
    return report


def advance(run_dir):
    """Run one fair turn, with a bounded slice for each chosen case."""
    run_dir, lock, lock_sha = _load_lock(run_dir)
    with RunLock(run_dir):
        report = progress(read_records(run_dir, lock['run_id'], lock_sha))
        topo = report['cases']['holdout_shared_crosslink_cycle']
        if topo['status'] == 'pending':
            if not _batch(run_dir, lock, lock_sha, [topo['case_id']], 'topology'):
                return {**status(run_dir), 'execution_interrupted': True}
            report = progress(read_records(run_dir, lock['run_id'], lock_sha))
        if report['counts']['error']:
            return status(run_dir)
        order = {case['id']: i for i, case in enumerate(load_manifest()['cases'])}
        pending = [x for x in report['cases'].values() if x['kind'] == 'periodic_repeat'
                   and x['status'] not in TERMINAL and x['status'] != 'error']
        pending.sort(key=lambda x: (x['last_search_sequence'], order[x['case_id']]))
        chosen = [x['case_id'] for x in pending[:lock['execution']['workers']]]
        existing = [name for name in chosen if (run_dir / 'cases' / name / 'checkpoint.sqlite').is_file()]
        if existing and not _batch(run_dir, lock, lock_sha, existing, 'assessment'):
            return {**status(run_dir), 'execution_interrupted': True}
        report = progress(read_records(run_dir, lock['run_id'], lock_sha))
        if report['counts']['error']:
            return status(run_dir)
        search = [name for name in chosen if report['cases'][name]['status'] not in TERMINAL]
        if search:
            if not _batch(run_dir, lock, lock_sha, search, 'search'):
                return {**status(run_dir), 'execution_interrupted': True}
        return status(run_dir)


def verify(run_dir, case_ids=None):
    """Reassess and fully reverify the published fixed snapshot of each pass."""
    run_dir, lock, lock_sha = _load_lock(run_dir)
    with RunLock(run_dir):
        report = progress(read_records(run_dir, lock['run_id'], lock_sha))
        selected = case_ids or [name for name, item in report['cases'].items()
                                if item['status'] in TERMINAL and item['kind'] == 'periodic_repeat'
                                and item.get('snapshot')]
        for name in selected:
            if (name not in report['cases'] or report['cases'][name]['status'] not in TERMINAL or
                    not report['cases'][name].get('snapshot')):
                raise ValueError('Only finalized chemical snapshots can be reverified')
        for i in range(0, len(selected), lock['execution']['workers']):
            group = selected[i:i+lock['execution']['workers']]
            snapshots = {name: report['cases'][name]['snapshot']['path'] for name in group}
            if not _batch(run_dir, lock, lock_sha, group, 'reverification', snapshots=snapshots):
                break
        if case_ids is None and report['cases']['holdout_shared_crosslink_cycle']['status'] == 'passed':
            _batch(run_dir, lock, lock_sha, ['holdout_shared_crosslink_cycle'], 'topology')
        return status(run_dir)
