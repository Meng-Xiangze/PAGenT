"""One graph-derived caption per retained step. No model text is a reaction fact."""
from pagent_engine import photophysics as optical, radiation
from .store import digest


def _side(view):
    molecules = view['molecules']
    atoms = {a['number']: a for m in molecules for a in m['atoms']}
    bonds = {tuple(sorted(b['atoms'])): b['order'] for m in molecules for b in m['bonds']}
    terms = {tuple(sorted(a['number'] for a in m['atoms'])): m['electronic_state']
             for m in molecules if m.get('electronic_state')}
    return atoms, bonds, terms


def electronic_caption(photo, zh=False):
    state = photo['before'] or photo['after']
    event = photo['event']
    title = {optical.EXCITE: ('辐射激发', 'Radiation excitation'), optical.ABSORB: ('吸光', 'Absorption'), optical.ISC: ('系间窜越', 'Intersystem crossing'),
             optical.RELAX: ('退激', 'Relaxation')}[event][not zh]
    def spin(s):
        return {'singlet': 'S*', 'triplet': 'T*', 'unassigned': '*'}[s['spin']] if s else ('基态' if zh else 'ground')
    symbol = 'hν · ' if event == optical.ABSORB else ''
    sites = ', '.join(map(str, state['sites']))
    return {'title': symbol + title + ' · ' + optical.LABELS[state['transition']],
            'summary': f"{spin(photo['before'])} → {spin(photo['after'])} · {sites}"}


def caption(receipt, language='zh'):
    """Use the actual post-rearrangement products, including explicit and implicit H."""
    from pagent_engine.rule_object import find_rule
    if not receipt.get('before') or not receipt.get('after'):
        return {'title': '', 'summary': ''}
    rid = receipt.get('rule_id', '')
    if rid in optical.EVENTS and receipt.get('photo'):
        return electronic_caption(receipt['photo'], language == 'zh')
    rule = find_rule(rid) or {}
    title = rule.get('display', {}).get(language, {}).get('name') or rid
    if rid in radiation.EVENTS:
        title = {radiation.IONIZE: ('电离 · 释放 e⁻', 'Ionization · e⁻ out'),
                 radiation.CAPTURE: ('俘获 e⁻', 'Electron capture · e⁻ in')}[rid][language != 'zh']
    old, left, terms = _side(receipt['before'])
    new, right, final = _side(receipt['after'])
    atoms = {**old, **new}
    def label(n):
        return f"{atoms[n]['element']}{n}"
    zh = language == 'zh'
    changes = []
    if rid == radiation.CAPTURE:
        origin = receipt['electron']['source']
        changes.append(('电子束输入' if zh else 'Incident beam') if origin == 'beam' else
                       ('电子来自步骤 ' if zh else 'Electron from step ') + str(origin))
    if receipt.get('photo'):
        origin = receipt['photo']['before']['origin']
        changes.append(('承接激发步骤 ' if zh else 'Excitation from step ') + str(origin))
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
    return digest([[(op['call_id'], op.get('photo')) for op in state.get('exploration_log', [])],
                   state.get('material_pool'), state.get('endpoint'), state.get('model_conditions')])[:12]


def confirmed(state):
    return bool(not state.get('pending_step') and state.get('path_confirmation') and
                state['path_confirmation']['path_id'] == path_id(state))


def last_check(state):
    if state.get('pending_step'):
        return {}
    if confirmed(state):
        return state['path_confirmation']
    current = path_id(state)
    return next((entry['result'] for entry in state.get('journal', {}).values()
                 if entry.get('tool') == 'confirm_path' and
                 (entry.get('result') or {}).get('path_id') == current), {})


def active_excitation(state):
    """The retained prefix is the only state history, including after withdrawals."""
    return next((op['photo']['after'] for op in reversed(state.get('exploration_log', []))
                 if op.get('photo')), None)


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
    if conditions.get('radiation'):
        ledger = radiation.inventory(state.get('exploration_log', []))
        facts['radiation'] = dict(source=conditions['radiation'], emitted_at=ledger['free'],
                                  remaining_electrons=len(ledger['free']), incoming_electrons=ledger['incoming'])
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
            if op.get('electron'):
                rows[-1]['electron'] = op['electron']
            if op.get('photo'):
                rows[-1]['photo'] = op['photo']
            if op.get('absorbed_photons'):
                rows[-1]['absorbed_photons'] = op['absorbed_photons']
    return {'path_id': path_id(state) if rows else None, 'steps': rows,
            'endpoint': state.get('endpoint'), 'quotes': state.get('endpoint_quotes', {}),
            'confirmed': confirmed(state), **record(state),
            **({'active_excitation': active} if (active := active_excitation(state)) else {})}


def _edits(receipt):
    """Only atoms whose local state changed, never all atoms of a touched chain."""
    old, left, terms = _side(receipt['before'])
    new, right, final = _side(receipt['after'])
    # Carbon-bound H can first acquire its permanent number on transfer.
    for mol in receipt['after']['molecules']:
        for key, origin in mol.get('atom_origin', {}).items():
            if 'hydrogen_on' in origin and int(key) not in old:
                left[tuple(sorted((origin['hydrogen_on'], int(key))))] = 1
    atoms = {n for pair in left.keys() | right.keys() if left.get(pair) != right.get(pair) for n in pair}
    for n in old.keys() & new.keys():
        if any(old[n].get(k, 0) != new[n].get(k, 0)
               for k in ('hydrogen', 'formal_charge', 'unpaired_electrons')):
            atoms.add(n)
    for ids in terms.keys() | final.keys():
        if terms.get(ids) != final.get(ids):
            atoms.update(ids)
    return atoms, left.keys() - right.keys()


