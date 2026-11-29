"""State-gated reactions of ¹O₂(a¹Δg) with radicals, alkenes, dienes and sulfides.

Physical deactivation is the term-only reverse of triplet sensitization:
O=O(a¹Δg) returns to O=O(X³Σg−) with no bond, charge or radical edit.
Crossref records Schweitzer and Schmidt, Chem. Rev. 2003, 103, 1685–1758
as 10.1021/cr010371d. The nearby identifier 10.1021/cr010376k does not resolve.

The ene reaction is two elementary graph steps. Addition consumes the supplied
a¹Δg term and gives a perepoxide. Allylic abstraction on that perepoxide then
gives the hydroperoxide. Condensed-phase QM/MM finds the perepoxide as a
minimum; gas-phase calculations find a perepoxide-like transition state and
no minimum. These records follow the condensed-phase intermediate.

A conjugated 1,3-diene that can adopt s-cis also has a one-step [4+2]
cycloaddition. Both C–O bonds form together, O=O becomes O–O, and the product
is a 3,6-dihydro-1,2-dioxine. The diradical addition remains a separate record.
"""
from rdkit import Chem
from .chemical_state import perepoxide_centers
from .photochemical_event_rules import _copy_kekule, _mapped, _real
from .ros_rules import event_spec


ENE_DOIS = ('10.1021/ja027225p', '10.1021/ja803879k', '10.1016/S0040-4020(99)00950-3')
ENE_SCOPE = ('The perepoxide is treated as an intermediate because condensed-phase '
             'QM/MM finds a charge-separated minimum (Sheppard and Acevedo, 2009). '
             'Gas-phase calculations find a perepoxide-like transition state and no '
             'minimum (Singleton, Houk, Foote and coworkers, 2003). Other alkenes are '
             'local candidates.')
# Clennan, Tetrahedron 1991, reviews 1,3-diene photooxidation. Leach and Houk,
# Chem. Commun. 2002, review computed Diels–Alder transition states of singlet
# oxygen. Sevin and McKee, JACS 2001, is the 1,3-cyclohexadiene surface.
DIENE_42_DOIS = ('10.1016/S0040-4020(01)86413-9', '10.1039/b111251c', '10.1021/ja010138x')
DIENE_42_SCOPE = ('Concerted [4+2] of explicit O2(a1Delta_g) with a neutral closed-shell '
                  '1,3-diene that can adopt s-cis, giving a 3,6-dihydro-1,2-dioxine. '
                  'Clennan (Tetrahedron 1991) reviews 1,3-diene photooxidation, including '
                  'endoperoxide formation and competing channels for electron-rich or '
                  'twisted dienes. Leach and Houk (Chem. Commun. 2002) review computed '
                  'Diels–Alder transition states of singlet oxygen, which change between '
                  'concerted and stepwise. Sevin and McKee (JACS 2001) find a '
                  '1,3-cyclohexadiene diradical whose closure lies below that intermediate '
                  'in enthalpy, so the endoperoxide step is also nonsynchronous concerted. '
                  'Acyclic and chain-embedded dienes are local candidates. Triplet O2 is '
                  'outside this term.')


def _explicit_s_trans(mol, c1, c2, c3, c4):
    """True when stereo of C2–C3 places vinyl carbons C1 and C4 trans."""
    bond = mol.GetBondBetweenAtoms(c2, c3)
    if bond is None:
        return False
    stereo = bond.GetStereo()
    if stereo not in (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOZ,
                      Chem.BondStereo.STEREOCIS, Chem.BondStereo.STEREOTRANS):
        return False
    refs = list(bond.GetStereoAtoms())
    if len(refs) != 2:
        return False
    if bond.GetBeginAtomIdx() != c2:
        refs.reverse()
    trans = stereo in (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOTRANS)
    return bool(trans ^ (c1 != refs[0]) ^ (c4 != refs[1]))


