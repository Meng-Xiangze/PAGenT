"""Append-only, crash-safe execution records and a lightweight progress view."""
import hashlib
import json
import os
from pathlib import Path
import re
import uuid

from .frozen_jobs import canonical_bytes, load_manifest

TERMINAL = {'passed', 'exhausted_within_configured_limits', 'evaluation_pending'}
LIMIT_REASONS = {'expansion_budget', 'depth_limit', 'frontier_exhausted',
                 'bounded_frontier_exhausted', 'wall_time_budget'}
_RECORD_NAME = re.compile(r'^(\d{10})-[0-9a-f]{32}\.json$')


def _read_json_reference(run_dir, reference, *, limit):
    if not isinstance(reference, dict) or set(reference) != {'path', 'sha256'}:
        raise ValueError('Execution record lacks a complete evidence reference')
    path = Path(reference['path']).resolve(strict=True)
    try:
        path.relative_to((Path(run_dir) / 'receipts').resolve())
    except ValueError:
        raise ValueError('Execution evidence is outside the run receipt directory') from None
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit or hashlib.sha256(raw).hexdigest() != reference['sha256']:
        raise ValueError('Execution evidence size or SHA-256 differs')
    return json.loads(raw)


def _validate_references(run_dir, record):
    """Recheck small durable receipts; large snapshots are replayed separately."""
    kind, value, case_id = record.get('kind'), record.get('value'), record.get('case_id')
    if not isinstance(value, dict):
        raise ValueError('Execution record value is invalid')
    summary = _read_json_reference(run_dir, value.get('summary'), limit=16 * 1024**2)
    matches = [row for row in summary.get('results', []) if row.get('task_id') == case_id]
    if len(matches) > 1:
        raise ValueError('Batch summary contains duplicate worker results')
    if kind == 'execution_stop':
        if value.get('worker') != (matches[0] if matches else None):
            raise ValueError('Interrupted execution differs from its batch summary')
        return
    if kind not in ('topology', 'search', 'assessment', 'reverification') or len(matches) != 1:
        raise ValueError('Execution record has no matching worker result')
    row = matches[0]
    receipt_ref = value.get('receipt')
    if (not isinstance(receipt_ref, dict) or row.get('receipt_path') != receipt_ref.get('path') or
            row.get('receipt_sha256') != receipt_ref.get('sha256') or
            row.get('status') != 'execution_finished' or row.get('exitcode') != 0 or
            value.get('worker_exitcode') != 0):
        raise ValueError('Execution record lacks a successfully exited batch worker')
    receipt = _read_json_reference(run_dir, receipt_ref, limit=1024**2)
    if (receipt.get('run_id') != summary.get('run_id') or receipt.get('task_id') != case_id or
            receipt.get('status') != 'execution_finished' or
            receipt.get('result') != value.get('worker_result')):
        raise ValueError('Worker receipt differs from the recorded result')
    result = receipt['result']
    if kind in ('assessment', 'reverification') and result.get('status') in (
            'passed', 'exhausted_verified', 'evaluation_pending_verified'):
        snapshot = result.get('snapshot', {})
        path = Path(snapshot.get('path', '')).resolve(strict=True)
        expected = (Path(run_dir) / 'cases' / case_id / 'snapshots').resolve()
        if (path.parent != expected or not path.is_file() or
                path.stat().st_size != snapshot.get('size_bytes') or
                snapshot.get('sha256', '') not in path.name):
            raise ValueError('Recorded fixed snapshot is unavailable or inconsistent')
        detail = result.get('assessment_detail')
        if detail is not None:
            path = Path(detail.get('path', '')).resolve(strict=True)
            if path.parent != expected or not path.is_file() or path.stat().st_size != detail.get('size_bytes'):
                raise ValueError('Recorded per-path assessment is unavailable or inconsistent')


def read_records(run_dir, run_id, lock_sha256):
    directory = Path(run_dir) / 'records'
    entries = []
    for path in directory.glob('*.json') if directory.is_dir() else ():
        match = _RECORD_NAME.fullmatch(path.name)
        if not match:
            raise ValueError('Unexpected execution record filename: ' + path.name)
        entries.append((int(match.group(1)), path))
    entries.sort()
    records = []
    for expected, (sequence, path) in enumerate(entries, 1):
        record = json.loads(path.read_bytes())
        if (sequence != expected or record.get('sequence') != sequence or
                record.get('run_id') != run_id or record.get('source_lock_sha256') != lock_sha256):
            raise ValueError('Execution record ordering or source identity differs')
        _validate_references(run_dir, record)
        records.append(record)
    return records


