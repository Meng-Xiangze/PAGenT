"""Conservative atom/feature dependencies for a fully replayed path.

This is a backward slice of the recorded local graph and electronic-state
operations, not proof of a transition state, unique mechanism, or rate. It
does not delete/rebase steps: a side branch can remain necessary to replay an
exact whole-polymer token even when its edits are not local target inputs.
"""
from collections import Counter
from functools import lru_cache

from rdkit import Chem, rdBase

from .chemical_state import canonical_key, parse_molecule


MAX_MATCHES = 4096
ORDINARY_KINDS = {'ordinary_graph', 'ordinary_polymer', 'oxygen_electronic_state'}
KNOWN_ATOM_QUERY_TYPES = ('AtomAnd', 'AtomOr', 'AtomAtomicNum', 'AtomType', 'AtomFormalCharge',
    'AtomHCount', 'AtomImplicitHCount', 'AtomExplicitDegree', 'AtomTotalDegree',
    'AtomTotalValence', 'AtomValence', 'AtomImplicitValence', 'AtomIsotope',
    'AtomInNRings', 'AtomInRing', 'AtomMinRingSize', 'AtomRingBondCount',
    'AtomIsAromatic', 'AtomIsAliphatic', 'AtomHybridization', 'AtomNull')


@lru_cache(maxsize=256)
def _target_graph_key(smiles, resonance):
    return canonical_key(smiles, resonance=resonance)['key']


def same_molecule(mol, smiles):
    """Compare the actual mapped graph first, then allow resonance equivalence."""
    if canonical_key(mol, resonance=False)['key'] == _target_graph_key(smiles, False):
        return True
    return canonical_key(mol)['key'] == _target_graph_key(smiles, True)


def chain_end_molecule_maps(mol, smiles):
    """Maps of a chain end that is the molecule with one X–H replaced by the chain.

    Hydrolysis and similar cleavage leave the released unit attached through
    the bond that was not cut. That end satisfies "releases M" unless the
    selector sets detached=True. The intact chain, which would need two such
    replacements, does not match. A free molecule is handled separately.
    """
    if isinstance(mol, str):
        mol = parse_molecule(mol)
    target = Chem.RemoveHs(parse_molecule(smiles))
    if target is None:
        return []
    sites = [atom.GetIdx() for atom in target.GetAtoms()
             if atom.GetAtomicNum() in (7, 8, 16) and atom.GetTotalNumHs() >= 1]
    if not sites:
        return []
    found = []
    for site in sites:
        query = Chem.RWMol()
        placed = {}
        for atom in target.GetAtoms():
            hydrogens = atom.GetTotalNumHs() - (atom.GetIdx() == site)
            symbol = atom.GetSymbol()
            if atom.GetIsAromatic() and symbol in ('C', 'N', 'O', 'S'):
                symbol = symbol.lower()
            charge = atom.GetFormalCharge()
            charge_text = '' if charge == 0 else ('+' if charge == 1 else '-' if charge == -1 else f'{charge:+d}')
            placed[atom.GetIdx()] = query.AddAtom(Chem.AtomFromSmarts(f'[{symbol}H{hydrogens}{charge_text}]'))
        for bond in target.GetBonds():
            order = bond.GetBondType()
            if order == Chem.BondType.AROMATIC:
                order = Chem.BondType.UNSPECIFIED
            query.AddBond(placed[bond.GetBeginAtomIdx()], placed[bond.GetEndAtomIdx()], order)
        qmol = query.GetMol()
        site_query = placed[site]
        for match in mol.GetSubstructMatches(qmol, uniquify=True, maxMatches=32):
            if any(mol.GetAtomWithIdx(i).GetAtomicNum() == 0 for i in match):
                continue
            attached = mol.GetAtomWithIdx(match[site_query])
            outside = [neighbor for neighbor in attached.GetNeighbors() if neighbor.GetIdx() not in match]
            if len(outside) != 1:
                continue
            maps = tuple(sorted(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in match))
            if maps and all(maps) and maps not in found:
                found.append(maps)
    return found


