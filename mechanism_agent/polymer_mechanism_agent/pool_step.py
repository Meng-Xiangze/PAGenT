"""Check one submitted step n on the current material pool.

The model submits only the rule_id and the pool atom number of each role.
This tool reads that one rule, looks only at those atoms, and executes the
rule's defined structural change, including hydrogen scheme B. It does not
take a bond-change table, after-structures, or an event id. It does not
enumerate, rank, or judge the task complete. Accepting applies the change
to the pool and returns the complete pool. Failing leaves the pool as it was.
"""

from __future__ import annotations

from collections import Counter

from rdkit import Chem

from disk_backend.src.chemical_state import parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.material_pool import MaterialPool, pool_on
from disk_backend.src.polymer_context import PolymerContext, PolymerContextError, StaticBlockProvider, WindowInsufficient, graph_from_mol
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.chemical_state import ChemicalStateError

from .step_check import emphasize_current_expansion, under_current_expansion

BOND = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}


def _problem(code, field, actual, expected, message):
    return {'code': code, 'field': field, 'actual': actual, 'expected': expected, 'message': message}


def _int_order(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, float) and value >= 0 and value == int(value):
        return int(value)
    return None


def _is_written_o2(mol):
    from disk_backend.src.material_pool import _is_neutral_o2
    return _is_neutral_o2(mol)


def _oxygen_term(mol):
    """The electronic term of a neutral O2 molecule. Other molecules have no O2 term."""
    if not _is_written_o2(mol):
        return None
    state = mol.get('electronic_state')
    if state in (None, 'triplet'):
        return 'X3Sigma_g-'
    if isinstance(state, str) and state:
        return state
    return 'unknown'


def _o2_state_changes(molecules, after_states, products=()):
    """O2 terms the rule set. after_states is what execute_rule returned.

    An O2 already in the pool changes only when the rule changed its term. An O2
    the rule forms (one of products) takes the term the rule gave it; with no
    term it stays the triplet default.
    """
    changes = []
    known = set()
    for mol in molecules:
        if not _is_written_o2(mol):
            continue
        before = _oxygen_term(mol)
        numbers = sorted(int(atom['number']) for atom in mol['atoms'])
        known.add(tuple(numbers))
        after = next((after_states[n]['oxygen_term'] for n in numbers
                      if (after_states.get(n) or {}).get('oxygen_term')), before)
        if after != before:
            changes.append({'atom': numbers[0],
                            'electronic_state': 'triplet' if after == 'X3Sigma_g-' else after})
    for frag in products:
        atoms = list(frag.GetAtoms())
        if not (len(atoms) == 2 and all(a.GetSymbol() == 'O' and a.GetAtomMapNum() for a in atoms)
                and not any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in atoms)
                and frag.GetNumBonds() == 1 and frag.GetBondWithIdx(0).GetBondTypeAsDouble() == 2):
            continue
        numbers = sorted(a.GetAtomMapNum() for a in atoms)
        if tuple(numbers) in known:
            continue
        term = next((after_states[n]['oxygen_term'] for n in numbers
                     if (after_states.get(n) or {}).get('oxygen_term')), None)
        if term and term != 'X3Sigma_g-':
            changes.append({'atom': numbers[0], 'electronic_state': term})
    return changes


def _present(mol, next_map):
    """RDKit graph of one pool molecule for the rule library.

    Real atoms keep their pool numbers. Carbon hydrogen info becomes H atoms
    numbered from next_map, only for this check, never stored in the pool.
    A * is an open site, not an atom.
    """
    rw = Chem.RWMol()
    index = {}
    temp_h = {}
    for atom in mol['atoms']:
        node = Chem.Atom(atom['element'])
        node.SetFormalCharge(int(atom.get('formal_charge') or 0))
        node.SetNumRadicalElectrons(int(atom.get('unpaired_electrons') or 0))
        node.SetNoImplicit(True)
        node.SetAtomMapNum(atom['number'])
        index[atom['number']] = rw.AddAtom(node)
    for bond in mol['bonds']:
        order = _int_order(bond['order'])
        if order not in BOND:
            return None, {}, next_map, [_problem(
                'bond_order_not_integer', 'pool', bond,
                'an integer bond order of 1, 2 or 3',
                f"Bond {bond['atoms']} has order {bond['order']}. The rule library checks integer bond orders.")]
        rw.AddBond(index[bond['atoms'][0]], index[bond['atoms'][1]], BOND[order])
    for atom in mol['atoms']:
        if atom.get('element') != 'C':
            continue
        for _ in range(int(atom.get('hydrogen') or 0)):
            node = Chem.Atom('H')
            node.SetNoImplicit(True)
            node.SetAtomMapNum(next_map)
            rw.AddBond(index[atom['number']], rw.AddAtom(node), Chem.BondType.SINGLE)
            temp_h[next_map] = atom['number']
            next_map += 1
    sites = list(mol.get('open_sites') or [])
    for site in sites:
        node = Chem.Atom(0)
        node.SetNoImplicit(True)
        node.SetAtomMapNum(0)
        rw.AddBond(index[site['atom']], rw.AddAtom(node), Chem.BondType.SINGLE)
    built = rw.GetMol()
    Chem.SanitizeMol(built)
    rw = Chem.RWMol(built)
    for idx in sorted((atom.GetIdx() for atom in rw.GetAtoms() if not atom.GetAtomicNum()), reverse=True):
        rw.RemoveAtom(idx)
    return rw.GetMol(), temp_h, next_map, []


def _register(bridge, pool):
    tokens = {}
    temp_h = {}
    problems = []
    next_map = pool.max_atom_number + 1
    for mol in pool.molecules:
        presented, owned, next_map, found = _present(mol, next_map)
        problems += found
        if presented is None:
            continue
        temp_h.update(owned)
        sites = list(mol.get('open_sites') or [])
        if sites:
            graph = graph_from_mol(presented)
            ports = [{'id': site['site'], 'anchor_map': site['atom'],
                      'external_id': f"{mol['mol_id']}:{site['site']}", 'bond_order': 1}
                     for site in sites]
            context = PolymerContext(
                graph, set(graph), open_ports=ports,
                provider=StaticBlockProvider({}), atom_budget=len(graph))
            tokens[mol['mol_id']] = bridge.initial(context)
        else:
            tokens[mol['mol_id']] = bridge.initial(
                Chem.MolToSmiles(presented), oxygen_term=_oxygen_term(mol) or 'unknown')
    return tokens, temp_h, problems


