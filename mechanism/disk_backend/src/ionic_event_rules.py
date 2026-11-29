"""Local, atom-conserving acid/base and nucleophilic graph events.

All reactants and every explicit hydrogen require distinct positive atom maps.
The caller supplies real reactants (including water, acid and base), owns their
inventory, and controls electronic-state eligibility.  No implicit protons,
counterions, solvent stabilization, activation barriers or rates are added.

The templates are candidate elementary graph changes. In particular, a direct
intramolecular proton transfer, an E2 geometry, a carbonyl tetrahedral minimum
and their occurrence in a polymer are not established by generating the graph.
Only the participating closed-shell sites are edited; other radical sites can
remain unchanged. Triplet oxygen is not a lone-pair nucleophile in this module.
"""
from collections import Counter
from itertools import product

from rdkit import Chem
from .acid_base_reference import proton_transfer_reference
from .stereo_policy import apply_bond_stereo_edits, stereo_edits_for


RULE_VERSION = 'ionic_local_events_v9'
# Azofra, Alkorta, Elguero, and Toro-Labbé located B3LYP transition states for
# acid-catalyzed addition of methanol to formaldehyde, including the structures
# of those transition states. That saddle point is the reverse of C–O
# heterolysis of the protonated hemiacetal. Cordes and Bull review the
# experimental specific-acid cleavage of acetals, ketals and ortho esters.
ACETAL_DOIS = ('10.1021/jp304495f', '10.1021/cr60291a004')
ACETAL_SCOPE = ('B3LYP transition-state structures for acid-catalyzed addition of methanol '
                'to formaldehyde (Azofra, Alkorta, Elguero, and Toro-Labbé). The same saddle '
                'point is C–O heterolysis of the protonated hemiacetal in the reverse '
                'direction. Cordes and Bull review the experimental cleavage of a protonated '
                'acetal or hemiacetal to an oxocarbenium ion plus an alcohol or water. '
                'Protonation and later deprotonation of the oxocarbenium are separate '
                'proton transfers.')
HETERO = {'N', 'O', 'S'}
HALOGEN = {'F', 'Cl', 'Br'}
BASE_ATOMS = HETERO | HALOGEN
CONSERVATION_NOTE = ('Local graph candidate; proton transfer, ion separation, '
                     'reaction geometry, transition state and environmental '
                     'energetics require independent evidence.')


def _is_neutral_dioxygen(mol, fragment):
    """Mask only neutral O2; oxygen ions are distinct reactive species.

    Total charge, rather than each atom's formal charge, also excludes a
    charge-separated Lewis drawing of neutral O2.  The graph does not by
    itself select a singlet/triplet state or imply that O2 has lone pairs
    available as an ordinary nucleophile.
    """
    return (len(fragment) == 2
            and all(mol.GetAtomWithIdx(i).GetSymbol() == 'O' for i in fragment)
            and mol.GetBondBetweenAtoms(*fragment) is not None
            and sum(mol.GetAtomWithIdx(i).GetFormalCharge() for i in fragment) == 0)


def _parse_reactants(reactants):
    """Keep atom order equal to source_atom_maps and reject ambiguous maps."""
    if isinstance(reactants, str):
        raise TypeError('Pass an iterable of individual mapped reactant SMILES')
    reactants = tuple(reactants)
    if not reactants:
        raise ValueError('At least one reactant is required')
    params = Chem.SmilesParserParams()
    params.removeHs = False
    mols = []
    for graph in reactants:
        mol = Chem.MolFromSmiles(graph, params)
        if mol is None:
            raise ValueError('Invalid mapped reactant: ' + str(graph))
        mol = Chem.AddHs(mol)
        if len(Chem.GetMolFrags(mol)) != 1:
            raise ValueError('Each reactant must be one connected species')
        mols.append(mol)
    owners = [owner for owner, mol in enumerate(mols) for _ in mol.GetAtoms()]
    joined = mols[0]
    for mol in mols[1:]:
        joined = Chem.CombineMols(joined, mol)
    maps = [a.GetAtomMapNum() for a in joined.GetAtoms()]
    if any(n <= 0 for n in maps) or len(set(maps)) != len(maps):
        raise ValueError('Every atom, including H, requires a unique positive map')
    # A triplet O2 graph is sometimes drawn as ordinary O=O. A graph alone
    # does not grant it a closed-shell lone-pair reaction channel.
    oxygen = set()
    for frag in Chem.GetMolFrags(joined, asMols=False):
        if _is_neutral_dioxygen(joined, frag):
            oxygen.update(frag)
    return reactants, joined, oxygen, owners


def _sum_bonds(atom):
    return sum(b.GetBondTypeAsDouble() for b in atom.GetBonds())


def _acid_site(atom):
    """Only explicit N/O/S-H and hydrogen halide donors, with closed sites."""
    element = atom.GetSymbol()
    q = atom.GetFormalCharge()
    if element not in BASE_ATOMS or atom.GetNumRadicalElectrons() or q not in (0, 1):
        return False
    if not any(n.GetSymbol() == 'H' and not n.GetFormalCharge() and not n.GetNumRadicalElectrons()
               and atom.GetOwningMol().GetBondBetweenAtoms(atom.GetIdx(), n.GetIdx()).GetBondTypeAsDouble() == 1
               for n in atom.GetNeighbors()):
        return False
    if element in HALOGEN:
        return q == 0 and atom.GetDegree() == 1
    if atom.GetIsAromatic():
        return element in ('N', 'O', 'S')
    val = _sum_bonds(atom)
    return (element == 'O' and val == 2 + q or
            element == 'N' and val == 3 + q or
            element == 'S' and val == 2 + q)