def _mol(network, token):
    graph = network.graph(token)
    return Chem.Mol(graph) if isinstance(graph, Chem.Mol) else parse_molecule(graph)


def _descriptor(network, token):
    return network.descriptor(token)


def _query(spec):
    if 'smarts' in spec:
        result = Chem.MolFromSmarts(spec['smarts'])
    else:
        result = Chem.RemoveHs(parse_molecule(spec['smiles']))
    if result is None:
        raise ValueError('Invalid target query')
    return result


def query_pending_reasons(spec):
    """Explain which selector predicates exceed the dependency model.

    Call for target and every via/ordered selector; RDKit matchability alone
    does not prove that the backward feature slice supports its semantics.
    """
    result = []
    query_text = spec.get('smarts', spec.get('smiles', ''))
    if any(marker in query_text for marker in ('@', '/', '\\')):
        result.append('stereochemical target predicates are not yet included in the dependency slice')
    scope = spec.get('scope', 'fragment' if 'smarts' in spec else 'molecule')
    if 'charge' in spec and scope != 'molecule':
        result.append('whole-species charge constraint is not a local fragment predicate')
    if 'smarts' in spec or scope != 'molecule':
        for i, atom in enumerate(_query(spec).GetAtoms()):
            desc = atom.DescribeQuery()
            if 'Ring' in desc:
                result.append('ring SMARTS can depend on nonlocal topology beyond the local feature slice')
            lines = [line.strip().split(' ')[0] for line in desc.splitlines() if line.strip()]
            if any(not any(line.startswith(name) for name in KNOWN_ATOM_QUERY_TYPES)
                   for line in lines) or '$(' in atom.GetSmarts():
                result.append('SMARTS predicate has incomplete local feature modeling at query atom '+str(i))
    return list(dict.fromkeys(result))


def _matched_details(network, token, spec):
    """Return (real maps, query-index maps) for each accepted exact match."""
    descriptor = _descriptor(network, token)
    if descriptor.get('kind') not in ORDINARY_KINDS:
        return [], False
    if spec.get('term') and descriptor.get('term') != spec['term']:
        return [], False
    mol = _mol(network, token)
    real = [a for a in mol.GetAtoms() if a.GetAtomicNum()]
    if 'charge' in spec and sum(a.GetFormalCharge() for a in real) != spec['charge']:
        return [], False
    scope = spec.get('scope', 'fragment' if 'smarts' in spec else 'molecule')
    context = descriptor.get('context', descriptor.get('snapshot', {}))
    ports = context.get('open_ports', [])
    if scope == 'polymer_fragment' and not (token.startswith('C|') and ports):
        return [], False
    if scope == 'molecule' and (ports or any(not a.GetAtomicNum() for a in mol.GetAtoms())):
        if spec.get('detached') or 'smiles' not in spec:
            return [], False
        maps = chain_end_molecule_maps(mol, spec['smiles'])
        return ([(item, item) for item in maps], False)
    if 'smiles' in spec and scope == 'molecule':
        if not same_molecule(mol, spec['smiles']):
            return [], False
        maps = tuple(sorted(a.GetAtomMapNum() for a in real))
        return ([(maps, maps)] if maps and all(maps) else []), False
    query = _query(spec)
    matches = mol.GetSubstructMatches(query, uniquify=True, useChirality=True, maxMatches=MAX_MATCHES)
    found, seen = [], set()
    for match in matches:
        if any(not mol.GetAtomWithIdx(i).GetAtomicNum() for i in match):
            continue
        if scope == 'molecule' and any(a.GetSymbol() != 'H' and a.GetIdx() not in match for a in real):
            continue
        ordered = tuple(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in match)
        if not all(ordered):
            continue
        maps = (tuple(sorted(a.GetAtomMapNum() for a in real)) if scope == 'molecule'
                else tuple(sorted(ordered)))
        key = (maps, ordered)
        if key not in seen:
            seen.add(key)
            found.append((maps, ordered))
    return found, len(matches) >= MAX_MATCHES


