"""Literature-backed, neutral elementary *candidate* graph edits.

These are reaction families, not preselected species or demonstrated barriers
for an arbitrary polymer.  Concerted edits are one candidate chemical event;
resonance redrawing is retained separately and never counts as another step.
"""
import networkx as nx


SOURCES = {
    'qooh': {
        'doi': ['10.1021/jp112152n', '10.1016/j.pecs.2010.06.006'],
        'method': 'QOOH unimolecular reactions, including closure to a cyclic ether with loss of OH.',
        'reference_scope': 'Small alkyl QOOH models in the gas phase. A polymer site is the same local step, not a new measurement.',
    },
    'korcek': {
        'doi': ['10.1021/ja4034439'],
        'method': 'Ketohydroperoxide isomerization/decomposition: published stationary structures and reaction-path searches.',
        'reference_scope': 'Small neutral model molecules; analogous polymer sites require independent validation.',
    },
}


def _hydrogens(rule, info, atom):
    return [v for v in info['neighbors'][atom] if rule.elements[v] == 'H']


def _is_oo_h(rule, state, info, owner_carbon, ob, oc, h):
    """A saturated C-Ob-Oc-H motif; Oc-H leaves as bonded OH."""
    return (len({owner_carbon, ob, oc, h}) == 4
            and [rule.elements[i] for i in (owner_carbon, ob, oc, h)] == ['C', 'O', 'O', 'H']
            and state[rule.ix(owner_carbon, ob)] == 1
            and state[rule.ix(ob, oc)] == 1 and state[rule.ix(oc, h)] == 1
            and set(info['neighbors'][ob]) == {owner_carbon, oc}
            and set(info['neighbors'][oc]) == {ob, h}
            and not any(info['r'][i] or info['q'][i] for i in (ob, oc, h)))


def _event(rule, initial, form, info, changes, family, source, **details):
    from .resonance import misses_event_focus
    focus_map = getattr(rule, '_drawing_focus', None)
    if focus_map is not None:
        rule.event_focus = focus_map.get(form)
    if misses_event_focus(rule, (atom for left, right, _delta in changes for atom in (left, right))):
        return None
    from .site_focus import admit_indexed
    atoms = [atom for left, right, _delta in changes for atom in (left, right)]
    if not admit_indexed(rule, atoms, info.get('neighbors'), names=(family, details.get('rule_id'))):
        return None
    result = list(form)
    for a, b, delta in changes:
        result[rule.ix(a, b)] += delta
    if any(b < 0 or b > 3 for b in result):
        return None
    result = tuple(result)
    new = rule.info(result)
    if new is None or new['key'] == info['key']:
        return None
    physical = [{'atoms': list(rule.pairs[k]), 'before': form[k], 'after': result[k]}
                for k in range(len(form)) if form[k] != result[k]]
    resonance = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': form[k]}
                 for k in range(len(form)) if initial[k] != form[k]]
    net = [{'atoms': list(rule.pairs[k]), 'before': initial[k], 'after': result[k]}
           for k in range(len(form)) if initial[k] != result[k]]
    operations = []
    if any(e['before'] and not e['after'] for e in physical):operations.append('bond_cleavage')
    if any(not e['before'] and e['after'] for e in physical):operations.append('bond_formation')
    if any(e['before'] and e['after'] for e in physical):operations.append('bond_order_change')
    donor_h = {a for e in physical if e['before'] and not e['after']
               for a in e['atoms'] if rule.elements[a] == 'H'}
    acceptor_h = {a for e in physical if not e['before'] and e['after']
                  for a in e['atoms'] if rule.elements[a] == 'H'}
    if donor_h & acceptor_h:operations.append('hydrogen_transfer')
    edge = {'family': family, 'channel': 'elementary_candidate', 'event_kind': 'chemical',
            'event_operations': operations,
            'photons': 0, 'spin_validated': False, 'geometry_unverified': True,
            'elementary_status': 'literature_supported_family', 'substrate_validation': 'pending',
            'evidence': SOURCES[source], 'physical_edits': physical, 'resonance_edits': resonance,
            'reactant_resonance_graph': rule.raw(form)['key'],
            'reactant_resonance_expanded': form != initial, 'edits': net, **details}
    return result, new, edge


