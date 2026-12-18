"""Explicit invalidation of stereochemical notation at edited centers.

Unedited atom and bond stereo remains in the source graph.  When an edit
removes the structural basis for a local tetrahedral or E/Z assignment, the
assignment is cleared and the change is recorded; the products' geometry is
not guessed.  Bond-direction markers used by RDKit for E/Z SMILES must be
cleared together with the invalidated double-bond assignment.
"""
from rdkit import Chem


def stereo_edits_for(mol, bond_edits):
    changed = {int(i) for edit in bond_edits
               if edit.get('before') != edit.get('after') for i in edit['atoms']}
    atoms = []
    for i in sorted(changed):
        atom = mol.GetAtomWithIdx(i)
        if atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
            atoms.append({'atom': i, 'map': atom.GetAtomMapNum(),
                          'before': str(atom.GetChiralTag()), 'after': 'CHI_UNSPECIFIED',
                          'reason': 'edited stereocenter; product assignment pending'})
    stereo_bonds, directions = [], {}
    for double in mol.GetBonds():
        if double.GetStereo() == Chem.BondStereo.STEREONONE:
            continue
        a, b = double.GetBeginAtomIdx(), double.GetEndAtomIdx()
        if not ({a, b} & changed):
            continue
        stereo_bonds.append({'atoms': [a, b],
            'atom_maps': [mol.GetAtomWithIdx(a).GetAtomMapNum(), mol.GetAtomWithIdx(b).GetAtomMapNum()],
            'before': str(double.GetStereo()), 'after': 'STEREONONE',
            'reason': 'edited double-bond center; product assignment pending'})
        for endpoint in (a, b):
            for bond in mol.GetAtomWithIdx(endpoint).GetBonds():
                if bond.GetBondDir() == Chem.BondDir.NONE:
                    continue
                x, y = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                key = tuple(sorted((x, y)))
                directions[key] = {'atoms': [x, y],
                    'atom_maps': [mol.GetAtomWithIdx(x).GetAtomMapNum(), mol.GetAtomWithIdx(y).GetAtomMapNum()],
                    'before': str(bond.GetBondDir()), 'after': 'NONE'}
    return {'stereo_edits': atoms, 'stereo_bond_edits': stereo_bonds,
            'stereo_direction_edits': [directions[k] for k in sorted(directions)]}


def apply_bond_stereo_edits(rw, spec):
    """Validate/apply bond stereo invalidations before altering bonds."""
    for field, getter, clear in (
            ('stereo_bond_edits', lambda b: b.GetStereo(),
             lambda b: b.SetStereo(Chem.BondStereo.STEREONONE)),
            ('stereo_direction_edits', lambda b: b.GetBondDir(),
             lambda b: b.SetBondDir(Chem.BondDir.NONE))):
        for edit in spec.get(field, ()):
            a, b = edit['atoms']
            bond = rw.GetBondBetweenAtoms(a, b)
            if bond is None or str(getter(bond)) != edit['before']:
                raise ValueError((field, 'stereo precondition mismatch', edit))
            expected = edit.get('atom_maps')
            if expected is not None and expected != [rw.GetAtomWithIdx(a).GetAtomMapNum(),
                                                       rw.GetAtomWithIdx(b).GetAtomMapNum()]:
                raise ValueError((field, 'atom maps do not match source order', edit))
            if edit['after'] not in ('STEREONONE', 'NONE'):
                raise ValueError((field, 'unsupported stereochemical reassignment'))
            clear(bond)