def matched_atom_sets(network, token, spec):
    """All distinct mapped matches; typed continuation stubs are never atoms."""
    details, _ = _matched_details(network, token, spec)
    seen, result = set(), []
    for maps, _ in details:
        if maps not in seen:
            seen.add(maps)
            result.append(list(maps))
    return result


def _snapshot(network, tokens):
    atoms, bonds, neighbors = {}, {}, {}
    for token in tokens:
        mol = _mol(network, token)
        with rdBase.BlockLogs():
            try:
                Chem.GetSymmSSSR(mol)
            except (ValueError, RuntimeError):
                pass
        for a in mol.GetAtoms():
            if not a.GetAtomicNum():
                continue
            mapping = a.GetAtomMapNum()
            if not mapping or mapping in atoms:
                raise ValueError('Atom-level dependencies need unique positive maps per mixture')
            try:
                rings = mol.GetRingInfo().NumAtomRings(a.GetIdx())
            except RuntimeError:
                rings = None
            atoms[mapping] = {'element': a.GetSymbol(), 'isotope': a.GetIsotope(),
                              'charge': a.GetFormalCharge(), 'radical': a.GetNumRadicalElectrons(),
                              'aromatic': bool(a.GetIsAromatic()), 'ring': rings}
            neighbors[mapping] = set()
        for b in mol.GetBonds():
            a, c = b.GetBeginAtom(), b.GetEndAtom()
            if not (a.GetAtomicNum() and c.GetAtomicNum()):
                continue
            x, y = sorted((a.GetAtomMapNum(), c.GetAtomMapNum()))
            bonds[(x, y)] = b.GetBondTypeAsDouble()
            neighbors[x].add(y); neighbors[y].add(x)
    return {'atoms': atoms, 'bonds': bonds, 'neighbors': neighbors}


def _state_token(network, token):
    desc = _descriptor(network, token)
    return (token.startswith(('E|', 'O|')) or
            (token.startswith('C|') and desc.get('kind') not in ORDINARY_KINDS))


def _site_maps(network, edge):
    values = list(edge.get('site_maps') or edge.get('excitation_bond_maps') or ())
    for token in tuple(edge.get('reactant_tokens', ())) + tuple(edge.get('product_tokens', ())):
        desc = _descriptor(network, token)
        if not _state_token(network, token):
            continue
        electronic = desc.get('electronic', desc)
        values.extend(electronic.get('site_maps') or
                      electronic.get('excitation_site', {}).get('atom_maps', ()))
    return {x for x in values if isinstance(x, int) and x > 0}


