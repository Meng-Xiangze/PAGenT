import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import connection, provider, session


def request(cid, tool, **args):
    return {'id': cid, 'type': 'function',
            'function': {'name': tool, 'arguments': json.dumps(args)}}


class RouteFallback(unittest.TestCase):
    def test_dispatch_waits_for_observed_route_and_bounded_gap(self):
        args = {'scope': 'task'}
        step = {'submit': False, 'start_from': 'start', 'steps': [{'products': ['CC']}]}
        build = {'name': 'PE', 'mapped_smiles': '[*:1][CH2:3][CH2:4][*:2]', 'attach': None,
                 'assumptions': [], 'targets': [{'mode': 'formed', 'smiles': 'C=C'}], 'photons': 0}
        batches = iter([
            [request('build', 'define_structure', **build)],
            [request('early', 'search', **args), request('gap_early', 'search', scope='gap', target_smiles='C=C')],
            [request('bare', 'check_steps', **step)],
            [request('after_bare', 'search', **args)],
            [request('plan', 'check_steps', route_hypothesis='Cut the main chain, then form the alkene.', **step),
             request('same_batch', 'search', scope='gap', target_smiles='C=C', depth=2)],
            [request('prefix', 'search', **args)],
            [request('wide', 'search', scope='gap', target_smiles='C=C', depth=7)],
            [request('gap', 'search', scope='gap', target_smiles='C=C', depth=2), request('same_gap_batch', 'search', **args)],
            [request('global', 'search', **args)],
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
            if name == 'define_structure':
                job = Path(root) / 'job.json'
                session.write(job, {'target': {'smiles': 'C=C'}, 'search': {'depth': 24}})
                state.update(task_digest='task', job_path=str(job))
                return {'status': 'structure_ready', 'validated': True, 'task_digest': 'task'}
            if name == 'verify_step':
                if cid=='bare':
                    return {'status':'rejected','legal_event_count':17,'continuation_required':True}
                state['verified_signatures'] = ['mapped accepted step']
                return {'status': 'accepted', 'step_kind':'chemical'}
            if name == 'search_gap':
                return {'status': 'no_hit'}
            return {}

        with tempfile.TemporaryDirectory() as tmp, patch.object(connection, 'api_settings', return_value=(
                {'base_url': 'https://example.test', 'api_format': 'chat'}, 'test-key')), patch('openai.OpenAI'), \
                patch.object(provider, 'invoke', side_effect=invoke), patch.object(session, 'execute', side_effect=execute):
            result = session.ask('Find how PE could produce ethene.', tmp)
        self.assertEqual(result['report'], 'No verified path.')
        self.assertEqual(ran, ['build', 'bare', 'plan', 'prefix', 'gap', 'same_gap_batch', 'global'])
        for cid in ('early', 'gap_early', 'after_bare', 'same_batch'):
            self.assertEqual(seen[cid]['outcome'], 'deferred', cid)
            self.assertTrue(seen[cid]['next_action'], cid)
        self.assertFalse(seen['wide']['ok'])
        self.assertEqual([p['code'] for p in seen['wide']['problems']], ['gap_depth'])
        self.assertEqual(seen['prefix']['result']['reason_code'], 'depth_above_local')
        self.assertNotIn('\n', seen['prefix']['result']['message'])
        self.assertEqual(seen['global']['result']['reason_code'], 'repeated_local_miss')
        self.assertIn('repeated_local_miss', seen['global']['result']['detail']['causes'])
        self.assertNotIn('workbench', seen['global']['result']['message'].lower())
        self.assertIn('route_hypothesis', seen['plan']['result'])

    def test_representation_and_rejection_do_not_authorize_search(self):
        s = {'job_path':'job','task_digest':'t'}
        args={'route_hypothesis':'Try cleavage.','products':['C']}
        gap={'target_smiles':'C','depth':2}
        for i,result in enumerate((
            {'status':'rejected','legal_event_count':17},
            {'status':'ambiguous','legal_event_count':3},
            {'status':'accepted','step_kind':'representation','chemical_step':False},
        )):
            session._record_route_check(s,'verify_step',args,result,str(i))
            self.assertEqual(session._route_fallback(s,'search_gap',gap)['reason'],'chemical_step_not_accepted')
            self.assertEqual(session._route_fallback(s,'search_paths',{})['reason'],'chemical_step_not_accepted')
        session._record_route_check(s,'verify_step',args,{'status':'accepted','step_kind':'chemical'},'verified')
        self.assertIsNone(session._route_fallback(s,'search_gap',gap))
        session._record_route_check(s,'verify_step',{**args,'state_id':'start'},{'status':'rejected'},'reset')
        self.assertEqual(session._route_fallback(s,'search_gap',gap)['reason'],'chemical_step_not_accepted')

    def test_model_cannot_skip_first_check_with_network_mode_or_ordinary_text(self):
        s = {'job_path': 'job', 'task_digest': 'x', 'intent': {'mode': 'network'},
             'last_user_text': 'Find how PE could produce ethene.'}
        self.assertIsNotNone(session._route_fallback(s, 'search_paths', {}))

    def test_no_hit_never_auto_widens_and_resume_needs_user_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / 'job.json'
            session.write(job, {'target': {'smiles': 'C=C'}, 'search': {'depth': 2}})
            s = {'job_path': str(job), 'task_digest':'t', 'verified_signatures':['a'],
                 'route_check':{'task_digest':'t', 'accepted_call_id':'v'}}
            self.assertIsNone(session._route_fallback(s, 'search_paths', {}))
            session._record_route_check(s,'search_gap',{'target_smiles':'CC'},{'status':'no_hit'},'miss')
            self.assertIsNone(session._route_fallback(s,'search_paths',{}))
            note = session.chat_search_note(s)
            self.assertEqual(note['reason_code'], 'repeated_local_miss')
            self.assertEqual(note['detail']['applied_depth'], 2)
            s['route_check'].pop('gap_miss_prefix')
            session.write(job, {'target': {'smiles': 'C=C'}, 'search': {}})
            unset = session.apply_chat_search_depth(s)
            self.assertEqual(unset['reason_code'], 'depth_unset')
            self.assertEqual(session.read(job)['search']['depth'], 12)
            self.assertNotIn('budget', session.read(job)['search'])
            self.assertEqual(session.chat_search_note(s)['reason_code'], 'depth_above_local')
            self.assertIsNotNone(session._route_fallback(s,'continue_search',{}))
            s['last_user_text']='请继续上一轮搜索'
            self.assertIsNone(session._route_fallback(s,'continue_search',{'approval_quote':s['last_user_text'],'resume_requested':True}))