def _central_bond_can_be_s_cis(mol, c1, c2, c3, c4):
    """Whether C2–C3 of diene C1=C2–C3=C4 can adopt s-cis.

    An acyclic diene rotates about that single bond unless an explicit stereo
    label places C1 and C4 trans. Cyclopentadiene and 1,3-cyclohexadiene are
    s-cis because all four carbons share a ring of at most seven atoms. A
    1,2-dimethylenecycloalkane is s-cis as well: both termini sit outside the
    ring that contains the central bond. A ring locks s-trans when that bond
    cannot rotate and the two vinyl groups lie on opposite sides, as in a
    fused diene or a semicyclic diene with only one terminus in the ring.
    """
    if _explicit_s_trans(mol, c1, c2, c3, c4):
        return False
    bond = mol.GetBondBetweenAtoms(c2, c3)
    if bond is None or not bond.IsInRing():
        return True
    if not mol.GetRingInfo().AtomRings():
        Chem.FastFindRings(mol)
    rings = list(mol.GetRingInfo().AtomRings())
    for ring in rings:
        if {c1, c2, c3, c4} <= set(ring) and len(ring) <= 7:
            return True
    central = [ring for ring in rings if c2 in ring and c3 in ring]
    if central and all(c1 not in ring and c4 not in ring for ring in central):
        return True
    for ring in central:
        if {c1, c2, c3, c4} <= set(ring):
            return True
    return False


def _other_multiple_bond(mol, atom, partner):
    for neighbor in mol.GetAtomWithIdx(atom).GetNeighbors():
        other = neighbor.GetIdx()
        if other == partner:
            continue
        link = mol.GetBondBetweenAtoms(atom, other)
        if link is not None and link.GetBondTypeAsDouble() > 1:
            return True
    return False