def _rule_network(session):
    conditions = (session or {}).get('model_conditions') or {}
    network = UnifiedReactionNetwork(
        allow_thermal=conditions.get('allow_thermal', True) is not False,
        enable_ionic=bool(conditions['enable_ionic']) if 'enable_ionic' in conditions else True,
        allow_atomic_radical_dissociation=bool(conditions.get('allow_atomic_radical_dissociation', False)),
        gas_phase_pyrolysis=bool(conditions.get('gas_phase_pyrolysis', False)))
    network.custom_rules = rules_for_verification(session)
    return ContextEventBridge(network, oxygen_reservoir=False)


def rules_for_verification(session):
    """The rule library this check uses: built-in coded rules, plus session-only
    added rules, plus the added rules currently enabled in the library.

    Confirming, enabling or disabling a rule in the workbench changes this list.
    It is not frozen to a search task.
    """
    from disk_backend.src.rule_intake import enabled_engine_rules
    legacy = [rule for rule in ((session or {}).get('custom_rules') or [])
              if isinstance(rule, dict) and rule.get('kind') not in ('literature', 'user')]
    return legacy + list(enabled_engine_rules())


def _added_rule(session, rule_id):
    """The rule object of an enabled added rule, or None. Its roles are its template labels."""
    from disk_backend.src.rule_object import template_rule
    for rule in rules_for_verification(session):
        if rule.get('id') == rule_id and rule.get('status', 'enabled') == 'enabled':
            return template_rule(rule)
    return None


def _atom_index(pool):
    index = {}
    for mol in pool.molecules:
        for atom in mol['atoms']:
            index[atom['number']] = (mol, atom)
    return index


def _current_order(pool, a, b):
    pair = (a, b) if a < b else (b, a)
    for mol in pool.molecules:
        for bond in mol['bonds']:
            ends = bond['atoms']
            if (ends[0], ends[1]) == pair or (ends[1], ends[0]) == pair:
                return bond['order']
    return 0


def _written_bonds(changes, pool, field='steps[0].bond_changes'):
    problems = []
    wanted = {}
    if not isinstance(changes, list) or not changes:
        problems.append(_problem('step_not_written', 'steps[0].bond_changes', changes,
                                 'the bonds this chemical step changes, by the atom numbers in the complete pool',
                                 'Write the chemical step. Give the bond changes and the structures before and after. Do not submit an event_id.'))
        return wanted, problems
    index = _atom_index(pool)
    for i, edit in enumerate(changes):
        where = f'{field}[{i}]'
        ends = (edit or {}).get('atom_maps')
        if ends is None:
            ends = (edit or {}).get('atoms')
        before = _int_order((edit or {}).get('before'))
        after = _int_order((edit or {}).get('after'))
        if after is None and 'order' in (edit or {}):
            after = _int_order(edit.get('order'))
        if not (isinstance(ends, (list, tuple)) and len(ends) == 2 and all(type(x) is int for x in ends) and ends[0] != ends[1]):
            problems.append(_problem('bond_change_atoms_invalid', where, ends,
                                     'two different atom numbers currently in the pool',
                                     'Each bond change names two different atoms by their numbers in the complete pool.'))
            continue
        a, b = ends
        for n in (a, b):
            if n not in index:
                problems.append(_problem('atom_not_in_pool', where, n,
                                         'an atom number currently in the pool',
                                         f'Atom {n} is not in the current pool. Read atom numbers from the complete pool.'))
        if before is None or after is None:
            problems.append(_problem('bond_change_order_not_integer', where, edit,
                                     'integer before and after bond orders; after 0 removes the bond',
                                     'Bond orders must be integers. after 0 removes the bond.'))
            continue
        if before == after:
            problems.append(_problem('bond_change_unchanged', where, edit,
                                     'a bond whose order actually changes',
                                     f'Atoms {a} and {b} are written with the same order before and after.'))
            continue
        now = _current_order(pool, a, b)
        if now != before:
            problems.append(_problem('bond_change_before_mismatch', where, {'atoms': [a, b], 'written_before': before, 'pool': now},
                                     f'before equal to the current bond order in the pool ({now})',
                                     f'Atoms {a} and {b} currently have bond order {now} in the pool, not {before}.'))
        pair = (a, b) if a < b else (b, a)
        if pair in wanted and wanted[pair] != after:
            problems.append(_problem('bond_change_conflict', where, list(pair),
                                     'one after order for each pair',
                                     f'Atoms {pair[0]} and {pair[1]} are given two different after orders.'))
        wanted[pair] = after
    return wanted, problems


def _product_graphs(bridge, event):
    atoms = {}
    bonds = {}
    for token in event.get('product_tokens') or ():
        if str(token).startswith('C|'):
            snapshot = bridge.descriptor(token)['snapshot']
            for node in snapshot['nodes']:
                atoms[node['map']] = node['attrs']
            for bond in snapshot['bonds']:
                bonds[tuple(sorted((bond['a'], bond['b'])))] = bond['attrs'].get('order')
        else:
            mol = parse_molecule(bridge.graph(token))
            for atom in mol.GetAtoms():
                atoms[atom.GetAtomMapNum()] = {
                    'element': atom.GetSymbol(),
                    'formal_charge': atom.GetFormalCharge(),
                    'radical_electrons': atom.GetNumRadicalElectrons(),
                }
            for bond in mol.GetBonds():
                a = bond.GetBeginAtom().GetAtomMapNum()
                b = bond.GetEndAtom().GetAtomMapNum()
                bonds[tuple(sorted((a, b)))] = bond.GetBondTypeAsDouble()
    return atoms, bonds


def _neighbors(bonds, number):
    out = []
    for (a, b), order in bonds.items():
        if a == number:
            out.append((b, order))
        elif b == number:
            out.append((a, order))
    return out