def _base_site(atom, oxygen_indices):
    """Valence-restricted lone-pair donors; electron affinity is not assumed."""
    element, q = atom.GetSymbol(), atom.GetFormalCharge()
    if (atom.GetIdx() in oxygen_indices or element not in BASE_ATOMS or
            atom.GetNumRadicalElectrons() or q not in (-1, 0)):
        return False
    if element in HALOGEN:
        return q == -1 and atom.GetDegree() == 0
    if atom.GetIsAromatic():
        # [nH] has its lone pair in the aromatic system; pyridine-like n and
        # valid aromatic anions remain possible proton/atom acceptors.
        return element == 'N' and not any(n.GetSymbol() == 'H' for n in atom.GetNeighbors())
    val = _sum_bonds(atom)
    return (element == 'O' and val == 2 + q or
            element == 'N' and val == 3 + q or
            element == 'S' and val == 2 + q)


def _organic_leaving_site(atom, center):
    """Common halide, protonated heteroatom or acyl/sulfonyl O leaving sites."""
    e, q = atom.GetSymbol(), atom.GetFormalCharge()
    if atom.GetNumRadicalElectrons():
        return False
    bond = atom.GetOwningMol().GetBondBetweenAtoms(atom.GetIdx(), center.GetIdx())
    if not bond or bond.GetBondTypeAsDouble() != 1:
        return False
    if e in HALOGEN:
        return q == 0 and atom.GetDegree() == 1
    if e not in HETERO or atom.GetIsAromatic():
        return False
    if q == 1:
        return ((e == 'O' and _sum_bonds(atom) == 3) or
                (e == 'N' and _sum_bonds(atom) == 4) or
                (e == 'S' and _sum_bonds(atom) == 3))
    if e != 'O' or q != 0 or _sum_bonds(atom) != 2:
        return False
    for neighbor in atom.GetNeighbors():
        if neighbor.GetIdx() == center.GetIdx():
            continue
        if neighbor.GetSymbol() not in ('C', 'S'):
            continue
        if any(b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(neighbor).GetSymbol() == 'O'
               for b in neighbor.GetBonds()):
            return True
    return False


def _tetra_leaving_site(atom, center):
    """Heteroatom leaving C during carbonyl formation, not a bare H or C.

    Neutral nitrogen is included so an anionic tetrahedral intermediate can
    expel an amide, carbamate or urea anion. That is the same collapse as
    alkoxide departure, not a named-polymer shortcut. Protonated nitrogen
    remains the acid-catalyzed leaving group.
    """
    e, q = atom.GetSymbol(), atom.GetFormalCharge()
    if atom.GetNumRadicalElectrons() or atom.GetIsAromatic():
        return False
    bond = atom.GetOwningMol().GetBondBetweenAtoms(atom.GetIdx(), center.GetIdx())
    if not bond or bond.GetBondTypeAsDouble() != 1:
        return False
    if e in HALOGEN:
        return q == 0 and atom.GetDegree() == 1
    if e not in HETERO or q not in (0, 1):
        return False
    val = _sum_bonds(atom)
    return (e == 'O' and val == 2 + q or e == 'N' and val == 3 + q or
            e == 'S' and val == 2 + q)


def _bond_order(mol, a, b):
    bond = mol.GetBondBetweenAtoms(a, b)
    if bond is None:
        return 0
    value = bond.GetBondTypeAsDouble()
    if value not in (1, 2, 3):
        raise ValueError('An edited bond cannot be aromatic')
    return int(value)


def _inventory(mol):
    return Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum()) for a in mol.GetAtoms())