def singlet_oxygen_specs(mols, *, oxygen_term=None):
    """Return typed-Mol event specs; no O2 term is inferred from its graph."""
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
    if oxygen_term != 'a1Delta_g' or len(mols) != 2:
        return []
    if not all(isinstance(m, Chem.Mol) for m in mols):
        raise TypeError('Typed RDKit Mols required')
    oxygen_owner = []
    for i, mol in enumerate(mols):
        if (mol.GetNumAtoms() == 2 and mol.GetNumBonds() == 1 and
            all(a.GetSymbol() == 'O' and not a.GetFormalCharge() for a in mol.GetAtoms()) and
            mol.GetBondWithIdx(0).GetBondTypeAsDouble() == 2):
            oxygen_owner.append(i)
    if len(oxygen_owner) != 1:
        return []
    source = Chem.CombineMols(mols[0], mols[1])
    maps = _mapped(source)
    substrate_owner = 1 - oxygen_owner[0]
    offset = mols[0].GetNumAtoms() if oxygen_owner[0] == 1 else 0
    oxy = (offset, offset + 1)
    sub = mols[substrate_owner]
    offset_sub = mols[0].GetNumAtoms() if substrate_owner == 1 else 0
    sub_indices = set(range(offset_sub, offset_sub + sub.GetNumAtoms()))
    kekule, resonance = _copy_kekule(source)
    Chem.FastFindRings(kekule)
    events = []
    seen = set()
    aromatic = {atom.GetIdx() for atom in source.GetAtoms() if atom.GetIsAromatic()}

    def bond(a, b):
        x = kekule.GetBondBetweenAtoms(a, b)
        return int(x.GetBondTypeAsDouble()) if x else 0

    def add_perepoxide(changes, charges):
        key = ('singlet_oxygen_perepoxide_addition',
               tuple(sorted((min(a, b), max(a, b), after) for a, b, after in changes)))
        if key in seen:
            return
        touched = {i for a, b, _ in changes for i in (a, b)}
        if any(not _real(kekule.GetAtomWithIdx(i)) for i in touched):
            return
        if any(kekule.GetAtomWithIdx(i).GetFormalCharge() or
               kekule.GetAtomWithIdx(i).GetNumRadicalElectrons()
               for i in touched if i not in oxy):
            return
        seen.add(key)
        spec = event_spec(kekule, 'singlet O2 perepoxide addition', changes, charges=charges,
            doi=ENE_DOIS[0], status='elementary addition; the supplied singlet O2 term is consumed',
            scope=ENE_SCOPE)
        spec['rule_id'] = 'singlet_oxygen_perepoxide_addition'
        spec['oxygen_required_term'] = 'a1Delta_g'
        spec['resonance_edits'] = [e for e in resonance if e['atoms'][0] in sub_indices]
        spec['evidence'] = {'grade': 'model_experiment_and_quantum', 'doi': list(ENE_DOIS),
                            'scope': ENE_SCOPE}
        events.append(spec)

    # R· + ¹O₂ → R–O–O·. Only the oxygen attached to R pairs with its
    # electron. Keep both orientations so labelled oxygen can be traced.
    neutral_substrate = Chem.GetFormalCharge(sub) == 0
    closed_shell = (neutral_substrate and not any(
        atom.GetNumRadicalElectrons() for atom in sub.GetAtoms()))
    for atom in sub.GetAtoms():
        if (not neutral_substrate or not _real(atom) or atom.GetFormalCharge()
                or atom.GetNumRadicalElectrons() != 1):
            continue
        center = offset_sub + atom.GetIdx()
        for near, far in (oxy, oxy[::-1]):
            spec = event_spec(source, 'singlet O2 radical capture',
                [(center, near, 1), (near, far, 1)], radicals=[(center, 0), (far, 1)],
                doi='10.1016/j.combustflame.2012.11.020',
                scope='Gas-phase methyl + O2(a1Delta_g): excited methylperoxy adduct '
                      '(2A-prime). Other radical sites are local-valence candidates.')
            spec['oxygen_required_term'] = oxygen_term
            spec['product_state_policy'] = 'ordinary_products_spin_unresolved'
            spec['product_surface_pending'] = 'Electronic energy of the radical adduct from O2(a1Delta_g) is unassigned.'
            spec['event_operations'].append('oxygen_capture')
            events.append(spec)

    carbons = [i for i in sub_indices if kekule.GetAtomWithIdx(i).GetSymbol() == 'C']
    seen_alkenes = set()
    for a in carbons:
        for b_atom in kekule.GetAtomWithIdx(a).GetNeighbors():
            b = b_atom.GetIdx()
            if b not in sub_indices or b_atom.GetSymbol() != 'C' or bond(a, b) != 2:
                continue
            alkene = (min(a, b), max(a, b))
            if alkene not in seen_alkenes:
                seen_alkenes.add(alkene)
                left, right = kekule.GetAtomWithIdx(a), kekule.GetAtomWithIdx(b)
                if (not left.GetFormalCharge() and not right.GetFormalCharge()
                        and not left.GetNumRadicalElectrons() and not right.GetNumRadicalElectrons()):
                    for proximal, distal in (oxy, oxy[::-1]):
                        add_perepoxide([(a, b, 1), (proximal, distal, 1),
                                        (a, proximal, 1), (b, proximal, 1)],
                                       [(proximal, 1), (distal, -1)])
            for c_atom in b_atom.GetNeighbors():
                c = c_atom.GetIdx()
                if c in (a, b) or c not in sub_indices or c_atom.GetSymbol() != 'C' or bond(b, c) != 1:
                    continue
                for d_atom in c_atom.GetNeighbors():
                    d = d_atom.GetIdx()
                    if d in (a, b, c) or d not in sub_indices or d_atom.GetSymbol() != 'C' or bond(c, d) != 2:
                        continue
                    for o1, o2 in (oxy, oxy[::-1]):
                        touched = (a, b, c, d)
                        if any(kekule.GetAtomWithIdx(i).GetFormalCharge() or
                               kekule.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in touched):
                            continue
                        spec = event_spec(kekule, 'singlet O2 diene diradical addition',
                            [(a, b, 1), (o1, o2, 1), (a, o1, 1)],
                            radicals=[(b, 1), (o2, 1)], doi='10.1021/ja010138x',
                            scope='1,3-cyclohexadiene stepwise diradical surface; transfer to acyclic/polymer diene is a candidate.')
                        spec['resonance_edits'] = [e for e in resonance if e['atoms'][0] in sub_indices]
                        spec['oxygen_required_term'] = 'a1Delta_g'
                        events.append(spec)
                    # One-step [4+2]. Both C–O bonds form, the central bond
                    # becomes the remaining C=C, and O=O becomes O–O.
                    termini = (a, b, c, d)
                    if (not closed_shell
                            or any(kekule.GetAtomWithIdx(i).GetFormalCharge()
                                   or kekule.GetAtomWithIdx(i).GetNumRadicalElectrons()
                                   for i in termini)
                            or any(i in aromatic or not _real(kekule.GetAtomWithIdx(i)) for i in termini)
                            or _other_multiple_bond(kekule, a, b)
                            or _other_multiple_bond(kekule, d, c)
                            or not _central_bond_can_be_s_cis(kekule, a, b, c, d)):
                        continue
                    for o1, o2 in (oxy, oxy[::-1]):
                        if (kekule.GetBondBetweenAtoms(a, o1) or kekule.GetBondBetweenAtoms(d, o2)):
                            continue
                        changes = [(a, b, 1), (b, c, 2), (c, d, 1),
                                   (o1, o2, 1), (a, o1, 1), (d, o2, 1)]
                        key = ('singlet_oxygen_diene_4_2_cycloaddition',
                               tuple(sorted((min(x, y), max(x, y), after) for x, y, after in changes)))
                        if key in seen:
                            continue
                        seen.add(key)
                        spec = event_spec(kekule, 'singlet O2 diene [4+2] cycloaddition', changes,
                            doi=DIENE_42_DOIS[0],
                            status='elementary concerted [4+2]; both C–O bonds form in one step and the supplied singlet O2 term is consumed',
                            scope=DIENE_42_SCOPE)
                        spec['rule_id'] = 'singlet_oxygen_diene_4_2_cycloaddition'
                        spec['oxygen_required_term'] = 'a1Delta_g'
                        spec['resonance_edits'] = [e for e in resonance if e['atoms'][0] in sub_indices]
                        spec['evidence'] = {'grade': 'model_experiment_and_quantum',
                                            'doi': list(DIENE_42_DOIS), 'scope': DIENE_42_SCOPE}
                        events.append(spec)
    # Closed-shell dialkyl/aryl sulfide + explicitly supplied singlet O2.
    # No arbitrary ion separation: this is the named persulfoxide exception.
    for s in sub_indices:
        atom = kekule.GetAtomWithIdx(s)
        if (atom.GetSymbol() != 'S' or atom.GetFormalCharge() or atom.GetNumRadicalElectrons()
            or atom.GetDegree() != 2 or any(n.GetSymbol() != 'C' for n in atom.GetNeighbors())):
            continue
        for o1, o2 in (oxy, oxy[::-1]):
            spec = event_spec(kekule, 'singlet O2 sulfide persulfoxide addition',
                [(o1, o2, 1), (s, o1, 1)], charges=[(s, 1), (o2, -1)],
                doi='10.1021/ja973782d',
                scope='Dimethyl sulfide + singlet O2: weakly bound dipolar persulfoxide; named charge-separated local exception.')
            spec['oxygen_required_term'] = 'a1Delta_g'
            events.append(spec)
    return events


