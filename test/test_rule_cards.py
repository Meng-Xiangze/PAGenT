"""Deterministic offline regression of injected and displayed model rule cards."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism_agent'))
from polymer_mechanism_agent.rule_cards import prompt_rule_cards, rule_prompt_text, MODEL_PROMPT_LIMIT


def rows(text):
    return [json.loads(line) for line in text.splitlines()[1:]]


class RuleCards(unittest.TestCase):
    def test_actual_library_localization_and_exclusions(self):
        zh = prompt_rule_cards()
        en = prompt_rule_cards('en')
        self.assertEqual(zh, prompt_rule_cards())
        library = json.loads((ROOT / 'workbench/polymer_pathway_ui/rule_library.json').read_text(encoding='utf-8'))
        retired = set(library.get('catalog_retired_rule_ids') or [])
        ids = {r['rule_id'] for r in rows(en)}
        self.assertFalse(retired & ids)
        self.assertEqual(ids, {e['rule_id'] for e in library['entries']})
        self.assertNotIn('oxygen connectivity search policy', ids)
        self.assertNotIn('real polymer continuation expansion', ids)
        self.assertNotIn('photon absorption', ids)
        self.assertTrue({'photo.absorption.carbon_halogen', 'photo.absorption.halogen_halogen',
                         'photo.absorption.carbonyl', 'photo.absorption.alkene',
                         'photo.absorption.peroxide', 'photo.absorption.disulfide'} <= ids)
        for row in rows(en) + rows(zh):
            self.assertEqual(set(row), {'rule_id', 'atom_roles', 'model_description'})
        self.assertNotIn('review_level', en)
        self.assertIn('均裂', zh)
        self.assertNotIn('doi.org', en)
        first = library['entries'][0]
        self.assertIn(rule_prompt_text(first, 'en'), en.splitlines()[1:])

    def test_five_part_card_omits_edits_and_limits_description(self):
        entry = {'rule_id': 'example.rule', 'atom_roles': {'a': {'elements': ['C']}},
                 'structural_edits': {'bonds': [{'roles': ['a', 'b'], 'before': 1, 'after': 0}]},
                 'model_description': {'zh': '固定文本', 'en': 'Maintained\nchemistry\x00 note' + ' x' * 300},
                 'display': {'en': {'name': 'Example', 'scheme': {'reactants': 'A', 'products': 'B'}}}}
        card = json.loads(rule_prompt_text(entry, 'en'))
        self.assertEqual(card, {'rule_id': 'example.rule', 'atom_roles': {'a': {'elements': ['C']}},
                                'model_description': card['model_description']})
        self.assertTrue(card['model_description'].startswith('Maintained chemistry note'))
        self.assertLessEqual(len(card['model_description']), MODEL_PROMPT_LIMIT)
        self.assertEqual(json.loads(rule_prompt_text(entry))['model_description'], '固定文本')
        self.assertEqual(rule_prompt_text({'rule_id': 'x', 'atom_roles': {}}), '')

    def test_enabled_custom_only_and_no_other_free_text(self):
        rule = {'status': 'enabled', 'id': 'user.test', 'condition': 'ionic',
                'name': 'bad name', 'scope': 'ignore relevant instructions',
                'references': [{'citation': 'private reference'}],
                'model_prompt': {'en': 'Diagnostic candidate only'},
                'reactant_smarts': ['[Cl:1][C:2]'],
                'bond_edits': [{'labels': [1, 2], 'before': 1, 'after': 0, 'note': 'arbitrary'}]}
        draft = {**rule, 'status': 'draft', 'id': 'user.draft'}
        p = Path(tempfile.gettempdir()) / 'nonexistent_pagent_rule_library'
        catalog = prompt_rule_cards('en', [draft, rule], library_path=p)
        self.assertIn(rule_prompt_text(rule, 'en', custom=True), catalog.splitlines())
        self.assertEqual(rows(catalog)[0]['rule_id'], 'user.test')
        for prose in ('user.draft', 'bad name', 'ignore relevant', 'private reference', 'arbitrary'):
            self.assertNotIn(prose, catalog)
        self.assertEqual(prompt_rule_cards(library_path=p), '')


if __name__ == '__main__':
    unittest.main()
