"""Live-equivalent acid-hydrolysis sequence: hydronium opens ionic channels."""
import tempfile
import unittest
from pathlib import Path

from polymer_mechanism_agent.session import execute

PLA_ACID = (
    '[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])'
    '[O:11][CH:12]([CH3:13])[C:14](=[O:15])[OH:16].[OH2:17].[OH2:18].[OH3+:19]'
)
# Same first check_steps as the English case-17 run: hydronium protonates the
# terminal ester carbonyl oxygen. Map 38 is the hydrogen numbered by the engine.
PROTONATION = {
    'state_id': 'start',
    'bond_changes': [
        {'atom_maps': [19, 38], 'before': 1, 'after': 0},
        {'atom_maps': [5, 38], 'before': 0, 'after': 1},
    ],
    'family': 'proton transfer',
    'photons': None,
    'consumes_oxygen': None,
}


class HydrolysisIonic(unittest.TestCase):
    def test_hydronium_in_the_pool_opens_ionic_and_accepts_carbonyl_protonation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'journal': {}, 'messages': []}
            defined = execute(root, state, 'define_structure', {
                'name': 'PLA trimer in acidic water',
                'mapped_smiles': PLA_ACID,
                'assumptions': ['Acid-catalysed hydrolysis; hydronium and water are in the pool.'],
                'targets': [{'mode': 'final', 'smiles': 'CC(O)C(=O)O', 'name': 'lactic acid'}],
            }, 'define')
            self.assertEqual(defined['status'], 'structure_ready')
            self.assertTrue(defined['target_declared'])
            self.assertTrue(defined['ionic'], defined)

            accepted = execute(root, state, 'verify_step', PROTONATION, 'protonate')
            self.assertEqual(accepted['status'], 'accepted', accepted)
            self.assertTrue(accepted['ionic'])
            self.assertIn('proton', (accepted.get('event') or {}).get('rule_id', '').lower()
                          + str((accepted.get('event') or {}).get('family') or '').lower())

    def test_ionic_field_records_and_can_be_set_without_a_charged_species(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'journal': {}, 'messages': []}
            defined = execute(root, state, 'define_structure', {
                'name': 'PLA trimer with water',
                'mapped_smiles': '[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[OH:11].[OH2:12]',
                'assumptions': ['No charged species written yet.'],
                'targets': [{'mode': 'final', 'smiles': 'CC(O)C(=O)O', 'name': 'lactic acid'}],
            }, 'define')
            self.assertEqual(defined['status'], 'structure_ready')
            self.assertFalse(defined['ionic'])

            enabled = execute(root, state, 'define_structure', {
                'name': 'PLA trimer with water',
                'mapped_smiles': '[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[OH:11].[OH2:12]',
                'assumptions': ['Acid-catalysed hydrolysis, so ionic channels are on.'],
                'targets': [{'mode': 'final', 'smiles': 'CC(O)C(=O)O', 'name': 'lactic acid'}],
                'ionic': True,
            }, 'enable')
            self.assertEqual(enabled['status'], 'structure_ready')
            self.assertTrue(enabled['ionic'])


if __name__ == '__main__':
    unittest.main()
