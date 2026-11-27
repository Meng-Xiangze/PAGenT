"""Carbon–halogen heterolysis and declared gas-phase HX elimination.

Separated C–X heterolysis of an allylic or tertiary chloride or bromide is
emitted only in an explicit polar or protic medium: water, an alcohol or a
carboxylic acid, a closed-shell cationic acid such as H3O+ or ammonium, or
conditions.high_dielectric_solvent. A hydrogen halide present as a reagent
is not that medium. An undeclared or nonpolar mixture, including a dry
polymer bulk, does not offer the ion pair. The following halide abstraction
of a beta hydrogen is unchanged. A concerted four-centre elimination is
emitted only when gas-phase pyrolysis is declared. A six-atom double hydrogen
shift is a separate rule and runs when an H–Y partner is present. Fluoride
has no heterolysis. Four-centre HF elimination uses the same saturated
carbon–halogen plus beta-hydrogen pattern as HCl and HBr, and only when
gas-phase pyrolysis is declared.

Starnes, Prog. Polym. Sci. 2002, 27, 2133 (10.1016/S0079-6700(02)00063-1)
describes the ionic allylic and tertiary chloride sequence. Maccoll,
Chem. Rev. 1969, 69, 33 (10.1021/cr60257a002) covers gas-phase pyrolysis of
alkyl chlorides and bromides. The templates follow the local structure, not
a polymer identity.
"""
from rdkit import Chem


_HETEROLYSIS_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1016/S0079-6700(02)00063-1', '10.1021/cr60257a002'],
    'scope': ('Allylic or tertiary C–Cl and C–Br heterolysis to a separated '
              'carbenium/halide pair, only in an explicit polar or protic medium. '
              'C–F heterolysis is not emitted.'),
}
_ABSTRACTION_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1016/S0079-6700(02)00063-1', '10.1021/cr60257a002'],
    'scope': ('Halide abstraction of a hydrogen on a carbon directly attached '
              'to the carbenium, giving the alkene and HX. The halide and the '
              'carbenium are separate components.'),
}
_HF_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1016/j.fuel.2025.136459'],
    'scope': ('Concerted four-centre elimination of HF from a saturated C–F and '
              'a beta hydrogen, emitted only when gas-phase pyrolysis is declared. '
              'The PVDF model is 1,2-HF elimination of –CH2–CF2–. C–F heterolysis '
              'is not emitted.'),
}
_GAS_PHASE_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1021/cr60257a002'],
    'scope': ('Concerted four-centre elimination of HCl or HBr, emitted only '
              'when gas-phase pyrolysis is declared. HF is a separate channel.'),
}


def _saturated_carbon(atom):
    return (atom.GetSymbol() == 'C' and not atom.GetIsAromatic()
            and not atom.GetFormalCharge() and not atom.GetNumRadicalElectrons()
            and all(bond.GetBondTypeAsDouble() == 1 for bond in atom.GetBonds())
            and sum(bond.GetBondTypeAsDouble() for bond in atom.GetBonds()) == 4)


def _allylic(atom):
    if not _saturated_carbon(atom):
        return False
    for neighbor in atom.GetNeighbors():
        if neighbor.GetSymbol() != 'C':
            continue
        for bond in neighbor.GetBonds():
            other = bond.GetOtherAtom(neighbor)
            if other.GetIdx() == atom.GetIdx():
                continue
            if bond.GetBondTypeAsDouble() == 2 and other.GetSymbol() == 'C':
                return True
    return False


def _tertiary(atom):
    carbons = sum(neighbor.GetSymbol() == 'C' for neighbor in atom.GetNeighbors())
    return _saturated_carbon(atom) and carbons >= 3


def _component(mol, index):
    for fragment in Chem.GetMolFrags(mol):
        if index in fragment:
            return fragment
    return ()


_HALOGENS = {'F', 'Cl', 'Br', 'I'}
_NEUTRAL_PROTIC = {'O'}
_CATIONIC_ACID = {'O', 'N', 'S'}


def _bears_hydrogen(atom):
    return any(neighbor.GetSymbol() == 'H' for neighbor in atom.GetNeighbors())


