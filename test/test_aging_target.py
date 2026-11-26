"""Aging search uses a user-specified endpoint, not a model-selected product."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import session
from polymer_mechanism_agent.store import read


class AgingTarget(unittest.TestCase):
    args = {'research_scope': 'aging_mechanism', 'material': 'PE',
            'target_smiles': 'CC=O', 'thermal': True, 'photons': 0, 'reactants': [{'smiles': 'O=O', 'count': 1, 'role': 'oxidant'}]}

    def build(self, root, state, **options):
        return session.execute(root, state, 'build_search_task', {**self.args, **options}, 'test')

    def test_invented_target_is_not_prepared_or_searched(self):
        build = {'id': 'b', 'function': {'name': 'build_search_task',
                 'arguments': json.dumps({**self.args, 'target_quote': 'acetaldehyde'})}}
        search = {'id': 's', 'function': {'name': 'search_paths', 'arguments': '{}'}}
        with (tempfile.TemporaryDirectory() as directory,
            patch('polymer_mechanism_agent.connection.api_settings',
                  return_value=({'api_format': 'chat', 'base_url': 'https://example.test'}, 'fixture-key')),
            patch('openai.OpenAI'),
            patch('polymer_mechanism_agent.provider.invoke',
                  return_value=({'role': 'assistant', 'content': '', 'tool_calls': [build, search]}, {})),
        ):
            root = Path(directory)
            result = session.ask('How does PE age under heat, starting from the chain end?', root, language='en')
            state = read(root / 'session.json')
            self.assertEqual(result['status'], 'waiting_user')
            self.assertIn('Which free product', result['question']['question'])
            self.assertNotIn('job_path', state)
            self.assertEqual(state['journal']['s']['result']['reason'], 'awaiting_user_clarification')
            self.assertFalse((root / 'searches').exists())

    def test_fixed_explicit_product_and_chain_bound_target(self):
        for text, options in (
            ('The product I want is acetaldehyde.', {'target_quote': 'acetaldehyde', 'user_target_affirmed': True}),
            ('目标是链上新生成的末端醛基。', {'target_quote': '末端醛基', 'user_target_affirmed': True,
              'target_smiles': None, 'target_smarts': '[CX3H1]=[OX1]',
              'target_scope': 'polymer_fragment'}),
        ):
            with self.subTest(text=text), tempfile.TemporaryDirectory() as directory:
                state = {'messages': [{'role': 'user', 'content': text}]}
                self.assertTrue(self.build(Path(directory), state, **options)['validated'])

    def test_aging_network_cannot_stand_in_for_missing_product(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); state = {'language': 'zh',
                'messages': [{'role': 'user', 'content': '找老化后的产物。'}]}
            result = self.build(root, state, mode='network', target_smiles=None, target_quote=None)
            self.assertEqual(result['reason'], 'aging_target_required')
            self.assertIn('目标产物还不明确', result['question']['question'])
            self.assertNotIn('job_path', state)

    def test_aging_accepts_a_list_when_the_user_affirms_it(self):
        text = {'messages': [{'role': 'user', 'content': 'The products I want are acetaldehyde and formaldehyde.'}]}
        with tempfile.TemporaryDirectory() as directory:
            missing = self.build(Path(directory), dict(text), target_smiles=None,
                                 targets=[{'smiles': 'CC=O', 'mode': 'final'}])
            self.assertEqual(missing['reason'], 'aging_target_required')
        with tempfile.TemporaryDirectory() as directory:
            accepted = self.build(Path(directory), dict(text), target_smiles=None, user_target_affirmed=True,
                                  targets=[{'smiles': 'CC=O', 'mode': 'final', 'name': 'acetaldehyde'},
                                           {'smiles': 'C=O', 'mode': 'formed'}])
            self.assertTrue(accepted['validated'])
            self.assertEqual([item['mode'] for item in accepted['targets']], ['final', 'formed'])

    def test_assistant_quote_does_not_count(self):
        with tempfile.TemporaryDirectory() as directory:
            state = {'messages': [{'role': 'user', 'content': 'Study PE aging.'},
                                  {'role': 'assistant', 'content': 'acetaldehyde'}]}
            self.assertEqual(self.build(Path(directory), state,
                target_quote='acetaldehyde')['status'], 'waiting_user')
