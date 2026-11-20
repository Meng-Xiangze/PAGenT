"""Gap results reflect exact replay, not just the bounded search's candidate."""
import unittest
from unittest.mock import patch

from polymer_mechanism_agent import step_check
from test.test_model_led_steps import _job


class GapReceipt(unittest.TestCase):
    def test_partial_gap_keeps_only_exact_replayed_prefix(self):
        ledger = step_check.open_ledger(_job())
        _, edge = self._first_homolysis(ledger)
        found = {'paths': [{'steps': [edge, {'family': 'unreplayable'}, {'family': 'later'}]}],
                 'stop_reason': 'min_paths'}
        with patch('mechanism_api.run_task', return_value=found):
            result = step_check.run_gap(ledger, 'C', 2, 10)
        self.assertEqual(result['status'], 'partial')
        self.assertFalse(result['gap_target_reached'])
        self.assertFalse(result['target_reached'])
        self.assertEqual(len(result['signatures']), 1)
        self.assertEqual(result['unapplied_families'], ['unreplayable', 'later'])
        self.assertEqual(len(result['state']), 2)

    def test_fully_replayed_gap_reports_its_endpoint_not_original_target(self):
        ledger = step_check.open_ledger(_job())
        _, edge = self._first_homolysis(ledger)
        local_target = step_check._product_key(ledger['network'], edge)[0]
        found = {'paths': [{'steps': [edge]}], 'stop_reason': 'min_paths'}
        with patch('mechanism_api.run_task', return_value=found):
            result = step_check.run_gap(ledger, local_target, 1, 10)
        self.assertEqual(result['status'], 'hit')
        self.assertTrue(result['gap_target_reached'])
        self.assertFalse(result['target_reached'])
        self.assertIn(local_target, {row['smiles'] for row in result['state']})

    def test_candidate_without_any_replay_is_not_a_miss_or_hit(self):
        ledger = step_check.open_ledger(_job())
        found = {'paths': [{'steps': [{'family': 'unreplayable'}]}]}
        with patch('mechanism_api.run_task', return_value=found):
            result = step_check.run_gap(ledger, 'C', 2, 10)
        self.assertEqual(result['status'], 'unreplayed')
        self.assertFalse(result['gap_target_reached'])
        self.assertEqual(result['signatures'], [])
        self.assertEqual(len(result['state']), 1)

    @staticmethod
    def _first_homolysis(ledger):
        return next((identity, event) for identity, event in step_check._events_for(ledger).items()
                    if event['family'] == 'sigma homolysis')
