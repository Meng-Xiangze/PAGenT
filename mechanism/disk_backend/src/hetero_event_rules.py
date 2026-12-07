"""Local Si/O substitution and sulfide/phosphite hydroperoxide oxygen-transfer events.

Reactants are explicit, mapped molecules. Charge and atom conservation are
validated on every emitted graph. Siloxane substitution is stepwise.
Under acid, a separate proton transfer protonates the siloxane oxygen; water
or an alcohol then adds to that silicon, and the pentacoordinate silicon
intermediate later cleaves Si–O+. Under base, an anion adds to silicon and
the anionic pentacoordinate intermediate later expels the leaving oxygen.
Protons move only in separate proton-transfer steps. The pentacoordinate
silicon species is an intermediate graph, not a transition state.

These approximate graph rules do not include nonbonded solvation, activation
barriers or quantum calculations. The references are small-model studies, not
proof of a pathway or rate at an arbitrary polymer site.
"""
from rdkit import Chem

from .event_policy import atomic_radical_policy
from .ionic_event_rules import (_base_site, _event, _is_neutral_dioxygen,
                               _parse_reactants, _sum_bonds)


RULE_VERSION = 'hetero_local_events_v3'
IONIC_SILICON_RULES = frozenset({
    'tetracoordinate_silicon_addition',
    'pentacoordinate_silicon_ligand_departure',
})
RULE_REACTANT_ARITIES = {
    'tetracoordinate_silicon_addition': (1, 2),
    'pentacoordinate_silicon_ligand_departure': (1,),
    'sulfide_peroxide_oxygen_transfer': (1, 2),
    'phosphite_hydroperoxide_ion_pair': (1, 2),
    'hydroxyphosphonium_alkoxide_proton_transfer': (1, 2),
}
SILICON_ACID_REFERENCE = 'https://pubs.acs.org/doi/10.1021/om011055s'
SILICON_BASE_REFERENCE = 'https://pubs.rsc.org/en/content/articlehtml/2019/nj/c9nj03719e'
SULFIDE_OXIDATION_REFERENCE = 'https://pubs.acs.org/doi/10.1021/ja036762m'
PHOSPHITE_OXIDATION_REFERENCE = 'https://pubs.acs.org/doi/10.1021/ja01491a027'


def _charge_after(atom, delta):
    return atom.GetIdx(), atom.GetFormalCharge() + delta


def _scoped_evidence(spec, mol):
    rule=spec['rule_id']
    grade=spec.get('evidence_grade','model_quantum_chemistry_partial')
    scope='Acid-catalysed siloxane model. Protonation is a separate proton transfer; addition then gives a pentacoordinate silicon intermediate that cleaves Si–O+. Other local Si environments are structural extensions.'
    if spec.get('reference')==SILICON_BASE_REFERENCE:
        scope='Reference: fluoride-catalysed methyltrialkoxysilane hydrolysis in methanol. Anionic addition gives a pentacoordinate silicon intermediate that expels the leaving oxygen. Other bases and siloxane networks are structural extensions; no barrier is transferred.'
    elif rule=='sulfide_peroxide_oxygen_transfer':
        sulfur=mol.GetAtomWithIdx(spec['center'][0])
        disulfide=any(a.GetSymbol()=='S' for a in sulfur.GetNeighbors())
        scope='Reference: dimethyl sulfide + H2O2 in aqueous solution. ROOH donors and polymer sites are structural extensions.'
        if disulfide:
            grade='structural_extension_surface_unresolved'
            scope+=' This S-S-containing acceptor is outside the directly studied sulfide model.'
    elif rule=='phosphite_hydroperoxide_ion_pair':
        scope=('Reference: trisubstituted phosphite + hydroperoxide (Denney 1960): P attacks '
               'the hydroxyl oxygen to give the hydroxyphosphonium/alkoxide ion pair. ROOH '
               'donors and polymer sites are structural extensions. Not a one-step net '
               'phosphate-forming elementary step.')
    elif rule=='hydroxyphosphonium_alkoxide_proton_transfer':
        scope=('Reference: Denney 1960 ion-pair collapse: proton transfer from '
               'hydroxyphosphonium to alkoxide gives phosphate and alcohol. Structural '
               'extensions to polymer ROOH sites do not transfer a barrier.')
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


