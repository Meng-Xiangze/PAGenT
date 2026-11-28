"""Shared policy for atom-conserving candidate event products.

An isolated atomic radical that was already present may be consumed. Creating
one through an ordinary generic template is deferred unless explicitly
enabled. A dedicated, evidence-identified photochemical cleavage is an
independent, opt-in-by-rule exception; this does not grant excitation to an
existing radical or a second photon to its products.
"""
from collections import Counter

from rdkit import Chem
from .stereo_policy import apply_bond_stereo_edits, stereo_edits_for
from .chemical_state import (atom_inventory, canonical_key, electron_inventory,
                            parse_molecule, validate_context_molecule, validate_molecule)


def oxygen_component_policy(products):
    """Default candidate limit: at most two directly O–O-connected atoms.

    Count components in the oxygen-induced graph. Bond order, charge and
    ring membership do not change connectivity; nonoxygen bridges and
    separate peroxide groups do not join components. Typed polymer boundary
    stubs are not oxygen atoms. Supplied structures are not admission-filtered.
    """
    for product in products:
        mol = product if isinstance(product, Chem.Mol) else parse_molecule(product)
        oxygen = {atom.GetIdx() for atom in mol.GetAtoms() if atom.GetAtomicNum() == 8}
        while oxygen:
            pending = [oxygen.pop()]
            size = 0
            while pending:
                index = pending.pop()
                size += 1
                if size > 2:
                    return {'allowed': False, 'status': 'deferred_oxygen_component',
                            'reason': 'Generated product has more than two directly connected oxygen atoms'}
                for atom in mol.GetAtomWithIdx(index).GetNeighbors():
                    neighbor = atom.GetIdx()
                    if neighbor in oxygen:
                        oxygen.remove(neighbor)
                        pending.append(neighbor)
    return {'allowed': True, 'status': 'allowed'}


def _atomic_radicals(graphs):
    items = Counter()
    for graph in graphs:
        mol = parse_molecule(graph)
        for part in Chem.GetMolFrags(mol, asMols=True):
            if part.GetNumAtoms() != 1:
                continue
            atom = part.GetAtomWithIdx(0)
            if not atom.GetNumRadicalElectrons():
                continue
            # A positive map tracks an individual nucleus. For unmapped legacy
            # events fall back to element/isotope/radical count, conservatively.
            atom_map = atom.GetAtomMapNum()
            key = ('map', atom_map) if atom_map else (
                'unmapped', atom.GetSymbol(), atom.GetIsotope(), atom.GetNumRadicalElectrons())
            items[key] += 1
    return items


def atomic_radical_policy(reactants, products, *, allow_atomic=False,
                          documented_photo=False):
    """Return a decision and newly formed single-atom radical identities."""
    created = _atomic_radicals(products) - _atomic_radicals(reactants)
    if created and not (allow_atomic or documented_photo):
        return {'allowed': False, 'status': 'deferred_atomic_radical',
                'reason': 'ordinary template creates an isolated atomic radical',
                'created': [list(k) + [v] for k, v in sorted(created.items(), key=str)]}
    return {'allowed': True, 'status': 'allowed',
            'created': [list(k) + [v] for k, v in sorted(created.items(), key=str)],
            'basis': ('explicit_opt_in' if created and allow_atomic else
                      'documented_photo_rule' if created and documented_photo else 'no_new_atomic_radical')}


