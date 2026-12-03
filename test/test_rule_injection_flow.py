"""Fresh provider requests and Rules UI use the same versioned model text."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent.session import provider_messages
from polymer_mechanism_agent.store import read
from polymer_pathway_ui import rules
from test_user_rules import RULE


class RuleInjectionFlow(unittest.TestCase):
    def test_actual_first_model_payload_has_rule_cards(self):
        messages = [{'role': 'user', 'content': 'A fresh study'}]
        system = provider_messages({'language': 'en', 'messages': messages})[0]['content']
        self.assertIn('photo.absorption.carbon_halogen', system)
        self.assertIn('radical.radical_recombination', system)
        self.assertNotIn('10.1126/science.adr1637', system)
        self.assertNotIn('oxygen connectivity search policy', system)
        self.assertNotIn('real polymer continuation expansion', system)
        self.assertNotIn('"structural_edits"', system)

    def test_agent_rule_saved_and_preview_matches_next_task_only_when_enabled(self):
        authored = {'zh': '核对两个相邻碳以及断开单键。', 'en': 'Inspect the two carbons before breaking the single bond.'}
        rule = {**RULE, 'model_prompt': authored}
        state = {'language': 'en', 'messages': [{'role': 'user', 'content': 'A fresh study'}]}
        with tempfile.TemporaryDirectory() as tmp, patch.object(rules, 'DATA', Path(tmp)):
            draft = rules.save_draft(rule)
            persisted = read(Path(tmp) / 'rules' / (rule['id'] + '.json'))
            self.assertEqual(persisted['model_prompt'], authored)
            self.assertNotIn('model_prompt_preview', persisted)
            self.assertEqual(json.loads(draft['model_prompt_preview']['en'])['model_prompt'], authored['en'])
            self.assertNotIn(rule['id'], provider_messages({**state, 'custom_rules': [draft]})[0]['content'])
            enabled = {**persisted, 'status': 'enabled'}
            system = provider_messages({**state, 'custom_rules': [enabled]})[0]['content']
            self.assertIn(draft['model_prompt_preview']['en'], system)
            self.assertNotIn('Internal software fixture', system)

    def test_old_rule_without_text_gets_bilingual_fallback(self):
        human = {lang: {'name': 'Fixture', 'summary': 'Remove a single bond.', 'applicability': 'Two axial centres.'}
                 for lang in ('zh', 'en')}
        rule = {**RULE, 'human_description': human, 'scheme': {'reactants': 'CC', 'products': '[C].[C]'}}
        with tempfile.TemporaryDirectory() as tmp, patch.object(rules, 'DATA', Path(tmp)):
            result = rules.save_draft(rule)
            self.assertEqual(result['model_prompt']['en'], 'Two axial centres. Remove a single bond.')
