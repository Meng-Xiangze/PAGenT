"""Mapped neutral radical event templates across the supported elements.

These graph candidates share explicit valence/charge validation with ionic
rules. They do not assert barriers, geometries or an accessible spin surface.
O2 reactions require an explicitly supplied X3Sigma_g- term; an O=O drawing
alone is not authorization to apply a triplet reaction recipe.
"""
from collections import Counter, deque
from functools import lru_cache

from rdkit import Chem

from .chemical_state import (parse_molecule, validate_molecule, ChemicalStateError,
    ConnectedRadicalLimit, observe_electronic_limit)
from .event_policy import atomic_radical_policy
from .stereo_policy import stereo_edits_for, apply_bond_stereo_edits


def _phenoxy_ring_hydrogen(atoms, neighbors, aromatic_atoms, radical, donor):
    """Phenoxy oxygen abstracting a hydrogen from its own aromatic ring."""
    if atoms[radical].GetSymbol() != 'O' or len(neighbors[radical]) != 1:
        return False
    ipso = neighbors[radical][0]
    if ipso not in aromatic_atoms or atoms[ipso].GetSymbol() != 'C':
        return False
    ring = set()
    stack = [ipso]
    while stack:
        atom = stack.pop()
        if atom in ring or atom not in aromatic_atoms or atoms[atom].GetSymbol() != 'C':
            continue
        ring.add(atom)
        stack.extend(neighbors[atom])
    return donor in ring


def transfer_topology_allowed(neighbors, acceptor, donor, min_bonds=3):
    """Allow intermolecular transfer and intramolecular transfer along a path.

    ``min_bonds`` is the shortest acceptor-to-donor path. A missing path is
    intermolecular and is allowed. Hydrogen-atom transfer uses 1, so a 1,2
    shift and every longer shift are kept. Other atom transfers keep 3.
    """
    queue = deque([(acceptor, 0)])
    seen = {acceptor}
    while queue:
        atom, distance = queue.popleft()
        if atom == donor:
            return distance >= min_bonds
        for neighbor in neighbors[atom]:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, distance + 1))
    return True


def _slice_mol(mol, start, end):
    editable = Chem.EditableMol(Chem.Mol(mol))
    for index in range(mol.GetNumAtoms() - 1, -1, -1):
        if index < start or index >= end:
            editable.RemoveAtom(index)
    return editable.GetMol()


def _spec_signature(item):
    edits = item.get('physical_edits') or item.get('bond_changes') or ()
    return (item.get('family'), item.get('rule_id'),
            tuple((tuple(edit.get('atoms', ())), edit.get('before'), edit.get('after')) for edit in edits))


def _bond_table(mol):
    table = {}
    for bond in mol.GetBonds():
        key = tuple(sorted((bond.GetBeginAtomIdx(), bond.GetEndAtomIdx())))
        table[key] = bond.GetBondTypeAsDouble()
    return table


def _drawing_focus(form, parent_orders, parent_radicals, parent_charges):
    """Atoms whose bond order, radical count or charge differs from the input drawing."""
    current = _bond_table(form)
    changed = set()
    for key in set(parent_orders) | set(current):
        if parent_orders.get(key) != current.get(key):
            changed.update(key)
    for index, atom in enumerate(form.GetAtoms()):
        if atom.GetNumRadicalElectrons() != parent_radicals[index] or atom.GetFormalCharge() != parent_charges[index]:
            changed.add(index)
    return frozenset(changed)