def molecule_is_protic_medium(mol):
    """Water, alcohol, carboxylic acid, or a closed-shell cationic acid.

    A hydrogen halide, a free halide ion, and an alkyl halide are not this
    medium. A declared high-dielectric solvent is a mixture condition.
    """
    if mol is None:
        return False
    if isinstance(mol, str):
        from .chemical_state import parse_molecule
        mol = parse_molecule(mol)
    atoms = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum()]
    if not atoms or any(atom.GetNumRadicalElectrons() for atom in atoms):
        return False
    if any(atom.GetSymbol() in _HALOGENS for atom in atoms):
        return False
    if any(atom.GetFormalCharge() < 0 for atom in atoms):
        return False
    if any(atom.GetFormalCharge() for atom in atoms):
        return any(atom.GetSymbol() in _CATIONIC_ACID and _bears_hydrogen(atom) for atom in atoms)
    return any(atom.GetSymbol() in _NEUTRAL_PROTIC and _bears_hydrogen(atom) for atom in atoms)


def mixture_is_polar_or_protic(tokens, graphs, conditions=None):
    """True when the whole mixture declares a polar or protic medium.

    A polymer token is not itself the medium. Water, an alcohol, a carboxylic
    acid, or a closed-shell cationic acid is. A hydrogen halide reagent is
    not. conditions['high_dielectric_solvent'] is an explicit declaration.
    """
    if conditions and conditions.get('high_dielectric_solvent') is True:
        return True
    for token, graph in zip(tokens, graphs):
        if str(token).startswith('C|'):
            continue
        if molecule_is_protic_medium(graph):
            return True
    return False


def carbon_halogen_heterolyses(mol, *, polar_medium=False):
    """C–Cl or C–Br heterolysis at an allylic or tertiary carbon, in a polar medium."""
    if not polar_medium:
        return
    for halogen in mol.GetAtoms():
        symbol = halogen.GetSymbol()
        if symbol not in ('Cl', 'Br'):
            continue
        if (halogen.GetFormalCharge() or halogen.GetNumRadicalElectrons()
                or halogen.GetDegree() != 1):
            continue
        carbon = halogen.GetNeighbors()[0]
        bond = mol.GetBondBetweenAtoms(carbon.GetIdx(), halogen.GetIdx())
        if bond is None or bond.GetBondTypeAsDouble() != 1:
            continue
        if not (_allylic(carbon) or _tertiary(carbon)):
            continue
        c, x = carbon.GetIdx(), halogen.GetIdx()
        yield {'rule_id': 'c_halogen_heterolysis',
               'family': 'allylic or tertiary carbon–halogen heterolysis',
               'bond_changes': [(c, x, 0)],
               'charge_changes': [(c, 1), (x, -1)],
               'center': [c, x],
               'note': f'C–{symbol} heterolysis to a carbenium/{symbol}− pair',
               'elementary_status': f'elementary C–{symbol} heterolysis; allylic or tertiary carbon only',
               'evidence': dict(_HETEROLYSIS_EVIDENCE),
               'stereo_centers': [c]}