def _event(reactants, source, *, rule_id, family, bond_changes, charge_changes,
           center, note, policy, stereo_centers=(), proton_transfer_assessment=None,
           substitution_readiness=None, evidence=None, elementary_status=None):
    """Apply a local edit, reject invalid valence, and build a replayable edge."""
    rw = Chem.RWMol(source)
    maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
    physical = []
    for i, j, after in bond_changes:
        before = _bond_order(source, i, j)
        if before == after:
            raise ValueError('No-op bond change')
        physical.append({'atoms': [i, j], 'atom_maps': [maps[i], maps[j]],
                         'before': before, 'after': after})
    # Stereochemistry on *any* edited atom can become undefined, including
    # a chiral leaving group.  Derive changes from the original graph before
    # removing bonds so RDKit cannot silently erase the source information.
    stereo = stereo_edits_for(source, physical)
    present = {e['atom'] for e in stereo['stereo_edits']}
    for i in stereo_centers:
        atom = source.GetAtomWithIdx(i)
        if i not in present and atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
            stereo['stereo_edits'].append({'atom':i, 'map':maps[i],
                'before':str(atom.GetChiralTag()), 'after':'CHI_UNSPECIFIED',
                'reason':'reactive stereocenter; product assignment pending'})
    apply_bond_stereo_edits(rw, stereo)
    for edit in stereo['stereo_edits']:
        rw.GetAtomWithIdx(edit['atom']).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    for i, j, after in bond_changes:
        if rw.GetBondBetweenAtoms(i, j):
            rw.RemoveBond(i, j)
        if after:
            rw.AddBond(i, j, {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE,
                              3: Chem.BondType.TRIPLE}[after])
    charge_edits = []
    for i, after in charge_changes:
        atom = rw.GetAtomWithIdx(i)
        before = source.GetAtomWithIdx(i).GetFormalCharge()
        if before == after:
            raise ValueError('No-op charge change')
        atom.SetFormalCharge(after)
        charge_edits.append({'atom': i, 'source_index': i, 'map': maps[i],
                             'before': before, 'after': after})
    try:
        mol = rw.GetMol()
        Chem.SanitizeMol(mol)
        if _inventory(mol) != _inventory(source):
            raise AssertionError('Atom or isotope identity changed')
        before_q = sum(a.GetFormalCharge() for a in source.GetAtoms())
        after_q = sum(a.GetFormalCharge() for a in mol.GetAtoms())
        if before_q != after_q:
            raise AssertionError('Total charge changed')
        if any(a.GetNumRadicalElectrons() != source.GetAtomWithIdx(a.GetIdx()).GetNumRadicalElectrons()
               for a in mol.GetAtoms()):
            return None
        for component in Chem.GetMolFrags(mol, asMols=False):
            if sum(mol.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in component) > 2:
                return None
        from .photochemical_event_rules import complete_ordinary_spec, apply_spec
        completed=complete_ordinary_spec(source,{'physical_edits':physical,
            'charge_edits':charge_edits,'radical_edits':[],**stereo})
        mol=apply_spec(source,completed);Chem.SanitizeMol(mol)
        physical=completed['physical_edits'];charge_edits=completed['charge_edits']
        for edit in physical:edit['atom_maps']=[maps[i] for i in edit['atoms']]
        stereo={k:completed.get(k,[]) for k in ('stereo_edits','stereo_bond_edits','stereo_direction_edits')}
        # The shared validator enforces the declared element/ionic policy;
        # rejected states are rule inapplicability, not a new species.
        from .chemical_state import validate_molecule, ChemicalStateError
        try:
            validate_molecule(mol, policy=policy)
        except ChemicalStateError:
            return None
    except (ValueError, RuntimeError):
        return None
    parts = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=True)
    products = tuple(sorted(Chem.MolToSmiles(p, canonical=True, isomericSmiles=True)
                            for p in parts))
    subtype = tuple(sorted(f"{'-'.join(sorted((source.GetAtomWithIdx(e['atoms'][0]).GetSymbol(), source.GetAtomWithIdx(e['atoms'][1]).GetSymbol())))}:{e['before']}>{e['after']}"
                           for e in physical))
    return {'rule_id': rule_id, 'rule_version': RULE_VERSION, 'family': family,
            'event_kind': 'chemical_reaction', 'physical_event': True,
            'proton_transfer_assessment': proton_transfer_assessment,
            'substitution_readiness':substitution_readiness,
            'reactants': tuple(reactants), 'products': products,
            'source_atom_maps': maps,
            'source_atom_isotopes': [a.GetIsotope() for a in source.GetAtoms()],
            'physical_edits': physical, 'edits': physical,
            'charge_edits': charge_edits, 'radical_edits': completed['radical_edits'],
            'ordinary_pairing_adjustments':completed.get('ordinary_pairing_adjustments',[]),
            'electron_edits': [{'kind': 'formal_charge', **entry} for entry in charge_edits],
            'electronic_representation_edits': [], 'resonance_edits': [],
            **stereo, 'event_center_atom_indices': sorted(set(center)),
            'reaction_subtype': subtype, 'photons': 0,
            'event_operations': ['bond_order_change' if e['before'] and e['after']
                                 else 'bond_cleavage' if e['before'] else 'bond_formation'
                                 for e in physical],
            'total_charge_before': before_q, 'total_charge_after': after_q,
            'geometry_unverified': True, 'spin_validated': False,
            'elementary_status': elementary_status or ('local candidate; ' + note),
            'evidence': evidence or {'grade': 'pending', 'scope': CONSERVATION_NOTE},
            'energy': {'dH_bond_kJ_mol': None, 'dH_state_aware_kJ_mol': None,
                       'state_energy_status': 'pending',
                       'state_energy_pending_reason': 'No compatible ionic thermochemistry supplied',
                       'interpretation': 'Neutral homolytic average BDEs do not define this ionic event'}}


def _fragment_index(mol):
    mapping = {}
    for index, component in enumerate(Chem.GetMolFrags(mol)):
        for atom in component:
            mapping[atom] = index
    return mapping


def _ordered_ring(mol, ringset):
    start = min(ringset)
    order = [start]
    previous = None
    while len(order) < len(ringset):
        nxt = None
        for bond in mol.GetAtomWithIdx(order[-1]).GetBonds():
            other = bond.GetOtherAtomIdx(order[-1])
            if other in ringset and other != previous and other not in order:
                nxt = other
                break
        if nxt is None:
            return None
        previous = order[-1]
        order.append(nxt)
    return order


