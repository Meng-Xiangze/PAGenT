import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import connection, provider, session


def request(cid, name, **args):
    return {'id': cid, 'type': 'function',
            'function': {'name': name, 'arguments': json.dumps(args)}}


class RouteFallback(unittest.TestCase):
    def test_dispatch_waits_for_observed_route_and_bounded_gap(self):
        args = {'task_digest': 'task'}
        step = {'state_id': 'start', 'bond_changes': None, 'products': ['CC'],
                'family': None, 'photons': None, 'consumes_oxygen': None}
        build = {'material': 'PE', 'target_smiles': 'C=C', 'thermal': True,
                 'research_scope': 'other', 'photons': 0, 'reactants': []}
        batches = iter([
            [request('build', 'build_search_task', **build)],
            [request('early', 'search_paths', **args), request('gap_early', 'search_gap')],
            [request('bare', 'verify_step', **step)],
            [request('after_bare', 'search_paths', **args)],
            [request('plan', 'verify_step', route_hypothesis='Cut the main chain, then form the alkene.', **step),
             request('same_batch', 'search_gap')],
            [request('prefix', 'search_paths', **args)],
            [request('gap', 'search_gap'), request('same_gap_batch', 'search_paths', **args)],
            [request('global', 'search_paths', **args)],
            [],
        ])
        seen, ran = {}, []

        def invoke(client, cfg, messages, tools):
            seen.update({m['tool_call_id']: json.loads(m['content'])
                         for m in messages if m['role'] == 'tool'})
            calls = next(batches)
            return ({'role': 'assistant', 'tool_calls': calls} if calls else
                    {'role': 'assistant', 'content': 'No verified path.'}), {}

        def execute(root, state, name, arguments, cid):
            ran.append(cid)
            if name == 'build_search_task':
                job = Path(root) / 'job.json'
                session.write(job, {'target': {'smiles': 'C=C'}})
                state.update(task_digest='task', job_path=str(job))
                return {'validated': True, 'task_digest': 'task'}
            if name == 'verify_step':
                state['verified_signatures'] = ['mapped accepted step']
                return {'status': 'accepted'}
            if name == 'search_gap':
                return {'status': 'no_hit'}
            return {}

        with tempfile.TemporaryDirectory() as tmp, patch.object(connection, 'api_settings', return_value=(
                {'base_url': 'https://example.test', 'api_format': 'chat'}, 'test-key')), patch('openai.OpenAI'), \
                patch.object(provider, 'invoke', side_effect=invoke), patch.object(session, 'execute', side_effect=execute):
            result = session.ask('Find how PE could produce ethene.', tmp)
        self.assertEqual(result['report'], 'No verified path.')
        self.assertEqual(ran, ['build', 'bare', 'plan', 'gap', 'global'])
        for cid in ('early', 'gap_early', 'after_bare', 'same_batch', 'prefix', 'same_gap_batch'):
            self.assertEqual(seen[cid]['outcome'], 'deferred', cid)
            self.assertTrue(seen[cid]['evidence']['next_action'], cid)
        self.assertIn('route_hypothesis', seen['plan']['evidence'])

    def test_rejected_proposal_counts_only_if_the_engine_checked_it(self):
        s = {'job_path': 'job', 'task_digest': 't'}
        args = {'route_hypothesis': 'Try cleavage at the named site.', 'products': ['C']}
        session._record_route_check(s, 'verify_step', args, {'status': 'rejected', 'validated': False}, 'invalid')
        self.assertIsNotNone(session._route_fallback(s, 'search_paths', {}))
        session._record_route_check(s, 'verify_step', args, {'status': 'rejected', 'legal_event_count': 2}, 'no_match')
        self.assertIsNone(session._route_fallback(s, 'search_gap', {}))
        s['task_digest'] = 'new'
        self.assertIsNotNone(session._route_fallback(s, 'search_gap', {}))

    def test_model_cannot_skip_first_check_with_network_mode_or_ordinary_text(self):
        s = {'job_path': 'job', 'task_digest': 'x', 'intent': {'mode': 'network'},
             'last_user_text': 'Find how PE could produce ethene.'}
        self.assertIsNotNone(session._route_fallback(s, 'search_paths', {}))

    def test_interrupted_or_other_target_gap_does_not_override_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / 'job.json'
            session.write(job, {'target': {'smiles': 'C=C'}})
            s = {'job_path': str(job), 'task_digest': 't', 'verified_signatures': ['a'],
                 'route_check': {'task_digest': 't', 'call_id': 'v'}}
            session._record_route_check(s, 'search_gap', {}, {'status': 'interrupted'}, 'stop')
            session._record_route_check(s, 'search_gap', {'target_smiles': 'CC'}, {'status': 'no_hit'}, 'other')
            self.assertIsNotNone(session._route_fallback(s, 'search_paths', {}))
            session._record_route_check(s, 'search_gap', {}, {'status': 'no_hit'}, 'miss')
            self.assertIsNone(session._route_fallback(s, 'search_paths', {}))
            s['verified_signatures'].append('b')
            self.assertIsNotNone(session._route_fallback(s, 'search_paths', {}))
