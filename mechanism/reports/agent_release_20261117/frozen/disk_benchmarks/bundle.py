"""Freeze the executable sources, inputs and launcher identity for a run."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

from .frozen_jobs import FROZEN_SHA256, canonical_bytes, frozen_jobs

HERE = Path(__file__).resolve().parent
if (HERE.parent / 'disk_backend').is_dir() and (HERE.parent / 'mechanism_batch.py').is_file():
    # Published repo: packages, launchers and audit modules live at its root.
    ROOT = WORK = HERE.parent
    INTEGRATION = AUDIT = ROOT
    AUDIT_EVIDENCE = ROOT / 'validation' / 'fixtures'
    ORIGINAL_PHOTO = ROOT / 'validation' / 'photo_v2_original.py'
elif (HERE.parent / 'disk_backend').is_dir() and (HERE.parent / 'disk_api_integration').is_dir():
    # Workspace: launchers and validation helpers are separate work subdirs.
    WORK = HERE.parent
    ROOT = WORK.parent
    INTEGRATION = WORK / 'disk_api_integration'
    AUDIT = WORK / 'disk_backend_audit'
    AUDIT_EVIDENCE = AUDIT
    ORIGINAL_PHOTO = ROOT / 'outputs' / 'mechanism_photo_assessment.py'
else:
    raise RuntimeError('Benchmark package is not in a supported workspace or release-root layout')
LAUNCHER_NAMES = ('mechanism_batch.py', 'mechanism_worker.py', 'mechanism_leases.py',
                  'source_snapshot.py', 'windows_job.py')
AUDIT_NAMES = ('disk_validation.py', 'validation_network.py', 'disk_photo_assessment.py')
AUDIT_SOURCE_SHA256 = {
    'disk_photo_assessment.py': '856dbaa072621d1d9d6d0604fdf220c63efb57c17808802fab9243972ce26999',
    'disk_validation.py': '8f1716e364f3fbf92ad843131627a9352f46d1b21345e33b68587eee5f8760c9',
    'validation_network.py': '4c6798008a78abf1d29fa134bef3d32aa0d98ee925291a54b78d85152fecfad1'}
AUDIT_EVIDENCE_SHA256 = {
    'disk_photo_assessment_result.json': '32e404a5d36122d93191e25dc144c86de9174c6ffb1e586ea862da3a51fa4c67',
    'staged_photo_import_result.json': 'e7aa0e29483cc29a31e815248f92de4d104ccb3906fc6ecfe8f10dfe295d5b11',
    'photo_output_protection_result.json': 'dc11c78bd109281849b4767c414c482084cc41339b2b19e876c253aed18b9308'}
ORIGINAL_PHOTO_SHA256 = 'a36c40af937609a3a7674f2ccb2fab0994b22da4f0d263c9641c84f1afd814f6'
SOFTWARE_SUMMARY_SHA256 = 'abe3900c44e17973ad0083954bb69873abcf2a737fac0cc6b3bc2705852da397'
SOFTWARE_VERIFICATION_SHA256 = '2c9aa4a53b402e2dd5d63dd051677d6a5b81db27399743c1f96bb6588a11acb2'


def file_sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _source_files():
    """Only ordinary package sources and explicitly selected data are staged."""
    result = {}
    backend = WORK / 'disk_backend'
    for parent in (backend, backend / 'src'):
        for path in sorted(parent.glob('*.py')):
            result[path.relative_to(WORK).as_posix()] = path
    result['disk_backend/original_sources.json'] = backend / 'original_sources.json'
    for name in AUDIT_NAMES:
        result[name] = AUDIT / name
    for path in sorted(HERE.glob('*.py')):
        result['disk_benchmarks/' + path.name] = path
    result['disk_benchmarks/frozen_manifest.json'] = HERE / 'frozen_manifest.json'
    return result


def _copy_checked(source, destination):
    source = Path(source)
    if source.is_symlink() or not source.is_file():
        raise ValueError('Missing or linked source file: ' + str(source))
    before = source.stat()
    expected = file_sha256(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open('rb') as src, destination.open('xb') as dst:
        shutil.copyfileobj(src, dst, 128 * 1024)
        dst.flush()
        os.fsync(dst.fileno())
    after = source.stat()
    if ((before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or
            file_sha256(source) != expected or file_sha256(destination) != expected):
        raise ValueError('Source changed during capture: ' + str(source))
    return expected


def launcher_hashes():
    return {name: file_sha256(INTEGRATION / name) for name in LAUNCHER_NAMES}


def require_source_root(source_root):
    if source_root is not None and Path(source_root).resolve() != ROOT.resolve():
        raise ValueError('Explicit source root does not contain the currently imported benchmark package')


def write_json_exclusive(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(canonical_bytes(value) + b'\n')
        stream.flush()
        os.fsync(stream.fileno())


def _software_evidence(summary_path, verification_path, sources):
    if file_sha256(summary_path) != SOFTWARE_SUMMARY_SHA256:
        raise ValueError('Software summary bytes are not the approved frozen 43-check report')
    if file_sha256(verification_path) != SOFTWARE_VERIFICATION_SHA256:
        raise ValueError('Independent software verification bytes differ')
    summary = json.loads(Path(summary_path).read_bytes())
    verification = json.loads(Path(verification_path).read_bytes())
    expected_groups = {'CORE': {'passed': 31, 'executed': 31, 'requested': 31},
                       'LEGACY': {'passed': 12, 'executed': 12, 'requested': 12}}
    if (summary.get('schema_version') != 'disk-bound-software-validation-v1' or
            summary.get('status') != 'passed' or summary.get('groups') != expected_groups or
            summary.get('sources_tests_and_harness_unchanged') is not True or
            summary.get('native_runtime_issues') != [] or len(summary.get('tests', [])) != 43 or
            not all(item.get('passed') is True and item.get('exit_code') == 0 for item in summary['tests'])):
        raise ValueError('Software validation did not pass all 43 checks unchanged')
    if (verification.get('schema_version') != 'disk-bound-software-validation-verification-v1' or
            verification.get('status') != 'passed' or
            verification.get('verified_summary_sha256') != SOFTWARE_SUMMARY_SHA256 or
            verification.get('tests_verified') != 43 or verification.get('groups') != expected_groups):
        raise ValueError('Independent verification does not establish the frozen 43-check report')
    for name, digest in summary['private_source_sha256'].items():
        if sources.get('disk_backend/src/' + name) != digest:
            raise ValueError('Tested generator source differs from bundle: ' + name)
    for name, digest in summary['backend_source_sha256'].items():
        if sources.get('disk_backend/' + name) != digest:
            raise ValueError('Tested SQLite backend differs from bundle: ' + name)
    for key in ('private_source_sha256', 'backend_source_sha256', 'runtime'):
        if verification.get(key) != summary.get(key):
            raise ValueError('Independent software verification differs: ' + key)
    native = summary['native_runtime_before']
    if native != summary['native_runtime_after']:
        raise ValueError('Native runtime changed during software checks')
    for path, digest in native['binary_sha256'].items():
        if file_sha256(path) != digest:
            raise ValueError('Tested native-runtime bytes differ: ' + path)
    return {'summary_path': str(Path(summary_path).resolve()),
            'summary_sha256': SOFTWARE_SUMMARY_SHA256,
            'verification_path': str(Path(verification_path).resolve()),
            'verification_sha256': SOFTWARE_VERIFICATION_SHA256,
            'runtime': summary['runtime'], 'native_runtime': native,
            'private_source_sha256': summary['private_source_sha256'],
            'backend_source_sha256': summary['backend_source_sha256'],
            'tests': {item['test']: item['test_sha256'] for item in summary['tests']},
            'harness_sha256': summary['harness_sha256']}


def _audit_evidence(paths, sources, software):
    if any(sources.get(name) != digest for name, digest in AUDIT_SOURCE_SHA256.items()):
        raise ValueError('Audited photo or verification source differs from the frozen version')
    evidence = {}
    for name, expected in AUDIT_EVIDENCE_SHA256.items():
        path = Path(paths[name])
        if file_sha256(path) != expected:
            raise ValueError('Photo/validator test evidence differs: ' + name)
        data = json.loads(path.read_bytes())
        if data.get('status') != 'passed':
            raise ValueError('Photo/validator tests did not pass: ' + name)
        evidence[name] = {'path': str(path.resolve()), 'sha256': expected}
    photo = json.loads(Path(paths['disk_photo_assessment_result.json']).read_bytes())
    staged = json.loads(Path(paths['staged_photo_import_result.json']).read_bytes())
    protection = json.loads(Path(paths['photo_output_protection_result.json']).read_bytes())
    if (photo.get('adapter_sha256') != sources['disk_photo_assessment.py'] or
            photo.get('original_v2_sha256') != ORIGINAL_PHOTO_SHA256 or
            photo.get('generation_source_sha256') != software['private_source_sha256'] or
            photo.get('backend_source_sha256') != software['backend_source_sha256'] or
            staged.get('photo_sha256') != sources['disk_photo_assessment.py'] or
            staged.get('verifier_sha256') != sources['disk_validation.py'] or
            protection.get('photo_sha256') != sources['disk_photo_assessment.py']):
        raise ValueError('Photo/validator evidence was produced from different sources')
    return evidence


def capture_bundle(run_dir, software_summary, software_verification):
    """Create a new source bundle; called only after software checks are frozen."""
    from source_snapshot import snapshot_entry, verify_snapshot
    run_dir = Path(run_dir).resolve()
    staging = run_dir / 'source_stage'
    staging.mkdir(parents=True, exist_ok=False)
    copied = {name: _copy_checked(source, staging.joinpath(*name.split('/')))
              for name, source in _source_files().items()}
    if copied['disk_benchmarks/frozen_manifest.json'] != FROZEN_SHA256:
        raise ValueError('Frozen case source bytes differ')
    evidence = run_dir / 'evidence' / 'photo_v2_original.py'
    if _copy_checked(ORIGINAL_PHOTO, evidence) != ORIGINAL_PHOTO_SHA256:
        raise ValueError('Original strict photo v2 bytes differ')
    sealed = snapshot_entry(staging, 'disk_benchmarks.search_worker', run_dir / 'sealed')
    manifest = verify_snapshot(sealed['manifest_path'], sealed['manifest_sha256'])
    entries = {item['path']: item['sha256'] for item in manifest['files']}
    if entries != copied:
        raise ValueError('Sealed source snapshot does not match the captured source set')
    evidence_summary = run_dir / 'evidence' / 'software_summary.json'
    evidence_verification = run_dir / 'evidence' / 'software_verification.json'
    _copy_checked(software_summary, evidence_summary)
    _copy_checked(software_verification, evidence_verification)
    software = _software_evidence(evidence_summary, evidence_verification, entries)
    audit_paths = {}
    for name in AUDIT_EVIDENCE_SHA256:
        target = run_dir / 'evidence' / name
        _copy_checked(AUDIT_EVIDENCE / name, target)
        audit_paths[name] = target
    audit = _audit_evidence(audit_paths, entries, software)
    jobs_dir = run_dir / 'jobs'
    jobs = {}
    for name, job in frozen_jobs().items():
        path = jobs_dir / (name + '.json')
        write_json_exclusive(path, job)
        jobs[name] = {'path': str(path), 'sha256': file_sha256(path)}
    topology = jobs_dir / 'holdout_shared_crosslink_cycle.json'
    write_json_exclusive(topology, {'case_id': 'holdout_shared_crosslink_cycle',
                                    'manifest_sha256': FROZEN_SHA256})
    jobs['holdout_shared_crosslink_cycle'] = {'path': str(topology), 'sha256': file_sha256(topology)}
    return {'schema': 'disk-benchmark-source-lock-v1', 'frozen_manifest_sha256': FROZEN_SHA256,
            'photo_v2_original': {'path': str(evidence), 'sha256': ORIGINAL_PHOTO_SHA256},
            'sources': entries, 'sealed': sealed, 'launchers': launcher_hashes(),
            'software': software, 'audit': audit, 'jobs': jobs}


def verify_bundle(lock):
    from source_snapshot import verify_snapshot
    if lock.get('schema') != 'disk-benchmark-source-lock-v1' or lock.get('frozen_manifest_sha256') != FROZEN_SHA256:
        raise ValueError('Unknown benchmark source lock')
    manifest = verify_snapshot(lock['sealed']['manifest_path'], lock['sealed']['manifest_sha256'])
    if {item['path']: item['sha256'] for item in manifest['files']} != lock['sources']:
        raise ValueError('Sealed source inventory differs from the run lock')
    if launcher_hashes() != lock['launchers']:
        raise ValueError('Batch launcher source differs from the run lock')
    local_names = {path.name for path in HERE.glob('*.py')}
    locked_names = {name.split('/', 1)[1] for name in lock['sources']
                    if name.startswith('disk_benchmarks/') and name.endswith('.py')}
    if local_names != locked_names or any(
            file_sha256(HERE / name) != lock['sources']['disk_benchmarks/' + name]
            for name in locked_names):
        raise ValueError('Benchmark driver or worker sources differ from the run lock')
    if file_sha256(lock['photo_v2_original']['path']) != ORIGINAL_PHOTO_SHA256:
        raise ValueError('Archived original photo evaluator differs')
    software = lock['software']
    if _software_evidence(software['summary_path'], software['verification_path'], lock['sources']) != software:
        raise ValueError('Software validation or native-runtime evidence differs from the run lock')
    if _audit_evidence({name: entry['path'] for name, entry in lock['audit'].items()},
                       lock['sources'], software) != lock['audit']:
        raise ValueError('Photo/validator evidence differs from the run lock')
    expected_jobs = frozen_jobs()
    for name, entry in lock['jobs'].items():
        path = Path(entry['path'])
        if file_sha256(path) != entry['sha256']:
            raise ValueError('Frozen job bytes differ: ' + name)
        actual = json.loads(path.read_bytes())
        if name in expected_jobs:
            if canonical_bytes(actual) != canonical_bytes(expected_jobs[name]):
                raise ValueError('Frozen job fields differ: ' + name)
        elif name == 'holdout_shared_crosslink_cycle':
            if actual != {'case_id': name, 'manifest_sha256': FROZEN_SHA256}:
                raise ValueError('Frozen topology task differs')
        else:
            raise ValueError('Unknown case in source lock')
    if set(lock['jobs']) != set(expected_jobs) | {'holdout_shared_crosslink_cycle'}:
        raise ValueError('Source lock does not contain all 22 frozen cases')
    return True
