"""Reassess and independently replay an already-published fixed snapshot."""
from pathlib import Path
import re

from .worker_common import (case_for_job, check_checkpoint_job, pin_case_runtime,
                            runtime_fingerprint, sha256_file)

_NAME = re.compile(r'^(?:candidate|terminal)-[0-9a-f]{32}-([0-9a-f]{64})\.sqlite$')


def _verify(job, db_path):
    from disk_backend.disk_search import inspect_checkpoint
    from disk_photo_assessment import assess_disk_benchmark
    from disk_validation import verify_disk_result
    snapshot = Path(db_path).resolve(strict=True)
    match = _NAME.fullmatch(snapshot.name)
    if match is None or snapshot.parent.name != 'snapshots':
        raise ValueError('Snapshot path does not carry its expected SHA-256')
    checkpoint = snapshot.parent.parent / 'checkpoint.sqlite'
    case = case_for_job(checkpoint, job)
    check_checkpoint_job(snapshot, job)
    expected = match.group(1)
    if sha256_file(snapshot) != expected:
        raise ValueError('Published snapshot bytes differ from their name')
    runtime = runtime_fingerprint(checkpoint)
    pin_case_runtime(checkpoint, job, runtime, create=False)
    assessment = assess_disk_benchmark(case, snapshot)
    if assessment.get('status') not in ('matched', 'not_matched', 'pending'):
        return {'operation': 'reverification', 'status': 'assessment_failed',
                'snapshot': {'path': str(snapshot), 'sha256': expected},
                'assessment': assessment, 'runtime': runtime}
    verification = verify_disk_result(snapshot)
    if verification.get('status') != 'passed' or sha256_file(snapshot) != expected:
        raise ValueError('Full snapshot verification failed or changed the snapshot')
    return {'operation': 'reverification', 'status': 'passed',
            'snapshot': {'path': str(snapshot), 'sha256': expected,
                         'size_bytes': snapshot.stat().st_size},
            'cursor': inspect_checkpoint(snapshot), 'assessment': assessment,
            'verification': verification, 'runtime': runtime}


def run_disk_job(job, db_path, *, cache_bytes, stop_after=None, stop_after_combinations=None):
    return _verify(job, db_path)


def resume_disk_job(db_path, *, expected_job, cache_bytes=None,
                    stop_after=None, stop_after_combinations=None):
    return _verify(expected_job, db_path)