def translate_event(event, bridge, pool, temp_h, participating_numbers):
    """The rule event as pool edits. None if it is not a pool reaction.

    Carbon hydrogen info is not a pool atom. An H that the rule moves onto a
    non-carbon atom becomes a new H atom the pool will number. An H that stays
    on carbon, or moves to another carbon, stays hydrogen info. New atoms that
    are not that H, or a change at an open site, mean the chain would have to
    be extended. That is not applied here.
    """
    maps = list(event.get('source_atom_maps') or ())
    pool_numbers = set(participating_numbers)
    for edit in event.get('physical_edits') or []:
        for idx in edit.get('atoms') or []:
            if not isinstance(idx, int) or idx >= len(maps):
                return None, 'event_maps_invalid'
            if maps[idx] == 0:
                return None, 'needs_expand'
    atoms, bonds = _product_graphs(bridge, event)
    extra = {n for n in atoms if n and n not in pool_numbers and n not in temp_h}
    if extra:
        return None, 'needs_expand'
    if pool_numbers - set(atoms):
        return None, 'atoms_disappeared'
    index = _atom_index(pool)
    info = {n: int(index[n][1].get('hydrogen') or 0) for n in pool_numbers}
    element = {n: index[n][1]['element'] for n in pool_numbers}
    new_atoms = []
    for h, owner in sorted(temp_h.items()):
        if owner not in pool_numbers and h not in pool_numbers:
            continue
        if h not in atoms:
            return None, 'hydrogen_lost'
        neighbors = _neighbors(bonds, h)
        if len(neighbors) != 1:
            return None, 'hydrogen_destination_unclear'
        dest, order = neighbors[0]
        order = _int_order(order)
        if order is None or order < 1:
            return None, 'bond_order_not_integer'
        if dest == owner:
            continue
        info[owner] -= 1
        if dest in pool_numbers and element.get(dest) == 'C':
            info[dest] = info.get(dest, 0) + 1
        elif dest in pool_numbers:
            new_atoms.append({'element': 'H', 'formal_charge': int(atoms[h].get('formal_charge') or 0),
                              'unpaired_electrons': int(atoms[h].get('radical_electrons') or 0),
                              'hydrogen': 0, 'bonded_to': [{'atom': dest, 'order': order}]})
        else:
            return None, 'hydrogen_destination_unclear'
    if any(value < 0 for value in info.values()):
        return None, 'hydrogen_lost'

    kept = {}
    for pair, order in bonds.items():
        a, b = pair
        if a not in pool_numbers or b not in pool_numbers:
            continue
        got = _int_order(order)
        if got is None or got < 1:
            return None, 'bond_order_not_integer'
        kept[pair] = got
    bond_changes = []
    for mol in pool.molecules:
        if not any(atom['number'] in pool_numbers for atom in mol['atoms']):
            continue
        for bond in mol['bonds']:
            pair = tuple(sorted(bond['atoms']))
            if pair[0] not in pool_numbers or pair[1] not in pool_numbers:
                continue
            if pair not in kept and bond['order'] != 0:
                bond_changes.append({'atoms': list(pair), 'order': 0})
    for pair, order in kept.items():
        if order != _current_order(pool, *pair):
            bond_changes.append({'atoms': list(pair), 'order': order})

    atom_changes = []
    for number, attrs in atoms.items():
        if number not in pool_numbers:
            continue
        mol, atom = index[number]
        change = {'atom': number}
        rad = int(attrs.get('radical_electrons') or 0)
        charge = int(attrs.get('formal_charge') or 0)
        if rad != int(atom.get('unpaired_electrons') or 0):
            change['unpaired_electrons'] = rad
        if charge != int(atom.get('formal_charge') or 0):
            change['formal_charge'] = charge
        if info[number] != int(atom.get('hydrogen') or 0):
            change['hydrogen'] = info[number]
        if len(change) > 1:
            atom_changes.append(change)
    return {'bond_changes': bond_changes, 'atom_changes': atom_changes, 'new_atoms': new_atoms,
            'family': event.get('family'), 'photons': event.get('photons') or 0}, None


def _edits_key(edits):
    bonds = tuple(sorted((tuple(item['atoms']) if item['atoms'][0] < item['atoms'][1] else tuple(item['atoms'][::-1]),
                          item['order']) for item in edits['bond_changes']))
    atoms = tuple(sorted((item['atom'], item.get('formal_charge'), item.get('unpaired_electrons'), item.get('hydrogen'))
                         for item in edits['atom_changes']))
    added = tuple(sorted((item['element'], item.get('formal_charge'), item.get('unpaired_electrons'),
                          tuple(sorted((link.get('atom', 0), link.get('new_atom', -1), link['order'])
                                       for link in item['bonded_to'])))
                         for item in edits['new_atoms']))
    return (bonds, atoms, added)


def _inventory(pool):
    elements = Counter()
    charge = 0
    hydrogen = 0
    for mol in pool.molecules:
        for atom in mol['atoms']:
            elements[atom['element']] += 1
            charge += int(atom.get('formal_charge') or 0)
            hydrogen += int(atom.get('hydrogen') or 0)
            if atom['element'] == 'H':
                hydrogen += 1
    return elements, charge, hydrogen


def _element_counts(molecules):
    """Element counts of these molecules. A written [H] is an H atom and counts
    once. Unwritten hydrogen is the hydrogen count on its atom. Not counted twice.
    A * is not an atom.
    """
    counts = Counter()
    for mol in molecules:
        for atom in mol['atoms']:
            counts[atom['element']] += 1
            counts['H'] += int(atom.get('hydrogen') or 0)
    return {element: counts[element] for element in sorted(counts)}


def _touched_side(view, mol_ids):
    """A pool-shaped view listing only these molecules, in pool order."""
    wanted = {mol_id for mol_id in mol_ids if mol_id}
    molecules = [row for row in view.get('molecules') or [] if row.get('mol_id') in wanted]
    return {
        'established': view.get('established'),
        'molecule_count': len(molecules),
        'max_assigned_atom_number': view.get('max_assigned_atom_number'),
        'next_molecule_number': view.get('next_molecule_number'),
        'molecules': molecules,
    }


def _reason_for(kind):
    return {
        'needs_expand': _problem(
            'needs_expand_chain', 'steps[0]', None,
            'atoms that are already in the complete pool, or expand_chain at the open site first',
            'This step needs an atom that is not in the current pool. Call expand_chain at the open site. That is not a chemical step, and n does not change.'),
        'open_site': _problem(
            'open_site_is_not_an_atom', 'steps[0]', None,
            'real atom numbers from the complete pool',
            'An open site is not an atom. A chemical step names the real atoms in the complete pool.'),
        'hydrogen_lost': _problem(
            'rule_event_not_applicable', 'steps[0]', None,
            'a rule event whose atoms are the current pool',
            'A matching rule event does not keep the atoms of the current pool.'),
        'atoms_disappeared': _problem(
            'rule_event_not_applicable', 'steps[0]', None,
            'a rule event whose atoms are the current pool',
            'A matching rule event does not keep the atoms of the current pool.'),
        'hydrogen_destination_unclear': _problem(
            'rule_event_not_applicable', 'steps[0]', None,
            'a rule event whose hydrogen ends on one atom',
            'A matching rule event does not place the moved hydrogen on one atom.'),
        'bond_order_not_integer': _problem(
            'bond_order_not_integer', 'steps[0]', None,
            'integer bond orders',
            'A matching rule event does not keep integer bond orders.'),
        'event_maps_invalid': _problem(
            'rule_event_not_applicable', 'steps[0]', None,
            'a rule event on the current pool',
            'A matching rule event does not name the atoms of the current pool.'),
    }.get(kind)



