"""Local Si/O substitution and sulfide/hydroperoxide oxygen-transfer events.

Reactants are explicit, mapped molecules. Charge and atom conservation are
validated on every emitted graph. Connected products are not asserted to be
stable minima; an associative five-coordinate silicon geometry may be part of
the reaction surface without becoming an extra, fabricated graph species.

These approximate graph rules do not include nonbonded solvation, activation
barriers or quantum calculations. In particular the references are small-model
studies, not proof of a pathway or rate at an arbitrary polymer site.
"""
from itertools import product

from rdkit import Chem

from .event_policy import atomic_radical_policy
from .ionic_event_rules import (_base_site, _event, _is_neutral_dioxygen,
                               _parse_reactants, _sum_bonds)


RULE_VERSION = 'hetero_local_events_v2'
RULE_REACTANT_ARITIES = {
    'silicon_nucleophilic_substitution': (1, 2),
    'acid_assisted_silicon_substitution': (3,),
    'base_assisted_silicon_substitution': (3,),
    'sulfide_peroxide_oxygen_transfer': (1, 2),
    'sulfoxide_peroxide_oxygen_transfer': (1, 2),
}
SILICON_ACID_REFERENCE = 'https://pubs.acs.org/doi/10.1021/om011055s'
SILICON_BASE_REFERENCE = 'https://pubs.rsc.org/en/content/articlehtml/2019/nj/c9nj03719e'
SULFIDE_OXIDATION_REFERENCE = 'https://pubs.acs.org/doi/10.1021/ja036762m'
SULFOXIDE_OXIDATION_REFERENCE = None  # No step-specific computational source assigned.


def _scoped_evidence(spec, mol):
    rule=spec['rule_id']
    grade=spec.get('evidence_grade','model_quantum_chemistry_partial')
    scope='Acid-catalysed siloxane/silanol model; other local Si environments are structural extensions.'
    if rule=='base_assisted_silicon_substitution':
        scope='Reference: fluoride-catalysed methyltrialkoxysilane hydrolysis in methanol. Other bases and siloxane networks are structural extensions; no barrier is transferred.'
    elif rule=='sulfoxide_peroxide_oxygen_transfer':
        scope='Sulfoxide + hydroperoxide net oxygenation candidate; no step-specific computational surface assigned.'
    elif rule=='sulfide_peroxide_oxygen_transfer':
        sulfur=mol.GetAtomWithIdx(spec['center'][0])
        disulfide=any(a.GetSymbol()=='S' for a in sulfur.GetNeighbors())
        scope='Reference: dimethyl sulfide + H2O2 in aqueous solution. ROOH donors and polymer sites are structural extensions.'
        if disulfide:
            grade='structural_extension_surface_unresolved'
            scope+=' This S-S-containing acceptor is outside the directly studied sulfide model.'
    return {'grade':grade,'url':[spec['reference']] if spec.get('reference') else [],'scope':scope}


def _closed(atom):
    return not atom.GetNumRadicalElectrons() and not atom.GetIsAromatic()


def _silicon(atom):
    return (atom.GetSymbol() == 'Si' and _closed(atom) and atom.GetFormalCharge() == 0
            and len(atom.GetNeighbors()) == 4
            and all(b.GetBondTypeAsDouble() == 1 for b in atom.GetBonds()))


def _leaving_oxygen(atom, si):
    bond = atom.GetOwningMol().GetBondBetweenAtoms(atom.GetIdx(), si.GetIdx())
    if not bond or bond.GetBondTypeAsDouble() != 1:
        return False
    return (atom.GetSymbol() == 'O' and _closed(atom)
            and atom.GetFormalCharge() in (0, 1)
            and _sum_bonds(atom) == 2 + atom.GetFormalCharge()
            and len(atom.GetNeighbors()) == 2 + atom.GetFormalCharge())