def halide_beta_abstractions(mol):
    """Separate Cl− or Br− abstracts a hydrogen beta to a carbenium."""
    halides = [atom for atom in mol.GetAtoms()
               if atom.GetSymbol() in ('Cl', 'Br') and atom.GetFormalCharge() == -1
               and atom.GetDegree() == 0 and not atom.GetNumRadicalElectrons()]
    cations = [atom for atom in mol.GetAtoms()
               if atom.GetSymbol() == 'C' and atom.GetFormalCharge() == 1
               and not atom.GetNumRadicalElectrons()]
    for cation in cations:
        cation_component = _component(mol, cation.GetIdx())
        cation_sum = sum(bond.GetBondTypeAsDouble() for bond in cation.GetBonds())
        if cation_sum + 1 > 4:
            continue
        for beta in cation.GetNeighbors():
            if beta.GetSymbol() != 'C':
                continue
            link = mol.GetBondBetweenAtoms(cation.GetIdx(), beta.GetIdx())
            if link is None or link.GetBondTypeAsDouble() != 1:
                continue
            beta_sum = sum(bond.GetBondTypeAsDouble() for bond in beta.GetBonds())
            if beta_sum != 4:
                continue
            for hydrogen in beta.GetNeighbors():
                if (hydrogen.GetSymbol() != 'H' or hydrogen.GetFormalCharge()
                        or hydrogen.GetNumRadicalElectrons()):
                    continue
                hb = mol.GetBondBetweenAtoms(beta.GetIdx(), hydrogen.GetIdx())
                if hb is None or hb.GetBondTypeAsDouble() != 1:
                    continue
                for halide in halides:
                    if _component(mol, halide.GetIdx()) == cation_component:
                        continue
                    if mol.GetBondBetweenAtoms(halide.GetIdx(), hydrogen.GetIdx()):
                        continue
                    symbol = halide.GetSymbol()
                    yield {'rule_id': 'halide_beta_h_abstraction',
                           'family': 'halide beta-hydrogen abstraction',
                           'bond_changes': [(beta.GetIdx(), hydrogen.GetIdx(), 0),
                                            (cation.GetIdx(), beta.GetIdx(), 2),
                                            (halide.GetIdx(), hydrogen.GetIdx(), 1)],
                           'charge_changes': [(cation.GetIdx(), 0), (halide.GetIdx(), 0)],
                           'center': [cation.GetIdx(), beta.GetIdx(), hydrogen.GetIdx(), halide.GetIdx()],
                           'note': f'{symbol}− abstracts the beta hydrogen and forms the alkene and H{symbol}',
                           'elementary_status': f'elementary {symbol}− beta-hydrogen abstraction from a carbenium',
                           'evidence': dict(_ABSTRACTION_EVIDENCE)}


_HX_FAMILY = {'F': 'neutral beta-HF elimination',
               'Cl': 'neutral beta-HCl elimination',
               'Br': 'neutral beta-HBr elimination'}


def generate(rule, s, info):
    """Four-centre HF, HCl or HBr elimination, only for declared gas-phase pyrolysis."""
    if not getattr(rule, 'gas_phase_pyrolysis', False):
        return
    nb = info['neighbors']; r = info['r']; q = info['q']; seen = set()
    for x in range(rule.n):
        element = rule.elements[x]
        if element not in ('F', 'Cl', 'Br') or r[x] or q[x] or len(nb[x]) != 1:
            continue
        a = nb[x][0]
        if rule.elements[a] != 'C' or s[rule.ix(a, x)] != 1:
            continue
        component = next(c for c in info['components'] if a in c)
        if any(r[k] or q[k] for k in component):
            continue
        for b in nb[a]:
            if b == x or rule.elements[b] != 'C' or s[rule.ix(a, b)] != 1:
                continue
            if any(s[rule.ix(a, k)] != 1 for k in nb[a]):
                continue
            if any(s[rule.ix(b, k)] != 1 for k in nb[b]):
                continue
            for h in nb[b]:
                if rule.elements[h] != 'H' or h in (a, b, x) or s[rule.ix(b, h)] != 1:
                    continue
                if s[rule.ix(x, h)]:
                    continue
                target = list(s)
                for i, j, d in ((a, x, -1), (b, h, -1), (a, b, 1), (x, h, 1)):
                    target[rule.ix(i, j)] += d
                target = tuple(target); new = rule.info(target)
                if new is None or new['key'] == info['key']:
                    continue
                edits = [{'atoms': list(rule.pairs[k]), 'before': s[k], 'after': target[k]}
                         for k in range(len(s)) if s[k] != target[k]]
                sig = (new['key'], tuple((tuple(e['atoms']), e['before'], e['after']) for e in edits))
                if sig in seen:
                    continue
                seen.add(sig)
                family = _HX_FAMILY[element]
                evidence = _HF_EVIDENCE if element == 'F' else _GAS_PHASE_EVIDENCE
                yield target, new, {'family': family,
                    'event_kind': 'chemical', 'channel': 'dissociation', 'photons': 0,
                    'event_operations': ['hydrogen_transfer', 'bond_cleavage', 'bond_formation', 'bond_order_change'],
                    'physical_edits': edits, 'resonance_edits': [], 'edits': edits,
                    'spin_validated': False, 'geometry_unverified': True,
                    'elementary_status': f'gas-phase four-centre H{element} elimination; declared pyrolysis only',
                    'evidence': dict(evidence)}
