"""Evidence from real continuation events and mapped bond-edit differences."""
import unittest

from polymer_mechanism_agent import step_check
from test_model_led_steps import _job


class ContinuationFeedback(unittest.TestCase):
    def test_reject_pe_chemistry_then_materialize_real_continuation(self):
        ledger = step_check.open_ledger({
            'polymer': {'repeat_smiles': '[*:1]CC[*:2]', 'minimum_repeats': 1},
            'mode': 'paths', 'target': {'smiles': 'C=C', 'scope': 'molecule'},
            'conditions': {'allow_thermal': True}, 'search': {'depth': 3, 'budget': 8},
        })
        original = ledger['node_id']
        rejected = step_check.check_step(ledger, {'family': 'sigma homolysis',
            'bond_changes': [{'atom_maps': [1, 2], 'before': 1, 'after': 0}]})
        self.assertEqual(rejected['status'], 'rejected')
        self.assertTrue(rejected['continuation_required'])
        self.assertIn('verify_step', rejected['next_action'])
        self.assertEqual(ledger['node_id'], original)
        choices = rejected['continuation_options']
        self.assertGreater(len(choices), 0)
        self.assertLessEqual(len(choices), 3)
        real_events = step_check._events_for(ledger)
        self.assertGreater(len(real_events), len(choices))
        for choice in choices:
            actual = real_events[choice['event_id']]
            self.assertEqual(actual['event_kind'], 'context_expansion')
            self.assertEqual(choice['required_atom_maps'], actual['required_maps'])
            self.assertEqual(set(choice['materialized_atom_maps']),
                             {atom['map'] for atom in actual['expansion_delta']})
        picked = choices[0]
        with_edits = step_check.check_step(ledger, {'event_id': picked['event_id'],
            'bond_changes': [{'atom_maps': [1, 2], 'before': 1, 'after': 0}]})
        self.assertEqual(with_edits['status'], 'rejected')
        accepted = step_check.check_step(ledger, {'event_id': picked['event_id']})
        self.assertEqual(accepted['status'], 'accepted')
        self.assertEqual(accepted['step_kind'], 'representation')
        self.assertFalse(accepted['chemical_step'])
        self.assertEqual(accepted['steps'], 0)
        self.assertFalse(accepted['target_reached'])
        self.assertIsNone(accepted['result'])
        self.assertNotEqual(ledger['node_id'], original)
        for number in picked['materialized_atom_maps']:
            self.assertTrue(any(f':{number}]' in row['mapped_smiles'] for row in accepted['state']))

    def test_wrong_order_reports_exact_missing_and_extra_for_unique_site(self):
        ledger = step_check.open_ledger(_job())
        events = step_check._events_for(ledger)
        identity, edge = next((key, value) for key, value in events.items()
                              if value['family'] == 'sigma homolysis')
        mapped = step_check.describe_event(ledger['network'], edge, identity)['bond_changes'][0]
        proposed = {**mapped, 'after': 2}
        rejected = step_check.check_step(ledger, {'family': edge['family'], 'bond_changes': [proposed]})
        self.assertEqual(rejected['status'], 'rejected')
        self.assertNotIn('continuation_required', rejected)
        feedback = rejected['bond_edit_feedback']
        self.assertEqual(feedback['event_id'], identity)
        self.assertEqual(feedback['missing_bond_changes'], [{**mapped, 'atom_maps': sorted(mapped['atom_maps'])}])
        self.assertEqual(feedback['extra_bond_changes'], [{**proposed, 'atom_maps': sorted(mapped['atom_maps'])}])
        self.assertFalse(ledger['edges'])
        self.assertNotIn('tied_event_ids', feedback)

    def test_tied_sites_still_return_missing_and_extra_edits(self):
        def edge(left, right):
            return {'event_kind': 'chemical_reaction', 'source_atom_maps': [left, right],
                    'physical_edits': [{'atoms': [0, 1], 'before': 1, 'after': 0}]}
        wanted = (((5, 7), 1, 2),)
        feedback = step_check._bond_edit_feedback(wanted, [
            ('event-a', edge(5, 6)), ('event-b', edge(5, 8))])['bond_edit_feedback']
        self.assertEqual(feedback['tied_event_ids'], ['event-a', 'event-b'])
        self.assertEqual({row['event_id'] for row in feedback['events']}, {'event-a', 'event-b'})
        self.assertTrue(all(row['missing_bond_changes'] and row['extra_bond_changes'] for row in feedback['events']))

    def test_window_too_small_lists_continuation_ids(self):
        events = step_check._EventSet()
        events.update({
            'c1': {'event_kind': 'context_expansion'},
            'c2': {'event_kind': 'context_expansion'},
            'chem': {'event_kind': 'chemical_reaction'},
        })
        events.support_causes = {((((1, 2), 1, 0),), 'sigma homolysis', 'rule.a'): {'c1', 'c2'}}
        proposal = {'photons': 0, 'consumes_oxygen': False, 'family': 'sigma homolysis'}
        ids = step_check._window_continuation_ids(events, (((1, 2), 1, 0),), proposal, {})
        self.assertEqual(set(ids), {'c1', 'c2'})
        only = step_check._EventSet()
        only.update({
            'c1': {'event_kind': 'context_expansion'},
            'c2': {'event_kind': 'context_expansion'},
        })
        listed = step_check._window_continuation_ids(
            only, None, {}, {'continuation_reason': 'only_expansion_events'})
        self.assertEqual(listed, [])
        grown = step_check._EventSet()
        grown.update({
            'c1': {'event_kind': 'context_expansion', 'expansion_delta': [{'map': 4, 'element': 'C'}]},
            'idle': {'event_kind': 'context_expansion'},
        })
        self.assertEqual(step_check._window_continuation_ids(
            grown, None, {}, {'continuation_reason': 'only_expansion_events'}), ['c1'])
