"""Trace the atoms of supplied dioxygen through recorded mixture transitions."""
from collections import deque

from rdkit import Chem


def _atoms_and_bonds(descriptor):
    """Read mapped atoms from a saved graph or polymer-context snapshot."""
    snapshot = descriptor.get('snapshot')
    if snapshot:
        atoms = {node['map']: node['attrs'] for node in snapshot.get('nodes', [])}
        bonds = [(bond['a'], bond['b'], bond['attrs']['order'])
                 for bond in snapshot.get('bonds', [])]
        return atoms, bonds

    graph = descriptor.get('graph')
    if not graph:
        return {}, []
    options = Chem.SmilesParserParams()
    options.removeHs = False
    mol = Chem.MolFromSmiles(graph, options)
    if mol is None:
        return {}, []
    atoms = {atom.GetAtomMapNum(): {
        'element': atom.GetSymbol(), 'isotope': atom.GetIsotope(), 'formal_charge': atom.GetFormalCharge(),
        'radical_electrons': atom.GetNumRadicalElectrons(),
        'hydrogens': atom.GetTotalNumHs()
    } for atom in mol.GetAtoms()}
    bonds = [(bond.GetBeginAtom().GetAtomMapNum(),
              bond.GetEndAtom().GetAtomMapNum(), bond.GetBondTypeAsDouble())
             for bond in mol.GetBonds()]
    return atoms, bonds


def _oxygen_state(tokens, pair, species, parsed):
    fragments = []
    for token in tokens:
        descriptor = species[token]
        if token not in parsed:
            parsed[token] = _atoms_and_bonds(descriptor)
        atoms, bonds = parsed[token]
        present = set(pair).intersection(atoms)
        if not present:
            continue
        involved = [{'atoms': [a, b], 'elements': [atoms[a]['element'], atoms[b]['element']],
                     'order': order}
                    for a, b, order in bonds if a in present or b in present]
        free = (not descriptor.get('snapshot') and present == set(pair) and len(atoms) == 2
                and all(atom['element'] == 'O' and not atom.get('formal_charge', 0)
                        and not atom.get('hydrogens', 0)
                        for atom in atoms.values()))
        if free:
            form = 'free_O2'
        elif descriptor.get('snapshot'):
            form = 'polymer_bound'
        elif any(item.get('identity') == 'hydroperoxyl'
                 for item in descriptor.get('reactive_oxygen', [])):
            form = 'hydroperoxyl'
        else:
            form = 'other_species'
        fragments.append({
            'form': form,
            'atom_maps': sorted(present),
            'electronic_state': descriptor.get('term', 'unknown') if free else None,
            'mapped_structure': descriptor.get('graph') if not descriptor.get('snapshot') else None,
            'oxygen_bonds': involved,
            'oxygen_atoms': [{
                'map': atom_map, 'isotope': atoms[atom_map].get('isotope', 0),
                'charge': atoms[atom_map].get('formal_charge', 0),
                'unpaired_electrons': atoms[atom_map].get('radical_electrons', 0)
            } for atom_map in sorted(present)],
        })
    return fragments


def _signature(fragments):
    result = []
    for fragment in fragments:
        oxygen_maps = set(fragment['atom_maps'])
        oxygen_sites = []
        for atom in fragment['oxygen_atoms']:
            neighbours = []
            for bond in fragment['oxygen_bonds']:
                a, b = bond['atoms']
                ea, eb = bond['elements']
                if atom['map'] == b:
                    a, b, ea, eb = b, a, eb, ea
                if atom['map'] == a:
                    neighbours.append(('tracked_O' if b in oxygen_maps else eb, bond['order']))
            oxygen_sites.append((atom['isotope'], atom['charge'], atom['unpaired_electrons'],
                                 tuple(sorted(neighbours))))
        # Equivalent O/site orientations share a group; isotopes, protonation,
        # radical state and actual electronic term remain distinct.
        result.append((fragment['form'], tuple(sorted(oxygen_sites)),
                       fragment.get('electronic_state')))
    return tuple(sorted(result, key=str))