def _silicon_substitutions(mol, oxygen):
    nucleophiles = [a for a in mol.GetAtoms() if _base_site(a, oxygen)]
    for si in mol.GetAtoms():
        if not _silicon(si):
            continue
        for leave in si.GetNeighbors():
            if not _leaving_oxygen(leave, si):
                continue
            for nuc in nucleophiles:
                s, l, n = si.GetIdx(), leave.GetIdx(), nuc.GetIdx()
                if n in (s, l) or mol.GetBondBetweenAtoms(s, n):
                    continue
                # Explicit anionic nucleophile OR an already protonated leaving
                # O. Neutral water attacking an unactivated Si-O would otherwise
                # create an unsupported arbitrary ion pair in one graph edit.
                if nuc.GetFormalCharge() != -1 and leave.GetFormalCharge() != 1:
                    continue
                yield {'rule_id': 'silicon_nucleophilic_substitution',
                    'family': 'siloxane substitution',
                    'bond_changes': [(s, l, 0), (s, n, 1)],
                    'charge_changes': [(l, leave.GetFormalCharge() - 1),
                                       (n, nuc.GetFormalCharge() + 1)],
                    'center': [s, l, n], 'stereo_centers': [s],
                    'note': 'Si-O exchange graph candidate; association, possible hypercoordination and geometry pending',
                    'reference': SILICON_ACID_REFERENCE}


def _waterlike_oxygen(atom):
    return (atom.GetSymbol() == 'O' and _closed(atom) and atom.GetFormalCharge() == 0
            and _sum_bonds(atom) == 2 and len(atom.GetNeighbors()) == 2
            and any(n.GetSymbol() == 'H' for n in atom.GetNeighbors()))


def _charged_acid_oxygen(atom):
    return (atom.GetSymbol() == 'O' and _closed(atom) and atom.GetFormalCharge() == 1
            and _sum_bonds(atom) == 3
            and any(n.GetSymbol() == 'H' for n in atom.GetNeighbors()))


def _silicon_acid_cooperative(mol, owners):
    """Explicit Si-O substrate + water/alcohol + protonated O donor."""
    donors = [a for a in mol.GetAtoms() if _charged_acid_oxygen(a)]
    nucleophiles = [a for a in mol.GetAtoms() if _waterlike_oxygen(a)]
    for si in mol.GetAtoms():
        if not _silicon(si):
            continue
        for leave in si.GetNeighbors():
            if not _leaving_oxygen(leave, si) or leave.GetFormalCharge() != 0:
                continue
            s, l = si.GetIdx(), leave.GetIdx()
            for nuc, donor in product(nucleophiles, donors):
                n, d = nuc.GetIdx(), donor.GetIdx()
                if len({owners[s], owners[n], owners[d]}) != 3 or n in (s, l, d):
                    continue
                if mol.GetBondBetweenAtoms(s, n):
                    continue
                for h in donor.GetNeighbors():
                    if h.GetSymbol() != 'H' or h.GetFormalCharge() or h.GetNumRadicalElectrons():
                        continue
                    hi = h.GetIdx()
                    if mol.GetBondBetweenAtoms(l, hi):
                        continue
                    yield {'rule_id': 'acid_assisted_silicon_substitution',
                        'family': 'acid-assisted siloxane substitution',
                        'bond_changes': [(s, l, 0), (s, n, 1), (d, hi, 0), (l, hi, 1)],
                        'charge_changes': [(d, 0), (n, 1)],
                        'center': [s, l, n, d, hi], 'stereo_centers': [s],
                        'note': 'three-partner acid-assisted Si-O cleavage; concerted/asynchronous surface and geometry pending',
                        'reference': SILICON_ACID_REFERENCE}


def _silicon_base_cooperative(mol, oxygen, owners):
    """Explicit Si-O substrate + water/alcohol + anionic proton acceptor."""
    donors = [a for a in mol.GetAtoms() if _waterlike_oxygen(a)]
    bases = [a for a in mol.GetAtoms()
             if _base_site(a, oxygen) and a.GetFormalCharge() == -1]
    for si in mol.GetAtoms():
        if not _silicon(si):
            continue
        for leave in si.GetNeighbors():
            if not _leaving_oxygen(leave, si) or leave.GetFormalCharge() != 0:
                continue
            s, l = si.GetIdx(), leave.GetIdx()
            for nuc, base in product(donors, bases):
                n, b = nuc.GetIdx(), base.GetIdx()
                if len({owners[s], owners[n], owners[b]}) != 3 or n in (s, l, b):
                    continue
                if mol.GetBondBetweenAtoms(s, n):
                    continue
                for h in nuc.GetNeighbors():
                    if h.GetSymbol() != 'H' or h.GetFormalCharge() or h.GetNumRadicalElectrons():
                        continue
                    hi = h.GetIdx()
                    if mol.GetBondBetweenAtoms(b, hi):
                        continue
                    yield {'rule_id': 'base_assisted_silicon_substitution',
                        'family': 'base-assisted siloxane substitution',
                        'bond_changes': [(s, l, 0), (s, n, 1), (n, hi, 0), (b, hi, 1)],
                        'charge_changes': [(l, -1), (b, 0)],
                        'center': [s, l, n, b, hi], 'stereo_centers': [s],
                        'note': 'three-partner base-assisted Si-O cleavage; concerted/asynchronous surface and geometry pending',
                        'reference': SILICON_BASE_REFERENCE}


