"""Ensure policy diagnostics and drawings remain truthful in model-facing receipts."""
import unittest
from copy import deepcopy

from polymer_mechanism_agent.candidate_lookup import inspect_candidates
from polymer_mechanism_agent.chemistry_drawing import draw_chemistry
from polymer_mechanism_agent.receipt_guidance import receipt_guidance
from polymer_mechanism_agent.session import model_tool_result
from polymer_mechanism_agent.step_check import check_step, open_ledger


class PolicyReceipts(unittest.TestCase):
    def test_exact_match_rejected_without_advancing(self):
        # Br selects the supported general rather than older CHOCl-only engine.
        ledger = open_ledger({
            'reactants': ['[CH2:1][CH:2]([O:3][O:4][CH2:5]Br)[CH2:6]'],
            'conditions': {'max_photons': 0},
            'target': {'smiles': 'O'},
        })
        before = ledger['node_id']
        site = {'atom_maps': [3, 4], 'before': 1, 'after': 0}
        # This checks the actual chemical outcome rather than mocking the reason.
        focused = inspect_candidates(ledger, atom_maps=[3,4], family='sigma homolysis')
        self.assertEqual(focused['candidate_status'], 'rejected_by_policy')
        self.assertEqual(focused['matched_candidate_count'], 0)
        outcome = check_step(ledger, {'bond_changes':[site], 'family':'sigma homolysis','photons':0})
        self.assertEqual(outcome['status'], 'rejected')
        self.assertEqual(outcome['reason_code'], 'connected_radical_limit')
        [row] = model_tool_result('verify_step',outcome)['policy_rejections']
        self.assertEqual(row['limit'],2)
        self.assertEqual(sorted(c['formal_unpaired_electrons'] for c in row['components']),[1,3])
        self.assertEqual(receipt_guidance('verify_step',outcome)['next_action']['code'],'report_product_state_limit')
        light=check_step(ledger, {'bond_changes':[site], 'family':'sigma homolysis','photons':1})
        self.assertNotEqual(light['reason_code'],'connected_radical_limit')
        self.assertEqual(before,ledger['node_id'])
        self.assertEqual([],ledger['saved_signatures'])

    def test_draw_rejected_products_as_illustration_not_validation(self):
        draw={'reactants':['[CH2]C(OOCC)[CH2]'],'products':['[CH2]C([O])[CH2]','[O]CC'],'caption':'提案，尚未通过验证'}
        before=deepcopy(draw)
        r=draw_chemistry(draw)
        shown={**draw,'caption':'独立示意，未验证。 '+draw['caption']}
        self.assertEqual(r['chemical_drawing'],{'kind':'reaction',**shown})
        self.assertFalse(r['reaction_verified'])
        self.assertFalse(r['state_changed'])
        self.assertEqual(draw,before)
        self.assertEqual(draw_chemistry({'reactants':['[broken']})['reason_code'],'structure_not_drawable')
