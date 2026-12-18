"""Apply indexed edits to one copy of a graph, without finding alternative reactions."""
from rdkit import Chem

from .stereo_policy import apply_bond_stereo_edits


def apply_indexed(mol, spec):
    rw = Chem.RWMol(mol)
    apply_bond_stereo_edits(rw, spec)
    bond_types = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE,
                  3: Chem.BondType.TRIPLE, 1.5: Chem.BondType.AROMATIC}

    def charge_changes(field):
        for edit in spec.get(field, []):
            i = edit.get('atom', edit.get('source_index'))
            atom = rw.GetAtomWithIdx(i)
            if atom.GetFormalCharge() != edit['before']:
                raise ValueError('Charge precondition mismatch')
            atom.SetFormalCharge(edit['after'])

    def radical_changes(field):
        for edit in spec.get(field, []):
            i = edit.get('atom', edit.get('source_index'))
            atom = rw.GetAtomWithIdx(i)
            if atom.GetNumRadicalElectrons() != edit['before']:
                raise ValueError('Radical precondition mismatch')
            atom.SetNumRadicalElectrons(edit['after'])

    for field in ('initial_representation_edits', 'resonance_edits', 'electronic_representation_edits', 'physical_edits'):
        edits = spec.get(field, [])
        if field == 'initial_representation_edits':
            # Kekulé alignment replaces aromatic bonds with explicit bond orders.
            # Their atoms must also leave the aromatic representation before a
            # subsequent physical edit can open the ring.
            for edit in edits:
                if edit['before'] == 1.5 and edit['after'] != 1.5:
                    for i in edit['atoms']:
                        rw.GetAtomWithIdx(i).SetIsAromatic(False)
        if field == 'resonance_edits' and any(e['before'] == 1.5 for e in edits):
            aromatic_atoms = {i for edit in edits if edit['before'] == 1.5 for i in edit['atoms']}
            for i in aromatic_atoms:
                rw.GetAtomWithIdx(i).SetIsAromatic(False)
            for bond in rw.GetBonds():
                if bond.GetBeginAtomIdx() in aromatic_atoms and bond.GetEndAtomIdx() in aromatic_atoms:
                    bond.SetIsAromatic(False)
        for edit in edits:
            a, b = edit['atoms']; bond = rw.GetBondBetweenAtoms(a, b)
            before = bond.GetBondTypeAsDouble() if bond else 0
            if before != edit['before']:
                raise ValueError((field, 'bond precondition mismatch', edit, before))
            if bond:
                rw.RemoveBond(a, b)
            if edit['after']:
                rw.AddBond(a, b, bond_types[edit['after']])
        if field == 'resonance_edits':
            charge_changes('resonance_charge_edits')
            radical_changes('resonance_radical_edits')
    charge_changes('charge_edits')
    radical_changes('radical_edits')
    for i in spec.get('stereo_center_indices', []):
        rw.GetAtomWithIdx(i).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    for edit in spec.get('stereo_edits', []):
        i = edit.get('atom', edit.get('source_index'))
        if edit.get('after') != 'CHI_UNSPECIFIED':
            raise ValueError('Unsupported stereochemical reassignment')
        rw.GetAtomWithIdx(i).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    return rw.GetMol()
