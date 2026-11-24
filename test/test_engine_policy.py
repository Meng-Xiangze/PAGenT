"""Mechanism answers use the engine unless the user explicitly opts out."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent.engine_policy import (
    asks_for_mechanism, explicit_engine_opt_out, mechanism_finish, with_unverified_disclaimer)
from polymer_mechanism_agent.prompts import instruction, system_prompt
from polymer_mechanism_agent.receipt_guidance import receipt_guidance
from polymer_mechanism_agent.session import execute, tool_definitions
from polymer_mechanism_agent.tool_feedback import feedback
from polymer_pathway_ui.server import attach_tool_io, public_messages

PVC = ('Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. '
       'Propose a plausible elementary pathway that releases hydrogen chloride (HCl) '
       'and leaves a C=C bond on the polymer backbone.')
PVC_ZH = '考虑聚氯乙烯在无光无氧下受热。提出一条释放氯化氢并在主链留下碳碳双键的基元路径。'


class WordingTests(unittest.TestCase):
    def test_prompts_require_the_engine_in_both_languages(self):
        for language, required, retired in (
            ('en', ('must go through the engine', 'without the engine', 'unverified', 'textbook'),
             'Ordinary explanations and drawings do not require engine verification'),
            ('zh', ('都必须走引擎', '不用调用工具', '直接回答', '不用验证', '未经核验', '教科书'),
             '普通解释和绘图不需要引擎核验'),
        ):
            text = system_prompt(language)
            for phrase in required:
                self.assertIn(phrase, text)
            self.assertNotIn(retired, text)
            self.assertNotIn('Answer knowledge questions directly.', text)
            self.assertNotIn('知识问答直接回答。', text)

    def test_unstated_conditions_are_assumed_and_reagent_invention_stays_forbidden(self):
        english = system_prompt('en')
        chinese = system_prompt('zh')
        for text in (english, chinese):
            self.assertIn('gas_phase_pyrolysis', text)
            self.assertIn('assumptions', text)
        self.assertIn('no photons under thermo-oxidative', english)
        self.assertIn('contradictory or impossible', english)
        self.assertIn('alkoxide', english)
        self.assertIn('terrestrial sunlight', english)
        self.assertIn('Temperature is not a gate', english)
        self.assertIn('do not refuse or stall', english)
        self.assertIn('热氧不加光子', chinese)
        self.assertIn('互相矛盾或无法实现', chinese)
        self.assertIn('烷氧负离子', chinese)
        self.assertIn('地表太阳光', chinese)
        self.assertIn('温度不是门槛', chinese)
        self.assertIn('不要拒绝或停住', chinese)
        for language, flag, ask in (
            ('en', 'gas_phase_pyrolysis', 'unlikely path'),
            ('zh', 'gas_phase_pyrolysis', '不大可能'),
        ):
            tools = {item['function']['name']: item['function'] for item in tool_definitions({'language': language})}
            self.assertIn(flag, tools['build_search_task']['description'])
            self.assertIn(flag, tools['build_search_task']['parameters']['properties']['gas_phase_pyrolysis']['description'])
            self.assertIn(ask, tools['request_user_decision']['description'])

    def test_chain_scission_guidance_prefers_a_repeat_over_a_capped_segment(self):
        english = system_prompt('en')
        chinese = system_prompt('zh')
        self.assertIn('Backbone bond cleavage (chain scission) on a repeat-defined polymer is supported directly', english)
        self.assertIn('open infinite continuation ports on both sides', english)
        self.assertIn('do not hand-write a capped finite segment', english)
        self.assertIn('genuinely specific finite structure or defined end groups', english)
        self.assertIn('主链断键（链断裂）', chinese)
        self.assertIn('无限续链口', chinese)
        self.assertIn('封端的有限链段', chinese)
        self.assertIn('已定义的端基', chinese)
        for language, cleavage, ports, caps, finite in (
            ('en', 'supported directly', 'infinite continuation ports', 'capped finite segment', 'defined end groups'),
            ('zh', '主链断键', '无限续链口', '封端', '已定义的端基'),
        ):
            tools = {item['function']['name']: item['function']['description']
                     for item in tool_definitions({'language': language})}
            for name in ('define_material', 'define_explicit_context'):
                self.assertIn(cleavage, tools[name])
                self.assertIn(ports, tools[name])
            self.assertIn(caps, tools['define_material'])
            self.assertIn(finite, tools['define_explicit_context'])
            self.assertIn('define_material', tools['define_explicit_context'])

    def test_tool_text_blocks_an_illustration_answer_in_both_languages(self):
        for language, needle in (('en', 'unless the user explicitly said'),
                                 ('zh', '不用工具或不经过引擎')):
            tools = {item['function']['name']: item['function']['description']
                     for item in tool_definitions({'language': language})}
            self.assertIn(needle, tools['draw_chemistry'])
            self.assertIn(needle, tools['submit_mechanism'])
            self.assertNotIn('Not for ordinary explanations', tools['submit_mechanism'])

    def test_explicit_opt_out_is_recognized_in_english_and_chinese(self):
        for text in ('answer directly, no tools', 'without the engine',
                     'just answer from knowledge, no tools', 'do not use tools',
                     '不用调用工具', '直接回答', '不用验证', '不要用引擎'):
            self.assertTrue(explicit_engine_opt_out(text), text)
        self.assertFalse(explicit_engine_opt_out(PVC))
        self.assertFalse(explicit_engine_opt_out(PVC_ZH))

    def test_mechanism_requests_are_not_ordinary_questions(self):
        for text in (PVC, PVC_ZH, 'Find how PE could produce ethene.',
                     'Find one photo-oxidative pathway to CO2.',
                     'what is the mechanism of this elimination?'):
            self.assertTrue(asks_for_mechanism(text), text)
        for text in ('draw the structure of PVC', '画出聚氯乙烯的结构',
                     'What is an elementary step?', '什么是基元步骤？',
                     'How does PET break down?', '聚乙烯在阳光下怎么老化？',
                     '用当前结构只准备生成二氧化碳的任务，提供两个单线态氧。',
                     '第一条路径第一步的改键是什么？', 'Dry PTFE to tetrafluoroethylene',
                     'Check candidate steps'):
            self.assertFalse(asks_for_mechanism(text), text)

    def test_opt_out_answer_states_that_it_is_unverified_in_the_session_language(self):
        for language, marker in (('en', 'This answer is unverified'), ('zh', '此回答未经核验')):
            text = with_unverified_disclaimer('One textbook step.', language)
            self.assertIn('One textbook step.', text)
            self.assertIn(marker, text)
            self.assertEqual(with_unverified_disclaimer(text, language), text)
        self.assertEqual(instruction('unverified_disclaimer', 'en'),
                         'This answer is unverified: it was not checked by the mechanism engine.')
        self.assertIn('未经核验', instruction('unverified_disclaimer', 'zh'))


class GateTests(unittest.TestCase):
    def test_unverified_illustration_is_not_delivered(self):
        session = {'language': 'en', 'last_user_text': PVC, 'engine_redirects': 0, 'journal': {}}
        action, text = mechanism_finish(session, 'Chlorine leaves in one step.')
        self.assertEqual(action, 'redirect')
        self.assertIn('must go through the engine', text)
        session['engine_redirects'] = 1
        action, text = mechanism_finish(session, 'Chlorine leaves in one step.')
        self.assertEqual(action, 'block')
        self.assertNotIn('Chlorine', text)
        self.assertIn('no verified answer', text)

    def test_explicit_opt_out_keeps_the_answer_and_adds_the_disclaimer(self):
        session = {'language': 'zh', 'last_user_text': PVC_ZH + ' 不用调用工具', 'journal': {}}
        action, text = mechanism_finish(session, '氯原子直接离去。')
        self.assertEqual(action, 'deliver')
        self.assertIn('氯原子直接离去。', text)
        self.assertIn('此回答未经核验', text)

    def test_engine_work_can_still_be_reported(self):
        session = {'language': 'en', 'last_user_text': PVC, 'turn_started': 1, 'journal': {
            'build': {'tool': 'build_search_task', 'status': 'complete', 'completed_at': 2,
                      'result': {'validated': True}}}}
        action, text = mechanism_finish(session, 'No pathway was found in this search.')
        self.assertEqual((action, text), ('deliver', 'No pathway was found in this search.'))

    def test_structure_drawing_is_unchanged(self):
        session = {'language': 'en', 'last_user_text': 'draw the structure of PVC', 'journal': {}}
        self.assertEqual(mechanism_finish(session, 'The repeat is shown above.'),
                         ('deliver', 'The repeat is shown above.'))


class DrawingReceiptTests(unittest.TestCase):
    def test_mechanism_drawing_receipt_does_not_treat_the_figure_as_the_answer(self):
        state = {'language': 'zh', 'last_user_text': PVC_ZH}
        drawn = execute(Path('/unused'), state, 'draw_chemistry',
                        {'reactants': ['C'], 'products': ['C'], 'basis': 'illustration'}, 'draw')
        self.assertTrue(drawn['not_a_mechanism_answer'])
        self.assertEqual(drawn['chemical_drawing']['kind'], 'reaction')
        for language, code_text in (('en', 'not the mechanism answer'), ('zh', '不是机理答案')):
            guide = receipt_guidance('draw_chemistry', drawn, language)
            self.assertEqual(guide['next_action']['code'], 'continue_mechanism_engine')
            self.assertIn(code_text, guide['next_action']['text'])
        receipt = feedback({'tool': 'draw_chemistry', 'result': drawn}, 'draw')
        self.assertIn('submit_mechanism', receipt['next_action']['text'])
        self.assertNotIn('next_action', receipt['evidence'])

    def test_opt_out_drawing_requires_the_unverified_statement(self):
        state = {'language': 'en', 'last_user_text': 'Propose a pathway. Answer directly, no tools.'}
        drawn = execute(Path('/unused'), state, 'draw_chemistry', {'reactants': ['C']}, 'draw')
        self.assertTrue(drawn['unverified_knowledge_answer'])
        guide = receipt_guidance('draw_chemistry', drawn, 'zh')
        self.assertEqual(guide['next_action']['code'], 'state_unverified_answer')
        self.assertIn('未经核验', guide['next_action']['text'])

    def test_withheld_illustration_is_not_shown_as_the_answer(self):
        diagram = {'kind': 'reaction', 'reactants': ['Cl'], 'products': ['Cl'], 'caption': 'wrong'}
        entry = {'tool': 'draw_chemistry', 'status': 'complete', 'completed_at': 3,
                 'result': {'chemical_drawing': diagram, 'withheld_answer': True}}
        events = attach_tool_io([{'tool': 'draw_chemistry', 'call_id': 'd', 'time': 2, 'kind': 'tool_end'}],
                                {'d': entry})
        self.assertNotIn('chemical_drawing', events[0]['result'])
        recovered = attach_tool_io([{'tool': 'draw_chemistry', 'call_id': 'd', 'time': 2, 'kind': 'tool_start'}],
                                   {'d': entry})
        self.assertEqual([event['kind'] for event in recovered], ['tool_start'])


class AskLoopTests(unittest.TestCase):
    def ask(self, text, outputs, language):
        seen = []

        def invoke(_client, _settings, messages, _tools):
            seen.append(messages)
            return outputs[len(seen) - 1]

        with tempfile.TemporaryDirectory() as tmp, \
                patch('polymer_mechanism_agent.connection.api_settings',
                      return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test-key')), \
                patch('openai.OpenAI'), \
                patch('polymer_mechanism_agent.provider.invoke', side_effect=invoke):
            from polymer_mechanism_agent import session
            from polymer_mechanism_agent.store import read
            result = session.ask(text, tmp, language=language)
            saved = read(Path(tmp) / 'session.json')
        return result, saved, seen

    def test_pvc_pathway_cannot_stop_on_an_illustration(self):
        draw = {'role': 'assistant', 'content': 'A textbook elimination.', 'tool_calls': [{
            'id': 'd1', 'type': 'function', 'function': {
                'name': 'draw_chemistry', 'arguments': json.dumps({
                    'reactants': ['Cl'], 'products': ['Cl'], 'basis': 'illustration'})}}]}
        prose = {'role': 'assistant', 'content': 'Chlorine leaves in one elementary step.'}
        again = {'role': 'assistant', 'content': 'Still just an explanation.'}
        result, saved, seen = self.ask(PVC, [(draw, {}), (prose, {}), (again, {})], 'en')
        self.assertEqual(len(seen), 3)
        self.assertIn('no verified answer', result['report'])
        self.assertNotIn('Chlorine leaves', result['report'])
        self.assertNotIn('textbook', result['report'].lower())
        self.assertTrue(saved['journal']['d1']['result']['withheld_answer'])
        self.assertTrue(saved['journal']['d1']['result']['not_a_mechanism_answer'])
        shown = public_messages(saved)
        self.assertTrue(any('no verified answer' in item['content'] for item in shown))
        self.assertFalse(any('Chlorine' in item['content'] or 'textbook' in item['content'].lower()
                             for item in shown))
        self.assertFalse(any(item['role'] == 'user' and item['content'] != PVC for item in shown))
        self.assertTrue(any(item.get('role') == 'user' and 'must go through the engine' in item.get('content', '')
                            for item in seen[-1]))

    def test_explicit_chinese_opt_out_is_labeled_unverified(self):
        answer = {'role': 'assistant', 'content': '氯化氢由一步消除放出。'}
        result, saved, seen = self.ask(PVC_ZH + ' 不用验证', [(answer, {})], 'zh')
        self.assertEqual(len(seen), 1)
        self.assertIn('氯化氢由一步消除放出。', result['report'])
        self.assertIn('此回答未经核验', result['report'])
        self.assertEqual(public_messages(saved)[-1]['content'], result['report'])

    def test_english_opt_out_uses_the_english_disclaimer(self):
        answer = {'role': 'assistant', 'content': 'HCl leaves by elimination.'}
        result, _saved, seen = self.ask(PVC + ' Just answer from knowledge, no tools.', [(answer, {})], 'en')
        self.assertEqual(len(seen), 1)
        self.assertIn('HCl leaves by elimination.', result['report'])
        self.assertIn('This answer is unverified: it was not checked by the mechanism engine.', result['report'])


if __name__ == '__main__':
    unittest.main()
