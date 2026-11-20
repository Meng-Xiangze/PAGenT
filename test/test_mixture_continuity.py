"""A fresh model turn can read the actual accepted state without any engine work."""
import json
import tempfile
import unittest
from unittest.mock import patch

from polymer_mechanism_agent import session


START = [{'token_kind': 'G', 'mapped_smiles': '[CH3:1][CH3:2]'}]
ADVANCED = [{'token_kind': 'G', 'mapped_smiles': '[CH3:1]'},
            {'token_kind': 'G', 'mapped_smiles': '[CH3:2]'}]


class MixtureContinuity(unittest.TestCase):
    def historical(self):
        return {
            'task_digest': 'current', 'verified_job_digest': 'current',
            'verified_signatures': [json.dumps({'event_id': 'split'})], 'language': 'en',
            'messages': [
                {'role': 'assistant', 'tool_calls': [{'id': 'first', 'function': {'name': 'verify_step'}}],
                 'created_at': 1},
                {'role': 'tool', 'tool_call_id': 'first', 'content': 'old tool state'},
                {'role': 'user', 'content': 'Continue from the previous state.'},
            ],
            'turn_started': 2,
            'journal': {
                'build': {'status': 'complete', 'tool': 'build_search_task',
                          'result': {'validated': True, 'task_digest': 'current',
                                     'initial_state': {'species': START}}},
                'first': {'status': 'complete', 'tool': 'verify_step',
                          'result': {'status': 'accepted', 'task_used': 'current',
                                     'event': {'event_id': 'split'}, 'photons': 0, 'state': ADVANCED}},
                'gap': {'status': 'complete', 'tool': 'search_gap',
                        'result': {'status': 'no_hit', 'task_used': 'current', 'state': ADVANCED}},
                'bad': {'status': 'complete', 'tool': 'verify_step',
                        'arguments': {'state_id': 'start'}, 'result': {'error': 'malformed'}},
            },
        }

    def test_fresh_turn_has_exact_previous_state_even_after_native_history_compaction(self):
        state = self.historical()
        with patch('polymer_mechanism_agent.step_check._events_for',
                   side_effect=AssertionError('must not enumerate')):
            messages = session.provider_messages(state)
            self.assertFalse(any(row.get('tool_call_id') == 'first' for row in messages))
            self.assertIn('[CH3:2]', messages[-1]['content'])
            with tempfile.TemporaryDirectory() as tmp:
                receipt = session.execute(tmp, state, 'inspect_current_mixture', {}, 'read')
        self.assertEqual(receipt['status'], 'recorded')
        self.assertEqual(receipt['state_id'], 'current')
        self.assertEqual(receipt['species'], ADVANCED)
        self.assertEqual(receipt['verified_transition_count'], 1)

    def test_no_state_from_prior_task_or_different_signature(self):
        state = self.historical()
        state['task_digest'] = 'new'
        self.assertIsNone(session._current_mixture(state))
        state['task_digest'] = 'current'
        state['verified_signatures'] = [json.dumps({'event_id': 'other'})]
        self.assertIsNone(session._current_mixture(state))

    def test_rejected_restart_and_finished_gap_keep_correct_state(self):
        state = self.historical()
        state['verified_signatures'] = []
        state['journal']['restart'] = {'status': 'complete', 'tool': 'verify_step',
            'arguments': {'state_id': 'start'}, 'result': {'status': 'rejected', 'task_used': 'current'}}
        self.assertEqual(session._current_mixture(state)['species'], START)
        state['journal']['new_gap'] = {'status': 'complete', 'tool': 'search_gap',
            'result': {'status': 'partial', 'task_used': 'current', 'state': ADVANCED,
                       'applied_steps': [{'signature': 'example', 'photons': 1}]}}
        state['verified_signatures'] = ['example']
        self.assertEqual(session._current_mixture(state)['photons_used'], 1)
        self.assertEqual(session._current_mixture(state)['species'], ADVANCED)

    def test_snapshot_pages_without_truncating_mapped_species(self):
        state = {'task_digest': 'new', 'verified_signatures': []}
        long = [{'token_kind': 'C', 'mapped_smiles': '*' * 6000}, *ADVANCED]
        session._save_current_mixture(state, long, call_id='build')
        compact = session._mixture_view(state, compact=True)
        self.assertEqual(compact['species'], [])
        self.assertEqual(compact['next_species_offset'], 0)
        explicit = session._mixture_view(state, offset=0)
        self.assertEqual(explicit['species'], long[:1])
        self.assertEqual(explicit['next_species_offset'], 1)
        self.assertEqual(session._mixture_view(state, offset=1)['species'], ADVANCED)