def _oxidizable_sulfur(atom):
    if atom.GetSymbol() != 'S' or not _closed(atom) or atom.GetFormalCharge() != 0:
        return False
    single, double = [], []
    for bond in atom.GetBonds():
        neighbor = bond.GetOtherAtom(atom)
        if bond.GetBondTypeAsDouble() == 1:
            single.append(neighbor)
        elif bond.GetBondTypeAsDouble() == 2:
            double.append(neighbor)
        else:
            return False
    # Thioether/disulfide sulfur and sulfoxide S can transfer another oxygen;
    # exclude thiol S-H, already fully oxidized S, ionic S and bare atoms.
    return (len(single) == 2 and all(n.GetSymbol() in ('C', 'S') for n in single)
            and len(double) <= 1 and all(n.GetSymbol() == 'O' for n in double))


def _peroxide_donors(mol):
    """Yield explicit R-O-O-H/H-O-O-H without O-O-O or bare atomic O."""
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 1:
            continue
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if any(x.GetSymbol() != 'O' or not _closed(x) or x.GetFormalCharge()
               or len(x.GetNeighbors()) != 2 for x in (a, b)):
            continue
        for transfer, leaving in ((a, b), (b, a)):
            donor_h = [x for x in transfer.GetNeighbors() if x.GetIdx() != leaving.GetIdx()]
            leave_group = [x for x in leaving.GetNeighbors() if x.GetIdx() != transfer.GetIdx()]
            if len(donor_h) != 1 or donor_h[0].GetSymbol() != 'H':
                continue
            if len(leave_group) != 1 or leave_group[0].GetSymbol() not in ('H', 'C'):
                continue
            yield transfer, leaving, donor_h[0]


def _sulfide_oxygen_transfer(mol):
    for sulfur in mol.GetAtoms():
        if not _oxidizable_sulfur(sulfur):
            continue
        s = sulfur.GetIdx()
        sulfoxide = any(bond.GetBondTypeAsDouble() == 2 and
                        bond.GetOtherAtom(sulfur).GetSymbol() == 'O'
                        for bond in sulfur.GetBonds())
        for transfer, leaving, h in _peroxide_donors(mol):
            a, b, hi = transfer.GetIdx(), leaving.GetIdx(), h.GetIdx()
            if s in (a, b, hi) or mol.GetBondBetweenAtoms(s, a) or mol.GetBondBetweenAtoms(b, hi):
                continue
            yield {'rule_id': ('sulfoxide_peroxide_oxygen_transfer' if sulfoxide else
                               'sulfide_peroxide_oxygen_transfer'),
                'family': ('sulfoxide peroxide oxygen transfer' if sulfoxide else
                           'sulfide peroxide oxygen transfer'),
                'bond_changes': [(s, a, 2), (a, b, 0), (a, hi, 0), (b, hi, 1)],
                'charge_changes': [], 'center': [s, a, b, hi],
                'stereo_centers': [s],
                'note': 'peroxide oxygen transfer candidate; asynchronous/concerted geometry, spin and surface pending',
                'reference': (SULFOXIDE_OXIDATION_REFERENCE if sulfoxide else
                              SULFIDE_OXIDATION_REFERENCE),
                'evidence_grade': ('net_transformation_surface_unresolved' if sulfoxide else
                                   'model_quantum_chemistry_partial')}


