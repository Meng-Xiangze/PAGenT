import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism_agent"))

from disk_backend.src.mechanism_io import verify_result
from polymer_mechanism_agent.session import _route_fallback, execute
from polymer_mechanism_agent.step_check import check_step, open_ledger
from polymer_mechanism_agent.store import digest, write
from polymer_mechanism_agent.verified_branch import search_verified_prefix


class VerifiedBranchTests(unittest.TestCase):
    def prepare(self):
        ledger = open_ledger({
            'reactants': ['[CH3:1]', '[CH3:2]', '[OH:3]', '[H:4]'],
            'target': {'smiles': 'O'},
            'search': {'depth': 4, 'budget': 8},
        })
        step = check_step(ledger, {
            'bond_changes': [{'atom_maps': [1, 2], 'before': 0, 'after': 1}],
            'family': 'radical recombination',
        })
        self.assertEqual(step['status'], 'accepted')
        return ledger

    def test_exact_prefix_is_part_of_independently_verified_path(self):
        ledger = self.prepare()
        tip, signature, nodes = ledger['node_id'], list(ledger['saved_signatures']), set(ledger['session']['nodes'])
        result = search_verified_prefix(ledger, depth=2, count=1)
        self.assertEqual(len(result['paths']), 1)
        self.assertEqual(verify_result(result)['status'], 'passed')
        self.assertEqual(result['paths'][0]['steps'][0]['family'], 'radical recombination')
        self.assertEqual(ledger['node_id'], tip)
        self.assertEqual(ledger['saved_signatures'], signature)
        self.assertEqual(set(ledger['session']['nodes']), nodes)

    def test_explicit_approval_branches_without_rebuilding_the_job(self):
        ledger = self.prepare()
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            directory = root / 'old'
            directory.mkdir()
            job = ledger['job']
            write(directory/'job.json', job)
            state = {'language': 'en', 'intent': {'path_count': 1}, 'job_path': str(directory/'job.json'),
                     'search_directory': str(directory), 'task_digest': digest(job), 'task_review_pending':True,
                     'verified_job_digest': digest(job), 'verified_signatures': ledger['saved_signatures'],
                     'last_user_text': 'Look a bit further from here.'}
            original = deepcopy(state)
            args = {'approval_quote': state['last_user_text'], 'resume_requested': True, 'task_digest': state['task_digest'], 'depth': 2, 'path_count': 1}
            self.assertEqual(_route_fallback(state, 'continue_search', {})['reason'], 'resume_not_requested')
            self.assertIsNone(_route_fallback(state, 'continue_search', args))
            outcome = execute(root, state, 'continue_search', args, 'branch')
            self.assertTrue(outcome['from_verified_state'])
            self.assertEqual(outcome['status'], 'hit')
            self.assertEqual(outcome['verification']['status'], 'passed')
            self.assertEqual(state['job_path'], original['job_path'])
            self.assertEqual(state['verified_signatures'], original['verified_signatures'])
            self.assertTrue(Path(state['result_path']).is_relative_to(root/'branches'))
            state['turn_started']=10
            state['journal']={'branch':{'tool':'continue_search','status':'complete','completed_at':11,
                                       'result':{**outcome,'task_used':state['task_digest']}}}
            second=execute(root,state,'continue_search',args,'duplicate')
            self.assertTrue(second['reused'])
            self.assertFalse(second['executed'])
            self.assertEqual(len(list((root/'branches').iterdir())),1)
