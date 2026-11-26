"""Validate an explicitly submitted path without changing an unfinished route."""
import re
from pathlib import Path

from .store import digest, read, write

# Admission notes, including an incomplete endpoint, are not storage gates.
# The endpoint mismatch keeps its existing reason unless a storage gate fired.
_IGNORED_TRACE_REASONS = {
    'local hit; endpoint incomplete',
    'reserve storage for a newly discovered mechanism family sequence',
    'replay failed',
    'target has no mapped atoms',
    'intermediate dependency query pending',
    'target dependency analysis pending',
    'carried from initial state',
    'constraints not satisfied',
}

# Every return path in _store_admitted_path that records a reason and does not store.
_STORAGE_GATES = {
    'light-driven question requires a photon absorption step': (
        'light_required_no_photon_absorption',
        'The task allows photons (max_photons is not zero), so a stored path must include at least one photon_absorption step.'),
    'photo-oxidation requires a step that consumes O2': (
        'photo_oxidation_no_dioxygen_step',
        'Photo-oxidation requires a step that consumes O2 before the path can be stored.'),
    'duplicate mechanism signature': (
        'duplicate_mechanism_signature',
        'An equivalent mechanism is already stored, so this copy was not kept.'),
    'duplicate route': (
        'duplicate_route',
        'An equivalent route is already stored, so this copy was not kept.'),
    'path quota already reached': (
        'path_quota_reached',
        'The path quota is already filled, so this candidate was not stored.'),
    'output path quota': (
        'output_path_quota',
        'The output path quota for this category is full, so this candidate was not stored.'),
    'external path predicate rejected candidate': (
        'external_path_predicate_rejected',
        'An external path predicate rejected this candidate, so it was not stored.'),
}


def _gate_code(reason):
    slug = re.sub(r'[^a-z0-9]+', '_', reason.lower()).strip('_')
    return slug or 'storage_gate'


def storage_rejection(trace):
    """Last storage-gate reason, or None when the trace does not name one."""
    found = None
    for item in trace or []:
        if not isinstance(item, dict):
            continue
        reason = item.get('reason')
        if not isinstance(reason, str) or reason in _IGNORED_TRACE_REASONS:
            continue
        found = _STORAGE_GATES.get(reason) or (
            _gate_code(reason), 'The path was not stored: ' + reason.rstrip('.') + '.')
    return found


def submit_mechanism(root, state, args):
    from disk_backend.src.mechanism_search import publish_chain
    from polymer_pathway_ui.common import load_result, save_search_result
    from .session import compact_paths, load_kernel
    from .step_check import check_step, ledger_for, open_ledger

    if not state.get('job_path'):
        return {'status': 'deferred', 'reason': 'missing_task',
                'next_action': 'Build a task to record the starting structures, target and conditions.'}
    job = read(state['job_path'])
    if args['task_digest'] != digest(job):
        return {'status': 'deferred', 'reason': 'task_reference_mismatch',
                'next_action': 'Use the digest of the current task.'}
    if job.get('mode') != 'paths':
        return {'status': 'deferred', 'reason': 'path_task_required'}
    # Reuse the network and event list from verify_step. A fresh ledger
    # re-enumerates every mixture, which is what made a repeat submit take minutes.
    directory = state.get('search_directory') or (
        str(Path(state['job_path']).parent) if state.get('job_path') else None)
    ledger = ledger_for(directory, job, (), start=True) if directory else open_ledger(job)
    for index, proposal in enumerate(args['steps'], 1):
        try:
            outcome = check_step(ledger, proposal)
        except ValueError as exc:
            return {'status': 'rejected', 'reason': 'invalid_step', 'step_number': index,
                    'step_receipt': {'error': str(exc)}}
        if outcome.get('status') != 'accepted':
            return {'status': 'rejected', 'reason': 'step_not_accepted', 'step_number': index,
                    'step_receipt': {k: v for k, v in outcome.items() if k != 'result'}}
    data = publish_chain(ledger['network'], ledger['initial_session'], ledger['edges'])
    path = next((p for p in data['paths'] if len(p['steps']) == len(ledger['edges'])
                 and p['node_id'] == ledger['node_id']), None)
    if path is None:
        gate = storage_rejection(data.get('path_storage_trace'))
        receipt = {'status': 'rejected',
                   'reason': gate[0] if gate else 'final_state_does_not_match_endpoint',
                   'target': job.get('target'), 'endpoint': job.get('endpoint'),
                   'step_number': len(args['steps']),
                   'final_state': outcome.get('state', [])}
        if gate:
            receipt['explanation'] = gate[1]
        return receipt
    data['paths'] = [path]
    directory = Path(root) / 'submissions' / digest(args)[:16]
    result_path = save_search_result(data, directory)
    data = load_result(result_path)
    verification = load_kernel().verify_result(data)
    if verification.get('status') != 'passed' or verification.get('paths_replayed') != 1:
        return {'status': 'rejected', 'reason': 'path_replay_failed', 'verification': verification}

    # Publish only after all steps and the exact submitted endpoint are verified.
    from .intermediate_selection import remember_prefix, remember_result
    from .session import _save_current_mixture
    remember_prefix(state)
    remember_result(state)
    verification = {**verification, 'result_sha256': digest(data)}
    write(Path(root) / 'verification.json', verification)
    summary = {'result_path': str(result_path), 'path_count': 1, 'stop_reason': 'verified_chain',
               'depth_limit': job['search']['depth'], 'requested_path_count': 1,
               'checkpoint_exists': False, 'source': 'submitted_mechanism'}
    import time
    state.update(result_path=str(result_path), search_summary=summary,
                 inspection={'result_sha256': verification['result_sha256'],
                             'verification': verification, 'verified_at': time.time()},
                 verified_signatures=ledger['saved_signatures'], verified_job_digest=digest(job))
    _save_current_mixture(state, outcome['state'], photons=path['photons'])
    return {'status': 'accepted', 'recorded_path': True,
            'verification': verification, 'candidates': compact_paths(data),
            'step_count': len(args['steps'])}