def _dienone_records(mol):
    """Cyclohexadienones, including the O-protonated carbonyl."""
    records = []
    for ring in Chem.GetSymmSSSR(mol):
        if len(ring) != 6 or any(mol.GetAtomWithIdx(i).GetSymbol() != 'C' for i in ring):
            continue
        ringset = set(ring)
        ordered = _ordered_ring(mol, ringset)
        if ordered is None:
            continue
        doubles = sum(1 for index, atom in enumerate(ordered)
                      if mol.GetBondBetweenAtoms(atom, ordered[(index + 1) % 6]).GetBondTypeAsDouble() == 2)
        if doubles != 2:
            continue
        carbonyls = []
        for index in ordered:
            atom = mol.GetAtomWithIdx(index)
            for bond in atom.GetBonds():
                other = bond.GetOtherAtom(atom)
                if other.GetIdx() in ringset or other.GetSymbol() != 'O' or other.GetNumRadicalElectrons():
                    continue
                heavies = [neighbor.GetIdx() for neighbor in other.GetNeighbors() if neighbor.GetSymbol() != 'H']
                if (bond.GetBondTypeAsDouble() == 2 and heavies == [atom.GetIdx()]
                        and other.GetFormalCharge() in (0, 1)):
                    carbonyls.append(other)
        if len(carbonyls) != 1:
            continue
        oxygen = carbonyls[0]
        carbonyl_carbon = next(neighbor.GetIdx() for neighbor in oxygen.GetNeighbors()
                               if neighbor.GetSymbol() != 'H')
        sp3 = []
        for index in ordered:
            if index == carbonyl_carbon:
                continue
            atom = mol.GetAtomWithIdx(index)
            if atom.GetFormalCharge() or atom.GetNumRadicalElectrons() or atom.GetIsAromatic():
                continue
            ring_bonds = [bond for bond in atom.GetBonds() if bond.GetOtherAtomIdx(atom.GetIdx()) in ringset]
            if len(ring_bonds) != 2 or any(bond.GetBondTypeAsDouble() != 1 for bond in ring_bonds):
                continue
            hydrogens = [neighbor.GetIdx() for neighbor in atom.GetNeighbors()
                         if neighbor.GetSymbol() == 'H' and not neighbor.GetFormalCharge()
                         and not neighbor.GetNumRadicalElectrons()]
            if hydrogens:
                sp3.append((index, hydrogens[0]))
        if len(sp3) != 1:
            continue
        records.append({'ring': ordered, 'carbonyl_c': carbonyl_carbon, 'oxygen': oxygen.GetIdx(),
                        'protonated': oxygen.GetFormalCharge() == 1, 'sp3': sp3[0][0],
                        'hydrogen': sp3[0][1]})
    return records


def _dienone_carbonyl_oxygen(atom):
    mol = atom.GetOwningMol()
    return any(record['oxygen'] == atom.GetIdx() and not record['protonated']
               for record in _dienone_records(mol))


def _explicit_protic_oxygen(atom):
    """Water, an alcohol or a phenol. The partner must be a real molecule."""
    if atom.GetSymbol() != 'O' or atom.GetFormalCharge() or atom.GetNumRadicalElectrons():
        return False
    hydrogens = [neighbor for neighbor in atom.GetNeighbors() if neighbor.GetSymbol() == 'H']
    if not hydrogens:
        return False
    heavies = [neighbor for neighbor in atom.GetNeighbors() if neighbor.GetSymbol() != 'H']
    if not heavies:
        return len(hydrogens) == 2
    return len(heavies) == 1 and heavies[0].GetSymbol() == 'C'


def _phenolate_oxygen(atom):
    if (atom.GetSymbol() != 'O' or not atom.GetIsAromatic() or atom.GetFormalCharge() != -1
            or atom.GetNumRadicalElectrons()):
        return False
    heavies = [neighbor for neighbor in atom.GetNeighbors() if neighbor.GetSymbol() != 'H']
    return len(heavies) == 1 and heavies[0].GetSymbol() == 'C'


def _medium_base(atom):
    """An external protic base or an O/N anion. A ketone carbonyl is not enough."""
    if atom.GetNumRadicalElectrons():
        return False
    if not (_base_site(atom, set()) or _phenolate_oxygen(atom)):
        return False
    if atom.GetFormalCharge() == -1:
        return atom.GetSymbol() in ('O', 'N')
    return any(neighbor.GetSymbol() == 'H' for neighbor in atom.GetNeighbors())


def _phenol_bond_orders(mol, record, pattern):
    ordered = record['ring']
    start = ordered.index(record['carbonyl_c'])
    ordered = ordered[start:] + ordered[:start]
    changes = []
    for index, order in enumerate(pattern):
        left, right = ordered[index], ordered[(index + 1) % 6]
        current = mol.GetBondBetweenAtoms(left, right).GetBondTypeAsDouble()
        if current != order:
            changes.append((left, right, order))
    carbonyl = mol.GetBondBetweenAtoms(record['carbonyl_c'], record['oxygen']).GetBondTypeAsDouble()
    if carbonyl != 1:
        changes.append((record['carbonyl_c'], record['oxygen'], 1))
    return changes


def _dienone_ch_transfers(mol):
    """External base removes the sp3 ring hydrogen; the ring pi bonds follow it."""
    fragments = _fragment_index(mol)
    bases = [atom for atom in mol.GetAtoms() if _medium_base(atom)]
    for record in _dienone_records(mol):
        oxygen = mol.GetAtomWithIdx(record['oxygen'])
        if oxygen.GetFormalCharge() not in (0, 1):
            continue
        for base in bases:
            if fragments[base.GetIdx()] == fragments[record['oxygen']]:
                continue
            for pattern in ((2, 1, 2, 1, 2, 1),):
                bond_changes = _phenol_bond_orders(mol, record, pattern)
                bond_changes.append((record['sp3'], record['hydrogen'], 0))
                bond_changes.append((base.GetIdx(), record['hydrogen'], 1))
                oxygen_charge = -1 if oxygen.GetFormalCharge() == 0 else 0
                yield {'rule_id': 'proton_transfer_dienone_ch', 'family': 'proton transfer',
                       'bond_changes': bond_changes,
                       'charge_changes': [(record['oxygen'], oxygen_charge),
                                          (base.GetIdx(), base.GetFormalCharge() + 1)],
                       'center': [record['sp3'], record['hydrogen'], base.GetIdx(), record['oxygen']],
                       'note': ('cyclohexadienone C–H deprotonation by an external base; '
                                'the ring pi bonds follow the proton'),
                       'elementary_status': ('elementary proton transfer; cyclohexadienone C–H '
                                              'deprotonation with the ring pi bonds following the proton'),
                       'evidence': {'grade': 'structural_template',
                                    'scope': ('One proton leaves the sp3 carbon of a cyclohexadienone '
                                              'for a different molecule. The ring pi bonds follow that '
                                              'proton. Not an intramolecular hydrogen shift.')}}