def _read_written_structures(products):
    """Mapped atoms, bonds, hydrogen and open * of the structures the model wrote after the step.

    A written [H] with no map is not given a number. On carbon it is hydrogen info.
    On any other atom it is an H atom the pool would number. A * is an open site
    on the atom it is bonded to; its site number is not checked, because new
    pieces are renumbered only when the step is accepted.
    """
    if not products:
        return None, []
    if not isinstance(products, list):
        return None, [_problem('structures_after_invalid', 'steps[0].products', products,
                               'a list of SMILES of the structures after this step, with the current atom numbers',
                               'Write the structures after this step as SMILES, using the atom numbers in the complete pool.')]
    atoms, bonds = {}, {}
    stars, new_h = {}, {}
    problems = []
    for i, smiles in enumerate(products):
        where = f'steps[0].products[{i}]'
        mol = Chem.MolFromSmiles(str(smiles), sanitize=False)
        if mol is None:
            problems.append(_problem('structure_after_unreadable', where, smiles,
                                     'SMILES of one or more structures after this step',
                                     'This structure after the step could not be read.'))
            continue
        try:
            Chem.SanitizeMol(mol)
            Chem.Kekulize(mol, clearAromaticFlags=True)
        except Exception as exc:
            problems.append(_problem('structure_after_not_integer_bonds', where, smiles,
                                     'integer bond orders in the structure after this step',
                                     f'This structure after the step has no integer Kekule form: {exc}'))
            continue
        for frag in Chem.GetMolFrags(mol, asMols=True):
            for atom in frag.GetAtoms():
                if atom.GetAtomicNum() == 0:
                    neighbors = list(atom.GetNeighbors())
                    if len(neighbors) != 1 or neighbors[0].GetAtomMapNum() < 1:
                        problems.append(_problem('open_site_not_on_a_numbered_atom', where, smiles,
                                                 'a * bonded to one atom that has its current number',
                                                 'A * is an open site on one numbered atom.'))
                        continue
                    owner = neighbors[0].GetAtomMapNum()
                    stars[owner] = stars.get(owner, 0) + 1
                    continue
                number = atom.GetAtomMapNum()
                if atom.GetAtomicNum() == 1 and number < 1:
                    neighbors = [n for n in atom.GetNeighbors() if n.GetAtomicNum()]
                    if len(neighbors) != 1 or neighbors[0].GetAtomMapNum() < 1:
                        problems.append(_problem('hydrogen_not_on_a_numbered_atom', where, smiles,
                                                 'an unnumbered H bonded to one atom that has its current number',
                                                 'An H without a number is hydrogen on the one numbered atom it is bonded to.'))
                        continue
                    owner = neighbors[0]
                    if owner.GetAtomicNum() != 6:
                        new_h[owner.GetAtomMapNum()] = new_h.get(owner.GetAtomMapNum(), 0) + 1
                    continue
                if number < 1:
                    problems.append(_problem('structure_after_needs_atom_numbers', where, atom.GetSymbol(),
                                             'every real atom except an unnumbered H, with its current number from the pool',
                                             f'Atom {atom.GetSymbol()} in the structure after has no number. Use the numbers in the complete pool. Do not invent a number for a new H; write it as [H] without a number.'))
                    continue
                if number in atoms:
                    problems.append(_problem('atom_number_repeated', where, number,
                                             'each atom number used once',
                                             f'Atom number {number} appears more than once in the structures after.'))
                    continue
                # GetTotalNumHs is H still counted on this atom. A written [H] neighbour is already an atom and is not in that count.
                hydrogen = atom.GetTotalNumHs() if atom.GetAtomicNum() == 6 else 0
                if atom.GetAtomicNum() != 6:
                    new_h[number] = new_h.get(number, 0) + atom.GetNumImplicitHs()
                atoms[number] = {'element': atom.GetSymbol(), 'formal_charge': atom.GetFormalCharge(),
                                 'unpaired_electrons': atom.GetNumRadicalElectrons(), 'hydrogen': hydrogen}
            for bond in frag.GetBonds():
                a, b = bond.GetBeginAtom(), bond.GetEndAtom()
                if a.GetAtomicNum() == 0 or b.GetAtomicNum() == 0:
                    continue
                an, bn = a.GetAtomMapNum(), b.GetAtomMapNum()
                if an < 1 or bn < 1:
                    continue
                order = _int_order(bond.GetBondTypeAsDouble())
                if order is None:
                    problems.append(_problem('bond_order_not_integer', where, [an, bn],
                                             'an integer bond order',
                                             f'Bond {an}-{bn} in the structure after is not an integer order.'))
                    continue
                pair = (an, bn) if an < bn else (bn, an)
                if pair in bonds and bonds[pair] != order:
                    problems.append(_problem('bond_conflict', where, list(pair),
                                             'one order for each pair',
                                             f'Atoms {pair[0]} and {pair[1]} are given two different orders in the structures after.'))
                bonds[pair] = order
    return {'atoms': atoms, 'bonds': bonds, 'stars': stars, 'new_h': new_h}, problems


def _agrees_with_written(trial, written):
    """Whether this applied change is the structures the model wrote after the step."""
    return not _structure_mismatches(trial, written)