def append_record(run_dir, run_id, lock_sha256, kind, case_id, value):
    directory = Path(run_dir) / 'records'
    directory.mkdir(parents=True, exist_ok=True)
    sequence = len(read_records(run_dir, run_id, lock_sha256)) + 1
    record = {'schema': 'disk-benchmark-execution-record-v1', 'sequence': sequence,
              'run_id': run_id, 'source_lock_sha256': lock_sha256,
              'kind': kind, 'case_id': case_id, 'value': value}
    identity = uuid.uuid4().hex
    temporary = directory / ('.' + identity + '.tmp')
    final = directory / (f'{sequence:010d}-' + identity + '.json')
    try:
        with temporary.open('xb') as stream:
            stream.write(canonical_bytes(record) + b'\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, final)
        temporary.unlink()
    finally:
        if temporary.exists():
            temporary.unlink()
    return str(final)


def progress(records):
    cases = load_manifest()['cases']
    state = {case['id']: {'case_id': case['id'], 'partition': case['partition'],
                          'kind': case['substrate']['kind'], 'status': 'pending',
                          'last_search_sequence': 0, 'search_slices': 0,
                          'cursor': None, 'assessment': None}
             for case in cases}
    for record in records:
        kind, name, value = record['kind'], record['case_id'], record['value']
        if name not in state:
            raise ValueError('Execution record references an unknown frozen case')
        if kind in ('topology', 'search', 'assessment', 'reverification') and value.get('worker_exitcode') != 0:
            raise ValueError('Execution record lacks a successful worker exit')
        item = state[name]
        if kind == 'topology':
            result = value.get('worker_result', {}).get('topology', {})
            item['status'] = 'passed' if result.get('status') == 'passed' else 'error'
            item['topology'] = result
        elif kind == 'search':
            result = value.get('worker_result', {})
            item.update(status='incomplete', cursor=result.get('output_cursor'),
                        last_search_sequence=record['sequence'],
                        search_slices=item['search_slices'] + 1,
                        needs_assessment=True)
        elif kind == 'assessment':
            result = value.get('worker_result', {})
            cursor = result.get('cursor')
            if not isinstance(cursor, dict):
                raise ValueError('Assessment has no committed source cursor')
            previous = item.get('cursor')
            if previous is not None and cursor.get('commit_count', -1) < previous.get('commit_count', -1):
                raise ValueError('Assessment refers to an older committed checkpoint')
            # An independently checked assessment can recover a committed DB
            # after the coordinator died before recording its search receipt.
            item['cursor'] = cursor
            item['assessment'] = result.get('assessment')
            item['needs_assessment'] = False
            status = result.get('status')
            if status == 'passed':
                if (result.get('verification', {}).get('status') != 'passed' or
                        result.get('assessment', {}).get('status') != 'matched' or
                        result.get('assessment', {}).get('accepted_count', 0) < 1 or
                        not result.get('snapshot', {}).get('sha256')):
                    raise ValueError('A claimed pass lacks strict assessment or full verification')
                item.update(status='passed', snapshot=result['snapshot'],
                            verification=result['verification'],
                            assessment_detail=result.get('assessment_detail'))
            elif status == 'no_qualified_path':
                item['status'] = 'incomplete'
            elif status in ('exhausted_verified', 'evaluation_pending_verified'):
                expected = 'pending' if status == 'evaluation_pending_verified' else 'not_matched'
                if (result.get('assessment', {}).get('status') != expected or
                        result.get('assessment', {}).get('accepted_count') != 0 or
                        result.get('verification', {}).get('status') != 'passed' or
                        not result.get('snapshot', {}).get('sha256') or
                        (item.get('cursor') or {}).get('stop_reason') not in LIMIT_REASONS):
                    raise ValueError('A terminal result lacks its limit or full-network verification')
                item.update(status='evaluation_pending' if expected == 'pending' else 'exhausted_within_configured_limits',
                            snapshot=result['snapshot'], verification=result['verification'],
                            assessment_detail=result.get('assessment_detail'))
            elif status in ('verification_failed', 'assessment_failed'):
                item.update(status='error', error=result.get('error') or result.get('assessment', {}).get('error'))
            else:
                raise ValueError('Unknown assessment worker outcome')
        elif kind == 'execution_stop':
            if value.get('operation') == 'reverification' and item['status'] in TERMINAL:
                item['reverification_stop'] = value
            else:
                item.update(status='incomplete', execution_stop=value)
        elif kind == 'reverification':
            result = value.get('worker_result', {})
            if (item['status'] not in TERMINAL or result.get('status') != 'passed' or
                    result.get('verification', {}).get('status') != 'passed' or
                    result.get('assessment', {}).get('status') != item.get('assessment', {}).get('status') or
                    result.get('assessment', {}).get('accepted_count') != item.get('assessment', {}).get('accepted_count') or
                    result.get('snapshot', {}).get('sha256') != item.get('snapshot', {}).get('sha256')):
                item.update(status='error', error='Fixed-snapshot reverification did not match the recorded pass')
            else:
                item['reverification'] = result
        else:
            raise ValueError('Unknown benchmark execution record kind')
    return {'schema': 'disk-benchmark-progress-v1', 'cases': state,
            'counts': {status: sum(item['status'] == status for item in state.values())
                       for status in ('pending', 'incomplete', 'passed',
                                      'exhausted_within_configured_limits',
                                      'evaluation_pending', 'error')},
            'all_passed': all(item['status'] == 'passed' for item in state.values()),
            'scope': 'committed execution records; chemical passes require strict path and full snapshot replay',
            'no_DFT': True}