def _event_features(network, edge):
    source = _snapshot(network, edge.get('reactant_tokens', ()))
    product = _snapshot(network, edge.get('product_tokens', ()))
    before, after = source['atoms'], product['atoms']
    maps = edge.get('source_atom_maps', ())
    declared, centers = [], set()
    for field in ('initial_representation_edits', 'resonance_edits',
                  'electronic_representation_edits', 'physical_edits'):
        for edit in edge.get(field, ()):
            a, b = edit['atoms']
            if a >= len(maps) or b >= len(maps):
                raise ValueError('Event edit index exceeds source atom mapping')
            x, y = maps[a], maps[b]
            if x and y:
                declared.append(tuple(sorted((x, y))))
                centers.update((x, y))
    for field in ('charge_edits', 'radical_edits', 'resonance_charge_edits',
                  'resonance_radical_edits', 'stereo_edits'):
        for edit in edge.get(field, ()):
            mapping = edit.get('map')
            if not mapping and edit.get('atom', edit.get('source_index')) is not None:
                mapping = maps[edit.get('atom', edit.get('source_index'))]
            if mapping:
                centers.add(mapping)
    for index in edge.get('event_center_atom_indices', ()):
        if index < len(maps) and maps[index]:
            centers.add(maps[index])
    centers.update(_site_maps(network, edge))
    writes = set()
    for mapping in set(before) | set(after):
        if (mapping in before) != (mapping in after):
            writes.add(('exist', mapping))
        if mapping in before and mapping in after:
            for field in ('charge', 'radical', 'aromatic', 'ring'):
                if before[mapping][field] != after[mapping][field]:
                    writes.add((field, mapping))
    for key in set(source['bonds']) | set(product['bonds']):
        if source['bonds'].get(key, 0) != product['bonds'].get(key, 0):
            writes.add(('bond', *key))
            # Degree/valence/hydrogen predicates can change for either atom.
            writes.update(('adj', m) for m in key)
    inputs = tuple(edge.get('reactant_tokens', ()))
    outputs = tuple(edge.get('product_tokens', ()))
    stateful_inputs = [t for t in inputs if _state_token(network, t)]
    for token in outputs:
        if (_state_token(network, token) or
                (stateful_inputs and edge.get('family') == 'product electronic relaxation')):
            writes.add(('state', token))
    reads = {('bond', *key) for key in declared}
    for mapping in centers:
        if mapping not in before:
            continue
        reads.update((field, mapping) for field in ('exist', 'charge', 'radical', 'adj'))
        # Local topology and valence on the actual reaction center, not the
        # identity of the entire (possibly huge) polymer token.
        for neighbor in source['neighbors'][mapping]:
            reads.add(('bond', *sorted((mapping, neighbor))))
    reads.update(('state', t) for t in stateful_inputs)
    oxygen = any(_descriptor(network, t).get('kind') == 'oxygen_electronic_state' for t in inputs)
    return {'writes': writes, 'reads': reads, 'centers': centers,
            'oxygen': oxygen, 'source': source, 'product': product}


def _initial_features(network, token, spec, maps, ordered):
    mol = _mol(network, token)
    snapshot = _snapshot(network, (token,))
    target = set(maps)
    features = {('exist', m) for m in target}
    pending = query_pending_reasons(spec)
    if spec.get('term') and not token.startswith('O|'):
        pending.append('electronic-term dependency is only implemented for explicit O2 state tokens')
    if spec.get('scope', 'fragment' if 'smarts' in spec else 'molecule') == 'molecule':
        for m in target:
            features.update((field, m) for field in ('charge', 'radical', 'aromatic', 'adj'))
        features.update(('bond', *key) for key in snapshot['bonds'] if set(key) <= target)
        return features, pending
    query = _query(spec)
    if len(ordered) != query.GetNumAtoms():
        return features, ['query mapping length does not match the query graph']
    for i, atom in enumerate(query.GetAtoms()):
        mapping = ordered[i]
        desc = atom.DescribeQuery()
        if 'smiles' in spec:
            features.update((field, mapping) for field in ('charge', 'aromatic', 'adj'))
        if 'AtomFormalCharge' in desc:
            features.add(('charge', mapping))
        if any(x in desc for x in ('HCount', 'Degree', 'Valence', 'Hybridization', 'RingBondCount')):
            features.add(('adj', mapping))
        if any(x in desc for x in ('AtomType', 'Aromatic', 'Aliphatic')):
            features.add(('aromatic', mapping))
        if 'Ring' in desc:
            features.add(('ring', mapping))
        lines = [line.strip().split(' ')[0] for line in desc.splitlines() if line.strip()]
        if any(not any(line.startswith(name) for name in KNOWN_ATOM_QUERY_TYPES)
               for line in lines) or '$(' in atom.GetSmarts():
            features.update((field, mapping) for field in ('charge', 'radical', 'adj', 'aromatic', 'ring'))
    for bond in query.GetBonds():
        x, y = ordered[bond.GetBeginAtomIdx()], ordered[bond.GetEndAtomIdx()]
        features.add(('bond', *sorted((x, y))))
    return features, pending


