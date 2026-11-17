"""One frozen-case search slice inside the guarded batch worker."""
from pathlib import Path

from .worker_common import case_for_job, check_checkpoint_job, pin_case_runtime, runtime_fingerprint


def run_disk_job(job, db_path, *, cache_bytes, stop_after=None, stop_after_combinations=None):
    from disk_backend import disk_search
    case_for_job(db_path, job)
    if Path(db_path).exists():
        raise ValueError('Fresh benchmark job refuses to overwrite an existing database')
    runtime = runtime_fingerprint(db_path)
    runtime_record = pin_case_runtime(db_path, job, runtime, create=True)
    receipt = disk_search.run_disk_job(job, db_path, cache_bytes=cache_bytes,
        stop_after=stop_after, stop_after_combinations=stop_after_combinations)
    check_checkpoint_job(db_path, job)
    return {'operation': 'search_slice', 'input_cursor': None,
            'output_cursor': disk_search.inspect_checkpoint(db_path),
            'search_receipt': receipt, 'runtime': runtime, 'runtime_record': runtime_record}


def resume_disk_job(db_path, *, expected_job, cache_bytes=None,
                    stop_after=None, stop_after_combinations=None):
    from disk_backend import disk_search
    case_for_job(db_path, expected_job)
    check_checkpoint_job(db_path, expected_job)
    before = disk_search.inspect_checkpoint(db_path)
    runtime = runtime_fingerprint(db_path)
    runtime_record = pin_case_runtime(db_path, expected_job, runtime, create=False)
    receipt = disk_search.resume_disk_job(db_path, expected_job=expected_job,
        cache_bytes=cache_bytes, stop_after=stop_after,
        stop_after_combinations=stop_after_combinations)
    check_checkpoint_job(db_path, expected_job)
    after = disk_search.inspect_checkpoint(db_path)
    if after['expanded'] < before['expanded'] or after['commit_count'] < before['commit_count']:
        raise ValueError('Checkpoint progress moved backwards')
    return {'operation': 'search_slice', 'input_cursor': before,
            'output_cursor': after, 'search_receipt': receipt, 'runtime': runtime,
            'runtime_record': runtime_record}
