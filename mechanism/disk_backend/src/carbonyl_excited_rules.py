"""Excited carbonyl alpha and beta cleavage on the C•–O• drawing.

Alpha cleavage (Norrish I) restores C=O and breaks C(O)–Y, where Y is carbon
or the acyl oxygen. Beta cleavage forms C=Cα and releases X• from a saturated
Cα. Neither event is the generic radical beta-scission template. The excited
state is labelled S1/T1.
"""

_KETONE = {'grade': 'literature',
    'doi': ['10.1002/1439-7641(20010518)2:5<273::aid-cphc273>3.0.co;2-h'],
    'scope': 'Ketone Norrish I C–C alpha cleavage (Diau, Kötting and Zewail).'}
_ACYL_O = {'grade': 'literature',
    'doi': ['10.1063/1.3020761',
            '10.1002/1439-7641(20010518)2:5<273::aid-cphc273>3.0.co;2-h'],
    'scope': 'Acyl C–O alpha cleavage is measured for methyl formate at 193.3 nm (Lee: CH3O + HCO). The same edit on other esters extends that model. C–H is not emitted.'}
_BETA = {'grade': 'literature',
    'doi': ['10.1021/ja00244a032', '10.1021/jo00288a019', '10.1021/jp805593m',
            '10.1021/cr300177k', '10.1021/acs.jpca.4c03615'],
    'scope': ('S1/T1 carbonyl diradical only. Cα–Y breaks when Y is O, S, Cl, '
              'Br, I, or a resonance-stabilised carbon. H, N, F and plain alkyl '
              'carbon are excluded. Candidate for later DFT validation.')}


def _resonance_stabilized_carbon(rule, form, raw, leaving, anchor):
    """Saturated carbon Y next to C=C, aryl or C=O. Not a plain alkyl carbon."""
    if rule.elements[leaving] != 'C':
        return False
    if any(form[rule.ix(leaving, n)] != 1 for n in raw['neighbors'][leaving]):
        return False
    for neighbor in raw['neighbors'][leaving]:
        if neighbor == anchor:
            continue
        for other in raw['neighbors'][neighbor]:
            if other == leaving:
                continue
            if form[rule.ix(neighbor, other)] >= 2:
                return True
    return False


def generate(rule, initial, info, guard_maps=()):
    emitted = set()
    guard_maps = set(guard_maps)
    for form in info['resonance_forms']:
        raw = rule.raw(form)
        if raw is None:
            continue
        for c in range(rule.n):
            if rule.elements[c] != 'C' or raw['r'][c] != 1:
                continue
            for o in raw['neighbors'][c]:
                if (rule.elements[o] != 'O' or raw['r'][o] != 1 or
                        raw['neighbors'][o] != [c] or form[rule.ix(c, o)] != 1):
                    continue
                for leaving in raw['neighbors'][c]:
                    if leaving == o or form[rule.ix(c, leaving)] != 1:
                        continue
                    kind = rule.elements[leaving]
                    if kind not in ('C', 'O'):
                        continue
                    if any(rule.atom_maps[i] in guard_maps for i in (c, o, leaving)):
                        continue
                    target = list(form)
                    target[rule.ix(c, o)] = 2
                    target[rule.ix(c, leaving)] = 0
                    target = tuple(target)
                    product = rule.info(target)
                    if product is None:
                        continue
                    final = rule.raw(target)
                    if final is None or final['r'][c] != 1 or final['r'][o] != 0:
                        continue
                    key = ('alpha', product['key'], c, o, leaving)
                    if key in emitted:
                        continue
                    emitted.add(key)
                    net = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': target[k]}
                           for k in range(len(initial)) if initial[k] != target[k]]
                    resonance = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': form[k]}
                                 for k in range(len(initial)) if initial[k] != form[k]]
                    yield target, product, {
                        'family': 'excited carbonyl alpha cleavage', 'event_kind': 'bond_reaction',
                        'event_operations': ['bond_cleavage', 'electronic_representation_change'],
                        'photons': 0, 'edits': net,
                        'physical_edits': [{'atoms': [c, leaving], 'before': 1, 'after': 0}],
                        'resonance_edits': resonance,
                        'electronic_representation_edits': [{'atoms': [c, o], 'before': 1, 'after': 2}],
                        'H_transfers': [], 'acyl_radical_atom_map': rule.atom_maps[c],
                        'carbonyl_oxygen_atom_map': rule.atom_maps[o],
                        'leaving_atom_map': rule.atom_maps[leaving],
                        'excited_state_label': 'S1/T1',
                        'elementary_status': ('excited carbonyl alpha cleavage (S1/T1); acyl C–O measured for methyl formate'
                                              if kind == 'O' else
                                              'excited carbonyl alpha cleavage (S1/T1); ketone C–C'),
                        'substrate_validation': 'local structure', 'spin_validated': False,
                        'evidence': dict(_ACYL_O if kind == 'O' else _KETONE),
                        'meaning': 'C=O restoration closes the formal excited depiction during alpha cleavage.'}
                for alpha in raw['neighbors'][c]:
                    if alpha == o or rule.elements[alpha] not in ('C', 'O', 'N') or form[rule.ix(c, alpha)] != 1:
                        continue
                    if any(form[rule.ix(alpha, n)] != 1 for n in raw['neighbors'][alpha]):
                        continue
                    hetero_alpha = rule.elements[alpha] in ('O', 'N')
                    for leaving in raw['neighbors'][alpha]:
                        if leaving == c or form[rule.ix(alpha, leaving)] != 1:
                            continue
                        symbol = rule.elements[leaving]
                        if raw['r'][leaving] or raw['q'][leaving]:
                            continue
                        if symbol == 'H':
                            continue
                        if not hetero_alpha and symbol not in ('O', 'S', 'Cl', 'Br', 'I') and not _resonance_stabilized_carbon(
                                rule, form, raw, leaving, alpha):
                            continue
                        if any(rule.atom_maps[i] in guard_maps for i in (c, o, alpha, leaving)):
                            continue
                        target = list(form)
                        target[rule.ix(c, alpha)] = 2
                        target[rule.ix(alpha, leaving)] = 0
                        target = tuple(target)
                        product = rule.info(target)
                        if product is None:
                            continue
                        final = rule.raw(target)
                        if final is None or final['r'][c] != 0 or final['r'][leaving] != 1 or final['r'][o] != 1:
                            continue
                        key = ('beta', product['key'], c, alpha, leaving)
                        if key in emitted:
                            continue
                        emitted.add(key)
                        net = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': target[k]}
                               for k in range(len(initial)) if initial[k] != target[k]]
                        resonance = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': form[k]}
                                     for k in range(len(initial)) if initial[k] != form[k]]
                        yield target, product, {
                            'family': 'excited carbonyl beta cleavage', 'event_kind': 'bond_reaction',
                            'event_operations': ['bond_cleavage', 'bond_order_change'],
                            'photons': 0, 'edits': net,
                            'physical_edits': [{'atoms': [c, alpha], 'before': 1, 'after': 2},
                                               {'atoms': [alpha, leaving], 'before': 1, 'after': 0}],
                            'resonance_edits': resonance, 'electronic_representation_edits': [],
                            'H_transfers': [], 'excited_state_label': 'S1/T1',
                            'elementary_status': 'excited carbonyl beta cleavage (S1/T1); one photochemical step',
                            'substrate_validation': 'local structure', 'spin_validated': False,
                            'evidence': dict(_BETA),
                            'documented_photo_atomic_channel': symbol in ('Cl', 'Br', 'I')}