def _sulfur_resonance_variants(mol, *, typed_context=False):
    """Convert only one charged S-O Lewis center at a time, without chemistry."""
    maps = [a.GetAtomMapNum() for a in mol.GetAtoms()]
    for sulfur in mol.GetAtoms():
        if (sulfur.GetSymbol() != 'S' or sulfur.GetFormalCharge() <= 0
                or sulfur.GetNumRadicalElectrons() or sulfur.GetIsAromatic()):
            continue
        options = [bond for bond in sulfur.GetBonds()
                   if bond.GetBondTypeAsDouble() == 1
                   and bond.GetOtherAtom(sulfur).GetSymbol() == 'O'
                   and bond.GetOtherAtom(sulfur).GetFormalCharge() == -1
                   and bond.GetOtherAtom(sulfur).GetDegree() == 1
                   and not bond.GetOtherAtom(sulfur).GetNumRadicalElectrons()]
        if not options:
            continue
        rw = Chem.RWMol(mol)
        idx = sulfur.GetIdx()
        count = min(sulfur.GetFormalCharge(), len(options))
        edits, charge_edits = [], []
        for bond in sorted(options, key=lambda b: maps[b.GetOtherAtomIdx(idx)])[:count]:
            other = bond.GetOtherAtomIdx(idx)
            rw.GetBondBetweenAtoms(idx, other).SetBondType(Chem.BondType.DOUBLE)
            oxygen = rw.GetAtomWithIdx(other)
            oxygen.SetFormalCharge(0)
            edits.append({'atoms': [idx, other], 'atom_maps': [maps[idx], maps[other]],
                          'before': 1, 'after': 2})
            charge_edits.append({'atom': other, 'source_index': other, 'map': maps[other],
                                 'before': -1, 'after': 0})
        rw.GetAtomWithIdx(idx).SetFormalCharge(sulfur.GetFormalCharge() - count)
        charge_edits.insert(0, {'atom': idx, 'source_index': idx, 'map': maps[idx],
                                'before': sulfur.GetFormalCharge(),
                                'after': sulfur.GetFormalCharge() - count})
        variant = rw.GetMol()
        try:
            Chem.SanitizeMol(variant)
            if not typed_context:
                from .chemical_state import validate_molecule
                validate_molecule(variant, policy='restricted_ions', state_scope='representation')
        except (ValueError, RuntimeError):
            continue
        yield idx, variant, edits, charge_edits


def _templates(mol, oxygen, owners, policy, *, typed_context=False):
    templates = [(mol, _silicon_substitutions(mol, oxygen), None),
                 (mol, _silicon_acid_cooperative(mol, owners), None),
                 (mol, _silicon_base_cooperative(mol, oxygen, owners), None),
                 (mol, _sulfide_oxygen_transfer(mol), None)]
    if policy == 'restricted_ions':
        for sulfur, variant, redrawn_bonds, redrawn_charges in _sulfur_resonance_variants(
                mol, typed_context=typed_context):
            templates.append((variant, _sulfide_oxygen_transfer(variant),
                              (sulfur, redrawn_bonds, redrawn_charges)))
    return templates


