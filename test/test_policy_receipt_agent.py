"""Ensure policy diagnostics and drawings remain truthful in model-facing receipts."""
import json
import unittest
from copy import deepcopy

from polymer_mechanism_agent.candidate_lookup import inspect_candidates
from polymer_mechanism_agent.chemistry_drawing import draw_chemistry
from polymer_mechanism_agent.receipt_guidance import receipt_guidance
from polymer_mechanism_agent.session import model_tool_result
from polymer_mechanism_agent.step_check import check_step, open_ledger


class PolicyReceipts(unittest.TestCase):
    def test_peroxide_homolysis_on_a_diradical_is_accepted_and_replayed(self):
        # Br selects the supported general rather than older CHOCl-only engine.
        # The chain already has two carbon radicals; O–O homolysis leaves three
        # formal unpaired electrons on the alkoxy fragment.
        job = {
            'reactants': ['[CH2:1][CH:2]([O:3][O:4][CH2:5]Br)[CH2:6]'],
            'conditions': {'max_photons': 0},
            'target': {'smiles': 'O'},
        }
        light_ledger = open_ledger(job)
        site = {'atom_maps': [3, 4], 'before': 1, 'after': 0}
        light = check_step(light_ledger, {'bond_changes': [site], 'family': 'sigma homolysis', 'photons': 1})
        self.assertNotEqual(light.get('status'), 'accepted')
        self.assertEqual([], light_ledger['saved_signatures'])
        ledger = open_ledger(job)
        before = ledger['node_id']
        focused = inspect_candidates(ledger, atom_maps=[3, 4], family='sigma homolysis')
        self.assertEqual(focused['candidate_status'], 'matched')
        self.assertGreater(focused['matched_candidate_count'], 0)
        outcome = check_step(ledger, {'bond_changes': [site], 'family': 'sigma homolysis', 'photons': 0})
        self.assertEqual(outcome['status'], 'accepted')
        self.assertNotEqual(before, ledger['node_id'])
        self.assertEqual(len(ledger['saved_signatures']), 1)
        self.assertTrue(ledger['network'].validate_event(ledger['edges'][-1])['mapped_replay'])
        visible = model_tool_result('verify_step', outcome)
        self.assertNotIn('policy_rejections', visible)
        self.assertNotIn('report_product_state_limit', json.dumps(receipt_guidance('verify_step', outcome)))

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