def _structure_mismatches(trial, written):
    """Every way the written structures after differ from the applied rule change."""
    index = {atom['number']: (mol, atom) for mol in trial.molecules for atom in mol['atoms']}
    # A written numbered [H] is already that atom. Only an H the model did not number
    # is the unnumbered hydrogen on the atom it is bonded to.
    unnamed_h_on = {}
    for mol in trial.molecules:
        for bond in mol['bonds']:
            a, b = bond['atoms']
            if index[a][1]['element'] == 'H' and a not in written['atoms']:
                unnamed_h_on[b] = unnamed_h_on.get(b, 0) + 1
            if index[b][1]['element'] == 'H' and b not in written['atoms']:
                unnamed_h_on[a] = unnamed_h_on.get(a, 0) + 1
    sites = {}
    for mol in trial.molecules:
        for site in mol.get('open_sites') or []:
            sites[site['atom']] = sites.get(site['atom'], 0) + 1
    problems = []
    where = 'steps[0].products'
    for number, want in written['atoms'].items():
        if number not in index:
            problems.append(_problem(
                'atom_not_in_pool', where, number,
                'an atom number that is in the pool after this change',
                f'Atom {number} is in the structure after, but it is not in the pool after the rule change.'))
            continue
        atom = index[number][1]
        got = {'element': atom['element'],
               'formal_charge': int(atom.get('formal_charge') or 0),
               'unpaired_electrons': int(atom.get('unpaired_electrons') or 0),
               'hydrogen': int(atom.get('hydrogen') or 0)}
        if got != want:
            problems.append(_problem(
                'structures_after_do_not_match', where, {'atom': number, 'after_the_rule': got, 'written': want},
                'the atom after the rule change',
                f'Atom {number} after the rule change is {got["element"]}, unpaired electrons {got["unpaired_electrons"]}, '
                f'hydrogen {got["hydrogen"]}, formal charge {got["formal_charge"]}. '
                f'The structure after has {want["element"]}, unpaired electrons {want["unpaired_electrons"]}, '
                f'hydrogen {want["hydrogen"]}, formal charge {want["formal_charge"]}. '
                f'Hydrogen still counted on carbon is not a written [H]. A * is an open site, not a radical.'))
    for number, count in written['new_h'].items():
        got = unnamed_h_on.get(number, 0)
        if got != count:
            problems.append(_problem(
                'structures_after_do_not_match', where,
                {'atom': number, 'unnumbered_hydrogen_after_the_rule': got, 'written': count},
                'unnumbered hydrogen on this atom after the rule change',
                f'Atom {number} has {got} unnumbered H after the rule change, not {count}. '
                f'A numbered [H] is that H atom; do not also count it as unnumbered hydrogen. '
                f'An H that left a carbon and is not itself a pool atom is written [H] without a number.'))
    for number, count in written['stars'].items():
        got = sites.get(number, 0)
        if got != count:
            problems.append(_problem(
                'structures_after_do_not_match', where,
                {'atom': number, 'open_sites_after_the_rule': got, 'written': count},
                'the open sites after the rule change',
                f'Atom {number} has {got} open site(s) after the rule change, not {count}. '
                f'A * is an open site on the chain, not a radical and not a new end you drew.'))
    for pair, order in written['bonds'].items():
        got = _current_order(trial, *pair)
        if got != order:
            problems.append(_problem(
                'structures_after_do_not_match', where,
                {'atoms': list(pair), 'order_after_the_rule': got, 'written': order},
                'the bond order after the rule change',
                f'Bond {pair[0]}-{pair[1]} after the rule change has order {got}, not {order}.'))
    return problems


def _o2_diradicals(mols):
    """Neutral two-oxygen pieces drawn as •O–O• (how the rule engine sees triplet O2).
    Returns the atom-map pairs, and rewrites each as O=O in place."""
    found = []
    for m in mols:
        for bond in m.GetBonds():
            x, y = bond.GetBeginAtom(), bond.GetEndAtom()
            if (x.GetSymbol() == y.GetSymbol() == 'O' and x.GetDegree() == y.GetDegree() == 1
                    and bond.GetBondTypeAsDouble() == 1
                    and x.GetNumRadicalElectrons() == y.GetNumRadicalElectrons() == 1
                    and not x.GetFormalCharge() and not y.GetFormalCharge()):
                bond.SetBondType(Chem.BondType.DOUBLE)
                x.SetNumRadicalElectrons(0)
                y.SetNumRadicalElectrons(0)
                found.append((x.GetAtomMapNum(), y.GetAtomMapNum()))
    return found


def _pool_mol_to_rdkit(mol):
    """Real atoms keep their pool numbers. Hydrogen info on an atom is unmapped H.

    A written [H] is already a numbered atom. A * is not an atom. Unmapped H
    is that atom's hydrogen info for scheme B; the rule moves it, and the tool
    numbers it only when it must become a written [H].
    """
    rw = Chem.RWMol()
    index = {}
    problems = []
    for atom in mol['atoms']:
        try:
            node = Chem.Atom(atom['element'])
        except Exception:
            problems.append(_problem(
                'atom_not_readable', 'atom_roles', atom.get('number'),
                'an element the rule can execute',
                f"Atom {atom.get('number')} has element {atom.get('element')!r} the tool cannot build."))
            continue
        node.SetFormalCharge(int(atom.get('formal_charge') or 0))
        node.SetNumRadicalElectrons(int(atom.get('unpaired_electrons') or 0))
        node.SetNoImplicit(True)
        node.SetNumExplicitHs(0)
        node.SetAtomMapNum(int(atom['number']))
        index[int(atom['number'])] = rw.AddAtom(node)
    if problems:
        return None, problems
    for bond in mol['bonds']:
        order = _int_order(bond['order'])
        if order not in BOND:
            problems.append(_problem(
                'bond_order_not_integer', 'atom_roles', bond,
                'integer bond order 1, 2 or 3',
                f"Bond {bond['atoms']} has order {bond['order']}, not an integer 1, 2 or 3."))
            continue
        a, b = (int(x) for x in bond['atoms'])
        if a not in index or b not in index:
            problems.append(_problem(
                'bond_atom_missing', 'atom_roles', bond['atoms'],
                'two atom numbers of this molecule',
                f"Bond {bond['atoms']} names an atom that is not in this molecule."))
            continue
        rw.AddBond(index[a], index[b], BOND[order])
    if problems:
        return None, problems
    for atom in mol['atoms']:
        if atom['element'] == 'H':
            continue
        number = int(atom['number'])
        for _ in range(int(atom.get('hydrogen') or 0)):
            h = Chem.Atom(1)
            h.SetNoImplicit(True)
            h.SetNumExplicitHs(0)
            h.SetAtomMapNum(0)
            hi = rw.AddAtom(h)
            rw.AddBond(index[number], hi, Chem.BondType.SINGLE)
    out = rw.GetMol()
    saved = {int(atom['number']): (int(atom.get('formal_charge') or 0),
                                   int(atom.get('unpaired_electrons') or 0))
             for atom in mol['atoms']}
    triplet_o2 = _oxygen_term(mol) == 'X3Sigma_g-'
    try:
        # The pool already supplies explicit integer bond orders. Reperceiving
        # aromaticity can shift the double bonds before a rule applies its delta.
        flags = Chem.SanitizeFlags
        Chem.SanitizeMol(out, sanitizeOps=flags.SANITIZE_ALL ^ flags.SANITIZE_SETAROMATICITY)
    except Exception as exc:
        return None, [_problem(
            'molecule_not_executable', 'atom_roles', mol.get('mol_id'),
            'a molecule the rule can execute',
            f'Molecule {mol.get("mol_id")} could not be prepared for the rule: {exc}')]
    # A * is not an atom, so a chain-end carbon looks electron-deficient to RDKit.
    # Keep the pool charge and radical. Do not let sanitize invent a radical or an H.
    for atom in out.GetAtoms():
        n = atom.GetAtomMapNum()
        if n in saved:
            charge, rad = saved[n]
            atom.SetFormalCharge(charge)
            atom.SetNumRadicalElectrons(rad)
            atom.SetNoImplicit(True)
            atom.SetNumExplicitHs(0)
        elif atom.GetAtomicNum() == 1:
            atom.SetNoImplicit(True)
            atom.SetNumExplicitHs(0)
            atom.SetNumRadicalElectrons(0)
    if triplet_o2:
        # Ground-state O2 is a triplet diradical; the rule engine sees its real valence picture •O–O•.
        out = Chem.RWMol(out)
        out.GetBondWithIdx(0).SetBondType(Chem.BondType.SINGLE)
        for atom in out.GetAtoms():
            atom.SetNumRadicalElectrons(1)
        out = out.GetMol()
    return out, []


