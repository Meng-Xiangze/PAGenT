"""One graph-derived caption per retained step. No model text is a reaction fact."""
from .store import digest


def _side(view):
    molecules = view['molecules']
    atoms = {a['number']: a for m in molecules for a in m['atoms']}
    bonds = {tuple(sorted(b['atoms'])): b['order'] for m in molecules for b in m['bonds']}
    terms = {tuple(sorted(a['number'] for a in m['atoms'])): m['electronic_state']
             for m in molecules if m.get('electronic_state')}
    return atoms, bonds, terms


def caption(receipt, language='zh'):
    """Use the actual post-rearrangement products, including explicit and implicit H."""
    from disk_backend.src.rule_object import find_rule
    if not receipt.get('before') or not receipt.get('after'):
        return {'title': '', 'summary': ''}
    rid = receipt.get('rule_id', '')
    rule = find_rule(rid) or {}
    title = rule.get('display', {}).get(language, {}).get('name') or rid
    old, left, terms = _side(receipt['before'])
    new, right, final = _side(receipt['after'])
    atoms = {**old, **new}
    def label(n):
        return f"{atoms[n]['element']}{n}"
    zh = language == 'zh'
    changes = []
    for pair in sorted(left.keys() | right.keys()):
        a, b = left.get(pair, 0), right.get(pair, 0)
        if a == b:
            continue
        names = '–'.join(map(label, pair))
        if not b:
            changes.append(('断开 ' if zh else 'Break ') + names)
        elif not a:
            changes.append(('形成 ' if zh else 'Form ') + names + (f' ×{b}' if b > 1 else ''))
        else:
            changes.append(f'{names} {a}→{b}')
    for n in sorted(atoms):
        for key, name in [('hydrogen', '隐式氢' if zh else 'implicit H'), ('formal_charge', '电荷' if zh else 'charge'),
                          ('unpaired_electrons', '未配对电子' if zh else 'unpaired e⁻')]:
            a, b = (side.get(n, {}).get(key, 0) for side in (old, new))
            if a != b:
                changes.append(f'{label(n)} {name} {a}→{b}')
    for ids in sorted(terms.keys() | final.keys()):
        if terms.get(ids) != final.get(ids):
            changes.append(f"{'–'.join(map(label, ids))} {terms.get(ids, '∅')}→{final.get(ids, '∅')}")
    return {'title': title, 'summary': ' · '.join(changes)}


def path_id(state):
    """Bind confirmation to this sequence, pool and endpoint, including supply and expansion."""
    return digest([[op['call_id'] for op in state.get('exploration_log', [])],
                   state.get('material_pool'), state.get('endpoint')])[:12]


def confirmed(state):
    return bool(not state.get('pending_step') and state.get('path_confirmation') and
                state['path_confirmation']['path_id'] == path_id(state))


def last_check(state):
    if state.get('pending_step'):
        return {}
    if confirmed(state):
        return state['path_confirmation']
    if not state.get('endpoint'):
        return {}
    current = path_id(state)
    return next((entry['result'] for entry in state.get('journal', {}).values()
                 if entry.get('tool') == 'confirm_path' and
                 (entry.get('result') or {}).get('path_id') == current), {})


def photon_count(state):
    return sum(op.get('absorbed_photons', 0) for op in state.get('exploration_log', []) if op['kind'] == 'step')


def record(state):
    """Retained chemistry and exploration actions have different denominators."""
    from collections import Counter
    retained = Counter(op['kind'] for op in state.get('exploration_log', []))
    counts = dict(steps=retained['step'], expansions=retained['expand_chain'],
                  supplies=retained['supplement_pool'], withdrawals=0, rejected_step_checks=0)
    for entry in reversed(state.get('journal', {}).values()):
        status = (entry.get('result') or {}).get('status')
        tool = entry.get('tool')
        if tool == 'define_structure' and status == 'accepted':
            break
        if tool == 'verify_step' and status == 'rejected':
            counts['rejected_step_checks'] += 1
        if tool == 'withdraw_steps' and status == 'accepted':
            counts['withdrawals'] += 1
    facts = dict(operations=counts, scope='declared_structures_only' if state.get('endpoint') else 'path_only')
    conditions = state.get('model_conditions') or {}
    recorded = photon_count(state)
    if recorded or ('max_photons' in conditions and conditions['max_photons'] != 0):
        facts['light'] = dict(cap=conditions.get('max_photons'), recorded=recorded,
                              absorption_verified=False, electronic_evolution_verified=False)
    return facts


def snapshot(state):
    rows = []
    for op in state.get('exploration_log', []):
        if op['kind'] == 'step':
            result = state['journal'][op['call_id']]['result']
            rows.append({'step': op['step'], **caption(result, state.get('language', 'zh'))})
            if op.get('absorbed_photons'):
                rows[-1]['absorbed_photons'] = op['absorbed_photons']
    return {'path_id': path_id(state) if rows else None, 'steps': rows,
            'endpoint': state.get('endpoint'), 'quotes': state.get('endpoint_quotes', {}),
            'confirmed': confirmed(state), **record(state)}


def confirm(state, reference, refinement=None):
    from .endpoints import assess, refine
    if state.get('pending_step') or not any(op['kind'] == 'step' for op in state.get('exploration_log', [])):
        return {'status': 'rejected', 'reason_code': 'incomplete_path', 'confirmed': False}
    if reference != path_id(state):
        return {'status': 'rejected', 'reason_code': 'stale_path', 'confirmed': False}
    target = state.get('endpoint')
    if refinement is not None:
        previous = last_check(state)
        if previous.get('reason_code') != 'endpoint_not_met':
            return {'status': 'rejected', 'confirmed': False, 'reason_code': 'no_unmet_endpoint'}
        try:
            target = refine(target, refinement, state.get('endpoint_source', state.get('last_user_text', '')), previous['missing'],
                            state.get('endpoint_quotes'))
        except ValueError as exc:
            return {'status': 'rejected', 'confirmed': False, 'reason_code': 'invalid_refinement',
                    'message': str(exc)}
    if target:
        check = assess(state, target)
        if check['missing'] or check['unresolved']:
            failed = bool(check['missing'])
            return {'status': 'rejected', 'confirmed': False, 'path_id': reference, **check,
                    'reason_code': 'endpoint_not_met' if failed else 'endpoint_context_unknown',
                    'endpoint_verified': False if failed else None}
    if refinement is not None:
        state['endpoint'] = target
        state['endpoint_refinement'] = refinement
        reference = path_id(state)
    state['path_confirmation'] = {'path_id': reference, 'endpoint_verified': True if target else None,
                                  'across_units': check['across_units'] if target else [],
                                  'checks': check['checks'] if target else [], **record(state)}
    if refinement is not None:
        state['path_confirmation'].update(refinement=refinement, endpoint=target)
    sample = state['material_pool'].get('sample')
    if sample:
        state['path_confirmation']['sample_id'] = sample['id']
    return {'status': 'confirmed', 'confirmed': True, **state['path_confirmation']}
