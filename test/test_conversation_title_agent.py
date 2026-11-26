import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import conversation_title, session
from polymer_mechanism_agent.store import read, write


def title_call(title, quote=None, rename_only=False, rename_requested=False):
    arguments = {'title': title, 'request_quote': quote, 'rename_only': rename_only}
    if rename_requested:
        arguments['rename_requested'] = True
    return {'role': 'assistant', 'content': '', 'tool_calls': [
        {'id': 'title_call', 'type': 'function', 'function': {
            'name': conversation_title.TOOL, 'arguments': json.dumps(arguments)}}
    ]}, {}


class ConversationTitleTest(unittest.TestCase):
    def run_model(self, root, text, outputs, **kwargs):
        with (patch('polymer_mechanism_agent.connection.api_settings',
                    return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
              patch('openai.OpenAI'),
              patch('polymer_mechanism_agent.provider.invoke', side_effect=outputs) as invoke):
            response = session.ask(text, root, **kwargs)
            return response, invoke.call_args_list

    def test_new_conversation_auto_title_is_in_same_agent_loop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = [title_call('Ethene structure'), ({'role': 'assistant', 'content': 'Ethene is C₂H₄.'}, {})]
            result, calls = self.run_model(root, '乙烯的结构是什么？', output, language='en',
                                           title_context={'current_title': '乙烯的结构是什么？', 'allow_auto': True})
            first_call = calls[0].args
            self.assertIn('short English title taken from the first message', first_call[2][0]['content'])
            self.assertIn(conversation_title.TOOL, [item['function']['name'] for item in first_call[3]])
            self.assertIn('Do not rename automatically', calls[1].args[2][0]['content'])
            self.assertEqual(result['report'], 'Ethene is C₂H₄.')
            record = read(root / 'conversation_title.json')
            self.assertEqual((record['title'], record['source']), ('Ethene structure', 'auto'))
            self.assertEqual(record['turn_started'], read(root / 'session.json')['turn_started'])

    def test_rename_only_uses_one_model_turn_and_leaves_question_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            question = {'question': 'What is the target product?'}
            write(root / 'session.json', {'api_calls': 0, 'journal': {}, 'messages': [], 'question': question})
            text = '请把这段对话的标题改成「Ethene 乙烯」'
            result, calls = self.run_model(root, text, [title_call('Ethene 乙烯', text, True, True)], language='zh',
                                          title_context={'current_title': '旧标题', 'allow_auto': False})
            state = read(root / 'session.json')
            self.assertEqual(len(calls), 1)
            self.assertEqual(state['question'], question)
            self.assertNotIn('answered_questions', state)
            self.assertEqual(result['status'], 'waiting_user')
            self.assertEqual(state['messages'][-1]['content'], '已改名为「Ethene 乙烯」。')
            self.assertEqual(read(root / 'conversation_title.json')['source'], 'request')

    def test_rename_only_preserves_paused_turn(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / 'session.json', {'api_calls': 2, 'journal': {}, 'messages': [],
                                          'status': 'paused', 'last_user_text': 'Prior research request',
                                          'turn_started': 1, 'approved_search_change': {'depth': 3}})
            text = 'Rename this conversation to Ethene'
            result, _ = self.run_model(root, text, [title_call('Ethene', text, True, True)], language='en',
                                      title_context={'current_title': 'Old title', 'allow_auto': False})
            state = read(root / 'session.json')
            self.assertEqual((result['status'], state['status']), ('paused', 'paused'))
            self.assertTrue(result['metadata_only'])
            self.assertEqual(state['turn_started'], 1)
            self.assertEqual(state['last_user_text'], 'Prior research request')
            self.assertEqual(state['approved_search_change'], {'depth': 3})

    def test_older_manual_title_changes_only_on_current_explicit_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / 'archive.json', {'title': 'Original manual title', 'title_updated_at': 10})
            state = {'title_context': {'allow_auto': True}, 'turn_started': 20,
                     'last_user_text': 'Rename this chat to Oxidation'}
            for quote in (None, '', 'A previous request', 'Rename this chat to Pyrolysis'):
                self.assertEqual(conversation_title.apply(root, state, {'title': 'Oxidation', 'request_quote': quote})['status'], 'unchanged')
            self.assertFalse((root / 'conversation_title.json').exists())
            result = conversation_title.apply(root, state, {'title': 'Oxidation', 'request_quote': state['last_user_text'], 'rename_requested': True})
            self.assertEqual(result['status'], 'updated')

    def test_newer_manual_edit_wins_and_invalid_multiline_title_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / 'archive.json', {'title': 'New manual title', 'title_updated_at': 21})
            text = 'Rename this chat to Oxidation'
            state = {'title_context': {'allow_auto': False}, 'turn_started': 20, 'last_user_text': text}
            result = conversation_title.apply(root, state, {'title': 'Oxidation', 'request_quote': text, 'rename_requested': True})
            self.assertEqual(result['reason'], 'newer_manual_title')
            self.assertFalse((root / 'conversation_title.json').exists())
            self.assertEqual(conversation_title.apply(root, state, {'title': 'Bad\nTitle'})['reason'], 'invalid_title')

    def test_tool_is_not_exposed_in_cli_or_drawing_assistant(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outputs = [({'role': 'assistant', 'content': 'Done.'}, {})]
            _, calls = self.run_model(root, 'Draw a molecule', outputs, origin='drawing',
                                      title_context={'current_title': 'Existing', 'allow_auto': True})
            names = [item['function']['name'] for item in calls[0].args[3]]
            self.assertNotIn(conversation_title.TOOL, names)
            self.assertNotIn(conversation_title.TOOL, [item['function']['name'] for item in session.tool_definitions({})])


if __name__ == '__main__':
    unittest.main()