def _states_of(mol):
    """The atom-map view execute_rule reads, built from the molecule's own state."""
    term = _oxygen_term(mol)
    if not term:
        return {}
    return {int(atom['number']): {'oxygen_term': term} for atom in mol['atoms']}


def _graph_of(mols, orig):
    """Mapped atoms, mapped-mapped bonds, carbon hydrogen info, and H that must be numbered."""
    atoms, bonds, carbon_h = {}, {}, {}
    new_h = []
    h2_pairs = 0
    for mol in mols:
        for atom in mol.GetAtoms():
            n = atom.GetAtomMapNum()
            if not n:
                continue
            atoms[n] = {
                'element': atom.GetSymbol(),
                'formal_charge': int(atom.GetFormalCharge()),
                'unpaired_electrons': int(atom.GetNumRadicalElectrons()),
            }
            if atom.GetSymbol() == 'C':
                carbon_h[n] = 0
        for atom in mol.GetAtoms():
            if atom.GetAtomicNum() != 1 or atom.GetAtomMapNum():
                continue
            neighbors = list(atom.GetNeighbors())
            if not neighbors:
                # A free H atom (H•) a homolysis released: it becomes a new pool atom.
                new_h.append({'element': 'H', 'bonded_to': [], 'free': True,
                              'formal_charge': int(atom.GetFormalCharge()),
                              'unpaired_electrons': int(atom.GetNumRadicalElectrons())})
                continue
            if len(neighbors) != 1:
                continue
            owner = neighbors[0]
            n = owner.GetAtomMapNum()
            if not n:
                # Two unwritten H that a rule joined into H2: both become new H atoms.
                if owner.GetAtomicNum() == 1 and atom.GetIdx() < owner.GetIdx():
                    h2_pairs += 1
                continue
            if owner.GetSymbol() == 'C':
                carbon_h[n] = carbon_h.get(n, 0) + 1
            else:
                new_h.append(n)
        for bond in mol.GetBonds():
            a = bond.GetBeginAtom().GetAtomMapNum()
            b = bond.GetEndAtom().GetAtomMapNum()
            if not a or not b:
                continue
            if a not in orig or b not in orig:
                continue
            bonds[(a, b) if a < b else (b, a)] = int(bond.GetBondTypeAsDouble())
    for mol in mols:
        for atom in mol.GetAtoms():
            n = atom.GetAtomMapNum()
            if not n or n in orig:
                continue
            links = []
            for nb in atom.GetNeighbors():
                on = nb.GetAtomMapNum()
                if on not in orig:
                    continue
                bond = mol.GetBondBetweenAtoms(atom.GetIdx(), nb.GetIdx())
                links.append({'atom': on, 'order': int(bond.GetBondTypeAsDouble())})
            new_h.append({'element': atom.GetSymbol(), 'bonded_to': links,
                          'formal_charge': int(atom.GetFormalCharge()),
                          'unpaired_electrons': int(atom.GetNumRadicalElectrons()),
                          **({'free': True} if not links else {})})
    numbered = []
    pending = []
    for item in new_h:
        if isinstance(item, dict):
            numbered.append(item)
        else:
            pending.append(item)
    for owner in pending:
        numbered.append({'element': 'H', 'bonded_to': [{'atom': owner, 'order': 1}]})
    for _ in range(h2_pairs):
        numbered.append({'element': 'H', 'bonded_to': []})
        numbered.append({'element': 'H', 'bonded_to': [{'new_atom': len(numbered) - 1, 'order': 1}]})
    return atoms, bonds, carbon_h, numbered


def _edits_from_execution(pool, before_mols, after_mols):
    orig = {int(atom['number']) for mol in pool.molecules for atom in mol['atoms']}
    before_atoms, before_bonds, before_h, before_new = _graph_of(before_mols, orig)
    after_atoms, after_bonds, after_h, after_new = _graph_of(after_mols, orig)
    if before_new:
        return None, [_problem(
            'hydrogen_not_in_pool', 'atom_roles', before_new,
            'hydrogen info on carbon, or a numbered [H] already in the pool',
            'A hydrogen that is not a pool atom is on a non-carbon atom before the step. '
            'That H should already be a numbered atom.')]
    bond_changes = []
    for pair in sorted(set(before_bonds) | set(after_bonds)):
        before = before_bonds.get(pair, 0)
        after = after_bonds.get(pair, 0)
        if before != after:
            bond_changes.append({'atoms': [pair[0], pair[1]], 'order': after})
    atom_changes = []
    for n in sorted(set(before_atoms) | set(after_atoms)):
        if n not in orig:
            continue
        if n not in after_atoms:
            return None, [_problem(
                'atom_missing_after_rule', 'rule_id', n,
                'every named atom still present after the rule',
                f'Atom {n} is gone after the rule. This tool does not delete an existing atom number.')]
        b, a = before_atoms[n], after_atoms[n]
        if b['element'] != a['element']:
            return None, [_problem(
                'element_changed', 'rule_id', {'atom': n, 'before': b['element'], 'after': a['element']},
                'the same element',
                f'Atom {n} changed element from {b["element"]} to {a["element"]}.')]
        patch = {}
        if b['formal_charge'] != a['formal_charge']:
            patch['formal_charge'] = a['formal_charge']
        if b['unpaired_electrons'] != a['unpaired_electrons']:
            patch['unpaired_electrons'] = a['unpaired_electrons']
        bh = before_h.get(n, 0)
        ah = after_h.get(n, 0)
        if bh != ah:
            patch['hydrogen'] = ah
        if patch:
            atom_changes.append({'atom': n, **patch})
    return {'bond_changes': bond_changes, 'atom_changes': atom_changes, 'new_atoms': after_new}, []