def _step(transition, event, local_structure, event_centers):
    maps = event.get('source_atom_maps', [])
    if transition['event'] not in event_centers:
        event_centers[transition['event']] = local_structure.event(event)['center']
    center = event_centers[transition['event']]
    changes = event.get('physical_edits', [])
    if len(center) != len(changes):
        raise ValueError('Recorded bond changes and their atom labels do not match')
    return {
        'source_mixture': transition['source'],
        'target_mixture': transition['target'],
        'event': transition['event'],
        'family': event.get('family', event.get('rule_id')),
        'physical_event': event.get('physical_event', True),
        'bond_changes': [
            {'atom_maps': [maps[index] for index in change['atoms']],
             'atoms': resolved['atoms'],
             'before': change['before'], 'after': change['after']}
            for change, resolved in zip(changes, center)
        ],
    }


def oxygen_flow(result):
    """Return actual representative branches for each supplied neutral O2 molecule.

    Counts describe recorded transitions, which can include symmetry-equivalent
    mapped events. Electronic states come from the saved species descriptors.
    """
    net = result.get('network') or {}
    species = net.get('species') or {}
    mixtures = net.get('mixtures') or {}
    transitions = net.get('transitions') or []
    events = net.get('events') or {}
    root = result.get('initial_mixture_id')
    inputs = []
    parsed = {}
    for item in result.get('input_ledger', []):
        token = item.get('token')
        descriptor = species.get(token, {})
        if token not in parsed:
            parsed[token] = _atoms_and_bonds(descriptor)
        atoms, _ = parsed[token]
        if (not descriptor.get('snapshot') and len(atoms) == 2 and all(atom['element'] == 'O'
                                     and not atom.get('formal_charge', 0)
                                     and not atom.get('hydrogens', 0)
                                     for atom in atoms.values())):
            inputs.append((item, sorted(atoms)))
    if not inputs or root not in mixtures:
        return {'oxygen_inputs': []}

    from .local_structure import LocalStructure
    local_structure = LocalStructure(result)
    event_centers = {}
    outgoing = {}
    for transition in transitions:
        outgoing.setdefault(transition['source'], []).append(transition)
    # Every example is traced along actual edges from the initial mixture.
    previous = {root: None}
    queue = deque([root])
    while queue:
        source = queue.popleft()
        for transition in outgoing.get(source, []):
            target = transition['target']
            if target in mixtures and target not in previous:
                previous[target] = transition
                queue.append(target)

    def path_to(target):
        path = []
        while previous.get(target) is not None:
            transition = previous[target]
            path.append(_step(transition, events[transition['event']], local_structure, event_centers))
            target = transition['source']
        return list(reversed(path))

    reports = []
    for item, pair in inputs:
        cache = {}
        def state(mixture):
            if mixture not in cache:
                cache[mixture] = _oxygen_state(mixtures[mixture]['tokens'], pair, species, parsed)
            return cache[mixture]

        groups = {}
        regeneration = {'recorded_transitions': 0, 'by_electronic_state': {}, 'by_reaction_family': {}}
        for transition in transitions:
            source, target = transition['source'], transition['target']
            if source not in previous or target not in previous or transition['event'] not in events:
                continue
            event = events[transition['event']]
            if event.get('physical_event') is False:
                continue
            before, after = state(source), state(target)
            if not before or not after:
                continue
            family = event.get('family', event.get('rule_id'))
            source_signature, target_signature = _signature(before), _signature(after)
            is_free = len(before) == 1 and before[0]['form'] == 'free_O2'
            becomes_free = len(after) == 1 and after[0]['form'] == 'free_O2'
            if not is_free and becomes_free:
                term = after[0]['electronic_state'] or 'unknown'
                regeneration['recorded_transitions'] += 1
                state_counts = regeneration['by_electronic_state']
                state_counts[term] = state_counts.get(term, 0) + 1
                family_counts = regeneration['by_reaction_family'].setdefault(
                    family, {'recorded_transitions': 0, 'by_electronic_state': {}})
                family_counts['recorded_transitions'] += 1
                family_counts['by_electronic_state'][term] = family_counts['by_electronic_state'].get(term, 0) + 1
            if source_signature == target_signature and not is_free:
                continue
            key = (family, source_signature, target_signature)
            if key not in groups:
                groups[key] = {
                    'family': family,
                    'oxygen_before': before,
                    'oxygen_after': after,
                    'recorded_transitions': 0,
                    'example_branch': path_to(source) + [_step(transition, event, local_structure, event_centers)],
                }
            groups[key]['recorded_transitions'] += 1
        reports.append({
            'source_id': item.get('source_id'),
            'occurrence': item.get('occurrence'),
            'atom_maps': pair,
            'initial': state(root),
            'regenerated_free_oxygen': regeneration,
            'groups': list(groups.values()),
        })
    return {'oxygen_inputs': reports}