def atomic_radical_policy_context(reactant_mols, product_mols, *, reactant_ports,
                                  product_ports, policy='restricted_ions',
                                  allow_atomic=False, documented_photo=False):
    """Same policy on verified typed Mols, without serializing polymer stubs.

    Port metadata is supplied per Mol and must match its typed stubs. A real
    atom bonded to a continuation is not an isolated atomic product.
    """
    def inventory(mols, ports):
        if len(mols) != len(ports):
            raise ValueError('Port metadata is required for each typed molecule')
        result = Counter()
        for mol, open_ports in zip(mols, ports):
            if not isinstance(mol, Chem.Mol):
                raise TypeError('Typed RDKit Mol required for polymer context')
            if open_ports or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
                validate_context_molecule(mol, open_ports, policy=policy, state_scope='representation')
            else:
                # Parsing a complete component is safe: there are no stubs.
                mol = parse_molecule(mol)
            for part in Chem.GetMolFrags(mol, asMols=True):
                if part.GetNumAtoms() != 1:
                    continue
                atom = part.GetAtomWithIdx(0)
                if atom.GetAtomicNum() == 0 or not atom.GetNumRadicalElectrons():
                    continue
                atom_map = atom.GetAtomMapNum()
                key = ('map', atom_map) if atom_map else (
                    'unmapped', atom.GetSymbol(), atom.GetIsotope(), atom.GetNumRadicalElectrons())
                result[key] += 1
        return result
    created = inventory(product_mols, product_ports) - inventory(reactant_mols, reactant_ports)
    if created and not (allow_atomic or documented_photo):
        return {'allowed': False, 'status': 'deferred_atomic_radical',
                'reason': 'ordinary template creates an isolated atomic radical',
                'created': [list(k) + [v] for k, v in sorted(created.items(), key=str)]}
    return {'allowed': True, 'status': 'allowed',
            'created': [list(k) + [v] for k, v in sorted(created.items(), key=str)],
            'basis': ('explicit_opt_in' if created and allow_atomic else
                      'documented_photo_rule' if created and documented_photo else 'no_new_atomic_radical')}


# Ids named by stored results and by published cases under cases/live-cases/.
# Fresh events use the canonical id. These names are not additional reactions.
_RULE_ID_ALIASES = {
    'ozone_alkene_cycloaddition': 'dipolar_3_2_cycloaddition',
    'protonated_acetal_heterolysis': 'carbonyl_forming_elimination',
    'carbonyl_nucleophilic_addition': 'nucleophilic_carbonyl_addition',
    'tetrahedral_carbonyl_elimination': 'carbonyl_forming_elimination',
    'protonated_siloxane_addition': 'tetracoordinate_silicon_addition',
    'anionic_silicon_addition': 'tetracoordinate_silicon_addition',
    'pentacoordinate_silicon_collapse': 'pentacoordinate_silicon_ligand_departure',
    'anionic_pentacoordinate_silicon_collapse': 'pentacoordinate_silicon_ligand_departure',
    'concerted.thermal_6pi_electrocyclic_closure': 'concerted.thermal_6pi_electrocyclic',
}
_FAMILY_ALIASES = {
    'ozone alkene cycloaddition': '1,3-dipolar cycloaddition',
    'protonated acetal heterolysis': 'carbonyl-forming elimination',
    'tetrahedral carbonyl elimination': 'carbonyl-forming elimination',
    'protonated siloxane addition': 'tetracoordinate silicon addition',
    'anionic silicon addition': 'tetracoordinate silicon addition',
    'pentacoordinate silicon collapse': 'pentacoordinate silicon ligand departure',
    'anionic pentacoordinate silicon collapse': 'pentacoordinate silicon ligand departure',
    'thermal 6pi electrocyclic closure': 'thermal 6pi electrocyclic',
}


def canonical_rule_id(rule_id):
    return _RULE_ID_ALIASES.get(rule_id, rule_id)


def admits_connected_oxygen(rule_id, *, allow_extended_oxygen=False):
    """The 1,2,3-trioxolane is the dipolar cycloaddition product.

    That one rule is admitted wherever it is emitted. Every other generated
    product with more than two directly connected oxygens stays deferred.
    """
    if allow_extended_oxygen:
        return True
    return canonical_rule_id(rule_id) == 'dipolar_3_2_cycloaddition'


def canonical_family(family):
    return _FAMILY_ALIASES.get(family, family)


def canonical_rule_fields(event):
    """Copy an event with a stored member id rewritten to the merged rule.

    The stored object is left unchanged. Graph edits are not rewritten.
    """
    if not isinstance(event, dict):
        return event
    rule_id = canonical_rule_id(event.get('rule_id'))
    family = canonical_family(event.get('family'))
    if rule_id == event.get('rule_id') and family == event.get('family'):
        return event
    copied = dict(event)
    if 'rule_id' in copied:
        copied['rule_id'] = rule_id
    if 'family' in copied:
        copied['family'] = family
    return copied


