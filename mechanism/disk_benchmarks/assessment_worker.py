"""Inspect stored paths; verify a fixed network only after a strict match."""
import hashlib
import json
from pathlib import Path
import os
import uuid

from .worker_common import (case_for_job, check_checkpoint_job, pin_case_runtime,
                            runtime_fingerprint, sha256_file)
from .records import LIMIT_REASONS


def _core_assessment(value):
    keys = ('status', 'path_count', 'graph_matched_count', 'accepted_count', 'pending_count',
            'accepted_path_ids', 'accepted_path_ids_truncated', 'evaluator', 'job_sha256',
            'input_sha256', 'case_sha256', 'generation_source_sha256', 'backend_source_sha256',
            'backend_runtime', 'validation_source_sha256')
    return {key: value.get(key) for key in keys}


def _assess_validated_case(case, db_path, runtime):
    from disk_backend.disk_search import inspect_checkpoint
    from disk_photo_assessment import assess_disk_benchmark
    from disk_validation import verify_disk_result
    from .sqlite_snapshot import create_snapshot

    cursor = inspect_checkpoint(db_path)
    first = assess_disk_benchmark(case, db_path)
    if first.get('status') == 'error':
        return {'operation': 'assessment', 'status': 'assessment_failed',
                'cursor': cursor, 'assessment': first, 'runtime': runtime}
    case_sha = hashlib.sha256(json.dumps(case, sort_keys=True, separators=(',', ':'),
                                         ensure_ascii=True).encode()).hexdigest()
    if first.get('case_sha256') != case_sha:
        raise ValueError('Strict evaluator did not bind the entire frozen case')
    matched = first.get('status') == 'matched' and first.get('accepted_count', 0) > 0
    if not matched and first.get('status') not in ('not_matched', 'pending'):
        raise ValueError('Unknown or inconsistent strict assessment status')
    if not matched and cursor.get('stop_reason') not in LIMIT_REASONS:
        return {'operation': 'assessment', 'status': 'no_qualified_path',
                'cursor': cursor, 'assessment': first, 'runtime': runtime}

    case_dir = Path(db_path).resolve().parent
    snapshot_dir = case_dir / 'snapshots'
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    snapshot_path = snapshot_dir / (('candidate-' if matched else 'terminal-') + uuid.uuid4().hex + '.sqlite')
    snapshot = create_snapshot(db_path, snapshot_path)
    addressed_path = snapshot_path.with_name(snapshot_path.stem + '-' + snapshot['sha256'] + '.sqlite')
    os.link(snapshot_path, addressed_path)
    snapshot_path.unlink()
    snapshot_path = addressed_path
    snapshot['path'] = str(snapshot_path)
    # The initial assessment and snapshot must refer to exactly the same commit.
    logical = {key: cursor[key] for key in snapshot['source_cursor']}
    if logical != snapshot['source_cursor']:
        raise ValueError('The accepted assessment and fixed snapshot have different cursors')
    detail_path = snapshot_path.with_suffix('.assessment.jsonl')
    if detail_path.exists() or detail_path.is_symlink():
        raise FileExistsError('Per-path assessment destination already exists')
    second = assess_disk_benchmark(case, snapshot_path, assessment_path=detail_path)
    if _core_assessment(first) != _core_assessment(second):
        raise ValueError('The fixed snapshot has a different strict assessment')
    if matched and (second.get('status') != 'matched' or second.get('accepted_count', 0) < 1):
        raise ValueError('The fixed snapshot does not retain the strict match')
    detail = {'path': str(detail_path), 'sha256': sha256_file(detail_path),
              'size_bytes': detail_path.stat().st_size}
    try:
        verification = verify_disk_result(snapshot_path)
        if verification.get('status') != 'passed':
            raise ValueError('Independent full-network verifier did not pass')
        if sha256_file(snapshot_path) != snapshot['sha256']:
            raise ValueError('Snapshot bytes changed during independent verification')
    except Exception as exc:
        return {'operation': 'assessment', 'status': 'verification_failed',
                'cursor': cursor, 'assessment': second, 'snapshot': snapshot,
                'assessment_detail': detail, 'runtime': runtime,
                'error': {'type': type(exc).__name__, 'message': str(exc)}}
    status = ('passed' if matched else 'evaluation_pending_verified' if first['status'] == 'pending'
              else 'exhausted_verified')
    return {'operation': 'assessment', 'status': status, 'cursor': cursor,
            'assessment': second, 'snapshot': snapshot, 'assessment_detail': detail,
            'verification': verification, 'runtime': runtime,
            'interpretation': ('Stored network replayed; a strict candidate passed' if matched else
                               'Stored network replayed at a search limit; no strict candidate was established')}


def _assess(job, db_path):
    case = case_for_job(db_path, job)
    check_checkpoint_job(db_path, job)
    runtime = runtime_fingerprint(db_path)
    pin_case_runtime(db_path, job, runtime, create=False)
    return _assess_validated_case(case, db_path, runtime)


def run_disk_job(job, db_path, *, cache_bytes, stop_after=None, stop_after_combinations=None):
    return _assess(job, db_path)


def resume_disk_job(db_path, *, expected_job, cache_bytes=None,
                    stop_after=None, stop_after_combinations=None):
    return _assess(expected_job, db_path)