def _proton_transfers(mol, oxygen):
    donors = [a for a in mol.GetAtoms() if _acid_site(a)]
    acceptors = [a for a in mol.GetAtoms() if _base_site(a, oxygen) or _phenolate_oxygen(a)]
    for donor, acceptor in product(donors, acceptors):
        d, a = donor.GetIdx(), acceptor.GetIdx()
        if d == a:
            continue
        reference = proton_transfer_reference(donor, acceptor)
        if donor.GetFormalCharge() == acceptor.GetFormalCharge() == 0:
            neutral_acid = donor.GetSymbol() in HALOGEN or (
                donor.GetSymbol() == 'O' and any(n.GetSymbol() in ('C', 'S') and any(
                    b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(n).GetSymbol() == 'O'
                    for b in n.GetBonds()) for n in donor.GetNeighbors()))
            # Explicit, referenced acid-base pairs such as H2O + NH3 may
            # form separated ions.  Keep the pKa direction on the event so
            # an unfavorable equilibrium is never mistaken for zero cost.
            referenced_pair = reference['donor'] and reference['acceptor_conjugate_acid']
            # Water, an alcohol or a phenol may protonate a cyclohexadienone
            # carbonyl. The two molecules are both real inventory.
            medium_dienone = (_explicit_protic_oxygen(donor) and _dienone_carbonyl_oxygen(acceptor)
                              and _fragment_index(mol)[d] != _fragment_index(mol)[a])
            if not neutral_acid and not referenced_pair and not medium_dienone:
                continue
        for h in donor.GetNeighbors():
            if h.GetSymbol() != 'H' or h.GetFormalCharge() or h.GetNumRadicalElectrons():
                continue
            hi = h.GetIdx()
            if _bond_order(mol, d, hi) != 1 or mol.GetBondBetweenAtoms(a, hi):
                continue
            yield {'rule_id': 'proton_transfer_hetero', 'family': 'proton transfer',
                   'bond_changes': [(d, hi, 0), (a, hi, 1)],
                   'charge_changes': [(d, donor.GetFormalCharge() - 1),
                                      (a, acceptor.GetFormalCharge() + 1)],
                   'center': [d, hi, a],
                   'proton_transfer_assessment': reference,
                   'note': 'proton transfer, not H-atom abstraction; a single H+ shift with no ring-size cutoff'}


def _carbonyl_additions(mol, oxygen):
    nucleophiles = [a for a in mol.GetAtoms() if _base_site(a, oxygen)]
    nucleophiles = [a for a in nucleophiles if a.GetFormalCharge() < 0 or not (
        a.GetSymbol() == 'O' and not any(n.GetSymbol() == 'H' for n in a.GetNeighbors()) or
        a.GetSymbol() == 'N' and any(n.GetSymbol() == 'C' and any(
            b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(n).GetSymbol() == 'O'
            for b in n.GetBonds()) for n in a.GetNeighbors()))]
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 2:
            continue
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if {a.GetSymbol(), b.GetSymbol()} != {'C', 'O'}:
            continue
        carbon, oxo = (a, b) if a.GetSymbol() == 'C' else (b, a)
        if (carbon.GetFormalCharge() or carbon.GetNumRadicalElectrons() or
                carbon.GetIsAromatic() or oxo.GetFormalCharge() not in (0, 1) or
                oxo.GetNumRadicalElectrons()):
            continue
        c, o = carbon.GetIdx(), oxo.GetIdx()
        for nuc in nucleophiles:
            n = nuc.GetIdx()
            if n in (c, o) or mol.GetBondBetweenAtoms(c, n):
                continue
            path = Chem.GetShortestPath(mol, c, n)
            if path and len(path) < 5:
                continue
            # Water or alcohol adding to C=O+ is one sub-case. Anion addition
            # to the same carbon keeps the ordinary nucleophile gate.
            oxocarbenium = (oxo.GetFormalCharge() == 1 and nuc.GetSymbol() == 'O'
                            and nuc.GetFormalCharge() == 0
                            and any(atom.GetSymbol() == 'H' and not atom.GetFormalCharge()
                                    for atom in nuc.GetNeighbors()))
            event = {'rule_id': 'nucleophilic_carbonyl_addition',
                     'family': 'nucleophilic carbonyl addition',
                     'bond_changes': [(c, o, 1), (c, n, 1)],
                     'charge_changes': [(o, oxo.GetFormalCharge() - 1),
                                        (n, nuc.GetFormalCharge() + 1)],
                     'center': [c, o, n],
                     'note': 'tetrahedral product and spin surface are provisional',
                     'stereo_centers': [c]}
            if oxocarbenium:
                event.update(note='water or alcohol addition to an oxocarbenium ion',
                             elementary_status='elementary addition; the reverse is protonated acetal C–O heterolysis',
                             evidence={'grade': 'model_experiment_and_quantum',
                                       'doi': list(ACETAL_DOIS), 'scope': ACETAL_SCOPE})
            yield event


