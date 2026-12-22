"""Numerical protocols and mapped molecular inputs. No session or solver imports."""

MINIMUM = 'stationary-v2'
OPEN_MINIMUM = 'uks-minimum-v2'
REACTION = 'reaction-irc-v4'
SCAN = 'reaction-scan-v1'
SIDES = ('reactants', 'products')
EPS_WATER = 78.3553
PCM_ORDER = 29
DISPLACEMENT_BOHR = 0.003
S2_TOLERANCE = 0.10


def profile(spec):
    """Both the client and the numerical process derive the method from the physical input."""
    path = 'reactants' in spec
    mult = spec.get('multiplicity', 1)
    water = spec.get('medium', 'gas') == 'water'
    if spec.get('medium', 'gas') not in ('gas', 'water') or type(mult) is not int:
        raise ValueError('Expected gas or water and an integer multiplicity')
    if mult not in (1, 2, 3) or (path and (mult == 3 or mult == 2 and spec.get('charge', 0))):
        raise ValueError('Paths support a closed-shell singlet or a neutral doublet')
    if path:
        protocol = SCAN if spec.get('scan') else REACTION
        method = ('UKS' if mult > 1 else 'RKS') + ' B3LYP-D3(BJ)/def2-SVP, gas, '
        method += ('doublet' if mult == 2 else 'singlet') + ', grid 2'
    elif mult > 1:
        protocol, method = OPEN_MINIMUM, 'UKS B3LYP-D3(BJ)/def2-SVP, gas, grid 3'
    else:
        protocol, method = MINIMUM, 'RKS B3LYP/def2-SVP, gas, singlet, grid 3'
    if water:
        method = method.replace(', gas,', f', C-PCM water (epsilon={EPS_WATER}, Lebedev {PCM_ORDER}),')
        if not spec.get('scan'):
            method += f', Hessian from C-PCM gradients ±{DISPLACEMENT_BOHR} bohr'
    return protocol, method


def symmetric_hessian(matrix):
    import numpy as np
    size = len(matrix)
    if (size % 3 or matrix.shape != (size, size) or not np.isfinite(matrix).all()
            or np.linalg.norm(matrix - matrix.T) > .005 * np.linalg.norm(matrix)):
        raise ValueError('Inconsistent solvent gradient differences')
    return ((matrix + matrix.T) / 2).reshape(size // 3, 3, size // 3, 3).transpose(0, 2, 1, 3)


def matches_geometry(mol, conformer):
    """Compare only declared frames, with the same atom indices on both sides."""
    from rdkit import Chem
    from rdkit.Chem.rdMolTransforms import GetDihedralDeg
    measured = Chem.Mol(mol)
    measured.RemoveAllConformers()
    measured.AddConformer(conformer)
    Chem.AssignAtomChiralTagsFromStructure(measured, replaceExistingTags=True)
    if any(int(a.GetChiralTag()) and a.GetChiralTag() != b.GetChiralTag()
           for a, b in zip(mol.GetAtoms(), measured.GetAtoms(), strict=True)):
        return False
    for bond in mol.GetBonds():
        if bond.GetStereo() in (Chem.BondStereo.STEREONONE, Chem.BondStereo.STEREOANY):
            continue
        a, b = bond.GetStereoAtoms()
        angle = abs(GetDihedralDeg(conformer, a, bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(), b))
        same = bond.GetStereo() in (Chem.BondStereo.STEREOCIS, Chem.BondStereo.STEREOZ)
        if not (angle < 90 if same else angle > 90):
            return False
    return True


def molecule(spec, side):
    """Rebuild the declared Lewis graph. Explicit atoms, including transferring H."""
    from rdkit import Chem
    m = Chem.RWMol()
    state = spec.get('states', {}).get(side, {})
    for i, element in enumerate(spec['elements']):
        a = Chem.Atom(element)
        a.SetNoImplicit(True)
        m.AddAtom(a)
    for i, charge, spin in state.get('atoms', []):
        a = m.GetAtomWithIdx(i)
        a.SetFormalCharge(charge)
        a.SetNumRadicalElectrons(spin)
    for i, j, order in spec[side]:
        m.AddBond(i, j, Chem.BondType.values[int(order)])
    for center, parity in state.get('stereo', []):
        a = m.GetAtomWithIdx(center)
        a.SetChiralTag(Chem.ChiralType.CHI_TETRAHEDRAL_CW if parity else
                       Chem.ChiralType.CHI_TETRAHEDRAL_CCW)
    Chem.SanitizeMol(m)
    for i, j, a, b, same in state.get('double_bonds', []):
        bond = m.GetBondBetweenAtoms(i, j)
        if not bond or bond.GetBondType() != Chem.BondType.DOUBLE:
            raise ValueError('Declared stereo needs an actual double bond')
        bond.SetStereoAtoms(a, b)
        bond.SetStereo(Chem.BondStereo.STEREOCIS if same else Chem.BondStereo.STEREOTRANS)
    Chem.SetDoubleBondNeighborDirections(m)
    if (Chem.GetFormalCharge(m) != spec.get('charge', 0)
            or sum(a.GetNumRadicalElectrons() for a in m.GetAtoms()) != spec.get('multiplicity', 1) - 1):
        raise ValueError('Mapped graph and electronic state disagree')
    return m.GetMol()
