"""Allylic or tertiary C–Cl and C–Br heterolysis, then halide abstraction.

Separated C–X heterolysis of an allylic or tertiary chloride or bromide is
emitted only in an explicit polar or protic medium: water, an alcohol or a
carboxylic acid, a closed-shell cationic acid such as H3O+ or ammonium, or
conditions.high_dielectric_solvent. A hydrogen halide present as a reagent
is not that medium. An undeclared or nonpolar mixture, including a dry
polymer bulk, does not offer the ion pair. The following halide abstraction
of a beta hydrogen is unchanged. Fluoride has no heterolysis. Neutral
four-centre loss of HX, water, an alcohol or another X–Y, and the reverse
addition, are the general pi-bond family, not a halogen-specific rule.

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