def _fill_resonance_attributes(edge, field, actual):
    """Write formal-charge or radical moves that a resonance redraw already made.

    Resonance bond edits change the Lewis drawing before the physical step.
    The attribute list is derived from the product when the record left it
    empty. Atoms named by those bond edits take the resonance list. Any
    other undeclared change stays on the physical list.
    """
    if edge.get(field) or not actual or not edge.get('resonance_edits'):
        return
    physical = 'charge_edits' if 'charge' in field else 'radical_edits'
    claimed = {edit.get('atom', edit.get('source_index')) for edit in edge.get(physical) or ()}
    touched = {index for edit in edge['resonance_edits'] for index in edit['atoms']}
    resonance, rest = [], []
    for change in actual:
        atom = change.get('atom', change.get('source_index'))
        if atom in claimed:
            continue
        (resonance if atom in touched else rest).append(dict(change))
    if resonance:
        edge[field] = resonance
    if rest and not edge.get(physical):
        edge[physical] = rest


def validate_event(edge, *, policy='restricted_ions'):
    """Independently replay one fully mapped chemical or electronic event.

    Physical bonds, notation changes and explicit formal-charge/radical edits
    are checked separately. Legacy events without attribute-change metadata
    receive endpoint-derived *net* attribute annotations; these do not claim
    to distinguish a resonance redraw from a physical electron transfer.
    """
    reactants, products = edge['reactants'], edge['products']
    # Structural replay is surface-agnostic; actual ordinary state endpoints
    # still obey the public admission policy, including per-product mixtures.
    for side,tokens_key in ((reactants,'reactant_tokens'),(products,'product_tokens')):
        tokens=edge.get(tokens_key,())
        for index,graph in enumerate(side):
            excited=(index<len(tokens) and tokens[index].startswith('E|'))
            validate_molecule(graph,policy=policy,state_scope='excited' if excited else 'ordinary')
    if atom_inventory(reactants) != atom_inventory(products):
        raise ValueError('Atom/isotope/map inventory changed')
    if electron_inventory(reactants) != electron_inventory(products):
        raise ValueError('Total charge/electron inventory changed')
    mols = [parse_molecule(g) for g in reactants]
    target_mols = [parse_molecule(g) for g in products]
    source = Chem.Mol(mols[0]); target = Chem.Mol(target_mols[0])
    for mol in mols[1:]:
        source = Chem.CombineMols(source, mol)
    for mol in target_mols[1:]:
        target = Chem.CombineMols(target, mol)
    maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
    target_maps = [a.GetAtomMapNum() for a in target.GetAtoms()]
    if not all(maps) or len(set(maps)) != len(maps) or len(set(target_maps)) != len(target_maps):
        raise ValueError('Independent event replay requires unique positive atom maps')
    if list(edge.get('source_atom_maps', ())) != maps:
        raise ValueError('Event source_atom_maps do not match source atom order')
    desired = {a.GetAtomMapNum(): a for a in target.GetAtoms()}
    if set(desired) != set(maps):
        raise ValueError('Mapped target atoms differ from source')
    rw = Chem.RWMol(source)
    fields = ('initial_representation_edits', 'resonance_edits',
              'electronic_representation_edits', 'physical_edits')
    expected_stereo = stereo_edits_for(source,
        [edit for field in fields for edit in edge.get(field, ())])
    declared_atoms = {e.get('atom', e.get('source_index')) for e in edge.get('stereo_edits', ())}
    declared_atoms.update(edge.get('stereo_center_indices', ()))
    if any(e['atom'] not in declared_atoms for e in expected_stereo['stereo_edits']):
        raise ValueError('An edited tetrahedral center has no recorded stereo invalidation')
    for field in ('stereo_bond_edits', 'stereo_direction_edits'):
        declared = {tuple(sorted(e['atoms'])) for e in edge.get(field, ())}
        if any(tuple(sorted(e['atoms'])) not in declared for e in expected_stereo[field]):
            raise ValueError((field, 'edited E/Z geometry has no recorded stereo invalidation'))
    apply_bond_stereo_edits(rw, edge)
    # A 1.5-to-integer notation alignment is applied before chemistry.
    if any(e.get('before') == 1.5 for f in fields for e in edge.get(f, ())):
        for atom in rw.GetAtoms():
            atom.SetIsAromatic(False)
        for bond in rw.GetBonds():
            bond.SetIsAromatic(False)
    types = {1: Chem.BondType.SINGLE, 1.5: Chem.BondType.AROMATIC,
             2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}
    for field in fields:
        for edit in edge.get(field, ()):
            i, j = edit['atoms']
            old = rw.GetBondBetweenAtoms(i, j)
            before = old.GetBondTypeAsDouble() if old else 0
            if before != edit['before']:
                raise ValueError((field, 'bond precondition mismatch', edit, before))
            if old:
                rw.RemoveBond(i, j)
            if edit['after']:
                rw.AddBond(i, j, types[edit['after']])

    actual_radical = []
    actual_charge = []
    for i, atom in enumerate(source.GetAtoms()):
        final = desired[maps[i]]
        if atom.GetNumRadicalElectrons() != final.GetNumRadicalElectrons():
            actual_radical.append({'atom': i, 'map': maps[i],
                'before': atom.GetNumRadicalElectrons(), 'after': final.GetNumRadicalElectrons()})
        if atom.GetFormalCharge() != final.GetFormalCharge():
            actual_charge.append({'atom': i, 'map': maps[i],
                'before': atom.GetFormalCharge(), 'after': final.GetFormalCharge()})
        rw.GetAtomWithIdx(i).SetNumRadicalElectrons(final.GetNumRadicalElectrons())
        rw.GetAtomWithIdx(i).SetFormalCharge(final.GetFormalCharge())
        rw.GetAtomWithIdx(i).SetNoImplicit(True)

    def declared_net(field_names, initial):
        current = dict(initial); used = False
        for field in field_names:
            for change in edge.get(field, ()):
                i = change.get('atom', change.get('source_index'))
                if i is None:
                    i = maps.index(change['map'])
                if change.get('map', maps[i]) != maps[i] or current[maps[i]] != change['before']:
                    raise ValueError((field, 'atomic attribute precondition mismatch', change))
                current[maps[i]] = change['after']; used = True
        return current, used

    for fields_to_check, actual, method in [
            (('resonance_charge_edits', 'charge_edits'), actual_charge, 'GetFormalCharge'),
            (('resonance_radical_edits', 'radical_edits'), actual_radical, 'GetNumRadicalElectrons')]:
        initial = {maps[i]: getattr(a, method)() for i, a in enumerate(source.GetAtoms())}
        _fill_resonance_attributes(edge, fields_to_check[0], actual)
        declared, used = declared_net(fields_to_check, initial)
        expected = {m: getattr(desired[m], method)() for m in maps}
        if used and declared != expected:
            raise ValueError((fields_to_check, 'declared atomic changes do not reproduce product'))
        # An empty list is "not supplied". Bond edits and a resonance redraw
        # already determine the formal charges and radical sites; the model
        # does not have to send them.
        declared_entries = [change for field in fields_to_check for change in edge.get(field) or ()]
        if not used and actual and declared_entries:
            raise ValueError((fields_to_check, 'atomic changes are missing from the explicit event record'))
        if not used and actual:
            field = fields_to_check[-1]
            edge[field] = actual
            edge[field + '_provenance'] = 'derived from bond edits and the product Lewis structure'
    for change in edge.get('stereo_edits', ()):
        i = change.get('atom', change.get('source_index'))
        if i is None:
            i = maps.index(change['map'])
        atom = rw.GetAtomWithIdx(i)
        if str(atom.GetChiralTag()) != change['before']:
            raise ValueError(('stereo_edits', 'precondition mismatch', change))
        if change['after'] != 'CHI_UNSPECIFIED':
            raise ValueError('Unsupported stereochemical assignment')
        atom.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    for i in edge.get('stereo_center_indices', ()):
        rw.GetAtomWithIdx(i).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    result = rw.GetMol()
    try:
        Chem.SanitizeMol(result)
        validate_molecule(result, policy=policy, state_scope='representation')
    except Exception as exc:
        raise ValueError('Replayed event has unsupported valence/electronic attributes') from exc
    # Exact mapped graph equality is already decisive and must not depend on
    # which subset of bounded resonance drawings RDKit happens to enumerate.
    # This is only the final endpoint comparison: atom/isotope/electron,
    # stereochemical preconditions and every declared edit were checked above.
    exact_result = Chem.MolToSmiles(result, canonical=True, isomericSmiles=True)
    exact_target = Chem.MolToSmiles(target, canonical=True, isomericSmiles=True)
    if (exact_result != exact_target and
            canonical_key(result)['mapped_key'] != canonical_key(target)['mapped_key']):
        raise ValueError(('Replayed mapped product differs from recorded product', edge.get('family')))
    return {'valid': True, 'atom_inventory': True, 'charge_electrons': True,
            'mapped_replay': True, 'policy': policy}
