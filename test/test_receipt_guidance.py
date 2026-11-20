"""Tool handoff policy uses receipts, never substitute chemistry or real searches."""
import unittest

from polymer_mechanism_agent.receipt_guidance import receipt_guidance


class ReceiptGuidanceTests(unittest.TestCase):
    def test_accepted_step_uses_state_and_keeps_only_exposed_fact_keys(self):
        raw = {'status': 'accepted', 'event': {'key': 'edge'}, 'state': ['actual mixture'],
               'model_secret_fixture': 'do not echo', 'target_reached': False}
        out = receipt_guidance('verify_step', raw, 'en', {'state': raw['state'], 'target_reached': False})
        self.assertEqual(out['next_action']['code'], 'use_accepted_state')
        self.assertEqual(out['next_action']['tool'], 'verify_step')
        self.assertEqual(out['usable_facts'], ['state', 'target_reached'])
        self.assertNotIn('actual mixture', str(out))
        self.assertNotIn('model_secret_fixture', str(out))

    def test_negative_chemistry_cannot_become_a_success_hint(self):
        checks = [
            ('verify_step', {'status': 'ambiguous', 'matching_legal_events': [{'event_id': 'A'}]},
             'disambiguate_event'),
            ('verify_step', {'status': 'rejected', 'bond_edit_feedback': {'missing': ['bond']}},
             'correct_reported_bond_edits'),
            ('verify_step', {'status': 'rejected', 'nearby_legal_events': [{'event_id': 'B'}]},
             'compare_candidate_events'),
            ('verify_step', {'status': 'rejected', 'reason': 'unsupported'},
             'report_rejected_input'),
            ('build_search_task', {'status': 'waiting_user', 'validated': False,
                                   'question': {'question': 'Which product?'}}, 'wait_for_user'),
            ('search_gap', {'status': 'no_hit', 'stop_reason': 'depth_limit'}, 'report_no_hit'),
            ('search_paths', {'path_count': 0, 'stop_reason': 'frontier_exhausted'}, 'report_no_hit'),
            ('search_paths', {'path_count': 0, 'mode': 'network'}, 'report_network'),
            ('continue_search', {'stop_reason': 'user_stopped', 'path_count': 1}, 'honor_stop'),
        ]
        for tool, result, code in checks:
            with self.subTest(tool=tool, code=code):
                for language in ('zh', 'en'):
                    out = receipt_guidance(tool, result, language)
                    self.assertEqual(out['next_action']['code'], code)
                    if code.startswith(('report_', 'wait_', 'honor_')):
                        self.assertNotIn('tool', out['next_action'])

    def test_continuation_and_partial_gap_distinguish_real_step_from_representation(self):
        actual = {'status': 'rejected', 'continuation_required': True,
                  'continuation_options': [{'event_id': 'actual link'}]}
        self.assertEqual(receipt_guidance('verify_step', actual)['next_action']['code'], 'use_explicit_continuation')
        self.assertEqual(receipt_guidance('verify_step', {**actual, 'continuation_options': []})['next_action']['code'],
                         'report_missing_continuation')
        expanded = {'status': 'accepted', 'step_kind': 'representation', 'state': ['expanded graph']}
        self.assertEqual(receipt_guidance('verify_step', expanded)['next_action']['code'], 'use_expanded_representation')
        hit = {'status': 'hit', 'gap_target_reached': True, 'target_reached': False, 'applied_steps': [{'event_id': 'A'}]}
        self.assertEqual(receipt_guidance('search_gap', hit)['next_action']['code'], 'use_replayed_intermediate')
        for partial in ({'status': 'partial'}, {'unreplayed': ['family']}, {'unapplied_families': ['family']}):
            self.assertEqual(receipt_guidance('search_gap', {**hit, **partial})['next_action']['code'],
                             'report_partial_gap_replay')

    def test_final_path_requires_saved_passed_replay(self):
        hit = {'status': 'accepted', 'target_reached': True, 'recorded_path': True,
               'verification': {'status': 'pending'}}
        self.assertEqual(receipt_guidance('verify_step', hit)['next_action']['code'], 'report_unverified_candidate')
        passed = {**hit, 'verification': {'status': 'passed'}}
        self.assertEqual(receipt_guidance('verify_step', passed)['next_action']['tool'], 'review_paths')

    def test_error_and_public_source_status_give_distinct_actions(self):
        sources = [
            ('continue_search', {'error': 'Ask the user to approve this depth before continuation'}, 'wait_for_user'),
            ('continue_search', {'error': 'No saved search checkpoint'}, 'report_missing_checkpoint'),
            ('verify_step', {'error': 'bad field', 'error_code': 'invalid_arguments'}, 'correct_reported_fields'),
            ('verify_step', {'error': 'worker crashed'}, 'report_or_correct_tool_error'),
            ('web_search', {'status': 'results', 'results': [{'url': 'example'}]}, 'read_public_source'),
            ('read_source', {'status': 'extracted', 'focus_status': 'not_located'}, 'report_source_gap'),
            ('read_source', {'status': 'paywall'}, 'report_public_source_limit'),
        ]
        for tool, result, code in sources:
            with self.subTest(tool=tool, code=code):
                self.assertEqual(receipt_guidance(tool, result, 'en')['next_action']['code'], code)


if __name__ == '__main__':
    unittest.main()