def _trace(state, witnesses, check):
    """Walk backwards once. A shared edit is necessary evidence, not kinetic proof."""
    cuts = witnesses['cuts']
    needed = set(witnesses['products']) or {n for row, *_ in cuts for n in row['broken_bond']}
    if not needed:
        return {}
    contributing, photons, broken = [], [], {}
    linked_origins, unlinked = set(), {}
    for op in reversed(state['exploration_log']):
        if op['kind'] != 'step':
            continue
        step = op['step']
        photo = op.get('photo')
        if op['rule_id'] in optical.EVENTS:
            # A reversible Lewis projection must never count as a productive edit.
            if step in linked_origins or (photo and photo['before'] and photo['before']['origin'] in linked_origins):
                contributing.append(step)
            elif op['rule_id'] == optical.EXCITE:
                unlinked[step] = None
            elif op['rule_id'] == optical.ABSORB:
                photons.append(step)
            continue
        atoms, losses = _edits(state['journal'][op['call_id']]['result'])
        for pair in losses:
            broken.setdefault(pair, step)
        if step in linked_origins or not atoms.isdisjoint(needed):
            if op.get('electron') and op['electron'].get('source') not in (None, 'beam'):
                linked_origins.add(op['electron']['source'])
            contributing.append(step)
            needed.update(atoms)
            if photo:
                linked_origins.add(photo['before']['origin'])
                needed.update(optical.host(n) for n in photo['before']['sites'])
        elif op.get('electron'):
            unlinked[step] = op['electron'].get('source')
    linked = set(contributing)
    # An electron can leave the product branch and be scavenged elsewhere.
    # Its destination belongs to the balance, not the product's causal ancestry.
    sinks = [step for step in reversed(unlinked) if unlinked[step] in linked]
    for step in sinks:
        del unlinked[step]
    unused, claimed = [], {}
    for row, pattern, choices, label in cuts:
        used = claimed.setdefault(pattern, set())
        pair = min(choices.keys() - used, key=lambda p: (broken.get(p) not in linked, not choices[p], p))
        used.add(pair)
        if row['across_units']:
            check['across_units'].remove(label)
        row.update(broken_bond=list(pair), across_units=not choices[pair], step=broken.get(pair))
        if row['across_units']:
            check['across_units'].append(label)
        if row['step'] not in linked:
            unused.append(row['index'])
    return dict(product_steps=contributing[::-1], unlinked_cleavages=unused, unlinked_photon_steps=photons[::-1],
                **({'electron_sink_steps': sinks} if sinks else {}),
                **({'unlinked_radiation_steps': list(reversed(unlinked))} if unlinked else {}))


def confirm(state, reference, refinement=None):
    from .endpoints import assess, refine
    if state.get('pending_step') or not any(op['kind'] == 'step' for op in state.get('exploration_log', [])):
        return {'status': 'rejected', 'reason_code': 'incomplete_path', 'confirmed': False}
    if reference != path_id(state):
        return {'status': 'rejected', 'reason_code': 'stale_path', 'confirmed': False}
    if active_excitation(state):
        return dict(status='rejected', confirmed=False, path_id=reference, reason_code='excitation_active',
                    active_excitation=active_excitation(state))
    if (state.get('model_conditions') or {}).get('max_photons', 0) != 0 and not photon_count(state):
        return dict(status='rejected', confirmed=False, path_id=reference, reason_code='missing_absorption',
                    message='No retained absorption for the declared light-driven path.')
    if (state.get('model_conditions') or {}).get('radiation') and not any(
            op.get('rule_id') == optical.EXCITE or op.get('electron') for op in state['exploration_log']):
        return dict(status='rejected', confirmed=False, path_id=reference, reason_code='missing_radiation',
                    message='No ionizing-radiation event was retained.')
    target = state.get('endpoint')
    trace = {}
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
        witnesses = dict(products=set(), cuts=[])
        check = assess(state, target, witnesses=witnesses)
        if check['missing'] or check['unresolved']:
            failed = bool(check['missing'])
            return {'status': 'rejected', 'confirmed': False, 'path_id': reference, **check,
                    'reason_code': 'endpoint_not_met' if failed else 'endpoint_context_unknown',
                    'endpoint_verified': False if failed else None}
        trace = _trace(state, witnesses, check)
        if trace.get('unlinked_cleavages') or trace.get('unlinked_photon_steps') or trace.get('unlinked_radiation_steps'):
            return dict(status='rejected', confirmed=False, path_id=reference, endpoint_verified=True,
                        reason_code='unlinked_process', **check, **trace)
    if refinement is not None:
        state['endpoint'] = target
        state['endpoint_refinement'] = refinement
        reference = path_id(state)
    state['path_confirmation'] = {'path_id': reference, 'endpoint_verified': True if target else None,
                                  'across_units': check['across_units'] if target else [],
                                  'checks': check['checks'] if target else [], **record(state), **trace}
    if refinement is not None:
        state['path_confirmation'].update(refinement=refinement, endpoint=target)
    sample = state['material_pool'].get('sample')
    if sample:
        state['path_confirmation']['sample_id'] = sample['id']
    return {'status': 'confirmed', 'confirmed': True, **state['path_confirmation']}
