import tempfile
import unittest
from pathlib import Path

from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.mechanism_search import run_job
from polymer_mechanism_agent.session import execute, model_state


class OpenSupplyAgentTests(unittest.TestCase):
    def test_open_oxygen_is_an_actual_nonchemical_feed_with_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            state = {'language': 'en'}
            args = {'material': None, 'target_smiles': 'CO[O]', 'thermal': True,
                    'photons': 0, 'oxygen_reservoir': 'X3Sigma_g-',
                    'reactants': [{'smiles': '[CH3]', 'count': 1, 'role': 'reactant'}],
                    'research_scope': 'other'}
            built = execute(Path(directory), state, 'build_search_task', args, 'build')
            self.assertTrue(built['validated'])
            supply = built['initial_state']['available_oxygen_supply']
            self.assertEqual(model_state(state)['Current verified mixture']['available_oxygen_supply'], supply)
            accepted = execute(directory, state, 'verify_step', {'event_id': supply['event_id']}, 'feed')
            self.assertEqual(accepted['step_kind'], 'supply')
            self.assertFalse(accepted['chemical_step'])
            self.assertEqual(accepted['steps'], 0)
            self.assertEqual(len(supply['atom_maps']), 2)
            self.assertEqual([r['oxygen_term'] for r in accepted['state'] if r['token_kind'] == 'O'], ['X3Sigma_g-'])
            ids = [2, *supply['atom_maps']]
            lookup = execute(directory, state, 'inspect_current_mixture',
                             {'atom_maps': ids, 'family': 'triplet O2 radical capture'}, 'lookup')
            event = lookup['legal_candidates'][0]
            path = execute(directory, state, 'verify_step', {'event_id': event['event_id']}, 'react')
            self.assertEqual(path['steps'], 1)
            self.assertTrue(path['target_reached'])
            self.assertEqual(path['verification']['status'], 'passed')

    def test_open_light_is_not_dark_and_counts_actual_absorption(self):
        job = {'reactants': ['CC(=[18O])[17O]C'], 'target': {'smiles': '[CH3]'},
               'conditions': {'allow_thermal': False, 'enable_ionic': False, 'max_photons': None},
               'search': {'depth': 2, 'budget': 12, 'beam': 16, 'local': 64, 'stop_after_paths': 1}}
        result = run_job(job, include_checkpoint=False)
        self.assertIsNone(result['job']['conditions']['max_photons'])
        self.assertEqual(result['paths'][0]['photons'], 1)
        self.assertEqual(verify_result(result)['status'], 'passed')
