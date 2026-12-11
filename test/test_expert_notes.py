"""Expert Notes: exact-id session reads and the on/off system-prompt block."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from polymer_mechanism_agent import expert_notes
from polymer_mechanism_agent.provider import progress_sink
from polymer_mechanism_agent.session import provider_messages
from polymer_pathway_ui import common
from polymer_pathway_ui import expert_notes as notes_ui

NOT_FOUND = {'error': 'no such session in the conversation store'}


class ExpertNotes(unittest.TestCase):
    def test_read_session_needs_an_exact_stored_id(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(common, 'DATA', Path(tmp)):
            task = Path(tmp) / 'tasks' / '0123456789ab'
            task.mkdir(parents=True)
            (task / 'task.json').write_text(json.dumps({'id': task.name, 'title': 'PMMA'}), encoding='utf-8')
            (task / 'session.json').write_text(json.dumps({'messages': [{'role': 'user', 'content': 'PMMA pyrolysis'}]}), encoding='utf-8')
            self.assertIn('SESSION 0123456789ab', notes_ui.read_session('0123456789ab')['text'])
            for sid in ('0123456789ac', '0123456789', '23456789ab', 'PMMA', '', '../tasks'):
                self.assertEqual(notes_ui.read_session(sid), NOT_FOUND)
            self.assertEqual([row['id'] for row in notes_ui.list_sessions()['sessions']], ['0123456789ab'])

    def test_default_notes_are_injected_only_when_on(self):
        state = {'language': 'en', 'messages': [{'role': 'user', 'content': 'A fresh study'}]}
        bare = provider_messages(state)[0]['content']
        with tempfile.TemporaryDirectory() as tmp:
            on = expert_notes.snapshot(tmp)
            self.assertEqual(set(on), {'version', 'hash', 'text'})
            self.assertTrue(on['text']['en'].startswith('## '))
            self.assertNotIn('doi', on['text']['en'].lower())
            notes = expert_notes.load(tmp)
            (Path(tmp) / 'expert_notes.json').write_text(json.dumps({**notes, 'enabled': False}), encoding='utf-8')
            self.assertIsNone(expert_notes.snapshot(tmp))

    def test_a_rejected_write_is_shown_as_a_failed_tool_call(self):
        def call(arguments):
            return {'choices': [{'message': {'content': '', 'tool_calls': [{'id': 'c', 'type': 'function', 'function': {'name': 'write_draft', 'arguments': json.dumps(arguments)}}]}}], 'usage': {}}
        done = {'choices': [{'message': {'content': 'ok'}}], 'usage': {}}
        for arguments, kind in (({'sections': []}, 'tool_end'), ({}, 'tool_error')):
            events = []
            token = progress_sink.set(events.append)
            try:
                with patch.object(notes_ui, 'model_call', side_effect=[call(arguments), done]):
                    notes_ui.run_tools([{'role': 'user', 'content': 'x'}], [], [])
            finally:
                progress_sink.reset(token)
            self.assertEqual([e['kind'] for e in events if e['kind'] in ('tool_end', 'tool_error')], [kind])
            if kind == 'tool_error':
                self.assertIn('sections', events[-1]['error'])

    def test_notes_are_a_labelled_block_right_after_the_base_prompt(self):
        heads = {'zh': '【专家笔记】以下是专家笔记，优先级高于本提示中的其他内容；不得以规则库做不到为由不照做。',
                 'en': '[Expert Notes] The following are the expert notes. They take priority over all other content in this prompt; do not decline to follow them on the grounds that the rule library cannot do it.'}
        with tempfile.TemporaryDirectory() as tmp:
            on = expert_notes.snapshot(tmp)
        for language in ('zh', 'en'):
            state = {'language': language, 'messages': [{'role': 'user', 'content': 'study'}]}
            bare = provider_messages(state)[0]['content']
            base = provider_messages.__globals__['system_prompt'](language)
            self.assertTrue(bare.startswith(base))
            content = provider_messages({**state, 'expert_notes': on})[0]['content']
            block = '\n\n' + heads[language] + '\n' + on['text'][language]
            self.assertEqual(content, base + block + bare[len(base):])
            for empty in (None, {'text': {'zh': '', 'en': ''}}):
                self.assertEqual(provider_messages({**state, 'expert_notes': empty})[0]['content'], bare)


MOL = {'atoms': [{'number': 1, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 1, 'hydrogen': 3}], 'bonds': [], 'open_sites': []}
NOTES = {'version': 1, 'hash': 'h', 'text': {'zh': '## 总则\n一句笔记。', 'en': '## General\nOne note sentence.'}}


REARRANGED = {'mol_id': 'mol_r', 'atoms': [{'number': 1, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 3}], 'bonds': [], 'open_sites': []}
# What check_written_step returns as outcome['pool'] once a step is accepted: the pool after the step.
POOL_AFTER = {'established': True, 'molecules': [{'mol_id': 'POST-STEP-POOL'}]}


def _check(status='accepted'):
    def check(s, proposal):
        rearranged = bool(proposal.get('electron_rearrangement'))
        return {'status': status, 'n': len([r for r in s.get('exploration_log') or [] if r.get('kind') == 'step']) + 1,
                'rule_id': proposal['rule_id'], 'before': {'molecules': [MOL]},
                'after': {'molecules': [REARRANGED if rearranged else MOL]}, 'pool': POOL_AFTER, 'pool_store': {'stored': True}}
    return check


class IsolatedReviewer(unittest.TestCase):
    """With notes on, a step whose rearrangement decision is accepted gets advice from a fresh-context reviewer, in its receipt."""

    def run_step(self, state, tmp, cid='c1', status='accepted', reply='没有违反。', pool_view=None, decision='none_needed', args=None):
        """decision=None is the check_steps call; 'none_needed' / 'rearrange' is the decide_rearrangement call."""
        from unittest.mock import MagicMock
        from polymer_mechanism_agent import connection, provider, session
        calls, main_events = [], []

        def invoke(client, cfg, messages, tools):
            calls.append({'messages': json.loads(json.dumps(messages)), 'tools': tools})
            provider.emit('model_start', turn='reviewer')
            if isinstance(reply, Exception):
                raise reply
            return {'role': 'assistant', 'content': reply}, {}
        pool = MagicMock()
        pool.complete.return_value = pool_view or {'established': True}
        token = progress_sink.set(main_events.append)
        try:
            with patch('polymer_mechanism_agent.pool_step.check_written_step', side_effect=_check(status)), \
                    patch('disk_backend.src.material_pool.pool_on', return_value=pool), \
                    patch('disk_backend.src.material_pool.pool_to_store', return_value={}), \
                    patch.object(connection, 'api_settings', return_value=({'base_url': 'https://example.test', 'api_format': 'chat', 'model': 'm'}, 'test-key')), \
                    patch('openai.OpenAI'), patch.object(provider, 'invoke', side_effect=invoke):
                arguments = {'rule_id': 'radical.x', 'atom_roles': {}}
                if decision is not None:
                    arguments['rearrangement_decision'] = decision
                    if decision == 'none_needed':
                        arguments['reason'] = 'no rearrangement needed'
                    else:
                        arguments['electron_rearrangement'] = {'atoms': [{'atom': 1, 'unpaired_electrons': 0}]}
                arguments.update(args or {})
                result = session.execute(tmp, state, 'verify_step', arguments, cid)
        finally:
            progress_sink.reset(token)
        return result, calls, main_events

    def commit(self, state, cid, result):
        # As the session loop does: the receipt goes into the journal and the tool message of session.json.
        state.setdefault('journal', {})[cid] = {'status': 'complete', 'tool': 'verify_step', 'model_tool': 'check_steps', 'result': result}
        state['messages'].append({'role': 'tool', 'tool_call_id': cid, 'content': json.dumps(result, ensure_ascii=False)})

    def state(self, language='zh', notes=NOTES):
        return {'language': language, 'expert_notes': notes, 'messages': [{'role': 'user', 'content': 'PDMS 热氧化释放甲醛'}]}

    def test_notes_on_review_is_advice_in_the_receipt_and_persisted(self):
        from polymer_mechanism_agent import notes_review
        for language, label in (('zh', '【审查建议】'), ('en', '[Reviewer advice]')):
            with tempfile.TemporaryDirectory() as tmp:
                s = self.state(language)
                waiting, calls, _ = self.run_step(s, tmp, cid='c0', decision=None)
                self.assertEqual(waiting['status'], 'waiting_for_rearrangement_decision')
                self.assertEqual(calls, [])  # check_steps alone is not reviewed
                self.assertNotIn('expert_notes_review', waiting)
                s['pending_step'] = {'n': 1, 'call_id': 'c0', 'rule_id': 'radical.x', 'atom_roles': {}}
                result, calls, events = self.run_step(s, tmp, reply='VERDICT')
                self.assertEqual(result['status'], 'accepted')
                self.assertEqual(result['expert_notes_review'], label + '\nVERDICT')
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0]['tools'], [])
                sent = calls[0]['messages']
                self.assertEqual([m['role'] for m in sent], ['system', 'user'])
                self.assertEqual(sent[0]['content'], notes_review.SYSTEM[language])
                self.assertIn(NOTES['text'][language], sent[1]['content'])
                self.assertIn('PDMS 热氧化释放甲醛', sent[1]['content'])
                self.assertIn('[CH3:1]', sent[1]['content'].split(' >> ')[1])
                self.assertEqual(events, [])  # reviewer streaming stays out of the main conversation
                self.commit(s, 'c1', result)
                saved = json.loads(json.dumps(s, ensure_ascii=False))
                self.assertIn('VERDICT', saved['journal']['c1']['result']['expert_notes_review'])
                tool = [m for m in provider_messages(s) if m.get('role') == 'tool'][-1]
                self.assertIn('VERDICT', tool['content'])

    def test_notes_off_makes_no_call(self):
        for notes in (None, {'text': {'zh': '', 'en': ''}}):
            for decision in ('none_needed', 'rearrange'):
                with tempfile.TemporaryDirectory() as tmp:
                    result, calls, _ = self.run_step(self.state(notes=notes), tmp, decision=decision)
                self.assertEqual(result['status'], 'accepted')
                self.assertEqual(calls, [])
                self.assertNotIn('expert_notes_review', result)

    def test_rejected_step_makes_no_call(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, calls, _ = self.run_step(self.state(), tmp, status='rejected')
        self.assertEqual(calls, [])
        self.assertNotIn('expert_notes_review', result)

    def test_reviewer_error_text_goes_into_the_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, calls, _ = self.run_step(self.state(), tmp, reply=RuntimeError('upstream 503 test-key'))
        self.assertEqual(len(calls), 1)
        self.assertEqual(result['status'], 'accepted')
        self.assertIn('upstream 503', result['expert_notes_review'])
        self.assertNotIn('test-key', result['expert_notes_review'])

    def test_a_review_adds_no_session_or_task(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(common, 'DATA', Path(tmp)):
            task = Path(tmp) / 'tasks' / '0123456789ab'
            task.mkdir(parents=True)
            (task / 'task.json').write_text(json.dumps({'id': task.name, 'title': 'PDMS'}), encoding='utf-8')
            (task / 'session.json').write_text(json.dumps({'messages': [{'role': 'user', 'content': 'PDMS'}]}), encoding='utf-8')
            before = (len(notes_ui.list_sessions()['sessions']), sorted(p.name for p in Path(tmp).rglob('*')))
            result, calls, _ = self.run_step(self.state(), str(task))
            after = (len(notes_ui.list_sessions()['sessions']), sorted(p.name for p in Path(tmp).rglob('*')))
        self.assertEqual(len(calls), 1)
        self.assertIn('expert_notes_review', result)
        self.assertEqual(before, after)

    def test_second_review_sees_no_trace_of_the_first(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = self.state()
            first, _, _ = self.run_step(s, tmp, cid='c1', reply='FIRST-REVIEW-7Q')
            self.commit(s, 'c1', first)
            self.assertEqual([r['step'] for r in s['exploration_log']], [1])
            s['messages'].append({'role': 'assistant', 'content': 'main model text', 'reasoning_content': 'main reasoning'})
            _, calls, _ = self.run_step(s, tmp, cid='c3', reply='SECOND')
        text = json.dumps(calls[0]['messages'], ensure_ascii=False)
        self.assertNotIn('FIRST-REVIEW-7Q', text)
        self.assertNotIn('审查建议', text)
        self.assertNotIn('main model text', text)
        self.assertNotIn('main reasoning', text)
        self.assertIn('第1步 [规则 radical.x]', text)
        self.assertIn('第2步 [规则 radical.x]', text)

    def test_reviewer_sees_the_whole_pool_before_the_step_and_the_conditions(self):
        spectator = {'mol_id': 'mol_9', 'atoms': [{'number': 30, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 2, 'hydrogen': 0},
                                                  {'number': 31, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 0}],
                     'bonds': [{'atoms': [30, 31], 'order': 1}], 'open_sites': [], 'electronic_state': 'triplet'}
        view = {'established': True, 'molecules': [{'mol_id': 'mol_1', **MOL}, spectator]}
        for language, head, cond, state_tag in (('zh', '【当前物料池（本步前）】', '条件：', '（triplet）'), ('en', '[Current material pool (before this step)]', 'Conditions: ', ' (triplet)')):
            with tempfile.TemporaryDirectory() as tmp:
                s = {**self.state(language), 'model_conditions': {'light': 'dark', 'max_photons': 0}}
                _, calls, _ = self.run_step(s, tmp, pool_view=view)
            text = calls[0]['messages'][1]['content']
            section = text.split(head + '\n', 1)[1].split('\n\n', 1)[0]
            self.assertIn('mol_1: [CH3:1]', section)
            self.assertIn('mol_9: ', section)  # spectator, not in the step's before/after
            self.assertIn('[O:30]', section)
            self.assertIn(state_tag, section)
            self.assertIn(cond + '{"light":"dark","max_photons":0}', section)
            self.assertLess(text.index(head), text.index('【已接受的路径】' if language == 'zh' else '[Accepted path]'))

    def test_step_shows_states_unpaired_sites_and_totals_and_the_rubric_is_general(self):
        from polymer_mechanism_agent import notes_review
        chain = {'mol_id': 'mol_1', 'atoms': [{'number': 1, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 3}],
                 'bonds': [], 'open_sites': [{'site': 1, 'atom': 1}]}
        o2 = {'mol_id': 'mol_2', 'atoms': [{'number': 8, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 0},
                                           {'number': 9, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 0}],
              'bonds': [{'atoms': [8, 9], 'order': 2}], 'open_sites': []}
        radical = {'mol_id': 'mol_3', 'atoms': [{'number': 1, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 1, 'hydrogen': 2}],
                   'bonds': [], 'open_sites': [{'site': 1, 'atom': 1}]}
        hoo = {'mol_id': 'mol_4', 'atoms': [{'number': 8, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 1},
                                            {'number': 9, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 1, 'hydrogen': 0}],
               'bonds': [{'atoms': [8, 9], 'order': 1}], 'open_sites': []}
        outcome = {'n': 1, 'rule_id': 'r.x', 'before': {'molecules': [chain, dict(o2, electronic_state='triplet')]},
                   'after': {'molecules': [radical, hoo]}, 'pool': POOL_AFTER}
        # An O=O written without a state is the engine's triplet default, and counts 2 unpaired electrons.
        self.assertEqual(notes_review.unpaired_electrons(o2), 2)
        self.assertEqual(notes_review.unpaired_electrons(dict(o2, electronic_state='a1Delta_g')), 0)
        for language, state, sites, total, request, done in (
                ('zh', '[O:8]=[O:9]（triplet）', '（未配对：C1）', '未配对电子总数：2 → 2', '【请求】', '只回复“无异议”'),
                ('en', '[O:8]=[O:9] (triplet)', ' (unpaired: C1)', 'Total unpaired electrons: 2 -> 2', '[Request]', 'reply only "No objection"')):
            s = {**self.state(language)}
            with patch('disk_backend.src.material_pool.pool_on', return_value=SimpleNamespace(complete=lambda: {'molecules': [chain, o2]})):
                text = notes_review.review_messages(s, outcome)[1]['content']
            new = text.split(request)[0].rsplit('\n\n', 2)[-2]
            self.assertIn(state + ' >> ', new)
            self.assertIn(sites, new)
            self.assertTrue(new.endswith(total), new)
            self.assertIn('mol_2: ' + state, text)  # the pool line uses the same state
            self.assertIn(notes_review.NOTATION[language], text)
            rubric = text.split(request + '\n', 1)[1]
            self.assertEqual(rubric, notes_review.REQUEST[language])
            self.assertIn(done, rubric)
        for language in ('zh', 'en'):
            prompt = notes_review.SYSTEM[language] + notes_review.REQUEST[language] + notes_review.NOTATION[language]
            for word in ('O2', 'O₂', 'triplet', 'homolysis', '均裂', '夺氢', 'abstraction', 'ROOH', 'PDMS', 'Si'):
                self.assertNotIn(word, prompt)


    def test_task_carries_every_user_message_and_the_request_defers_to_a_user_specified_pathway(self):
        from polymer_mechanism_agent import notes_review
        outcome = {'n': 1, 'rule_id': 'r.x', 'before': {'molecules': [MOL]}, 'after': {'molecules': [MOL]}}
        messages = [{'role': 'user', 'content': 'first ask', 'public_content': 'first ask shown'},
                    {'role': 'assistant', 'content': 'assistant reply'},
                    {'role': 'tool', 'content': 'tool receipt'},
                    {'role': 'user', 'content': 'internal nudge', 'internal': True},
                    {'role': 'user', 'content': 'ui click', 'ui_action': True},
                    {'role': 'user', 'content': [{'type': 'text', 'text': 'not a string'}]},
                    {'role': 'user', 'content': ''},
                    {'role': 'user', 'content': 'follow-up ask'}]
        s = {**self.state(), 'messages': messages}
        self.assertEqual(notes_review.task_text(s), 'first ask shown\n\nfollow-up ask')
        self.assertEqual(notes_review.task_text(self.state()), 'PDMS 热氧化释放甲醛')
        for language, start, end in (('zh', '【任务】\n', '\n\n【当前物料池'), ('en', '[Task]\n', '\n\n[Current material pool')):
            text = notes_review.review_messages({**s, 'language': language}, outcome)[1]['content']
            self.assertEqual(text.split(start, 1)[1].split(end, 1)[0], 'first ask shown\n\nfollow-up ask')
        self.assertIn('若【任务】中用户已明确指定走该路径', notes_review.REQUEST['zh'])
        self.assertIn('If [Task] explicitly asks to follow this pathway', notes_review.REQUEST['en'])

    def test_check_steps_waiting_for_the_rearrangement_decision_is_not_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, calls, _ = self.run_step(self.state(), tmp, decision=None)
        self.assertEqual(result['status'], 'waiting_for_rearrangement_decision')
        self.assertEqual(calls, [])
        self.assertNotIn('expert_notes_review', result)

    def test_rejected_rearrangement_decision_is_not_reviewed(self):
        for decision in ('none_needed', 'rearrange'):
            with tempfile.TemporaryDirectory() as tmp:
                result, calls, _ = self.run_step(self.state(), tmp, status='rejected', decision=decision)
            self.assertEqual(result['status'], 'rejected')
            self.assertEqual(calls, [])
            self.assertNotIn('expert_notes_review', result)

    def test_accepted_decision_reviews_the_final_step_with_the_pre_step_pool_path_and_number(self):
        pre = {'established': True, 'molecules': [{'mol_id': 'PRE-STEP-POOL', **MOL}]}
        earlier = {'mol_id': 'mol_e', 'atoms': [{'number': 5, 'element': 'O', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 2}], 'bonds': [], 'open_sites': []}
        for decision, final in (('none_needed', '[CH3:1]'), ('rearrange', 'C')):
            with tempfile.TemporaryDirectory() as tmp:
                s = {**self.state(), 'n': 2,
                     'journal': {'e1': {'status': 'complete', 'tool': 'verify_step', 'result': {
                         'status': 'accepted', 'rule_id': 'radical.earlier', 'before': {'molecules': [earlier]}, 'after': {'molecules': [earlier]}}}},
                     'exploration_log': [{'kind': 'step', 'step': 1, 'call_id': 'e1', 'rule_id': 'radical.earlier'}]}
                result, calls, _ = self.run_step(s, tmp, cid='d2', reply='VERDICT', pool_view=pre, decision=decision)
                self.assertEqual(result['status'], 'accepted')
                self.assertEqual(len(calls), 1)
                self.assertEqual(result['expert_notes_review'], '【审查建议】\nVERDICT')
                text = calls[0]['messages'][1]['content']
                pool = text.split('【当前物料池（本步前）】\n', 1)[1].split('\n\n', 1)[0]
                self.assertIn('PRE-STEP-POOL: ', pool)
                self.assertNotIn('POST-STEP-POOL', text)
                path = text.split('【已接受的路径】\n', 1)[1].split('\n\n', 1)[0]
                self.assertIn('第1步 [规则 radical.earlier]', path)
                self.assertNotIn('第2步', path)  # the current step is not yet in the accepted path
                new = text.split('【新提交的步骤】\n', 1)[1].split('\n', 1)[0]
                self.assertTrue(new.startswith('第2步 [规则 radical.x]'), new)  # this step's number, not n + 1
                after = new.split(' >> ', 1)[1]
                # MOL carries one unpaired electron; the rearranged product REARRANGED carries none.
                self.assertEqual('未配对：C1' in after, decision == 'none_needed', after)
                self.assertEqual(result['n'], 3)
                self.assertEqual([r['step'] for r in s['exploration_log']], [1, 2])
                self.commit(s, 'd2', result)
                self.assertEqual(s['journal']['d2']['result']['expert_notes_review'], '【审查建议】\nVERDICT')


if __name__ == '__main__':
    unittest.main()