def generate_context_specs(reactant_mols, *, policy='restricted_ions'):
    """Enumerate raw local edits over already-validated typed context Mols.

    No hydrogen addition, product construction or dummy-as-atom chemistry is
    performed. The caller must first validate each typed Mol and its complete
    port metadata, and must transactionally apply and validate returned edits.
    Indices refer to the input Mols concatenated in their supplied order.
    """
    if policy not in ('restricted_ions', 'neutral_only'):
        raise ValueError('Unknown ion policy: ' + str(policy))
    reactant_mols = list(reactant_mols)
    if not reactant_mols or any(not isinstance(m, Chem.Mol) for m in reactant_mols):
        raise TypeError('Typed RDKit reactant molecules are required')
    mols = [Chem.Mol(m) for m in reactant_mols]
    source = Chem.Mol(mols[0])
    owners = [0] * source.GetNumAtoms()
    oxygen, offset = set(), 0
    for owner, mol in enumerate(mols):
        if owner:
            source = Chem.CombineMols(source, mol)
            owners += [owner] * mol.GetNumAtoms()
        for part in Chem.GetMolFrags(mol, asMols=False):
            if _is_neutral_dioxygen(mol, part):
                oxygen.update(offset + i for i in part)
        offset += mol.GetNumAtoms()
    maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
    real_maps = [a.GetAtomMapNum() for a in source.GetAtoms() if a.GetAtomicNum() != 0]
    if any(m <= 0 for m in real_maps) or len(real_maps) != len(set(real_maps)):
        raise ValueError('Each real atom needs a unique positive map across reactants')
    for atom in source.GetAtoms():
        if atom.GetAtomicNum() == 0 and (atom.GetAtomMapNum() or
                not atom.HasProp('_PolymerBoundaryPort') or
                not atom.HasProp('_PolymerExternalInstance')):
            raise ValueError('Untyped or mapped dummy atom cannot enter a context rule')
    events, seen = [], set()
    for representation, generator, redraw in _templates(source, oxygen, owners, policy, typed_context=True):
        for spec in generator:
            if redraw is not None and spec['center'][0] != redraw[0]:
                continue
            if {owners[i] for i in spec['center']} != set(range(len(mols))):
                continue
            affected = set(spec['center'])
            affected.update(i for a,b,_ in spec['bond_changes'] for i in (a,b))
            affected.update(i for i,_ in spec['charge_changes'])
            if any(source.GetAtomWithIdx(i).GetAtomicNum() == 0 for i in affected):
                continue
            physical = []
            for a, b, after in spec['bond_changes']:
                bond = representation.GetBondBetweenAtoms(a,b)
                before = int(bond.GetBondTypeAsDouble()) if bond else 0
                physical.append({'atoms':[a,b], 'atom_maps':[maps[a],maps[b]],
                                 'before':before, 'after':after})
            changes = [{'atom':i, 'source_index':i, 'map':maps[i],
                        'before':representation.GetAtomWithIdx(i).GetFormalCharge(),
                        'after':after} for i,after in spec['charge_changes']]
            key = (spec['rule_id'], tuple((tuple(e['atom_maps']),e['before'],e['after'])
                                          for e in physical))
            if key in seen:
                continue
            seen.add(key)
            events.append({'rule_id':spec['rule_id'], 'rule_version':RULE_VERSION,
                'family':spec['family'], 'event_kind':'chemical_reaction',
                'physical_event':True, 'source_atom_maps':maps, 'physical_edits':physical,
                'edits':physical, 'charge_edits':changes, 'radical_edits':[],
                'electron_edits':[{'kind':'formal_charge',**e} for e in changes],
                'resonance_edits':[] if redraw is None else redraw[1],
                'resonance_charge_edits':[] if redraw is None else redraw[2],
                'electronic_representation_edits':[], 'photons':0,
                'event_center_atom_indices':sorted(set(spec['center'])),
                'stereo_centers':[maps[i] for i in spec.get('stereo_centers',())],
                'stereo_center_indices':list(spec.get('stereo_centers',())),
                'elementary_status':'local candidate; '+spec['note'],
                'evidence':_scoped_evidence(spec,source)})
    return events


def generate(reactant_smiles, *, policy='restricted_ions',
             allow_atomic_radical_dissociation=False):
    """Return atom-mapped local events from exactly the supplied molecules."""
    reactants, mol, oxygen, owners = _parse_reactants(reactant_smiles)
    from .chemical_state import validate_molecule
    validate_molecule(mol, policy=policy)
    events, seen = [], set()
    for source, generator, redraw in _templates(mol, oxygen, owners, policy):
        for spec in generator:
            spec = dict(spec)
            evidence = _scoped_evidence(spec,source)
            spec.pop('reference')
            spec.pop('evidence_grade', None)
            if redraw is not None and spec['center'][0] != redraw[0]:
                continue
            if {owners[i] for i in spec['center']} != set(range(len(reactants))):
                continue
            event = _event(reactants, source, policy=policy, **spec)
            if event is None:
                continue
            if redraw is not None:
                event['resonance_edits'] = redraw[1]
                event['resonance_charge_edits'] = redraw[2]
                event['reactant_representation'] = [Chem.MolToSmiles(part) for part in
                    Chem.GetMolFrags(source, asMols=True)]
                event['representation_note'] = 'S-O Lewis redrawing, not a separate reaction or physical oxygen transfer'
            decision = atomic_radical_policy(reactants, event['products'],
                allow_atomic=allow_atomic_radical_dissociation)
            if not decision['allowed']:
                continue
            event.update(rule_version=RULE_VERSION, atomic_radical_policy=decision,
                evidence=evidence)
            event['energy']['state_energy_pending_reason'] = (
                'No compatible Si/S, ionic, excited-state or solvent thermochemistry supplied')
            signature = (event['rule_id'], event['products'],
                tuple((tuple(x['atom_maps']), x['before'], x['after'])
                      for x in event['physical_edits']))
            if signature not in seen:
                seen.add(signature)
                events.append(event)
    return events