def _stabilized_hetero_leaving(atom, center):
    """Local conjugation exception for anionic O/S departure; not a pKa model."""
    for neighbor in atom.GetNeighbors():
        if neighbor.GetIdx() == center.GetIdx():
            continue
        if neighbor.GetIsAromatic():
            return True
        if neighbor.GetSymbol() in ('C', 'S', 'P') and any(
                b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(neighbor).GetSymbol() == 'O'
                for b in neighbor.GetBonds()):
            return True
    return False


def _carbonyl_eliminations(mol):
    for center in mol.GetAtoms():
        if (center.GetSymbol() != 'C' or center.GetIsAromatic() or center.GetFormalCharge() or
                center.GetNumRadicalElectrons() or _sum_bonds(center) != 4 or
                any(b.GetBondTypeAsDouble() != 1 for b in center.GetBonds())):
            continue
        neighbors = list(center.GetNeighbors())
        anionic_oxo = [a for a in neighbors if a.GetSymbol() == 'O' and
                       a.GetFormalCharge() == -1 and not a.GetNumRadicalElectrons()]
        for oxo in neighbors:
            # Prefer the existing oxyanion collapse. A neutral OH collapse in
            # its presence merely draws the same acid as C(O-)=OH+.
            if anionic_oxo and oxo not in anionic_oxo:
                continue

            if (oxo.GetSymbol() != 'O' or oxo.GetIsAromatic() or
                    oxo.GetNumRadicalElectrons() or oxo.GetFormalCharge() not in (-1, 0) or
                    _sum_bonds(oxo) != 2 + oxo.GetFormalCharge()):
                continue
            for leave in neighbors:
                if leave.GetIdx() == oxo.GetIdx() or not _tetra_leaving_site(leave, center):
                    continue
                # Unassisted departure of a poor O/S/N leaving group is not
                # granted merely by formal valence. Keep ordinary anionic
                # tetrahedral collapse (base hydrolysis and alcoholysis),
                # protonated departure, and locally conjugated candidates.
                # An oxonium or ammonium elsewhere at this center must first
                # be handled by explicit proton transfer.
                if (leave.GetSymbol() in ('O', 'S', 'N') and leave.GetFormalCharge() == 0 and
                        not _stabilized_hetero_leaving(leave, center) and
                        (oxo.GetFormalCharge() != -1 or
                         any(a.GetFormalCharge() > 0 for a in neighbors))):
                    continue
                c, o, x = center.GetIdx(), oxo.GetIdx(), leave.GetIdx()
                # Protonated acetal, hemiacetal, or the ether oxygen of an acetal.
                # The protonated oxygen leaves as the alcohol or water, and the
                # remaining oxygen becomes the oxocarbenium C=O+. A hemiacetal
                # end thereby releases protonated formaldehyde; the existing
                # proton transfer deprotonates it. Ester collapse that still
                # has an oxyanion keeps the generic tetrahedral rule.
                acetal = (not anionic_oxo and leave.GetSymbol() == 'O' and leave.GetFormalCharge() == 1
                          and oxo.GetFormalCharge() == 0 and oxo.GetSymbol() == 'O'
                          and sum(atom.GetSymbol() == 'O' for atom in neighbors) >= 2
                          and any(atom.GetSymbol() == 'H' and not atom.GetFormalCharge()
                                  for atom in leave.GetNeighbors()))
                event = {'rule_id': 'carbonyl_forming_elimination',
                         'family': 'carbonyl-forming elimination',
                         'bond_changes': [(c, o, 2), (c, x, 0)],
                         'charge_changes': [(o, oxo.GetFormalCharge() + 1),
                                            (x, leave.GetFormalCharge() - 1)],
                         'center': [c, o, x],
                         'note': 'leaving-group viability and tetrahedral minimum are provisional',
                         'stereo_centers': [c]}
                if acetal:
                    event.update(note='protonated acetal or hemiacetal C–O heterolysis to an oxocarbenium ion',
                                 elementary_status=('elementary C–O heterolysis; protonation and oxocarbenium '
                                                    'deprotonation are separate proton transfers'),
                                 evidence={'grade': 'model_experiment_and_quantum',
                                           'doi': list(ACETAL_DOIS), 'scope': ACETAL_SCOPE})
                yield event


def _saturated_carbon(atom):
    return (atom.GetSymbol() == 'C' and not atom.GetIsAromatic() and
            not atom.GetFormalCharge() and not atom.GetNumRadicalElectrons() and
            _sum_bonds(atom) == 4 and all(b.GetBondTypeAsDouble() == 1 for b in atom.GetBonds()))


def _sn2_readiness(nucleophile, leaving, center):
    """Local donor/leaving-group compatibility, not a barrier prediction.

    A permitted ion pair is not sufficient reaction evidence. Neutral donors
    do not generically eject carboxylate from an unactivated ester. Anionic
    donors, explicit local acid activation, and the existing halide/sulfonate
    families retain their channels. No polymer identity or target is inspected.
    """
    if nucleophile.GetFormalCharge()<0:
        return {'basis':'anionic_nucleophile','activation':'supplied_or_explicitly_generated_ion'}
    if leaving.GetFormalCharge()>0:
        return {'basis':'activated_leaving_site','activation':'explicit_positive_leaving_atom'}
    if leaving.GetSymbol() in HALOGEN:
        return {'basis':'halide_leaving_group','activation':'existing_halide_template; substrate barrier pending'}
    # Protonation at an adjacent acyl oxo also activates the departing group;
    # the existing acid Lewis service can close its product without moving H.
    for neighbour in leaving.GetNeighbors():
        if neighbour.GetIdx()==center.GetIdx():continue
        oxo=[bond.GetOtherAtom(neighbour) for bond in neighbour.GetBonds()
             if bond.GetBondTypeAsDouble()==2 and bond.GetOtherAtom(neighbour).GetSymbol()=='O']
        if neighbour.GetSymbol()=='C' and any(o.GetFormalCharge()>0 and
                any(h.GetSymbol()=='H' for h in o.GetNeighbors()) for o in oxo):
            return {'basis':'activated_leaving_group','activation':'explicit_protonated_acyl_oxo'}
        if neighbour.GetSymbol()=='S' and len(oxo)>=2:
            return {'basis':'sulfonate_leaving_group','activation':'local_sulfonyl_stabilization; substrate barrier pending'}
    return None