def _feature_maps(features):
    result = set()
    for feature in features:
        if feature[0] in ('bond',):
            result.update(feature[1:3])
        elif feature[0] != 'state' and len(feature) > 1 and isinstance(feature[1], int):
            result.add(feature[1])
    return result


def analyze_target_dependencies(network, steps, target_token, target_spec):
    """Slice each final mapped match against the original, fully replayed steps."""
    details, truncated = _matched_details(network, target_token, target_spec)
    if not details:
        return []
    records, error = [], None
    try:
        records = [_event_features(network, edge) for edge in steps]
        state_outputs = {feature for record in records for feature in record['writes']
                         if feature[0] == 'state'}
        for edge, record in zip(steps, records):
            record['reads'].update(('state', token) for token in edge.get('reactant_tokens', ())
                                   if ('state', token) in state_outputs)
    except (ValueError, RuntimeError, KeyError, IndexError) as exc:
        error = str(exc)
    output = []
    for target_maps, ordered in details:
        needed, pending = _initial_features(network, target_token, target_spec, target_maps, ordered)
        if truncated:
            pending.append('target substructure enumeration reached its match limit')
        if error:
            # Never label unknown events unrelated merely because their mapped
            # graphs could not be inspected. Keep all and report uncertainty.
            selected = list(range(len(steps)))
            event_maps = {str(i): sorted(set(steps[i].get('source_atom_maps', ())) - {0})
                          for i in selected}
            pending.append('event graph unavailable: '+error)
        else:
            # Electronic assignment is a real dependency when the final
            # ordinary token came specifically from an excited-state channel.
            if any(('state', target_token) in record['writes'] for record in records):
                needed.add(('state', target_token))
            selected, event_maps = [], {}
            for index in reversed(range(len(steps))):
                record = records[index]
                relevant = needed & record['writes']
                if not relevant:
                    continue
                selected.append(index)
                local_maps = record['centers'] | _feature_maps(relevant) | _feature_maps(record['reads'])
                # An explicit O2 electronic-state token is a two-real-atom
                # input/output of a state-sensitive event.  Its token-valued
                # state feature has no numeric map in _feature_maps; retain
                # just the O2 maps so term-specific intermediate queries can
                # be checked against this event.  Do not widen a polymer C|
                # state to all atoms of its entire context.
                oxygen_states = [feature[1] for feature in relevant | record['reads']
                                 if feature[0] == 'state' and feature[1].startswith('O|')]
                for token in oxygen_states:
                    if _descriptor(network, token).get('kind') == 'oxygen_electronic_state':
                        local_maps.update(a.GetAtomMapNum() for a in _mol(network, token).GetAtoms()
                                          if a.GetAtomicNum() and a.GetAtomMapNum())
                if not local_maps and any(f[0] == 'state' for f in relevant):
                    available = set(record['source']['atoms']) | set(record['product']['atoms'])
                    local_maps = _feature_maps(needed) & available
                needed.difference_update(record['writes'])
                needed.update(record['reads'])
                event_maps[str(index)] = sorted(local_maps)
            selected.reverse()
        chosen = set(selected)
        oxygen = any(records[i]['oxygen'] for i in selected) if not error else None
        output.append({'target_atom_maps': list(target_maps), 'event_indices': selected,
            'side_branch_event_indices': [i for i in range(len(steps)) if i not in chosen],
            'event_atom_maps': event_maps,
            'photons': sum(steps[i].get('photons', 0) for i in selected),
            'oxygen_involved': oxygen,
            'status': 'pending' if pending else 'complete', 'pending_reasons': pending,
            'scope': 'conservative mapped local feature/electronic-state slice, not PES causality',
            'full_steps_preserved': True,
            'note': 'Side-branch classification does not imply exact whole-polymer tokens can be replayed after deleting it.'})
    return output