def generate(reactants, *, policy='restricted_ions', oxygen_terms=None,
             allow_atomic_radical_dissociation=False, _return_specs=False, families=None,
             _from_resonance=False, _parent_orders=None, _parent_radicals=None,
             _parent_charges=None, _focus=None):
    from .site_focus import generator_relevant
    if not _from_resonance and not generator_relevant('chemistry'):
        return []
    mols = [Chem.Mol(s) if _return_specs and isinstance(s, Chem.Mol)
            else parse_molecule(s) for s in reactants]
    if not mols or len(mols) > 2:
        return []
    if not _from_resonance:
        from .resonance import matching_forms
        combined = Chem.Mol(mols[0])
        for mol in mols[1:]:
            combined = Chem.CombineMols(combined, mol)
        try:
            expanded = matching_forms(combined, max_forms=12)
        except (ValueError, RuntimeError):
            expanded = {'forms': [combined], 'count': 1}
        if expanded['count'] > 1:
            sizes = [mol.GetNumAtoms() for mol in mols]
            parent_orders = _bond_table(combined)
            parent_radicals = tuple(atom.GetNumRadicalElectrons() for atom in combined.GetAtoms())
            parent_charges = tuple(atom.GetFormalCharge() for atom in combined.GetAtoms())
            collected, seen = [], set()
            from search_observer import enumeration_expired
            for index, form in enumerate(expanded['forms']):
                if enumeration_expired():
                    break
                pieces, cursor = [], 0
                for size in sizes:
                    pieces.append(_slice_mol(form, cursor, cursor + size))
                    cursor += size
                # A drawing that moves formal charge is a different stored state
                # (nitro N+–O− on the other oxygen). Kekulé and phenoxy drawings
                # do not, so remote events are not rebuilt for those.
                charges_moved = any(atom.GetFormalCharge() != parent_charges[atom_index]
                                    for atom_index, atom in enumerate(form.GetAtoms()))
                focus = None if index == 0 or charges_moved else _drawing_focus(
                    form, parent_orders, parent_radicals, parent_charges)
                try:
                    produced = generate(
                        pieces, policy=policy, oxygen_terms=oxygen_terms,
                        allow_atomic_radical_dissociation=allow_atomic_radical_dissociation,
                        _return_specs=_return_specs, families=families,                         _from_resonance=True,
                        _parent_orders=parent_orders, _parent_radicals=parent_radicals,
                        _parent_charges=parent_charges, _focus=focus)
                except (ValueError, RuntimeError, ChemicalStateError):
                    continue
                for item in produced:
                    if not _return_specs:
                        item = {**item, 'reactants': tuple(reactants)}
                    key = (item.get('family'), item.get('products')) if not _return_specs else _spec_signature(item)
                    if key in seen:
                        continue
                    seen.add(key)
                    collected.append(item)
            if _return_specs:
                return collected
            return sorted(collected, key=lambda event: (event['family'], event['products']))
    source = Chem.Mol(mols[0])
    owners = [0] * source.GetNumAtoms()
    for owner, mol in enumerate(mols[1:], 1):
        source = Chem.CombineMols(source, mol)
        owners += [owner] * mol.GetNumAtoms()
    aromatic_maps = {a.GetAtomMapNum() for a in source.GetAtoms() if a.GetIsAromatic()}
    aromatic_bonds = {tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx())))
                      for b in source.GetBonds() if b.GetIsAromatic()}
    Chem.Kekulize(source, clearAromaticFlags=True)
    atoms = list(source.GetAtoms())
    maps = [a.GetAtomMapNum() for a in atoms]
    aromatic_atoms = {index for index, atom_map in enumerate(maps) if atom_map in aromatic_maps}
    from .thermal_pi_rules import phenoxy_hydrogen_acceptors
    phenoxy_blocked = phenoxy_hydrogen_acceptors(source)
    real_maps = [maps[i] for i, atom in enumerate(atoms) if atom.GetSymbol() != '*']
    if not all(real_maps) or len(set(real_maps)) != len(real_maps):
        raise ValueError('Radical rules require globally unique explicit atom maps')
    if any(atom.GetSymbol() == '*' and
           (not _return_specs or not atom.HasProp('_PolymerBoundaryPort') or atom.GetAtomMapNum())
           for atom in atoms):
        raise ValueError('Only typed continuation metadata stubs may occur in context rules')
    inventory = Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum()) for a in atoms)
    total_charge = sum(a.GetFormalCharge() for a in atoms)
    radicals = [a.GetNumRadicalElectrons() for a in atoms]
    neutral = [a.GetFormalCharge() == 0 for a in atoms]
    neighbors = [[n.GetIdx() for n in a.GetNeighbors()] for a in atoms]
    terms = list(oxygen_terms or [None] * len(mols))
    oxygen_pairs, all_oxygen_atoms = [], set()
    offset = 0
    for owner, mol in enumerate(mols):
        if (mol.GetNumAtoms() == 2
                and all(a.GetSymbol() == 'O' for a in mol.GetAtoms())
                and sum(a.GetFormalCharge() for a in mol.GetAtoms()) == 0
                and mol.GetNumBonds() == 1
                and mol.GetBondWithIdx(0).GetBondTypeAsDouble() in (1, 2)):
            all_oxygen_atoms.update((offset, offset + 1))
            if terms[owner] == 'X3Sigma_g-' and mol.GetBondWithIdx(0).GetBondTypeAsDouble() == 2:
                oxygen_pairs.append((offset, offset + 1))
        offset += mol.GetNumAtoms()
    events, specifications = {}, []

    def order(a, b):
        bond = source.GetBondBetweenAtoms(a, b)
        return int(bond.GetBondTypeAsDouble()) if bond else 0

    @lru_cache(maxsize=None)
    def transfer_allowed(acceptor, donor, minimum):
        return transfer_topology_allowed(neighbors, acceptor, donor, minimum)

    def emit(family, changes, radical_delta, *, operations, oxygen=False, co_pair=None,
             evidence=None, rule_id=None):
        if families is not None and family not in families:
            return
        affected = {i for a, b, _ in changes for i in (a, b)} | set(radical_delta)
        if _focus is not None and affected.isdisjoint(_focus):
            return
        from .site_focus import admit_rule, current, expand_maps
        focus_state = current()
        if focus_state is not None:
            allowed, names = None, ()
            if focus_state.maps or focus_state.family:
                slug = family.replace(' ', '_').replace('/', '_')
                names = {family, rule_id, 'radical.' + slug, 'legacy.' + slug}
                seeds = {maps[i] for i in affected if maps[i]}
                seeds.update(atom.GetAtomMapNum() for atom in source.GetAtoms()
                             if atom.GetNumRadicalElectrons() and atom.GetAtomMapNum())
                allowed = expand_maps(source, seeds, max(focus_state.radius, 2))
            if not admit_rule(allowed, names=names):
                return
        # Ordinary single-radical templates cannot create an on-atom
        # diradical/carbene by adding another unpaired electron to a radical.
        # Such states require a separately typed electronic/channel rule.
        if any(delta > 0 and radicals[i] for i, delta in radical_delta.items()):
            return
        if any(atoms[i].GetSymbol() == '*' for i in affected):
            return
        if not oxygen and affected & all_oxygen_atoms:
            return
        # Wider-element aromatic-ring edits require an explicit Kekule/
        # resonance alignment event, not unrecorded 1.5 -> integer changes.
        # Non-aromatic side-chain chemistry remains available here.
        if any(tuple(sorted((a, b))) in aromatic_bonds for a, b, _ in changes):
            return
        if {owners[i] for i in affected} != set(range(len(mols))):
            return
        if any(not neutral[i] for i in affected):
            return
        changed_bonds = [{'atoms': [a, b], 'before': order(a, b), 'after': after}
                         for a, b, after in changes if order(a, b) != after]
        from .thermal_pi_rules import moves_dienone_ring_hydrogen_to_carbonyl
        if moves_dienone_ring_hydrogen_to_carbonyl(source, changed_bonds):
            return
        resonance_bonds = []
        resonance_radicals = []
        resonance_charges = []
        if _parent_orders is not None:
            current_orders = _bond_table(source)
            keys = set(_parent_orders) | set(current_orders)
            for key in sorted(keys):
                before = _parent_orders.get(key, 0)
                after = current_orders.get(key, 0)
                if before != after:
                    resonance_bonds.append({'atoms': list(key), 'before': before, 'after': after})
            for index, radical in enumerate(radicals):
                before = _parent_radicals[index]
                if before != radical:
                    resonance_radicals.append({'atom': index, 'map': maps[index],
                                               'before': before, 'after': radical})
            if _parent_charges is not None:
                for index, atom in enumerate(atoms):
                    before = _parent_charges[index]
                    after = atom.GetFormalCharge()
                    if before != after:
                        resonance_charges.append({'atom': index, 'map': maps[index],
                                                  'before': before, 'after': after})
        stereo = stereo_edits_for(source, changed_bonds)
        charges = ({co_pair[0]: -1, co_pair[1]: 1} if co_pair else {})
        charge_edits = [{'atom': i, 'map': maps[i], 'before': atoms[i].GetFormalCharge(), 'after': q} for i, q in charges.items()]
        if _return_specs:
            specifications.append({'family': family, 'rule_id': rule_id,
                'physical_edits': [{'atoms': [a, b], 'before': order(a, b), 'after': after}
                                   for a, b, after in changes if order(a, b) != after],
                'radical_edits': [{'atom': i, 'map': maps[i], 'before': radicals[i],
                                    'after': radicals[i] + delta}
                                   for i, delta in radical_delta.items()],
                'charge_edits': charge_edits, 'source_atom_maps': maps,
                'resonance_edits': resonance_bonds,
                'resonance_charge_edits': resonance_charges,
                'resonance_radical_edits': resonance_radicals,
                'co_representation_exception': bool(co_pair),
                'stereo_center_indices': [i for i in affected if
                    atoms[i].GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED],
                'event_operations': operations,
                'oxygen_required_term': 'X3Sigma_g-' if oxygen else None,
                'evidence': evidence,
                **stereo})
            return
        rw = Chem.RWMol(source)
        apply_bond_stereo_edits(rw, stereo)
        physical = []
        for a, b, after in changes:
            before = order(a, b)
            if before == after:
                continue
            if before:
                rw.RemoveBond(a, b)
            if after:
                rw.AddBond(a, b, {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE,
                                  3: Chem.BondType.TRIPLE}[after])
            physical.append({'atoms': [a, b], 'before': before, 'after': after})
        for i, delta in radical_delta.items():
            new = radicals[i] + delta
            if new < 0 or new > 2:
                return
            rw.GetAtomWithIdx(i).SetNumRadicalElectrons(new)
        for i, q in charges.items():
            rw.GetAtomWithIdx(i).SetFormalCharge(q)
        stereo_edits = []
        for i in affected:
            atom = rw.GetAtomWithIdx(i)
            old = str(atom.GetChiralTag())
            if atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
                atom.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
                stereo_edits.append({'atom': i, 'map': maps[i], 'before': old,
                                     'after': 'CHI_UNSPECIFIED'})
        for atom in rw.GetAtoms():
            atom.SetNoImplicit(True)
        result = rw.GetMol()
        try:
            Chem.SanitizeMol(result)
            from .photochemical_event_rules import complete_ordinary_spec,apply_spec
            completed=complete_ordinary_spec(source,{'physical_edits':physical,
                'charge_edits':charge_edits,'radical_edits':[{'atom':i,'map':maps[i],
                    'before':radicals[i],'after':radicals[i]+d} for i,d in radical_delta.items()],**stereo})
            result=apply_spec(source,completed);Chem.SanitizeMol(result)
            physical=completed['physical_edits'];charge_edits=completed['charge_edits']
            # Ground-state pairing can add a change after the aromatic-bond check above.
            if any(tuple(sorted(edit['atoms'])) in aromatic_bonds for edit in physical):
                return
            stereo={k:completed.get(k,[]) for k in ('stereo_edits','stereo_bond_edits','stereo_direction_edits')}
            validate_molecule(result, policy=policy)
        except ConnectedRadicalLimit as exc:
            observe_electronic_limit(exc, {'family': family,
                'rule_id': 'radical.' + family.replace(' ', '_').replace('/', '_'),
                'physical_edits': physical}, source, consumes_oxygen=bool(oxygen))
            return
        except (ValueError, RuntimeError, ChemicalStateError):
            return
        if inventory != Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum())
                                for a in result.GetAtoms()):
            raise AssertionError('Radical event changed atom inventory')
        if total_charge != sum(a.GetFormalCharge() for a in result.GetAtoms()):
            raise AssertionError('Radical event changed total charge')
        products = tuple(sorted(Chem.MolToSmiles(m) for m in
                                Chem.GetMolFrags(result, asMols=True)))
        if not atomic_radical_policy(reactants, products,
                allow_atomic=allow_atomic_radical_dissociation)['allowed']:
            return
        # Protium permutations are search symmetry, not distinct observed
        # isotope identities. Keep the actual representative's full mapping.
        signatures = []
        for graph in products:
            mol = parse_molecule(graph)
            for atom in mol.GetAtoms():
                if atom.GetSymbol() == 'H' and not atom.GetIsotope():
                    atom.SetAtomMapNum(0)
            signatures.append(Chem.MolToSmiles(mol))
        key = (family, tuple(sorted(signatures)))
        if key in events:
            return
        changed_radicals = [{'atom': i, 'map': maps[i], 'before': radicals[i],
                             'after': result.GetAtomWithIdx(i).GetNumRadicalElectrons()}
                            for i in range(len(atoms))
                            if radicals[i] != result.GetAtomWithIdx(i).GetNumRadicalElectrons()]
        events[key] = {
            'rule_id': rule_id or ('radical.' + family.replace(' ', '_').replace('/', '_')),
            'rule_version': 2, 'family': family, 'event_kind': 'chemical_reaction',
            'reactants': tuple(reactants), 'products': products,
            'source_atom_maps': maps, 'physical_edits': physical, 'edits': physical,
            'charge_edits': charge_edits, 'radical_edits': changed_radicals,
            'ordinary_pairing_adjustments':completed.get('ordinary_pairing_adjustments',[]),
            'co_representation_exception': bool(co_pair),
            'stereo_edits': completed.get('stereo_edits',stereo_edits),
            'stereo_bond_edits': stereo['stereo_bond_edits'],
            'stereo_direction_edits': stereo['stereo_direction_edits'],
            'resonance_edits': resonance_bonds,
            'resonance_charge_edits': resonance_charges,
            'resonance_radical_edits': resonance_radicals,
            'electronic_representation_edits': [],
            'event_operations': operations, 'photons': 0, 'physical_event': True,
            'oxygen_required_term': 'X3Sigma_g-' if oxygen else None,
            'aromatic_or_conjugated_edit': bool(aromatic_maps & {maps[i] for i in affected}),
            'elementary_status': 'local event candidate; geometry, spin surface and barrier pending',
            'evidence': evidence or {'grade': 'structural_template',
                         'scope': 'Parameterized radical topology; no substrate-specific TS or rate is asserted.'}}

    def _halt():
        from search_observer import cancelled, enumeration_expired
        return cancelled() or enumeration_expired()

    for bond in source.GetBonds():
        if _halt():
            break
        a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if bond.GetBondTypeAsDouble() == 1:
            emit('sigma homolysis', [(a, b, 0)], {a: 1, b: 1},
                 operations=['bond_cleavage', 'radical_pair_formation'])
    radical_sites = [i for i, r in enumerate(radicals) if r == 1 and neutral[i]]
    for p, a in enumerate(radical_sites):
        if _halt():
            break
        for b in radical_sites[p + 1:]:
            if order(a, b) < 3:
                from .thermal_pi_rules import acyl_dienone_coupling
                fries = acyl_dienone_coupling(source, a, b)
                emit('photo-Fries radical-pair recombination' if fries else 'radical recombination',
                     [(a, b, order(a, b) + 1)], {a: -1, b: -1},
                     operations=['bond_formation', 'electron_pairing'],
                     rule_id='radical.photo_fries_recombination' if fries else None,
                     evidence=({'grade': 'literature',
                                'doi': ['10.1063/1.1752885', '10.1021/ja00809a021'],
                                'scope': ('Acyl radical coupling at an ortho or para carbon of a '
                                          'phenoxy resonance form. The product is the cyclohexadienone.')}
                               if fries else None))
    for center in radical_sites:
        if atoms[center].GetSymbol() != 'C' or len(neighbors[center]) != 2:
            continue
        for oxygen in neighbors[center]:
            if atoms[oxygen].GetSymbol() != 'O' or order(center, oxygen) != 2 or len(neighbors[oxygen]) != 1:
                continue
            leaving = next(i for i in neighbors[center] if i != oxygen)
            if order(center, leaving) != 1 or radicals[leaving]:
                continue
            emit('acyl radical decarbonylation', [(center, oxygen, 3), (center, leaving, 0)],
                 {center: -1, leaving: 1}, co_pair=(center, oxygen),
                 operations=['bond_cleavage', 'bond_order_change', 'CO_Lewis_representation'])
    for accept in radical_sites:
        if _halt():
            break
        for transferred, atom in enumerate(atoms):
            if len(neighbors[transferred]) != 1 or accept == transferred:
                continue
            donor = neighbors[transferred][0]
            minimum = 1 if atom.GetSymbol() == 'H' else 3
            if (donor == accept or radicals[donor] or radicals[transferred]
                    or order(accept, transferred) or order(donor, transferred) != 1
                    or not transfer_allowed(accept, donor, minimum)):
                continue
            if (atom.GetSymbol() == 'H'
                    and ((accept, donor) in phenoxy_blocked
                         or _phenoxy_ring_hydrogen(atoms, neighbors, aromatic_atoms, accept, donor))):
                continue
            family = 'H atom abstraction' if atom.GetSymbol() == 'H' else 'atom abstraction'
            operation = 'hydrogen_atom_transfer' if atom.GetSymbol() == 'H' else 'atom_transfer'
            emit(family, [(donor, transferred, 0), (accept, transferred, 1)],
                 {donor: 1, accept: -1}, operations=[operation])
        for bond in source.GetBonds():
            if bond.GetBondTypeAsDouble() not in (2, 3):
                continue
            a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            if accept in (a, b) or {a, b} in [set(x) for x in oxygen_pairs]:
                continue
            for attach, leave in ((a, b), (b, a)):
                if order(accept, attach) or atoms[attach].GetSymbol() == 'H':
                    continue
                emit('radical addition to pi bond',
                     [(a, b, order(a, b) - 1), (accept, attach, 1)],
                     {accept: -1, leave: 1}, operations=['radical_addition', 'bond_order_change'])
        for middle in neighbors[accept]:
            if atoms[middle].GetSymbol() == 'H' or order(accept, middle) not in (1, 2):
                continue
            for leave in neighbors[middle]:
                if leave == accept or order(middle, leave) != 1:
                    continue
                # A second radical centre bonded to the leaving atom makes the
                # cleaved sigma bond beta to both centres. Both unpaired
                # electrons pair into the new pi bonds in the same step
                # (Norrish type II 1,4-biradical fragmentation). The ordinary
                # monoradical shift remains the step when no such centre exists.
                partner = next((other for other in neighbors[leave]
                                if other not in (middle, accept) and radicals[other] == 1
                                and neutral[other] and atoms[other].GetSymbol() != 'H'
                                and order(leave, other) in (1, 2)), None)
                carbonyl = [other for other in neighbors[middle]
                            if other not in (accept, leave) and atoms[other].GetSymbol() == 'O'
                            and order(middle, other) == 2 and len(neighbors[other]) == 1]
                acyloxy = (atoms[accept].GetSymbol() == 'O' and len(neighbors[accept]) == 1
                           and atoms[middle].GetSymbol() == 'C' and order(accept, middle) == 1
                           and bool(carbonyl) and atoms[leave].GetSymbol() != 'H'
                           and order(middle, leave) == 1 and partner is None)
                alkoxy = (atoms[accept].GetSymbol() == 'O' and len(neighbors[accept]) == 1
                          and atoms[middle].GetSymbol() == 'C' and order(accept, middle) == 1
                          and not carbonyl and atoms[leave].GetSymbol() == 'C'
                          and partner is None)
                if acyloxy:
                    emit('acyloxy radical decarboxylation',
                         [(accept, middle, 2), (middle, leave, 0)],
                         {accept: -1, leave: 1},
                         operations=['bond_cleavage', 'bond_order_change'],
                         rule_id='radical.acyloxy_decarboxylation',
                         evidence={'grade': 'literature', 'doi': ['10.1021/ja00002a032'],
                                   'scope': ('RC(=O)O• decarboxylates to R• and CO2. '
                                             'Hilborn and Pincock, J. Am. Chem. Soc. 1991, 113, 2683, '
                                             'measured this for aroyloxy radicals. No rate is asserted.')})
                elif alkoxy:
                    emit('alkoxy radical beta-scission',
                         [(accept, middle, order(accept, middle) + 1), (middle, leave, 0)],
                         {accept: -1, leave: 1},
                         operations=['bond_cleavage', 'bond_order_change'],
                         rule_id='radical.alkoxy_beta_scission',
                         evidence={'grade': 'literature', 'doi': ['10.1021/cr020527p'],
                                   'scope': ('An alkoxy radical cleaves a beta carbon–carbon bond '
                                             'to a carbonyl and a carbon radical. Orlando, Tyndall '
                                             'and Wallington, Chem. Rev. 2003, 103, 4657, review the step. '
                                             'No rate is asserted.')})
                elif partner is not None:
                    emit('beta scission', [
                        (accept, middle, order(accept, middle) + 1),
                        (middle, leave, 0),
                        (leave, partner, order(leave, partner) + 1)],
                         {accept: -1, partner: -1},
                         operations=['bond_cleavage', 'bond_order_change', 'electron_pairing'],
                         evidence={'grade': 'structural_template',
                                   'doi': ['10.1021/ar50014a003'],
                                   'scope': ('Norrish type II fragmentation of 1,4-biradicals, '
                                             'e.g. Wagner, Acc. Chem. Res. 1971, 4, 168.')})
                else:
                    emit('beta scission', [(accept, middle, order(accept, middle) + 1),
                                           (middle, leave, 0)],
                         {accept: -1, leave: 1}, operations=['bond_cleavage', 'bond_order_change'])
        for other in radical_sites:
            if other == accept:
                continue
            for carbon in neighbors[other]:
                if atoms[carbon].GetSymbol() == 'H' or order(other, carbon) != 1:
                    continue
                for h in neighbors[carbon]:
                    if atoms[h].GetSymbol() != 'H' or order(accept, h):
                        continue
                    if (accept, carbon) in phenoxy_blocked:
                        continue
                    emit('radical disproportionation',
                         [(carbon, h, 0), (other, carbon, 2), (accept, h, 1)],
                         {accept: -1, other: -1},
                         operations=['hydrogen_atom_transfer', 'bond_order_change', 'electron_pairing'])
    for a, b in oxygen_pairs:
        for attach, terminal in ((a, b), (b, a)):
            for radical in radical_sites:
                if radical in (a, b) or order(radical, attach):
                    continue
                emit('triplet O2 radical capture', [(a, b, 1), (radical, attach, 1)],
                     {radical: -1, terminal: 1}, oxygen=True,
                     operations=['oxygen_capture', 'bond_formation', 'bond_order_change'])
            for h, atom in enumerate(atoms):
                if atom.GetSymbol() != 'H' or len(neighbors[h]) != 1:
                    continue
                donor = neighbors[h][0]
                if donor in (a, b) or radicals[donor] or order(donor, h) != 1:
                    continue
                emit('triplet O2 H abstraction', [(a, b, 1), (donor, h, 0), (attach, h, 1)],
                     {donor: 1, terminal: 1}, oxygen=True,
                     operations=['hydrogen_atom_transfer', 'bond_order_change'])
    if _return_specs:
        return specifications
    return sorted(events.values(), key=lambda e: (e['family'], e['products']))


def generate_context_specs(reactant_mols, *, oxygen_terms=None, _from_resonance=False):
    """Enumerate radical topology on prevalidated typed polymer-context Mols.

    Atom indices address the ordered concatenation of the supplied molecules;
    the bridge must apply each edit transactionally, keep port attributes,
    check all products, and enforce ``atomic_radical_policy``. These are raw
    candidate specifications, not confirmed valid chemical events.
    """
    if not all(isinstance(m, Chem.Mol) for m in reactant_mols):
        raise TypeError('Context topology requires typed RDKit Mol objects')
    return generate(reactant_mols, oxygen_terms=oxygen_terms, _return_specs=True,
                    _from_resonance=_from_resonance)