def _substitutions(mol, oxygen):
    nucleophiles = [a for a in mol.GetAtoms() if _base_site(a, oxygen)]
    for center in mol.GetAtoms():
        if not _saturated_carbon(center):
            continue
        c = center.GetIdx()
        # SN2 is not a general exchange rule for tetrahedral acyl adducts,
        # acetals/orthoesters, or tertiary carbon centers.
        neighbors = list(center.GetNeighbors())
        if (sum(a.GetSymbol() == 'C' for a in neighbors) >= 3 or
                sum(a.GetSymbol() in HETERO for a in neighbors) >= 3):
            continue
        for leave in neighbors:
            if not _organic_leaving_site(leave, center):
                continue
            x = leave.GetIdx()
            for nuc in nucleophiles:
                n = nuc.GetIdx()
                if n in (c, x) or mol.GetBondBetweenAtoms(c, n):
                    continue
                readiness=_sn2_readiness(nuc,leave,center)
                if readiness is None:continue
                if leave.GetFormalCharge() == 0 and leave.GetSymbol() not in HALOGEN and nuc.GetFormalCharge() == 0:
                    if nuc.GetSymbol() == 'O' and not any(a.GetSymbol() == 'H' for a in nuc.GetNeighbors()):
                        continue
                    if nuc.GetSymbol() == 'N' and any(a.GetSymbol() == 'C' and any(
                            b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(a).GetSymbol() == 'O'
                            for b in a.GetBonds()) for a in nuc.GetNeighbors()):
                        continue
                yield {'rule_id': 'sp3_nucleophilic_substitution',
                       'family': 'nucleophilic substitution',
                       'substitution_readiness':readiness,
                       'bond_changes': [(c, x, 0), (c, n, 1)],
                       'charge_changes': [(x, leave.GetFormalCharge() - 1),
                                          (n, nuc.GetFormalCharge() + 1)],
                       'center': [c, x, n],
                       'note': 'SN2 candidate; steric access and inversion geometry are unverified',
                       'stereo_centers': [c]}


def _e2_eliminations(mol, oxygen):
    bases = [a for a in mol.GetAtoms() if _base_site(a, oxygen)]
    for alpha in mol.GetAtoms():
        if not _saturated_carbon(alpha):
            continue
        a = alpha.GetIdx()
        for leave in alpha.GetNeighbors():
            if not _organic_leaving_site(leave, alpha):
                continue
            x = leave.GetIdx()
            for beta in alpha.GetNeighbors():
                b = beta.GetIdx()
                if b == x or not _saturated_carbon(beta):
                    continue
                for h in beta.GetNeighbors():
                    hi = h.GetIdx()
                    if h.GetSymbol() != 'H' or h.GetFormalCharge() or h.GetNumRadicalElectrons():
                        continue
                    if _bond_order(mol, b, hi) != 1:
                        continue
                    for base in bases:
                        if leave.GetFormalCharge() == 0:
                            strong = base.GetFormalCharge() == -1 and base.GetSymbol() in HETERO
                            amine = base.GetSymbol() == 'N' and base.GetFormalCharge() == 0 and not any(
                                a.GetSymbol() == 'C' and any(b.GetBondTypeAsDouble() == 2 and
                                b.GetOtherAtom(a).GetSymbol() == 'O' for b in a.GetBonds()) for a in base.GetNeighbors())
                            if not (strong or amine):
                                continue
                        n = base.GetIdx()
                        if n in (a, b, x, hi) or mol.GetBondBetweenAtoms(n, hi):
                            continue
                        yield {'rule_id': 'beta_elimination_e2', 'family': 'E2 elimination',
                               'bond_changes': [(a, x, 0), (b, hi, 0), (a, b, 2), (n, hi, 1)],
                               'charge_changes': [(x, leave.GetFormalCharge() - 1),
                                                  (n, base.GetFormalCharge() + 1)],
                               'center': [a, b, x, hi, n],
                               'note': 'concerted E2 candidate; anti geometry and alkene E/Z are unverified',
                               'stereo_centers': [a, b]}


_HYDRIDE_EVIDENCE = {
    'grade': 'model_quantum_chemistry',
    'doi': ['10.1016/j.apcata.2007.07.043'],
    'scope': ('Hydride moves from a tertiary C–H to a carbenium carbon. The '
              'donor carbon becomes the cation and the acceptor carbon is '
              'neutralized. A metal-free six-centre Meerwein–Ponndorf–Verley '
              'shift is not emitted; the located six-centre transition states '
              'include a Lewis acid in the ring.'),
}