def _unbalanced_atoms(pool, replaced):
    """Valence-electron bookkeeping of every atom in the molecules a step made.

    outer electrons - charge - (bond orders + hydrogen + open sites) - unpaired
    must be a non-negative even number: it is the atom's lone-pair electrons.
    This is the only valence limit; there is no element or functional-group list.
    """
    from disk_backend.src.chemical_state import VALENCE_ELECTRONS
    new_ids = {row['mol_id'] for row in (replaced or {}).get('new_molecules') or []}
    problems = []
    for mol in pool.molecules:
        if mol['mol_id'] not in new_ids:
            continue
        bonded = Counter()
        for bond in mol['bonds']:
            for n in bond['atoms']:
                bonded[n] += int(bond['order'])
        for site in mol.get('open_sites') or []:
            bonded[site['atom']] += 1
        for atom in mol['atoms']:
            outer = VALENCE_ELECTRONS.get(atom['element'])
            if outer is None:
                continue
            charge, unpaired = int(atom.get('formal_charge') or 0), int(atom.get('unpaired_electrons') or 0)
            bonds = bonded[atom['number']] + int(atom.get('hydrogen') or 0)
            lone = outer - charge - bonds - unpaired
            # First- and second-row atoms have no d shell: at most 2 (H) or 8 valence electrons.
            atomic = Chem.GetPeriodicTable().GetAtomicNumber(atom['element'])
            over = atomic <= 10 and 2 * bonds + lone + unpaired > (2 if atomic <= 2 else 8)
            if lone < 0 or lone % 2 or over:
                problems.append(_problem(
                    'valence_electrons_unbalanced', f"atom {atom['number']}",
                    {'element': atom['element'], 'formal_charge': charge, 'bond_orders_with_hydrogen': bonds,
                     'unpaired_electrons': unpaired, 'non_bonding_electrons': lone},
                    'outer electrons - charge - bond orders - unpaired = a non-negative even number',
                    f"After this step atom {atom['number']} ({atom['element']}, charge {charge:+d}) would have {bonds} bonds "
                    f'and {unpaired} unpaired electrons, leaving {lone} non-bonding electrons. The valence electrons do not balance.'))
    return problems


