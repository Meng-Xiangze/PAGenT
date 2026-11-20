import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent.intermediate_selection import available_intermediates, remember_prefix, select_intermediate
from polymer_pathway_ui.common import save_search_result
from polymer_mechanism_agent.step_check import check_step, ledger_for, open_ledger
from polymer_mechanism_agent.store import digest, read, write
from polymer_mechanism_agent.verified_branch import search_verified_prefix


class IntermediateSelectionTests(unittest.TestCase):
    def prepare(self, root):
        ledger = open_ledger({
            'reactants': ['[CH3:1]', '[CH3:2]', '[OH:3]', '[H:4]', '[Cl-:5]'],
            'target': {'smiles': 'O'},
            'conditions': {'max_photons': 0}, 'search': {'depth': 4, 'budget': 8},
        })
        first = check_step(ledger, {
            'bond_changes': [{'atom_maps': [1, 2], 'before': 0, 'after': 1}],
            'family': 'radical recombination',
        })
        self.assertEqual(first['status'], 'accepted')
        job = ledger['job']
        write(root / 'job.json', job)
        state = {'job_path': str(root / 'job.json'), 'task_digest': digest(job),
                 'language': 'en', 'verified_job_digest': digest(job), 'verified_signatures': list(ledger['saved_signatures']),
                 'route_check': {'accepted_call_id': 'old-check'},
                 'review': {'report': 'Keep the earlier report.'}}
        return state, ledger

    def test_can_go_back_then_return_to_longer_checked_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state, ledger = self.prepare(root)
            short = digest(ledger['saved_signatures'])
            self.assertNotIn('saved_intermediate_prefixes', state)
            second = check_step(ledger, {
                'bond_changes': [{'atom_maps': [3, 4], 'before': 0, 'after': 1}],
                'family': 'radical recombination',
            })
            self.assertEqual(second['status'], 'accepted')
            state['verified_signatures'] = list(ledger['saved_signatures'])
            long = digest(ledger['saved_signatures'])
            options = available_intermediates(state)
            self.assertEqual([(row['transition_index'], row['prefix_digest']) for row in options], [(1, short), (2, long)])
            self.assertEqual(available_intermediates(state, limit=1), options[-1:])
            self.assertNotIn('saved_intermediate_prefixes', state)
            review = deepcopy(state['review'])
            receipt = select_intermediate(state, {'prefix_digest': short}, 'select1')
            self.assertEqual((receipt['status'], receipt['verified_transition_count']), ('selected', 1))
            self.assertFalse(receipt['executed_search'])
            self.assertTrue(receipt['complete_mixture'])
            self.assertEqual({row['mapped_smiles'] for row in state['current_mixture']['species'] if 'Cl' in row['smiles']},
                             {'[Cl-:5]'})
            self.assertNotIn('route_check', state)
            self.assertEqual(state['review'], review)
            with patch('polymer_mechanism_agent.step_check.open_ledger', side_effect=AssertionError('replayed twice')):
                selected = ledger_for(tmp, read(root/'job.json'), state['verified_signatures'])
            passed = check_step(selected, {
                'bond_changes': [{'atom_maps': [3, 4], 'before': 0, 'after': 1}],
                'family': 'radical recombination',
            })
            self.assertEqual((passed['status'], passed['target_reached']), ('accepted', True))
            receipt = select_intermediate(state, {'prefix_digest': long}, 'select2')
            self.assertEqual((receipt['status'], receipt['verified_transition_count']), ('selected', 2))

    def test_saved_path_step_replays_exactly_without_modifying_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state, ledger = self.prepare(root)
            result = search_verified_prefix(ledger, depth=2, count=1)
            [path] = result['paths']
            archive = save_search_result(result, root / 'saved')
            state['result_path'] = str(archive)
            result_before = archive.read_bytes()
            first = select_intermediate(state, {'path_digest': digest(path), 'step_number': 1}, 'saved1')
            self.assertEqual(first['status'], 'selected')
            self.assertEqual(state['verified_signatures'], ledger['saved_signatures'])
            second = select_intermediate(state, {'path_digest': digest(path), 'step_number': 2}, 'saved2')
            self.assertEqual((second['status'], second['verified_transition_count']), ('selected', 2))
            self.assertIn('O', [item['smiles'] for item in state['current_mixture']['species']])
            self.assertEqual(archive.read_bytes(), result_before)
            state['result_path'] = str(root / 'newer-branch.json.gz')
            self.assertEqual(select_intermediate(state, {'path_digest': digest(path), 'step_number': 1}, 'old')['status'],
                             'selected')
            self.assertEqual(state['review'], {'report': 'Keep the earlier report.'})
            before = deepcopy(state)
            wrong = select_intermediate(state, {'path_digest': digest(path), 'step_number': 7}, 'wrong')
            self.assertEqual(wrong['reason'], 'invalid_saved_path_step')
            self.assertEqual(state, before)

    def test_slim_result_replays_nonphysical_supply_before_selected_chemical_step(self):
        from mechanism_api import run_task
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            job = open_ledger({'mode': 'paths', 'reactants': ['[CH3]'],
                               'target': {'smiles': 'CO[O]', 'scope': 'molecule'},
                               'conditions': {'oxygen_reservoir': {'oxygen_term': 'X3Sigma_g-'}},
                               'search': {'depth': 1, 'budget': 8, 'stop_after_paths': 1}})['job']
            result = run_task(job)
            [path] = result['paths']
            self.assertEqual(len(path['steps']), 2)
            archive = save_search_result(result, root / 'saved')
            write(root / 'job.json', job)
            state = {'result_path': str(archive), 'job_path': str(root / 'job.json'), 'task_digest': digest(job)}
            receipt = select_intermediate(state, {'path_digest': digest(path), 'step_number': 1}, 'supply')
            self.assertEqual((receipt['status'], receipt['verified_transition_count']), ('selected', 2))
            self.assertEqual(receipt['photons_used'], 0)
            self.assertIn('1000000000', receipt['species'][0]['mapped_smiles'])
            self.assertEqual(state['current_mixture']['available_oxygen_supply']['occurrence'], 2)

    def test_stale_and_nonexact_selectors_do_not_change_current_mixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state, ledger = self.prepare(root)
            identifier = remember_prefix(state)
            for args, reason in (
                ({'prefix_digest': identifier[:10]}, 'unknown_intermediate_prefix'),
                ({'prefix_digest': identifier, 'path_digest': 'other', 'step_number': 1}, 'invalid_intermediate_selector'),
            ):
                before = deepcopy(state)
                self.assertEqual(select_intermediate(state, args, 'select')['reason'], reason)
                self.assertEqual(state, before)
            state['saved_intermediate_prefixes'][identifier]['task_digest'] = 'different task'
            state.pop('verified_signatures')
            self.assertEqual(select_intermediate(state, {'prefix_digest': identifier}, 'select')['reason'],
                             'unknown_intermediate_prefix')