def _pentacoordinate_silicon(atom):
    """Hypercoordinate silicon is legal only in this anionic intermediate."""
    return (atom.GetSymbol() == 'Si' and _closed(atom) and atom.GetFormalCharge() == -1
            and len(atom.GetNeighbors()) == 5
            and all(b.GetBondTypeAsDouble() == 1 for b in atom.GetBonds()))


def _protonated_bridge_oxygen(atom, si):
    """O+–H on silicon that also holds one non-hydrogen substituent."""
    if not _leaving_oxygen(atom, si) or atom.GetFormalCharge() != 1:
        return False
    if not any(n.GetSymbol() == 'H' for n in atom.GetNeighbors()):
        return False
    heavy = [n for n in atom.GetNeighbors()
             if n.GetIdx() != si.GetIdx() and n.GetSymbol() != 'H']
    return len(heavy) == 1


def _neutral_leaving_oxygen(atom, si):
    return _leaving_oxygen(atom, si) and atom.GetFormalCharge() == 0


def _protonated_siloxane_additions(mol):
    """Water or alcohol adds to silicon that already bears a protonated siloxane O."""
    nucleophiles = [a for a in mol.GetAtoms() if _waterlike_oxygen(a)]
    for si in mol.GetAtoms():
        if not _silicon(si):
            continue
        bridges = [leave for leave in si.GetNeighbors() if _protonated_bridge_oxygen(leave, si)]
        if not bridges:
            continue
        s = si.GetIdx()
        for nuc in nucleophiles:
            n = nuc.GetIdx()
            if n == s or mol.GetBondBetweenAtoms(s, n):
                continue
            yield {'rule_id': 'tetracoordinate_silicon_addition',
                'family': 'tetracoordinate silicon addition',
                'bond_changes': [(s, n, 1)],
                'charge_changes': [_charge_after(si, -1), _charge_after(nuc, 1)],
                'center': [s, n, bridges[0].GetIdx()], 'stereo_centers': [s],
                'note': 'addition to protonated siloxane; pentacoordinate silicon is an intermediate, geometry pending',
                'reference': SILICON_ACID_REFERENCE}


def _pentacoordinate_silicon_collapses(mol):
    """Cleave Si–O+ of a pentacoordinate silicon intermediate; the oxygen becomes neutral."""
    for si in mol.GetAtoms():
        if not _pentacoordinate_silicon(si):
            continue
        s = si.GetIdx()
        for leave in si.GetNeighbors():
            if not _protonated_bridge_oxygen(leave, si):
                continue
            l = leave.GetIdx()
            yield {'rule_id': 'pentacoordinate_silicon_ligand_departure',
                'family': 'pentacoordinate silicon ligand departure',
                'bond_changes': [(s, l, 0)],
                'charge_changes': [_charge_after(si, 1), _charge_after(leave, -1)],
                'center': [s, l], 'stereo_centers': [s],
                'note': 'cleavage of Si–O+ from a pentacoordinate silicon intermediate; geometry pending',
                'reference': SILICON_ACID_REFERENCE}


