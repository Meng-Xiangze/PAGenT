"""Check that a Kekulé representation can be edited and replayed."""
import sys
import unittest
from pathlib import Path

ROOT = (Path(__file__).resolve().parents[1] / 'mechanism')
sys.path[:0] = [str(ROOT), str(ROOT.parent / 'test')]
from acceptance import setup
setup()
from rdkit import Chem
from disk_backend.src.photochemical_event_rules import apply_spec


class AromaticAlignmentTests(unittest.TestCase):
    def test_opened_ring_and_untouched_aromatic_component(self):
        source = Chem.MolFromSmiles('c1ccccc1.c1ccccc1')
        kekule = Chem.Mol(source)
        Chem.Kekulize(kekule, clearAromaticFlags=True)
        first_component = set(Chem.GetMolFrags(source)[0])
        alignment = []
        for bond in source.GetBonds():
            a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            if a in first_component and b in first_component:
                alignment.append({'atoms': [a, b], 'before': 1.5,
                                  'after': kekule.GetBondBetweenAtoms(a, b).GetBondTypeAsDouble()})
        removed = next(edit for edit in alignment if edit['after'] == 1)
        a, b = removed['atoms']
        spec = {'initial_representation_edits': alignment,
                'physical_edits': [{'atoms': [a, b], 'before': 1, 'after': 0}],
                'radical_edits': [{'atom': a, 'before': 0, 'after': 1},
                                  {'atom': b, 'before': 0, 'after': 1}]}
        product = apply_spec(source, spec)
        Chem.SanitizeMol(product)
        self.assertEqual(sum(atom.GetNumRadicalElectrons() for atom in product.GetAtoms()), 2)
        self.assertTrue(all(product.GetAtomWithIdx(i).GetIsAromatic() for i in range(6, 12)))
        self.assertFalse(any(product.GetAtomWithIdx(i).GetIsAromatic() for i in range(6)))
        self.assertIsNone(product.GetBondBetweenAtoms(a, b))


if __name__ == '__main__':
    unittest.main()
