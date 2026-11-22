"""Run with python test/check_drawing_state_feedback.py; no model/API needed."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism_agent'))
from polymer_mechanism_agent.chemistry_drawing import draw_chemistry
from polymer_mechanism_agent.tool_feedback import feedback

WRONG = 'CC(C)CC(C)CC(C)([O])CC(C)C'
RIGHT = 'CC(C)[CH]C(C)([O])CC(C)CC(C)C'
PRODUCTS = ['[CH2]C(C)CC(C)C', 'CC(=O)CC(C)C']
STATE = {'prefix_digest': 'recorded-prefix', 'species': [{'smiles': RIGHT}, {'smiles': '[OH]'}]}


class DrawingStateFeedback(unittest.TestCase):
    def test_silent_hydrogen_addition_is_rejected_in_both_languages(self):
        for language in ('zh', 'en'):
            r = draw_chemistry({'reactants': [WRONG], 'products': PRODUCTS}, language, mixture=STATE)
            self.assertEqual(r['reason_code'], 'reactants_do_not_match_current_state')
            self.assertNotIn('chemical_drawing', r)
            self.assertFalse(r['state_changed'])
            diff = r['reactant_mismatches'][0]['same_heavy_atom_inventory'][0]
            self.assertEqual((diff['hydrogen_delta'], diff['unpaired_electron_delta']), (1, -1))
            receipt = feedback({'tool': 'draw_chemistry', 'result': r}, 'test', language=language)
            self.assertEqual(receipt['outcome'], 'rejected')
            self.assertEqual(receipt['next_action']['code'], 'anchor_drawing_to_recorded_state')

    def test_different_start_can_be_drawn_as_a_separate_illustration(self):
        r = draw_chemistry({'reactants': [WRONG], 'products': PRODUCTS, 'basis': 'illustration'},
                           'en', mixture=STATE)
        self.assertEqual(r['status'], 'drawn')
        self.assertFalse(r['reaction_verified'])
        self.assertIn('Standalone illustration', r['chemical_drawing']['caption'])

    def test_correct_source_with_incorrect_products_is_reported(self):
        r = draw_chemistry({'reactants': [RIGHT], 'products': PRODUCTS}, 'en', mixture=STATE)
        self.assertEqual(r['reason_code'], 'drawing_not_balanced')
        self.assertEqual(r['balance_delta'], {'atoms': {'H': 1}, 'formal_charge': 0})

    def test_maps_and_uninvolved_species_do_not_block_a_drawing(self):
        state = {'prefix_digest': 'x', 'species': [{'smiles': 'CCO'}, {'smiles': 'O'}]}
        r = draw_chemistry({'reactants': ['[CH3:4][CH2:5][OH:6]'], 'products': ['COC']}, 'en',
                           mixture=state)
        self.assertEqual(r['status'], 'drawn')
        self.assertTrue(r['reactants_match_current_state'])
        self.assertFalse(r['reaction_verified'])

    def test_duplicate_reactant_must_exist_twice(self):
        state = {'prefix_digest': 'x', 'species': [{'smiles': 'O'}]}
        r = draw_chemistry({'reactants': ['O.O'], 'products': ['O', 'O']}, 'en', mixture=state)
        self.assertEqual(r['reason_code'], 'reactants_do_not_match_current_state')
        self.assertEqual(r['reactant_mismatches'][0]['same_heavy_atom_inventory'][0]['remaining_count'], 0)

if __name__ == '__main__':
    unittest.main()
