"""Validate an explicitly submitted path without changing an unfinished route."""
import re
from pathlib import Path

from .store import digest, read, write
from .tool_feedback import refusal

# An eviction that still stores the new family is not a rejection.
_IGNORED_TRACE_REASONS = {
    'reserve storage for a newly discovered mechanism family sequence',
}

# Causes written by _admit_target. Each keeps its own reason code.
# A storage gate still wins when one fired after admission.
_ADMISSION = {
    'target has no mapped atoms': (
        'target_never_matched',
        'The target never matched a mapped product of this chain.'),
    'carried from initial state': (
        'target_already_present',
        'The target was already present at the start, so this chain did not form it.'),
    'constraints not satisfied': (
        'constraints_unmet',
        'The path does not satisfy the via or ordered constraints.'),
    'intermediate dependency query pending': (
        'constraints_unmet',
        'The via or ordered constraints are still unresolved, so the path was not stored.'),
    'target dependency analysis pending': (
        'constraints_unmet',
        'The via or ordered dependency is still pending, so the path was not stored.'),
    'replay failed': (
        'replay_failed',
        'The chain could not be replayed onto the target.'),
    'local hit; endpoint incomplete': (
        'endpoint_incomplete',
        'The target was reached, but the endpoint is not complete.'),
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


def _trace_items(trace):
    for item in trace or []:
        if not isinstance(item, dict):
            continue
        reason = item.get('reason')
        if not isinstance(reason, str) or reason in _IGNORED_TRACE_REASONS:
            continue
        yield reason, item


def _trace_detail(item):
    return {key: value for key, value in item.items() if key != 'reason'}


def _receipt(code, message, item):
    return refusal('rejected', code, message, _trace_detail(item))


def storage_rejection(trace):
    """Last storage-gate receipt, or None when the trace does not name one."""
    found = None
    for reason, item in _trace_items(trace):
        if reason in _ADMISSION:
            continue
        code, message = _STORAGE_GATES.get(reason) or (
            _gate_code(reason), 'The path was not stored: ' + reason.rstrip('.') + '.')
        found = _receipt(code, message, item)
    return found


def admission_rejection(trace):
    """Last target-admission receipt, or None when the trace does not name one."""
    found = None
    for reason, item in _trace_items(trace):
        mapped = _ADMISSION.get(reason)
        if mapped:
            found = _receipt(mapped[0], mapped[1], item)
    return found


def _site_row(site):
    if not isinstance(site, dict):
        return None
    maps = site.get('atom_maps') or []
    return {'species_smiles': site.get('species_smiles'),
            'scope': site.get('scope'),
            'atom_maps': [list(item) for item in maps]}


def already_present_species(trace, start_matches=None):
    """Deduplicated species and atom maps that already matched the named product at the start."""
    rows, seen = [], set()
    def add(site):
        row = _site_row(site)
        if row is None:
            return
        key = (row['species_smiles'], row['scope'],
               tuple(tuple(item) for item in row['atom_maps']))
        if key in seen:
            return
        seen.add(key)
        rows.append(row)
    for site in start_matches or []:
        add(site)
    for reason, item in _trace_items(trace):
        if reason != 'carried from initial state':
            continue
        present = item.get('already_present')
        if isinstance(present, list):
            for site in present:
                add(site)
        else:
            add(present)
    return rows


_ALREADY_PRESENT_NOTE = (
    'The starting mixture already contained a match of the named product. '
    'That match is not a path and is not included in path_count. '
    'already_present_species lists each matched species and its atom maps. '
    'A stored path is one in which a step produced the product.')


def unstored_search_note(trace, *, stored, start_matches=None):
    """Why a search kept no path, or that the start already matched, with the matched species.

    When nothing was stored, a storage-gate receipt still wins, then a
    target-admission receipt. A start match is always listed, including when
    a later path was stored, and it is never counted as a path.
    """
    present = already_present_species(trace, start_matches)
    extra = None
    if present:
        extra = {'target_already_present': True,
                 'already_present_species': present,
                 'already_present_note': _ALREADY_PRESENT_NOTE}
    if stored:
        return extra
    note = storage_rejection(trace) or admission_rejection(trace)
    if note and extra:
        detail = dict(note.get('detail') or {})
        detail['already_present_species'] = present
        return {**note, **extra, 'detail': detail}
    if note:
        return note
    if extra:
        code, message = _ADMISSION['carried from initial state']
        return {**refusal('rejected', code, message), **extra}
    return None


def _species_smiles(row):
    return row.get('smiles') if isinstance(row, dict) else row


def _plain(mol, *, stereo):
    from rdkit import Chem
    copy = Chem.Mol(mol)
    for atom in copy.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(copy, isomericSmiles=stereo)


def _cip(mol):
    from rdkit import Chem
    from rdkit.Chem import rdCIPLabeler
    copy = Chem.Mol(mol)
    rdCIPLabeler.AssignCIPLabels(copy)
    labels = [atom.GetProp('_CIPCode') for atom in copy.GetAtoms() if atom.HasProp('_CIPCode')]
    return sorted(labels)


def target_differences(job, final_state):
    """Why the final mixture holds no target: every difference found for each target."""
    from rdkit import Chem
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    specs = job.get('targets') or ([job['target']] if job.get('target') else [])
    species = []
    for row in final_state or []:
        text = _species_smiles(row)
        mol = Chem.MolFromSmiles(text) if isinstance(text, str) else None
        if mol is not None:
            species.append((text, mol))
    reasons = []
    for spec in specs:
        smiles = spec.get('smiles')
        target = Chem.MolFromSmiles(smiles) if smiles else None
        if target is None:
            continue
        flat = _plain(target, stereo=False)
        formula = CalcMolFormula(target)
        same_graph = [(text, mol) for text, mol in species if _plain(mol, stereo=False) == flat]
        if same_graph:
            for text, mol in same_graph:
                reasons.append({'code': 'target_stereo_mismatch', 'field': 'steps',
                                'actual': {'smiles': _plain(mol, stereo=True), 'cip': _cip(mol)},
                                'expected': {'smiles': _plain(target, stereo=True), 'cip': _cip(target)},
                                'message': ('Stereo mismatch: the final mixture contains the target connectivity, but its stereochemistry differs: '
                                            + _plain(mol, stereo=True) + ' (CIP ' + (','.join(_cip(mol)) or 'none') + ') instead of '
                                            + _plain(target, stereo=True) + ' (CIP ' + (','.join(_cip(target)) or 'none') + ').')})
            continue
        same_formula = [(text, mol) for text, mol in species if CalcMolFormula(mol) == formula]
        if same_formula:
            for text, mol in same_formula:
                reasons.append({'code': 'target_connectivity_mismatch', 'field': 'steps',
                                'actual': _plain(mol, stereo=True), 'expected': _plain(target, stereo=True),
                                'message': 'A final species has the target formula ' + formula + ' but different connectivity.'})
            continue
        charge = sum(a.GetFormalCharge() for a in target.GetAtoms())
        radicals = sum(a.GetNumRadicalElectrons() for a in target.GetAtoms())
        reasons.append({'code': 'target_not_in_final_mixture', 'field': 'steps',
                        'actual': [_plain(mol, stereo=True) for _t, mol in species],
                        'expected': {'smiles': _plain(target, stereo=True), 'formula': formula,
                                     'formal_charge': charge, 'radical_electrons': radicals},
                        'message': 'No species of the final mixture has the target formula ' + formula + '.'})
    return reasons


def submit_mechanism(root, state, args):
    from disk_backend.src.mechanism_search import publish_chain
    from polymer_pathway_ui.common import load_result, save_search_result
    from .session import compact_paths, load_kernel
    from .step_check import check_step, ledger_for, open_ledger

    if not state.get('job_path'):
        from .session import _prepare_job_from_defined_structure
        try:
            _prepare_job_from_defined_structure(root, state, None)
        except ValueError as exc:
            return {'status': 'deferred', 'reason': 'missing_structure',
                    'reason_code': 'missing_structure', 'message': str(exc),
                    'reasons': [{'code': 'missing_structure', 'field': 'submit', 'actual': None,
                                 'expected': 'a structure recorded by define_structure',
                                 'message': str(exc)}]}
    job = read(state['job_path'])
    given = args.get('task_digest')
    if given and given != digest(job):
        return {'status': 'deferred', 'reason': 'task_reference_mismatch',
                'next_action': 'Use the digest of the current task.'}
    # Reuse the network and event list from verify_step. A fresh ledger
    # re-enumerates every mixture, which is what made a repeat submit take minutes.
    directory = state.get('search_directory') or (
        str(Path(state['job_path']).parent) if state.get('job_path') else None)
    ledger = ledger_for(directory, job, (), start=True) if directory else open_ledger(job)
    accepted_signatures = []
    for index, proposal in enumerate(args['steps'], 1):
        try:
            outcome = check_step(ledger, proposal)
        except ValueError as exc:
            return {'status': 'rejected', 'reason': 'invalid_step', 'step_number': index,
                    'reason_code': 'invalid_step', 'message': f'Step {index}: {exc}',
                    'reasons': [{'code': 'invalid_step', 'field': f'steps[{index - 1}]', 'actual': None, 'expected': None,
                                 'message': str(exc), 'step_number': index}],
                    'step_receipt': {'error': str(exc)}}
        if outcome.get('status') == 'accepted' and outcome.get('signature') is not None:
            accepted_signatures.append(outcome['signature'])
        if outcome.get('status') != 'accepted':
            if outcome.get('reason_code') in ('no_matching_rule', 'no_enumerated_event'):
                from .step_check import condition_reasons
                extra = condition_reasons(job, accepted_signatures, proposal)
                if extra:
                    outcome = {**outcome, 'reason_code': extra[0]['code'], 'message': extra[0]['message'],
                               'reasons': extra + [r for r in outcome.get('reasons') or []
                                                   if r.get('code') not in ('no_matching_rule', 'no_enumerated_event')]}
            rows = [{**row, 'field': str(row.get('field') or 'steps[0]').replace('steps[0]', f'steps[{index - 1}]'),
                     'step_number': index} for row in outcome.get('reasons') or
                    [{'code': outcome.get('reason_code') or 'step_not_accepted', 'field': 'steps[0]', 'actual': None,
                      'expected': None, 'message': outcome.get('message') or outcome.get('reason') or 'Step not accepted.'}]]
            return {'status': 'rejected', 'reason': 'step_not_accepted', 'step_number': index,
                    'reason_code': rows[0]['code'], 'message': f'Step {index}: ' + rows[0]['message'],
                    'reasons': rows, 'step_receipt': {k: v for k, v in outcome.items() if k != 'result'}}
    data = publish_chain(ledger['network'], ledger['initial_session'], ledger['edges'])
    path = next((p for p in data['paths'] if len(p['steps']) == len(ledger['edges'])
                 and p['node_id'] == ledger['node_id']), None)
    no_target = not job.get('target') and not job.get('targets')
    if path is None and no_target:
        directory = Path(root) / 'submissions' / digest(args)[:16]
        result_path = save_search_result(data, directory)
        data = load_result(result_path)
        verification = load_kernel().verify_result(data)
        transitions = len((data.get('network') or {}).get('transitions') or [])
        if verification.get('status') != 'passed' or transitions < len(ledger['edges']):
            return {'status': 'rejected', 'reason': 'chain_replay_failed', 'verification': verification,
                    'reason_code': 'chain_replay_failed',
                    'message': 'The submitted steps were accepted one by one, but the saved chain did not replay.',
                    'reasons': [{'code': 'chain_replay_failed', 'field': 'steps', 'actual': transitions,
                                 'expected': len(ledger['edges']),
                                 'message': 'The submitted steps were accepted one by one, but the saved chain did not replay.'}]}
        from .intermediate_selection import remember_prefix, remember_result
        from .session import _save_current_mixture
        remember_prefix(state)
        remember_result(state)
        verification = {**verification, 'result_sha256': digest(data)}
        write(Path(root) / 'verification.json', verification)
        summary = {'result_path': str(result_path), 'path_count': 0, 'stop_reason': 'verified_chain',
                   'depth_limit': job['search']['depth'], 'requested_path_count': 0,
                   'checkpoint_exists': False, 'source': 'submitted_mechanism', 'target_declared': False}
        import time
        state.update(result_path=str(result_path), search_summary=summary,
                     inspection={'result_sha256': verification['result_sha256'],
                                 'verification': verification, 'verified_at': time.time()},
                     verified_signatures=ledger['saved_signatures'], verified_job_digest=digest(job))
        _save_current_mixture(state, outcome.get('state', []))
        return {'status': 'accepted', 'recorded_path': True, 'target_declared': False,
                'verification': verification, 'step_count': len(args['steps']),
                'message': 'Every submitted step was accepted. No target product was declared, so the chain is recorded as the verified sequence, not as a path to a named product.'}
    if path is None:
        trace = data.get('path_storage_trace')
        gate = storage_rejection(trace) or admission_rejection(trace) or refusal(
            'rejected', 'target_never_matched',
            'The submitted chain never matched the requested target.', {})
        detail = dict(gate['detail'])
        detail.update(target=job.get('target'), step_number=len(args['steps']),
                      final_state=outcome.get('state', []))
        reasons = [{'code': gate['reason_code'], 'field': 'steps', 'actual': None, 'expected': None,
                    'message': gate['message']}]
        if gate['reason_code'] == 'target_never_matched':
            reasons = target_differences(job, outcome.get('state', [])) or reasons
            gate = {**gate, 'message': gate['message'] + ' ' + ' '.join(r['message'] for r in reasons if r.get('message'))}
        return {**gate, 'detail': detail, 'reasons': reasons}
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
