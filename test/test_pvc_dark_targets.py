"""Live-equivalent PVC planner sequence: declared targets and dark light."""
import tempfile
import unittest
from pathlib import Path

from polymer_mechanism_agent.session import execute

PVC = '[*:1][CH2:2][CH:3]([Cl:4])[CH2:5][CH:6]([Cl:7])[CH2:8][CH:9]([Cl:10])[*:11]'
CCl_CLEAVAGE = {
    'state_id': 'start',
    'bond_changes': [{'atom_maps': [3, 4], 'before': 1, 'after': 0}],
    'family': None,
    'photons': None,
    'consumes_oxygen': None,
}
ELIMINATION = {
    'state_id': 'start',
    'bond_changes': [
        {'atom_maps': [5, 6], 'before': 1, 'after': 2},
        {'atom_maps': [5, 15], 'before': 1, 'after': 0},
        {'atom_maps': [6, 7], 'before': 1, 'after': 0},
        {'atom_maps': [7, 15], 'before': 0, 'after': 1},
    ],
    'family': None,
    'photons': None,
    'consumes_oxygen': None,
}


class PvcDarkTargets(unittest.TestCase):
    def test_dark_job_rejects_photohomolysis_and_records_elimination_to_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'journal': {}, 'messages': []}
            defined = execute(root, state, 'define_structure', {
                'name': 'PVC three-unit segment',
                'mapped_smiles': PVC,
                'assumptions': ['Dark, anaerobic thermal aging of PVC.'],
                'targets': [
                    {'mode': 'formed', 'smiles': 'Cl', 'name': 'HCl'},
                    {'mode': 'formed', 'smarts': 'C=C', 'scope': 'polymer_fragment'},
                ],
                'photons': 0,
            }, 'define')
            self.assertEqual(defined['status'], 'structure_ready')
            self.assertTrue(defined['target_declared'])
            self.assertEqual(defined['light'], 'dark')
            self.assertEqual(defined['photons'], 0)

            # Same first check_steps as the PVC GUI run: C–Cl cleavage, no family, photons omitted.
            rejected = execute(root, state, 'verify_step', CCl_CLEAVAGE, 'homo')
            self.assertEqual(rejected['status'], 'rejected')
            self.assertIn('dark', str(rejected).lower())
            self.assertNotEqual((rejected.get('event') or {}).get('rule_id'),
                                'photo.absorption.carbon_halogen')

            photo = execute(root, state, 'verify_step', {
                **CCl_CLEAVAGE,
                'family': 'C–halogen photohomolysis',
                'photons': 1,
            }, 'photo')
            self.assertEqual(photo['status'], 'rejected')
            self.assertEqual(photo.get('reason_code'), 'light_forbidden')
            self.assertEqual(photo['light'], 'dark')

            accepted = execute(root, state, 'verify_step', ELIMINATION, 'elim')
            self.assertEqual(accepted['status'], 'accepted')
            self.assertEqual(accepted['event']['rule_id'], 'concerted.pi_xy_elimination')
            self.assertTrue(accepted['target_declared'])
            self.assertEqual(accepted['light'], 'dark')

            submitted = execute(root, state, 'submit_mechanism', {
                'steps': [{'bond_changes': ELIMINATION['bond_changes'],
                           'event_id': accepted['event']['event_id']}],
            }, 'submit')
            self.assertEqual(submitted['status'], 'accepted', submitted)
            self.assertTrue(submitted['target_declared'])
            self.assertEqual(submitted['light'], 'dark')
            self.assertNotIn('No target product was declared', submitted.get('message') or '')
            verification = submitted.get('verification') or {}
            self.assertEqual(verification.get('paths_replayed'), 1)


if __name__ == '__main__':
    unittest.main()
