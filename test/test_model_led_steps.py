"""A proposed step is legal only when the engine enumerates it, and a live worker is recognized by its token."""
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from polymer_mechanism_agent.step_check import check_step, describe_event, open_ledger
from polymer_pathway_ui.common import write
from polymer_pathway_ui import server
from disk_backend.src.mechanism_search import enumerate_legal_events


def _job():
    return {'mode': 'paths', 'reactants': [{'smiles': 'CCO', 'count': 1, 'role': 'reactant'}],
            'target': {'smiles': 'C', 'scope': 'molecule'},
            'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
            'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': False,
                           'policy': 'restricted_ions'},
            'search': {'depth': 2, 'budget': 4, 'beam': 4, 'family_cap': 8, 'local': 16,
                       'atom_limit': 40, 'stop_after_paths': 1, 'min_photons': 0,
                       'strategy': 'adaptive', 'checkpoint_every': 1000000,
                       'time_budget_seconds': None}}


class ModelLedSteps(unittest.TestCase):
    def test_legal_homolysis_is_accepted_and_a_fake_bond_is_not(self):
        ledger = open_ledger(_job())
        node = ledger['session']['nodes'][ledger['node_id']]
        events = enumerate_legal_events(ledger['network'], ledger['job'], node['tokens'], node['photons'])
        homolysis = next(edge for edge in events if edge.get('family') == 'sigma homolysis')
        accepted = check_step(ledger, {'bond_changes': describe_event(ledger['network'], homolysis)['bond_changes'],
                                       'family': 'sigma homolysis', 'photons': 0})
        self.assertEqual(accepted['status'], 'accepted')
        self.assertEqual(accepted['steps'], 1)
        self.assertTrue(accepted['state'])
        rejected = check_step(ledger, {'bond_changes': [{'atom_maps': [1, 2], 'before': 9, 'after': 0}],
                                       'family': 'sigma homolysis'})
        self.assertEqual(rejected['status'], 'rejected')
        self.assertFalse(rejected['nearby_legal_events'])  # no matching family in the new state

    def test_worker_with_a_whole_second_timestamp_is_still_alive(self):
        token = 'worker-token-model-led'
        child = subprocess.Popen(
            [sys.executable, '-c', 'import time; time.sleep(30)', 'polymer_pathway_ui.worker', token],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(lambda: child.poll() is None and child.kill())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            write(path / 'worker.json', {'pid': child.pid, 'created': 1, 'token': token})
            self.assertTrue(server.alive(path))
            child.terminate()
            child.wait(timeout=10)
            time.sleep(0.1)
            self.assertFalse(server.alive(path))


if __name__ == '__main__':
    unittest.main()