def _anionic_silicon_additions(mol, oxygen):
    """Anion adds to neutral siloxane silicon. Proton transfer stays a separate step."""
    nucleophiles = [a for a in mol.GetAtoms()
                    if _base_site(a, oxygen) and a.GetFormalCharge() == -1]
    for si in mol.GetAtoms():
        if not _silicon(si):
            continue
        leaving = [leave for leave in si.GetNeighbors() if _neutral_leaving_oxygen(leave, si)]
        if not leaving:
            continue
        s = si.GetIdx()
        for nuc in nucleophiles:
            n = nuc.GetIdx()
            if n == s or any(n == leave.GetIdx() for leave in leaving) or mol.GetBondBetweenAtoms(s, n):
                continue
            yield {'rule_id': 'tetracoordinate_silicon_addition',
                'family': 'tetracoordinate silicon addition',
                'bond_changes': [(s, n, 1)],
                'charge_changes': [_charge_after(si, -1), _charge_after(nuc, 1)],
                'center': [s, n, leaving[0].GetIdx()], 'stereo_centers': [s],
                'note': 'anionic addition to siloxane silicon; pentacoordinate silicon is an intermediate, geometry pending',
                'reference': SILICON_BASE_REFERENCE}


def _anionic_pentacoordinate_collapses(mol):
    """Expel a neutral oxygen ligand from an anionic pentacoordinate silicon intermediate."""
    for si in mol.GetAtoms():
        if not _pentacoordinate_silicon(si):
            continue
        s = si.GetIdx()
        for leave in si.GetNeighbors():
            if not _neutral_leaving_oxygen(leave, si):
                continue
            l = leave.GetIdx()
            yield {'rule_id': 'pentacoordinate_silicon_ligand_departure',
                'family': 'pentacoordinate silicon ligand departure',
                'bond_changes': [(s, l, 0)],
                'charge_changes': [_charge_after(si, 1), _charge_after(leave, -1)],
                'center': [s, l], 'stereo_centers': [s],
                'note': 'expulsion of leaving oxygen from an anionic pentacoordinate silicon intermediate; geometry pending',
                'reference': SILICON_BASE_REFERENCE}


def _waterlike_oxygen(atom):
    return (atom.GetSymbol() == 'O' and _closed(atom) and atom.GetFormalCharge() == 0
            and _sum_bonds(atom) == 2 and len(atom.GetNeighbors()) == 2
            and any(n.GetSymbol() == 'H' for n in atom.GetNeighbors()))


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
        # A sulfoxide already has S=O. Uncatalysed peroxide oxidation of that
        # sulfoxide is not an elementary step here; only sulfide + peroxide.
        if any(bond.GetBondTypeAsDouble() == 2 and bond.GetOtherAtom(sulfur).GetSymbol() == 'O'
               for bond in sulfur.GetBonds()):
            continue
        for transfer, leaving, h in _peroxide_donors(mol):
            a, b, hi = transfer.GetIdx(), leaving.GetIdx(), h.GetIdx()
            if s in (a, b, hi) or mol.GetBondBetweenAtoms(s, a) or mol.GetBondBetweenAtoms(b, hi):
                continue
            yield {'rule_id': 'sulfide_peroxide_oxygen_transfer',
                'family': 'sulfide peroxide oxygen transfer',
                'bond_changes': [(s, a, 2), (a, b, 0), (a, hi, 0), (b, hi, 1)],
                'charge_changes': [], 'center': [s, a, b, hi],
                'stereo_centers': [s],
                'note': 'peroxide oxygen transfer to a sulfide',
                'reference': SULFIDE_OXIDATION_REFERENCE,
                'evidence_grade': 'model_quantum_chemistry_partial'}


def _oxidizable_phosphite(atom):
    """Neutral closed-shell phosphite P(OR)3: three single bonds to oxygen."""
    if atom.GetSymbol() != 'P' or not _closed(atom) or atom.GetFormalCharge() != 0:
        return False
    bonds = list(atom.GetBonds())
    if len(bonds) != 3 or any(bond.GetBondTypeAsDouble() != 1 for bond in bonds):
        return False
    return all(bond.GetOtherAtom(atom).GetSymbol() == 'O' for bond in bonds)