def _neutral_double_dioxygen(mol):
    """True for the neutral O=O drawing, independent of its electronic term."""
    if not isinstance(mol, Chem.Mol) or mol.GetNumAtoms() != 2 or mol.GetNumBonds() != 1:
        return False
    atoms = list(mol.GetAtoms())
    bond = mol.GetBondWithIdx(0)
    return (all(atom.GetSymbol() == 'O' and not atom.GetFormalCharge()
                and not atom.GetNumRadicalElectrons() for atom in atoms)
            and bond.GetBondTypeAsDouble() == 2)


def singlet_oxygen_deactivation_details(mol, *, oxygen_term):
    """Metadata for unimolecular a¹Δg → X³Σg− deactivation, or None.

    The caller keeps the same mapped O=O graph and changes only the term.
    Sensitization instead promotes an X³Σg− acceptor to a¹Δg; this channel
    is that term change in the opposite direction, with no donor required.
    """
    if oxygen_term != 'a1Delta_g' or not _neutral_double_dioxygen(mol):
        return None
    return {
        'rule_id': 'singlet_oxygen.physical_deactivation',
        'rule_version': 1,
        'physical_event': False,
        'elementary_status': 'elementary physical deactivation; electronic term only, no bond change',
        'oxygen_required_term': 'a1Delta_g',
        'product_oxygen_term': 'X3Sigma_g-',
        'oxygen_state_evidence': {
            'term': 'X3Sigma_g-', 'conditional': False,
            'doi': ['10.1021/cr010371d']},
        'evidence': {
            'grade': 'review',
            'doi': ['10.1021/cr010371d'],
            'scope': ('Physical deactivation of O2(a1Delta_g) to O2(X3Sigma_g-). '
                      'Bond order, atom maps, charges and radical counts stay as drawn. '
                      'Solvent-specific rates and the b1Sigma_g+ branch are not assigned.')},
    }


