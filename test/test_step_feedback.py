"""Offline verification feedback, precise replay, cache and cooperative stop."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import step_check
from polymer_mechanism_agent.provider import progress_sink, stop_check
from polymer_mechanism_agent.session import execute, internal_tool_definitions
from polymer_pathway_ui.common import write

from test_model_led_steps import _job


def job():
    value = _job()
    value['reactants'][0]['smiles'] = 'CCC'
    return value


def chopping_proposal():
    return {'products': ['[CH3]', '[CH2]C'], 'family': 'sigma homolysis', 'photons': 0}


class StepFeedback(unittest.TestCase):
    def setUp(self):
        step_check._LEDGERS.clear()
        self.addCleanup(step_check._LEDGERS.clear)

    def test_ambiguity_reports_actual_sites_not_the_neighborhood(self):
        ledger = step_check.open_ledger(job())
        raw = step_check.enumerate_legal_events
        def duplicates(*args, **kwargs):
            events = raw(*args, **kwargs)
            return events + [copy.deepcopy(events[0])]
        with patch.object(step_check, 'enumerate_legal_events', side_effect=duplicates):
            outcome = step_check.check_step(ledger, chopping_proposal())
        self.assertEqual(outcome['status'], 'ambiguous')
        self.assertEqual(outcome['matching_event_count'], 2)
        self.assertNotIn('nearby_legal_events', outcome)
        candidates = outcome['matching_legal_events']
        self.assertEqual(len(candidates), 2)
        self.assertTrue(all(e['family'] == 'sigma homolysis' and e['bond_changes'] for e in candidates))
        self.assertEqual(len({tuple(e['bond_changes'][0]['atom_maps']) for e in candidates}), 2)
        self.assertEqual(len({e['event_id'] for e in candidates}), 2)
        self.assertFalse(ledger['edges'])
        site = step_check.check_step(ledger, {'bond_changes': candidates[0]['bond_changes']})
        self.assertEqual(site['status'], 'accepted')
        self.assertEqual(site['event']['event_id'], candidates[0]['event_id'])

    def test_exact_id_and_snapshot_replay(self):
        ledger = step_check.open_ledger(job())
        selected = step_check.check_step(ledger, chopping_proposal())['matching_legal_events'][1]
        accepted = step_check.check_step(ledger, {'event_id': selected['event_id']})
        self.assertEqual(accepted['event']['bond_changes'], selected['bond_changes'])
        self.assertEqual(accepted['reaction_view']['before'], ['CCC'])
        self.assertEqual(accepted['reaction_view']['after'], accepted['event']['products'])
        saved = step_check.ledger_for('second', job(), [accepted['signature']])
        self.assertEqual(saved['node_id'], ledger['node_id'])
        self.assertEqual(step_check.describe_event(saved['network'], saved['edges'][0])['event_id'],
                         accepted['event']['event_id'])
        schema = next(t['function']['parameters'] for t in internal_tool_definitions({})
                      if t['function']['name'] == 'verify_step')
        self.assertIn('event_id', schema['properties'])
        self.assertNotIn('event_id', schema['required'])

    def test_rejected_suggestions_use_requested_family_and_other_filters(self):
        ledger = step_check.open_ledger(job())
        wanted = {'bond_changes': [{'atom_maps': [1, 2], 'before': 9, 'after': 0}],
                  'family': 'sigma homolysis', 'photons': 0, 'consumes_oxygen': False}
        outcome = step_check.check_step(ledger, wanted)
        self.assertEqual(outcome['status'], 'rejected')
        self.assertEqual(outcome['reaction_view'], {'before': ['CCC'], 'after': []})
        self.assertTrue(outcome['nearby_legal_events'])
        self.assertTrue(all(e['family'] == wanted['family'] and e['photons'] == 0
                            and not e['consumes_oxygen'] for e in outcome['nearby_legal_events']))
        unrelated = step_check.check_step(ledger, {'family': 'not_a_rule', 'event_id': 'never-returned'})
        self.assertFalse(unrelated['nearby_legal_events'])

    def test_cheap_malformed_mapped_edit_and_product_inputs_are_distinct(self):
        ledger = step_check.open_ledger(job())
        seed = ledger['node_id']
        with patch.object(step_check, '_events_for', side_effect=AssertionError('Do not enumerate invalid input')):
            for changes in [
                [{'atom_maps': [1, 1], 'before': 1, 'after': 0}],
                [{'atom_maps': [1, 2], 'before': 1, 'after': 1}],
                [{'atom_maps': [1, 2], 'before': 1, 'after': 0},
                 {'atom_maps': [2, 1], 'before': 1, 'after': 2}],
            ]:
                receipt = step_check.check_step(ledger, {'bond_changes': changes})
                self.assertEqual(receipt['reason_code'], 'invalid_mapped_edits')
                self.assertFalse(receipt['validated'])
                self.assertTrue(receipt['mapped_edit_issues'])
            product = step_check.check_step(ledger, {'products': ['CCC', '[miswritten product']})
            self.assertEqual(product['reason_code'], 'invalid_product_smiles')
            self.assertEqual(product['invalid_product_indices'], [2])
        self.assertEqual(ledger['node_id'], seed)
        self.assertFalse(ledger['edges'])

    def test_before_mismatch_and_inactive_maps_are_specific(self):
        ledger = step_check.open_ledger(job())
        original = ledger['node_id']
        event_id, event = next((i, e) for i, e in step_check._events_for(ledger).items()
                               if e['family'] == 'sigma homolysis')
        bond = step_check.describe_event(ledger['network'], event, event_id)['bond_changes'][0]
        wrong = step_check.check_step(ledger, {'bond_changes': [{**bond, 'before': 3}]})
        self.assertEqual(wrong['reason_code'], 'mapped_state_mismatch')
        self.assertFalse(wrong['validated'])
        [issue] = wrong['mapped_edit_issues']
        self.assertEqual(issue['actual_before'], 1)
        self.assertEqual(issue['submitted_before'], 3)
        absent = step_check.check_step(ledger, {'bond_changes': [{**bond, 'atom_maps': [1, 98765]}]})
        self.assertEqual(absent['reason_code'], 'mapped_state_mismatch')
        [issue] = absent['mapped_edit_issues']
        self.assertEqual(issue['unavailable_atom_maps'], [98765])
        self.assertEqual(ledger['node_id'], original)

    def test_exact_mapped_edit_excluded_by_options_or_products(self):
        ledger = step_check.open_ledger(job())
        seed = ledger['node_id']
        event_id, event = next((i, e) for i, e in step_check._events_for(ledger).items()
                               if e['family'] == 'sigma homolysis')
        changes = step_check.describe_event(ledger['network'], event, event_id)['bond_changes']
        base = {'event_id': event_id, 'bond_changes': changes}
        excluded = step_check.check_step(ledger, {**base, 'family': 'not_a_rule', 'photons': 1})
        self.assertEqual(excluded['status'], 'rejected')
        self.assertEqual(excluded['reason_code'], 'matching_bond_edits_excluded_by_options')
        [conflict] = excluded['matching_edit_conflicts']
        self.assertEqual(conflict['event_id'], event_id)
        self.assertEqual(conflict['mismatches']['family']['actual'], event['family'])
        self.assertEqual(conflict['mismatches']['photons'], {'submitted': 1, 'actual': 0})
        products = step_check.check_step(ledger, {**base, 'products': ['CC']})
        self.assertEqual(products['reason_code'], 'matching_bond_edits_different_products')
        [conflict] = products['matching_edit_conflicts']
        self.assertEqual(conflict['mismatches']['products']['submitted'], ['CC'])
        self.assertTrue(conflict['mismatches']['products']['actual_event_products'])
        supported_shape = step_check.check_step(ledger, {'bond_changes': [{**changes[0], 'after': 2}]})
        self.assertEqual(supported_shape['reason_code'], 'no_enumerated_event')
        self.assertTrue(supported_shape['message'])
        self.assertNotIn('\n', supported_shape['message'])
        self.assertFalse(ledger['edges'])
        self.assertEqual(ledger['node_id'], seed)

    def test_repeat_start_rewinds_without_enumeration_and_new_job_invalidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / 'job.json', job())
            state = {'job_path': str(root / 'job.json'), 'search_directory': tmp}
            with patch.object(step_check, 'enumerate_legal_events', wraps=step_check.enumerate_legal_events) as enum:
                first = execute(root, state, 'verify_step', {'state_id': 'start', **chopping_proposal()}, 'a')
                second = execute(root, state, 'verify_step', {'state_id': 'start', **chopping_proposal()}, 'b')
                self.assertEqual(first['matching_legal_events'], second['matching_legal_events'])
                self.assertEqual(enum.call_count, 1)
                selected = first['matching_legal_events'][1]['event_id']
                accepted = execute(root, state, 'verify_step', {'state_id': 'start', 'event_id': selected}, 'c')
                self.assertEqual(enum.call_count, 1)
                self.assertEqual(accepted['steps'], 1)
                self.assertEqual(len(state['verified_signatures']), 1)
                retry = execute(root, state, 'verify_step', {'state_id': 'start', **chopping_proposal()}, 'd')
                self.assertEqual(retry['status'], 'ambiguous')
                self.assertEqual(enum.call_count, 1)
                self.assertFalse(state['verified_signatures'])
                changed = copy.deepcopy(job())
                changed['search']['local'] += 1
                write(root / 'job.json', changed)
                execute(root, state, 'verify_step', chopping_proposal(), 'e')
                self.assertEqual(enum.call_count, 2)

    def test_gap_progress_and_stop_do_not_apply_partial_candidate(self):
        ledger = step_check.open_ledger(job())
        events = []
        sink = progress_sink.set(events.append)
        stop = stop_check.set(lambda: True)
        def fake_run(gap, *, progress_callback, stop_requested):
            progress_callback({'expanded': 2, 'depth': 1, 'candidate_paths': 0})
            self.assertTrue(stop_requested())
            return {'expanded': 2, 'stop_reason':'user_stopped', 'paths':[{'steps': [{}]}]}
        try:
            with patch('mechanism_api.run_task', side_effect=fake_run):
                outcome = step_check.run_gap(ledger, 'C', 2, 3)
        finally:
            stop_check.reset(stop)
            progress_sink.reset(sink)
        self.assertEqual(outcome['status'], 'interrupted')
        self.assertEqual(outcome['stop_reason'], 'user_stopped')
        self.assertFalse(outcome['signatures'])
        self.assertFalse(ledger['edges'])
        self.assertEqual(events[0]['kind'], 'search_progress')
        self.assertEqual(events[0]['expanded'], 2)

    def test_radical_absorption_skip_and_empty_gap_storage_gate(self):
        ledger = step_check.open_ledger({
            'mode': 'paths', 'reactants': ['CC(=O)[CH2]'],
            'target': {'smiles': 'C=O', 'scope': 'molecule'},
            'conditions': {'allow_thermal': True, 'max_photons': 1},
            'search': {'depth': 2, 'budget': 4},
        })
        skipped = step_check.check_step(ledger, {'photons': 1, 'products': ['C']})
        self.assertEqual(skipped['reason_code'], 'photo_absorption_forbidden_radical')
        self.assertIn('radical', skipped['message'])
        self.assertEqual(skipped['detail']['rule_skips'][0]['code'], 'photo_absorption_forbidden_radical')
        found = {'paths': [], 'stop_reason': 'frontier_exhausted', 'expanded': 0,
                 'path_storage_trace': [{'reason': 'path quota already reached'}]}
        with patch('mechanism_api.run_task', return_value=found):
            gap = step_check.run_gap(ledger, 'C', 1, 1)
        self.assertEqual(gap['status'], 'rejected')
        self.assertEqual(gap['reason_code'], 'path_quota_reached')
        self.assertIn('quota', gap['message'])


if __name__ == '__main__':
    unittest.main()