def generate(rule, state, info):
    """Yield neutral local candidates with full net and two-stage provenance."""
    from .resonance import alternate_drawing_focus
    from search_observer import enumeration_expired
    if enumeration_expired():
        return
    rule._drawing_focus = alternate_drawing_focus(rule, state, info['resonance_forms'])
    seen = set()
    try:
        yield from _quantum_forms(rule, state, info, seen)
    finally:
        rule._drawing_focus = None
        rule.event_focus = None


def _quantum_forms(rule, state, info, seen):
    for form in info['resonance_forms']:
        current = rule.raw(form)
        if current is None:
            continue
        nb = current['neighbors']
        owner = {i: k for k, part in enumerate(current['components']) for i in part}
        graph = None

        def emit(changes, family, source, **details):
            item = _event(rule, state, form, info, changes, family, source, **details)
            if item is None:
                return None
            _, new, edge = item
            key = (family, new['key'], tuple((tuple(e['atoms']), e['before'], e['after'])
                                            for e in edge['physical_edits']))
            if key in seen:
                return None
            seen.add(key)
            return item

        # QOOH C-radical cyclization: C(i)-O(b) forms while O(b)-O(c)
        # breaks; the original O(c)-H remains in the neutral OH radical.
        # The reactants must be on the same complete connected graph.
        centers = [i for i, e in enumerate(rule.elements)
                   if e == 'C' and current['r'][i] == 1 and not current['q'][i]
                   and all(form[rule.ix(i, j)] == 1 for j in nb[i])]
        if centers:
            for ob, e in enumerate(rule.elements):
                if e != 'O' or len(nb[ob]) != 2:
                    continue
                for c3 in nb[ob]:
                    if rule.elements[c3] != 'C':
                        continue
                    for oc in nb[ob]:
                        if oc == c3 or rule.elements[oc] != 'O':
                            continue
                        for h in nb[oc]:
                            if not _is_oo_h(rule, form, current, c3, ob, oc, h):
                                continue
                            for center in centers:
                                if owner[center] != owner[ob] or center in (c3, ob, oc, h):
                                    continue
                                if form[rule.ix(center, ob)]:
                                    continue
                                if graph is None:
                                    graph = nx.Graph()
                                    graph.add_nodes_from(range(rule.n))
                                    graph.add_edges_from((a, b) for (a, b), order in zip(rule.pairs, form) if order)
                                path = nx.shortest_path(graph, center, ob)
                                event = emit([(ob, oc, -1), (center, ob, 1)],
                                    'QOOH cyclic ether / OH concerted', 'qooh',
                                    new_ring_size=len(path), new_ring_atoms=path,
                                    affected_centers={'carbon_radical': center, 'bound_peroxide_oxygen': ob,
                                                      'leaving_hydroxyl_oxygen': oc, 'hydrogen': h},
                                    spin_assignment='reactant/product radical-pair spin unresolved')
                                if event is not None:
                                    yield event

        # Korcek first event: Oa=C1-C2-C3-Ob-Oc-H.  The central C2
        # is CH2 and C1 or C3 has an H for one fragmentation branch.
        # Every atom in the reacting connected component is closed shell.
        for c1, element in enumerate(rule.elements):
            if element != 'C' or current['r'][c1] or current['q'][c1]:
                continue
            part = current['components'][owner[c1]]
            if any(current['r'][i] or current['q'][i] for i in part):
                continue
            for oa in nb[c1]:
                if rule.elements[oa] != 'O' or form[rule.ix(c1, oa)] != 2:
                    continue
                for c2 in nb[c1]:
                    if c2 == oa or rule.elements[c2] != 'C' or form[rule.ix(c1, c2)] != 1:
                        continue
                    if len(_hydrogens(rule, current, c2)) != 2:
                        continue
                    for c3 in nb[c2]:
                        if c3 == c1 or rule.elements[c3] != 'C' or form[rule.ix(c2, c3)] != 1:
                            continue
                        if not (_hydrogens(rule, current, c1) or _hydrogens(rule, current, c3)):
                            continue
                        for ob in nb[c3]:
                            if ob == c2 or rule.elements[ob] != 'O':
                                continue
                            for oc in nb[ob]:
                                if oc == c3 or rule.elements[oc] != 'O':
                                    continue
                                for h in nb[oc]:
                                    if not _is_oo_h(rule, form, current, c3, ob, oc, h):
                                        continue
                                    if len({c1, oa, c2, c3, ob, oc, h}) != 7 or form[rule.ix(c1, oc)]:
                                        continue
                                    event = emit([(oc, h, -1), (c1, oa, -1), (oa, h, 1), (c1, oc, 1)],
                                        'Korcek gamma-ketohydroperoxide cyclization', 'korcek',
                                        new_ring_size=5,
                                        affected_centers={'carbonyl_carbon': c1, 'carbonyl_oxygen': oa,
                                            'spacer_carbon': c2, 'peroxide_carbon': c3,
                                            'proximal_oxygen': ob, 'terminal_oxygen': oc, 'transferred_hydrogen': h},
                                        spin_assignment='closed-shell reactant/product; excited surfaces unresolved')
                                    if event is not None:
                                        yield event

        # Korcek second event: use the actual five-member C1-C2-C3-Ob-Oc
        # cyclic peroxide topology, with OH at C1. F transfers H from C3
        # to C2 and cleaves C1-C2; A transfers H from C1 to C2 and cleaves
        # C2-C3. Six concerted edits produce acid plus carbonyl in either
        # case; crosslinks may keep them connected elsewhere.
        for c1, element in enumerate(rule.elements):
            if element != 'C' or current['r'][c1] or current['q'][c1]:
                continue
            part = current['components'][owner[c1]]
            if any(current['r'][i] or current['q'][i] for i in part):
                continue
            for oa in nb[c1]:
                if rule.elements[oa] != 'O' or form[rule.ix(c1, oa)] != 1:
                    continue
                oh = [h for h in nb[oa] if rule.elements[h] == 'H' and form[rule.ix(oa, h)] == 1]
                if len(oh) != 1 or len(nb[oa]) != 2:
                    continue
                for c2 in nb[c1]:
                    if rule.elements[c2] != 'C' or form[rule.ix(c1, c2)] != 1:
                        continue
                    if len(_hydrogens(rule, current, c2)) != 2:
                        continue
                    for c3 in nb[c2]:
                        if c3 == c1 or rule.elements[c3] != 'C' or form[rule.ix(c2, c3)] != 1:
                            continue
                        for ob in nb[c3]:
                            if rule.elements[ob] != 'O' or form[rule.ix(c3, ob)] != 1:
                                continue
                            for oc in nb[ob]:
                                if oc == oa or rule.elements[oc] != 'O' or form[rule.ix(ob, oc)] != 1:
                                    continue
                                if len(nb[ob]) != 2 or set(nb[oc]) != {ob, c1} or form[rule.ix(c1, oc)] != 1:
                                    continue
                                if len({c1, oa, c2, c3, ob, oc}) != 6:
                                    continue
                                for donor, cut, branch in ((c3, (c1, c2), 'F'),
                                                           (c1, (c2, c3), 'A')):
                                    for h in _hydrogens(rule, current, donor):
                                        if form[rule.ix(c2, h)]:
                                            continue
                                        event = emit([(donor, h, -1), (ob, oc, -1), (*cut, -1),
                                                      (c1, oc, 1), (c3, ob, 1), (c2, h, 1)],
                                            'Korcek cyclic peroxide concerted fragmentation', 'korcek',
                                            fragmentation_variant=branch, source_ring_size=5,
                                            affected_centers={'acid_carbon': c1, 'spacer_carbon': c2,
                                                'carbonyl_carbon': c3, 'proximal_oxygen': ob,
                                                'terminal_oxygen': oc, 'transferred_hydrogen': h},
                                            spin_assignment='closed-shell reactant/product; excited surfaces unresolved')
                                        if event is not None:
                                            yield event