def perepoxide_abstraction_specs(mols):
    """Intramolecular allylic abstraction on one perepoxide.

    The exocyclic O− takes H from a carbon next to one ring carbon. The C–O
    bond at that ring carbon breaks, that ring carbon and the H-donor form
    a double bond, and the O+/O− charges cancel. The other ring carbon keeps
    the hydroperoxide.
    """
    if len(mols) != 1 or not isinstance(mols[0], Chem.Mol):
        return []
    source = mols[0]
    result = []
    seen = set()
    for oxygen_plus, left, right, oxide in perepoxide_centers(source):
        ring = {left, right, oxygen_plus}
        for ring_carbon in (left, right):
            for donor in source.GetAtomWithIdx(ring_carbon).GetNeighbors():
                donor_index = donor.GetIdx()
                if donor_index in ring or donor.GetSymbol() != 'C':
                    continue
                if donor.GetFormalCharge() or donor.GetNumRadicalElectrons():
                    continue
                link = source.GetBondBetweenAtoms(ring_carbon, donor_index)
                if link is None or link.GetBondTypeAsDouble() != 1:
                    continue
                for hydrogen in donor.GetNeighbors():
                    hydrogen_index = hydrogen.GetIdx()
                    if (hydrogen.GetSymbol() != 'H' or hydrogen.GetFormalCharge()
                            or hydrogen.GetNumRadicalElectrons()):
                        continue
                    bond = source.GetBondBetweenAtoms(donor_index, hydrogen_index)
                    if bond is None or bond.GetBondTypeAsDouble() != 1:
                        continue
                    if source.GetBondBetweenAtoms(oxide, hydrogen_index):
                        continue
                    changes = [(donor_index, hydrogen_index, 0), (oxide, hydrogen_index, 1),
                               (ring_carbon, oxygen_plus, 0), (ring_carbon, donor_index, 2)]
                    key = tuple(sorted((min(a, b), max(a, b), after) for a, b, after in changes))
                    if key in seen:
                        continue
                    seen.add(key)
                    spec = event_spec(source, 'perepoxide allylic hydrogen abstraction', changes,
                        charges=[(oxygen_plus, 0), (oxide, 0)], doi=ENE_DOIS[0],
                        status='elementary intramolecular allylic hydrogen abstraction',
                        scope=ENE_SCOPE)
                    spec['rule_id'] = 'perepoxide_allylic_hydrogen_abstraction'
                    spec['evidence'] = {'grade': 'model_experiment_and_quantum',
                                        'doi': list(ENE_DOIS), 'scope': ENE_SCOPE}
                    result.append(spec)
    return result