def _tertiary_hydride_donor(atom):
    """Saturated tertiary carbon with exactly one hydrogen and no heteroatom."""
    if (atom.GetSymbol() != 'C' or atom.GetFormalCharge() or atom.GetNumRadicalElectrons()
            or atom.GetIsAromatic()):
        return False
    if any(bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds()):
        return False
    hydrogens = [neighbor for neighbor in atom.GetNeighbors()
                 if neighbor.GetSymbol() == 'H' and not neighbor.GetFormalCharge()
                 and not neighbor.GetNumRadicalElectrons()]
    carbons = [neighbor for neighbor in atom.GetNeighbors() if neighbor.GetSymbol() == 'C']
    return len(hydrogens) == 1 and len(carbons) >= 3 and len(list(atom.GetNeighbors())) == len(hydrogens) + len(carbons)


def _carbenium_acceptor(atom):
    """Carbon cation with room to accept one hydride and no unpaired electron."""
    if (atom.GetSymbol() != 'C' or atom.GetFormalCharge() != 1
            or atom.GetNumRadicalElectrons() or atom.GetIsAromatic()):
        return False
    return sum(bond.GetBondTypeAsDouble() for bond in atom.GetBonds()) <= 3


def hydride_transfers(mol):
    """Single hydride shift from a tertiary C–H to a carbenium carbon."""
    donors = [atom for atom in mol.GetAtoms() if _tertiary_hydride_donor(atom)]
    acceptors = [atom for atom in mol.GetAtoms() if _carbenium_acceptor(atom)]
    for donor in donors:
        hydrogen = next(neighbor for neighbor in donor.GetNeighbors() if neighbor.GetSymbol() == 'H')
        for acceptor in acceptors:
            if acceptor.GetIdx() in (donor.GetIdx(), hydrogen.GetIdx()):
                continue
            if mol.GetBondBetweenAtoms(acceptor.GetIdx(), hydrogen.GetIdx()):
                continue
            yield {'rule_id': 'hydride_transfer', 'family': 'hydride transfer',
                   'bond_changes': [(donor.GetIdx(), hydrogen.GetIdx(), 0),
                                    (acceptor.GetIdx(), hydrogen.GetIdx(), 1)],
                   'charge_changes': [(donor.GetIdx(), 1), (acceptor.GetIdx(), 0)],
                   'center': [donor.GetIdx(), hydrogen.GetIdx(), acceptor.GetIdx()],
                   'note': 'hydride transfer from a tertiary C–H to a carbenium carbon',
                   'elementary_status': 'single hydride transfer; geometry and the substrate barrier are pending',
                   'evidence': dict(_HYDRIDE_EVIDENCE)}


def generate(reactant_smiles, *, policy='restricted_ions', allow_atomic_radical_dissociation=False,
             polar_medium=False):
    """Generate mapped local events from the *given* 1–3 or more species.

    Returns a list; no target, catalyst, photon, extra proton or intermediate
    is seeded. Each reaction center is restricted to the templates above.
    The calling network is responsible for enumerating reactant combinations,
    spin-tag eligibility, duplicate species and finite reactant inventories.
    """
    if policy not in ('restricted_ions', 'neutral_only'):
        raise ValueError('Unknown ion policy: ' + str(policy))
    reactants, mol, oxygen, owners = _parse_reactants(reactant_smiles)
    from .chemical_state import validate_molecule
    from .event_policy import atomic_radical_policy
    validate_molecule(mol, policy=policy)
    from .site_focus import admit_rule, current, expand_maps, generator_relevant
    if not generator_relevant('chemistry'):
        return []
    events, seen = [], set()
    from .halogen_rules import carbon_halogen_heterolyses, halide_beta_abstractions
    from .pi_xy_rules import ionic_specs as pi_xy_ionic_specs, nitrile_ionic_specs
    families = (_proton_transfers(mol, oxygen), _dienone_ch_transfers(mol),
                _carbonyl_additions(mol, oxygen),
                _carbonyl_eliminations(mol), _substitutions(mol, oxygen),
                _e2_eliminations(mol, oxygen),
                carbon_halogen_heterolyses(mol, polar_medium=polar_medium),
                halide_beta_abstractions(mol), hydride_transfers(mol),
                pi_xy_ionic_specs(mol, oxygen), nitrile_ionic_specs(mol, oxygen))
    for generator in families:
        for specification in generator:
            # Do not make a spectator a prerequisite merely because the
            # caller passed a larger reactant combination. Rule-level
            # mediators must have explicit participating centers of their own.
            if {owners[i] for i in specification['center']} != set(range(len(reactants))):
                continue
            focus_state = current()
            if focus_state is not None:
                allowed, names = None, ()
                if focus_state.maps or focus_state.family:
                    indexed = [atom.GetAtomMapNum() for atom in mol.GetAtoms()]
                    seeds = {indexed[i] for i in specification['center'] if indexed[i]}
                    allowed = expand_maps(mol, seeds, max(focus_state.radius, 2))
                    names = (specification.get('family'), specification.get('rule_id'))
                if not admit_rule(allowed, names=names):
                    continue
            event = _event(reactants, mol, policy=policy, **specification)
            if event is None:
                continue
            from .ros_state import annotate_superoxide
            event = annotate_superoxide(mol, event)
            decision = atomic_radical_policy(reactants, event['products'],
                allow_atomic=allow_atomic_radical_dissociation)
            if not decision['allowed']:
                continue
            event['atomic_radical_policy'] = decision
            signature = (event['rule_id'], event['products'],
                         tuple((tuple(x['atom_maps']), x['before'], x['after'])
                               for x in event['physical_edits']))
            if signature not in seen:
                seen.add(signature)
                events.append(event)
    return events