def _phosphite_hydroperoxide_ion_pair(mol):
    for phosphorus in mol.GetAtoms():
        if not _oxidizable_phosphite(phosphorus):
            continue
        p = phosphorus.GetIdx()
        for transfer, leaving, h in _peroxide_donors(mol):
            a, b, hi = transfer.GetIdx(), leaving.GetIdx(), h.GetIdx()
            if p in (a, b, hi) or mol.GetBondBetweenAtoms(p, a) or mol.GetBondBetweenAtoms(b, hi):
                continue
            # Keep the hydroxyl H on the transferred oxygen; P gets +1, leaving O gets -1.
            yield {'rule_id': 'phosphite_hydroperoxide_ion_pair',
                'family': 'phosphite hydroperoxide ion pair',
                'bond_changes': [(p, a, 1), (a, b, 0)],
                'charge_changes': [(p, 1), (b, -1)], 'center': [p, a, b],
                'stereo_centers': [p],
                'note': 'phosphite attack on hydroperoxide hydroxyl oxygen to an ion pair',
                'reference': PHOSPHITE_OXIDATION_REFERENCE,
                'evidence_grade': 'model_quantum_chemistry_partial'}


def _hydroxyphosphonium(atom):
    if atom.GetSymbol() != 'P' or not _closed(atom) or atom.GetFormalCharge() != 1:
        return False
    bonds = list(atom.GetBonds())
    if len(bonds) != 4 or any(bond.GetBondTypeAsDouble() != 1 for bond in bonds):
        return False
    return True


def _hydroxyphosphonium_alkoxide_proton_transfer(mol):
    for phosphorus in mol.GetAtoms():
        if not _hydroxyphosphonium(phosphorus):
            continue
        p = phosphorus.GetIdx()
        oh_options = []
        for bond in phosphorus.GetBonds():
            oxygen = bond.GetOtherAtom(phosphorus)
            if (oxygen.GetSymbol() == 'O' and _closed(oxygen) and oxygen.GetFormalCharge() == 0
                    and bond.GetBondTypeAsDouble() == 1
                    and any(n.GetSymbol() == 'H' for n in oxygen.GetNeighbors())):
                oh_options.append(oxygen)
        if not oh_options:
            continue
        alkoxides = [atom for atom in mol.GetAtoms()
                     if atom.GetSymbol() == 'O' and _closed(atom)
                     and atom.GetFormalCharge() == -1
                     and atom.GetIdx() != p
                     and not mol.GetBondBetweenAtoms(p, atom.GetIdx())]
        for oh in oh_options:
            hi = [n for n in oh.GetNeighbors() if n.GetSymbol() == 'H'][0].GetIdx()
            o = oh.GetIdx()
            for alk in alkoxides:
                a = alk.GetIdx()
                if a in (p, o, hi) or mol.GetBondBetweenAtoms(a, hi):
                    continue
                yield {'rule_id': 'hydroxyphosphonium_alkoxide_proton_transfer',
                    'family': 'hydroxyphosphonium alkoxide proton transfer',
                    'bond_changes': [(p, o, 2), (o, hi, 0), (a, hi, 1)],
                    'charge_changes': [(p, 0), (a, 0)], 'center': [p, o, a, hi],
                    'stereo_centers': [p],
                    'note': 'proton transfer from hydroxyphosphonium to alkoxide',
                    'reference': PHOSPHITE_OXIDATION_REFERENCE,
                    'evidence_grade': 'model_quantum_chemistry_partial'}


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


def _templates(mol, oxygen, _owners, policy, *, typed_context=False):
    templates = [(mol, _protonated_siloxane_additions(mol), None),
                 (mol, _pentacoordinate_silicon_collapses(mol), None),
                 (mol, _anionic_silicon_additions(mol, oxygen), None),
                 (mol, _anionic_pentacoordinate_collapses(mol), None),
                 (mol, _sulfide_oxygen_transfer(mol), None),
                 (mol, _phosphite_hydroperoxide_ion_pair(mol), None),
                 (mol, _hydroxyphosphonium_alkoxide_proton_transfer(mol), None)]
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
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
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
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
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