def check_written_step(session, proposal):
    """Execute the named rule on the named role atoms. Does not write the session."""
    from disk_backend.src.rule_object import execute_rule, find_rule

    pool = pool_on(session)
    step_n = session.get('n') or 1
    view = pool.complete()
    proposal = proposal or {}

    def reject(problems, expansion=False):
        rows = [dict(item) for item in problems]
        if expansion:
            for row in rows:
                row['message'] = under_current_expansion(row.get('message'))
        first = rows[0]
        out = {'status': 'rejected', 'reason_code': first['code'], 'reason': first['message'],
               'message': first['message'], 'problems': rows, 'pool': view, 'n': step_n,
               'pool_established': view['established'],
               'next_action': ('The pool is unchanged. Read this complete pool and every reason. n is unchanged. '
                               'Submit the rule_id and the pool atom of each role. '
                               'This is not a judgment that the task failed or that the task is complete.')}
        return emphasize_current_expansion(out) if expansion else out

    if not pool.established:
        return reject([_problem('pool_not_established', 'check_steps', None,
                                'define_structure once, then submit step n against that complete pool',
                                'The material pool is not established. Call define_structure once. Do not call a read tool for the pool.')])

    problems = []
    forbidden = ('bond_changes', 'products', 'event_id', 'atom_maps', 'family', 'steps', 'photons',
                 'consumes_oxygen', 'resonance_form', 'state_id', 'start_from', 'submit')
    for key in forbidden:
        if proposal.get(key) not in (None, False):
            problems.append(_problem(
                'not_the_step', key, proposal.get(key),
                'omitted; submit rule_id and atom_roles only',
                f'{key} is not how a step is submitted. Submit the rule_id and the pool atom number of each role. '
                'Do not submit a bond-change table, after-structures, or an event id.'))
    from . import electron_rearrangement as rearrangement
    rearrange = proposal.get('electron_rearrangement')
    problems.extend(rearrangement.shape_problems(rearrange))
    rearrange = rearrange if rearrangement.requested(rearrange) else None
    rule_id = proposal.get('rule_id')
    if not isinstance(rule_id, str) or not rule_id.strip():
        problems.append(_problem(
            'rule_id_missing', 'rule_id', rule_id,
            'the rule_id of one rule in the rule library',
            'Submit the rule_id of the one rule to execute.'))
        rule = None
    else:
        rule_id = rule_id.strip()
        rule = find_rule(rule_id) or _added_rule(session, rule_id)
        if not rule:
            problems.append(_problem(
                'unknown_rule', 'rule_id', rule_id,
                'a rule_id in the rule library',
                f'{rule_id} is not a rule in the rule library.'))
    roles_in = proposal.get('atom_roles')
    if not isinstance(roles_in, dict) or not roles_in:
        problems.append(_problem(
            'atom_roles_missing', 'atom_roles', roles_in,
            'each role name of that rule mapped to one pool atom number',
            'Submit the pool atom number of each role of that rule, or "H@n" for one hydrogen on atom n.'))
        roles_in = {}
    index = _atom_index(pool)
    roles = {}
    for name, number in roles_in.items():
        where = f'atom_roles.{name}'
        if isinstance(number, str) and number.strip().startswith('H@'):
            # One hydrogen on atom n: hydrogen is an ordinary vertex of the primitives.
            owner = number.strip()[2:]
            if owner.isdigit() and int(owner) in index:
                roles[str(name)] = 'H@' + owner
                continue
            problems.append(_problem(
                'atom_not_in_pool', where, number,
                'H@n with n an atom number in the current complete pool',
                f'{number} does not name an atom in the current complete pool.'))
            continue
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            problems.append(_problem(
                'role_atom_not_a_pool_number', where, number,
                'a current pool atom number',
                f'Role {name} must be a current pool atom number, or "H@n" for one hydrogen on atom n.'))
            continue
        if number not in index:
            problems.append(_problem(
                'atom_not_in_pool', where, number,
                'an atom number in the current complete pool',
                f'Atom {number} is not in the current complete pool.'))
            continue
        roles[str(name)] = number
    if rule is not None:
        expected = list((rule.get('atom_roles') or {}))
        for name in expected:
            if name not in roles_in:
                problems.append(_problem(
                    'missing_role', f'atom_roles.{name}', None,
                    f'atom_roles.{name} = a pool atom number',
                    f'Rule {rule_id} needs role {name}. Name the pool atom of that role.'))
        for name in roles_in:
            if name not in expected:
                problems.append(_problem(
                    'unknown_role', f'atom_roles.{name}', roles_in[name],
                    'a role of ' + rule_id + ': ' + ', '.join(expected),
                    f'{name} is not a role of {rule_id}. Roles: {", ".join(expected)}.'))
    if problems:
        return reject(problems)

    conditions = (session.get('model_conditions') or {})
    photons = int((rule.get('structural_edits') or {}).get('photons') or 0)
    dark = conditions.get('light') == 'dark' or conditions.get('max_photons') == 0
    if photons and dark:
        return reject([_problem(
            'light_forbidden', 'rule_id', rule_id,
            'a thermal rule, or a recorded light condition that is not dark',
            f'The recorded light condition is dark, so {rule_id} is forbidden.')])

    participating, seen = [], set()
    for number in roles.values():
        mol = index[int(str(number).replace('H@', ''))][0]
        if mol['mol_id'] not in seen:
            seen.add(mol['mol_id'])
            participating.append(mol)
    mols, states, build_problems = [], {}, []
    for mol in participating:
        rdmol, found = _pool_mol_to_rdkit(mol)
        if found:
            build_problems.extend(found)
            continue
        mols.append(rdmol)
        states.update(_states_of(mol))
    if build_problems:
        return reject(build_problems)

    result = execute_rule(rule_id, mols, roles, states=states, rule=rule)
    if not result.get('ok'):
        rows = []
        for err in result.get('errors') or []:
            text = err if isinstance(err, str) else str(err)
            rows.append(_problem('rule_not_applicable', 'atom_roles', roles, 'the roles as this rule defines them', text))
        if not rows:
            rows.append(_problem('rule_not_applicable', 'atom_roles', roles,
                                 'the roles as this rule defines them',
                                 f'{rule_id} did not execute on these atoms.'))
        return reject(rows)

    before_mols = [Chem.Mol(m) for m in mols]
    _o2_diradicals(before_mols)
    after_mols = [Chem.Mol(m) for m in result.get('mols') or []]
    for pair in _o2_diradicals(after_mols):
        # A free •O–O• after the rule is triplet O2, stored as O=O with the triplet term.
        for n in pair:
            result.setdefault('states', {})[n] = {'oxygen_term': 'X3Sigma_g-'}
    result['mols'] = after_mols
    edits, found = _edits_from_execution(pool, before_mols, after_mols)
    if found:
        return reject(found)
    edits['state_changes'] = _o2_state_changes(participating, result.get('states') or {},
                                               result.get('mols') or [])
    trial = pool.copy()
    applied, after, replaced = trial.apply_reaction(
        edits['bond_changes'], edits['atom_changes'], new_atoms=edits['new_atoms'] or None,
        state_changes=edits['state_changes'] or None)
    if applied:
        return reject(applied)
    rearranged = None
    if rearrange is not None:
        # The rule product is checked first; the rearrangement is checked on it,
        # then rule and rearrangement are applied to the pool as one change.
        found, bond_orders, atom_patches, changes = rearrangement.check(trial, replaced, rearrange)
        if found:
            return reject(found)
        raw_ids = [row['mol_id'] for row in replaced.get('new_molecules') or []]
        raw_product = [row for row in after['molecules'] if row['mol_id'] in raw_ids]
        edits = rearrangement.merge(edits, bond_orders, atom_patches)
        trial = pool.copy()
        applied, after, replaced = trial.apply_reaction(
            edits['bond_changes'], edits['atom_changes'], new_atoms=edits['new_atoms'] or None,
            state_changes=edits['state_changes'] or None)
        if applied:
            return reject(applied)
        new_ids = [row['mol_id'] for row in replaced.get('new_molecules') or []]
        rearranged = {
            'requested': rearrange,
            'rule_product': raw_product,
            'rearranged_product': [row for row in after['molecules'] if row['mol_id'] in new_ids],
            'changes': changes,
        }
    # The rule product alone may still wait for its rearrangement (a proton on an alkene carbon,
    # then the pi bond moves); the state that is committed has to balance its valence electrons.
    unbalanced = _unbalanced_atoms(trial, replaced) if proposal.get('committed') else []
    if unbalanced:
        return reject(unbalanced)
    before_el, before_charge, before_h = _inventory(pool)
    after_el, after_charge, after_h = _inventory(trial)
    conservation = []
    delta = after_el - before_el
    extra_h = delta.get('H', 0)
    if any(element != 'H' and count for element, count in delta.items()) or extra_h != len(edits['new_atoms']) or extra_h < 0:
        conservation.append(_problem(
            'atom_conservation', 'rule_id',
            {'before': dict(before_el), 'after': dict(after_el), 'new_atoms': len(edits['new_atoms'])},
            'the same atoms before and after; hydrogen info that leaves a carbon becomes an H atom when it must be written [H]',
            'This step does not conserve atoms.'))
    if before_charge != after_charge:
        conservation.append(_problem(
            'charge_conservation', 'rule_id',
            {'before': before_charge, 'after': after_charge},
            'the same total formal charge before and after',
            'This step does not conserve charge.'))
    if before_h != after_h:
        conservation.append(_problem(
            'atom_conservation', 'rule_id',
            {'hydrogen_before': before_h, 'hydrogen_after': after_h},
            'hydrogen info plus H atoms conserved',
            'This step does not conserve hydrogen.'))
    if conservation:
        return reject(conservation)
    from disk_backend.src.material_pool import pool_to_store
    consumed = [mol_id for mol_id in (replaced.get('consumed_mol_ids') or []) if mol_id]
    produced = [row['mol_id'] for row in (replaced.get('new_molecules') or [])
                if isinstance(row, dict) and row.get('mol_id')]
    before_view = _touched_side(view, consumed)
    after_view = _touched_side(after, produced)
    from .step_facts import bridged_ts_problem
    bridged = bridged_ts_problem(before_view, after_view, roles, rule)
    if bridged:
        return reject([_problem('bridged_ts', 'atom_roles', roles,
                                'a TS ring without a short bridge', bridged)])
    from .step_facts import hypercoordinated_ts_problem
    hyper = hypercoordinated_ts_problem(before_view, after_view, roles, rule)
    if hyper:
        return reject([_problem('hypercoordinated_ts', 'atom_roles', roles,
                                'no atom above its usual TS coordination, or equal numbers of sigma bonds broken and formed', hyper)])
    return {
        'status': 'accepted', 'before': before_view, 'after': after_view, 'pool': after, 'n': step_n,
        'element_counts': {
            'before': _element_counts(before_view['molecules']),
            'after': _element_counts(after_view['molecules']),
        },
        'pool_store': pool_to_store(trial),
        'pool_established': True,
        'replaced': replaced,
        'rule_id': rule_id,
        'atom_roles': roles,
        **({'electron_rearrangement': rearranged} if rearranged else {}),
        'next_action': ('The step is accepted. n increases by 1. Read this complete pool. '
                        'Do not treat acceptance as the task being complete. '
                        'Submit the next step as rule_id and atom_roles, or, when the question is answered, call summarize_step for each accepted step.'),
    }
