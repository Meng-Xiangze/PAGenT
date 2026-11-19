"""A target the feed cannot supply is rejected before any search starts."""
import tempfile
import unittest
from pathlib import Path

from polymer_mechanism_agent.session import execute


def _task(smiles, reactants=None):
    return {'material': 'PTFE', 'target_smiles': smiles, 'target_scope': 'molecule',
            'thermal': True, 'photons': 0, 'reactants': reactants or [], 'path_count': 1}


class TargetElements(unittest.TestCase):
    def test_ptfe_rejects_a_hydrogen_containing_target_before_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = {}
            rejected = execute(tmp, state, 'build_search_task', _task('C=C(F)F'), 'bad')
            self.assertFalse(rejected['validated'])
            self.assertEqual(rejected['formula'], 'C2H2F2')
            self.assertIn('C2H2F2', rejected['message'])
            self.assertIn('no H source', rejected['message'])
            self.assertNotIn('job_path', state)
            self.assertEqual(list(Path(tmp).rglob('job.json')), [])
            accepted = execute(tmp, {}, 'build_search_task', _task('FC(F)=C(F)F'), 'tfe')
            self.assertTrue(accepted['validated'])
            watered = execute(tmp, {}, 'build_search_task', _task('C=C(F)F', [
                {'smiles': 'O', 'count': 1, 'role': 'explicit_reagent'}]), 'water')
            self.assertTrue(watered['validated'])


if __name__ == '__main__':
    unittest.main()
