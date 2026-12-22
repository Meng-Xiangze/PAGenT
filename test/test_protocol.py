"""OpenAI SDK wire fixtures and real session state. HTTP terminates in memory."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import httpx
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_session import START as BASE, CHECK, DECIDE, snapshot
from polymer_mechanism_agent import connection, provider, session


START = BASE[0], dict(BASE[1], endpoint={'open': dict(quote='Test', reason='No outcome specified.')})


def decision(check_id):
    return DECIDE[0], dict(DECIDE[1], check_id=check_id)


def confirm(request):
    path = snapshot(request['messages'])['path']
    return chat(('confirm', ('confirm_path', dict(path_id=path['path_id']))))


def sse(events):
    body = ''.join('data: ' + json.dumps(e) + '\n\n' for e in events)
    return httpx.Response(200, headers={'Content-Type': 'text/event-stream'},
                          text=body + 'data: [DONE]\n\n')


def chat(*operations, finish=None, tail=False, content='Done.'):
    """Stream split arguments, followed by a separate usage-only chunk."""
    events = []

    def chunk(delta, reason=None):
        events.append(dict(id='local', object='chat.completion.chunk', model='deepseek-flash', created=1,
                           choices=[dict(index=0, delta=delta, finish_reason=reason)]))

    chunk(dict(role='assistant', reasoning_content='trace'))
    if not operations:
        chunk(dict(content=content))
    for index, (cid, (name, args)) in enumerate(operations):
        data = json.dumps(args)
        chunk(dict(tool_calls=[dict(index=index, type='function', id=cid,
                                    function=dict(name=name, arguments=data[:3]))]))
        chunk(dict(tool_calls=[dict(index=index, function=dict(arguments=data[3:]))]))
    if finish != 'disconnect':
        chunk({}, finish or ('tool_calls' if operations else 'stop'))
    if tail:
        chunk(dict(content='Unexpected'))
    events.append(dict(id='local', choices=[], usage=dict(prompt_tokens=10, completion_tokens=2, total_tokens=12)))
    return sse(events)


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.replies = []
        self.requests = []
        self.config = dict(connection.DEFAULTS, base_url='https://offline.invalid')
        transport = httpx.MockTransport(self.respond)
        def client(**kwargs):
            return OpenAI(**kwargs, http_client=httpx.Client(transport=transport))
        for mock in (patch.dict(os.environ, POLYMER_UI_DATA=temp.name, PAGENT_EVIDENCE='on',
                                POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')),
                     patch('openai.OpenAI', new=client),
                     patch.object(connection, 'api_settings', return_value=(self.config, 'offline-key')),
                     patch('polymer_mechanism_agent.chatgpt_auth.access_token', return_value='offline-key'),
                     patch.object(provider, 'log_chatgpt_call')):
            mock.start()
            self.addCleanup(mock.stop)

    def respond(self, request):
        self.requests.append(json.loads(request.content))
        reply = self.replies.pop(0)
        return reply(self.requests[-1]) if callable(reply) else reply

    def ask(self, *replies, text='Test', folder='session', **options):
        self.replies = list(replies)
        root = self.root / folder
        result = session.ask(text, root, language='en', custom_rules=[], **options)
        self.assertFalse(self.replies, result)
        return result, session.read(root / 'session.json')

    def test_split_calls_observation_and_recovery(self):
        result, state = self.ask(chat(('a', START)), chat(('b', CHECK), ('c', decision('b'))),
                                 chat(('d', decision('b')), ('f', ('confirm_path', {'path_id': 'unseen'}))),
                                 confirm, chat())
        self.assertTrue(result['mechanism_confirmed'], result)
        self.assertEqual(state['n'], 2)
        for cid in ('c', 'f'):
            self.assertEqual(state['journal'][cid]['result']['status'], 'deferred')
        for i, req in enumerate(self.requests):
            self.assertEqual((req['model'], req['reasoning_effort'], req['thinking']['type']),
                             ('deepseek-flash', 'low', 'enabled'))
            self.assertEqual([m['reasoning_content'] for m in req['messages'] if m['role'] == 'assistant'],
                             ['trace'] * max(0, i - 1))
        self.assertEqual(snapshot(self.requests[1]['messages'])['initial_input']['written_smiles'],
                         START[1]['mapped_smiles'])
        self.assertEqual(len(self.requests), 5)
        self.assertIn('"after"', self.requests[2]['messages'][-3]['content'])
        self.assertIn('O3–C4', snapshot(self.requests[3]['messages'])['path']['steps'][0]['summary'])

    def test_setup_sees_the_task_before_chemistry_and_requires_explicit_boundaries(self):
        implicit = (START[0], {k: v for k, v in START[1].items() if k != 'repeat_units'})
        _, state = self.ask(chat(('missing', implicit)), chat(('a', START)),
                            chat(('b', CHECK)), chat(('c', decision('b'))), confirm, chat())
        self.assertTrue(session.mechanism_confirmed(state))
        self.assertEqual(state['journal']['missing']['result']['problems'][0]['field'], 'repeat_units')
        for i, req in enumerate(self.requests):
            setup = i < 2
            names = {t['function']['name'] for t in req['tools']}
            prompt = req['messages'][0]['content']
            self.assertEqual('check_steps' in names, not setup)
            self.assertEqual('primitive.cyclic_6center' in prompt, not setup)
            self.assertEqual('A1 ' in prompt, not setup)
            self.assertIn('define_structure', names)
            self.assertIn('evidence', names)

    def test_partial_or_ambiguous_stream_never_commits(self):
        cases = [chat(finish=r) for r in ('disconnect', 'length', 'content_filter', 'aborted',
                                           'insufficient_system_resource', 'unknown', 'tool_calls')]
        cases += [chat(('x', START), finish='length'), chat(('x', START), finish='stop'),
                  chat(('x', START), tail=True), chat(('x', START), ('x', CHECK)),
                  chat(('x', START), ('', CHECK)), chat(('x', ('', {}))), chat(content=' ')]
        cases.append(httpx.Response(429, json={'error': {'message': 'limited'}}))
        for i, reply in enumerate(cases):
            with self.subTest(case=i):
                result, state = self.ask(reply, folder=str(i))
                self.assertEqual(result['status'], 'needs_attention')
                self.assertEqual(state['api_calls'], 1)
                self.assertEqual([m['role'] for m in state['messages']], ['user'])
                self.assertFalse(state['journal'])
                self.assertNotIn('report', state)
        self.assertEqual(len(self.requests), len(cases))

    def test_interrupted_report_and_next_question_do_not_reuse_text(self):
        steps = [chat(('a', START)), chat(('b', CHECK)), chat(('c', decision('b'))), confirm]
        result, s = self.ask(*steps, chat(content='Cut off', finish='length'))
        self.assertEqual(result['status'], 'needs_attention')
        self.assertTrue(session.mechanism_confirmed(s))
        self.assertNotIn('report', s)
        resumed, s = self.ask(chat(content='Complete'), text='')
        self.assertTrue(resumed['mechanism_confirmed'])
        self.assertEqual((s['report'], len(s['journal'])), ('Complete', 4))
        failed, s = self.ask(chat(finish='aborted'), text='New question')
        self.assertEqual(failed['status'], 'needs_attention')
        self.assertNotIn('report', s)
        self.assertEqual([m['content'] for m in s['messages'] if m.get('public_content')], ['Complete'])

    def test_reused_id_cannot_replace_an_earlier_receipt(self):
        result, state = self.ask(chat(('x', START)), chat(('y', CHECK), ('x', DECIDE)))
        self.assertIn('Duplicate', result['error'])
        self.assertEqual(list(state['journal']), ['x'])
        self.assertNotIn('pending_step', state)
        self.assertEqual([m['role'] for m in state['messages']], ['user', 'assistant', 'tool'])

    def test_parallel_edits_and_additions_do_not_commit_a_dependent_step(self):
        supply = ('supplement_pool', dict(kind='another_allowed_molecule', mapped_smiles='O'))
        title = ('set_conversation_title', dict(title='PEO'))
        check2 = (CHECK[0], dict(CHECK[1], atom_roles=dict(a=6, b=7)))
        result, s = self.ask(chat(('t', title), ('a', START), ('b', CHECK)),
                             chat(('c', supply), ('d', supply), ('e', CHECK)),
                             chat(('f', CHECK)), chat(('g', decision('f'))), chat(('h', check2)),
                             chat(('i', decision('h'))), confirm, chat(),
                             title_context={'allow_auto': True})
        self.assertTrue(result.get('mechanism_confirmed'), result)
        self.assertEqual(s['n'], 3)
        self.assertEqual(len(s['exploration_log']), 4)
        self.assertEqual(len(snapshot(self.requests[-1]['messages'])['path']['steps']), 2)
        for cid in ('b', 'e'):
            self.assertEqual(s['journal'][cid]['result']['status'], 'deferred')
        result, s = self.ask(chat(('m', supply)), chat(), text='Add water')
        self.assertEqual(result['status'], 'needs_attention')
        self.assertFalse(session.mechanism_confirmed(s))

    def test_stop_between_tool_calls_keeps_only_committed_work(self):
        events = []
        token = provider.progress_sink.set(events.append)
        self.addCleanup(provider.progress_sink.reset, token)
        def stop():
            return any(e['kind'] == 'tool_start' and e.get('call_id') == 'b' for e in events)
        result, s = self.ask(chat(('a', START), ('b', CHECK)), stop_requested=stop)
        self.assertEqual(result['status'], 'paused')
        self.assertEqual(s['journal']['a']['result']['status'], 'accepted')
        self.assertEqual(s['journal']['b']['result']['status'], 'interrupted')
        self.assertNotIn('pending_step', s)
        self.assertEqual([m.get('tool_call_id') for m in s['messages'][-2:]], ['a', 'b'])

    def test_crash_before_receipt_cannot_run_old_calls_on_resume_or_new_text(self):
        for folder, text in [('resume', ''), ('new', 'Change the subject')]:
            with self.subTest(text=text):
                def crash(e):
                    if e['kind'] == 'tool_start' and e['call_id'] == 'b':
                        raise SystemExit
                token = provider.progress_sink.set(crash)
                try:
                    with self.assertRaises(SystemExit):
                        self.ask(chat(('a', START)), chat(('b', CHECK), ('c', DECIDE)), folder=folder)
                finally:
                    provider.progress_sink.reset(token)
                result, s = self.ask(chat(), text=text, folder=folder)
                self.assertEqual(result['status'], 'needs_attention')
                self.assertEqual(s['n'], 1)
                self.assertNotIn('pending_step', s)
                self.assertEqual([s['journal'][k]['result']['status'] for k in 'abc'],
                                 ['accepted', 'interrupted', 'interrupted'])
                messages = self.requests[-1]['messages'][1:-1]
                self.assertEqual([m['role'] for m in messages], ['user', 'assistant', 'tool', 'tool']
                                 + (['user'] if text else []))

    def test_restoring_a_finished_turn_never_requests_a_second_answer(self):
        for status, reply in [('reported', chat()), ('not_achievable', chat(('a', ('report_infeasible',
                                                                                  dict(reason='No input')))))]:
            first, _ = self.ask(reply, folder=status)
            saved, _ = self.ask(text='', folder=status)
            self.assertEqual((saved['status'], saved['report']), (status, first['report']))
            self.assertTrue(saved['reused'])
        self.assertEqual(len(self.requests), 2)

    def test_stop_after_terminal_receipt_cannot_reopen_the_turn(self):
        events = []
        token = provider.progress_sink.set(events.append)
        self.addCleanup(provider.progress_sink.reset, token)
        op = ('report_infeasible', dict(reason='Missing input'))
        result, state = self.ask(chat(('a', op), ('b', START)),
                                 stop_requested=lambda: any(e['kind'] == 'tool_end' for e in events))
        self.assertEqual(result['status'], 'not_achievable')
        self.assertEqual(state['journal']['b']['result']['status'], 'interrupted')
        self.assertNotIn('material_pool', state)
        self.assertEqual(self.ask(text='')[0]['report'], result['report'])
        self.assertEqual(len(self.requests), 1)

    def test_notes_trial_can_discard_a_pending_step(self):
        from polymer_pathway_ui import expert_notes
        self.replies = [chat(('a', START)), chat(('b', CHECK)),
                        chat(('c', ('withdraw_steps', {'k': 1}))), chat(('d', CHECK)), chat(('e', decision('d'))), chat()]
        _, _, trace, *_ = expert_notes.run_tools([], [], [], language='en', question='Test')
        self.assertEqual([r['status'] for r in trace],
                         ['accepted', 'waiting_for_commit', 'accepted', 'waiting_for_commit', 'accepted'])

    def test_notes_trials_share_the_batch_boundary_and_request_limit(self):
        from polymer_pathway_ui import expert_notes
        self.replies = [chat(('a', START)), chat(('b', CHECK), ('c', decision('b'))), chat(('d', decision('b'))), chat()]
        _, _, trace, *_ = expert_notes.run_tools([], [], [], language='en', question='Test')
        self.assertEqual([row['status'] for row in trace],
                         ['accepted', 'waiting_for_commit', 'deferred', 'accepted'])
        self.replies = [chat(('e', START))]
        with self.assertRaisesRegex(RuntimeError, 'limit'):
            expert_notes.run_tools([], [], [], language='en', max_calls=1, question='Test')
        self.assertEqual(len(self.requests), 5)

    def test_rule_view_uses_exactly_the_executable_primitives(self):
        from polymer_pathway_ui import rules
        from pagent_engine.rule_object import load_library
        library = load_library()['entries']
        self.assertEqual(len(library), 10)
        self.assertEqual([r['rule_id'] for r in rules.catalog()], [r['rule_id'] for r in library])
        self.assertFalse(self.requests)

    def test_overload_cannot_exceed_the_budget_on_other_interfaces(self):
        for api in ('chatgpt', 'responses'):
            self.config['api_format'] = api
            result, s = self.ask(httpx.Response(503, json={'error': {'message': 'busy'}}), folder=api)
            self.assertEqual((result['status'], s['api_calls']), ('needs_attention', 1))
        self.assertEqual(len(self.requests), 2)

    def test_responses_rejects_partial_items_before_use(self):
        for api in ('chatgpt', 'responses'):
            self.config['api_format'] = api
            for status in ('incomplete', 'completed'):
                with self.subTest(api=api, status=status):
                    item = dict(type='message', id='m', role='assistant', status=status,
                                content=[dict(type='output_text', text='Done.', annotations=[])])
                    data = dict(id='resp', object='response', model='fixture', status='completed', output=[item])
                    reply = sse([dict(type='response.output_item.done', output_index=0, item=item),
                                 dict(type='response.completed', response=data)]) if api == 'chatgpt' else httpx.Response(200, json=data)
                    result, state = self.ask(reply, folder=api + status)
                    expected = 'reported' if status == 'completed' else 'needs_attention'
                    self.assertEqual(result['status'], expected, result)
                    self.assertEqual('report' in state, status == 'completed')
