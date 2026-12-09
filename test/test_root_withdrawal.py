"""Withdrawal reaches the initial pool and the conditions recorded with it."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from polymer_mechanism_agent.session import execute

PVC = '*CC(Cl)CC(Cl)CC(Cl)*'


def _state():
    return {'language': 'en', 'journal': {}, 'messages': []}


def _accept_step(root, state, rule_id, roles, cid):
    waiting = execute(root, state, 'verify_step', {'rule_id': rule_id, 'atom_roles': roles}, cid + '_check')
    if waiting['status'] != 'waiting_for_rearrangement_decision':
        return waiting
    return execute(root, state, 'verify_step', {
        'rule_id': rule_id, 'atom_roles': roles,
        'rearrangement_decision': 'none_needed',
        'reason': 'The rule product is the state to keep.'}, cid)


class RootWithdrawal(unittest.TestCase):
    def test_dark_pool_can_be_withdrawn_and_recorded_as_illumination(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = _state()
            defined = execute(root, state, 'define_structure', {
                'name': 'pool', 'mapped_smiles': 'CC.O=O', 'assumptions': ['dark'],
                'photons': 0, 'oxygen_term': 'X3Sigma_g-'}, 'define')
            self.assertEqual(defined['status'], 'accepted')
            self.assertEqual(defined['light'], 'dark')
            self.assertEqual(defined['photons'], 0)
            self.assertEqual(defined['oxygen_term'], 'X3Sigma_g-')
            self.assertTrue(defined['pool_established'])

            withdrawn = execute(root, state, 'withdraw_steps', {'k': 0}, 'root')
            self.assertEqual(withdrawn['status'], 'accepted')
            self.assertEqual(withdrawn['k'], 0)
            self.assertFalse(withdrawn['pool_established'])
            self.assertFalse(state['material_pool']['established'])
            self.assertEqual(state.get('model_conditions'), {})
            self.assertEqual(withdrawn['light'], 'unspecified')
            self.assertNotIn('photons', withdrawn)
            self.assertNotIn('oxygen_term', withdrawn)
            self.assertEqual(state.get('n'), 1)
            self.assertNotIn('exploration_handed_back', state)

            again = execute(root, state, 'define_structure', {
                'name': 'pool', 'mapped_smiles': 'CC.O=O', 'assumptions': ['illumination'],
                'photons': None, 'oxygen_term': 'a1Delta_g'}, 'redefine')
            self.assertEqual(again['status'], 'accepted', again.get('problems'))
            self.assertEqual(again['light'], 'open illumination')
            self.assertIsNone(again['photons'])
            self.assertEqual(again['oxygen_term'], 'a1Delta_g')
            self.assertTrue(again['pool_established'])
            self.assertNotEqual(state['model_conditions'].get('light'), 'dark')
            self.assertIsNone(state['model_conditions'].get('max_photons'))

    def test_withdraw_accepted_step_restores_the_pool_before_that_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = _state()
            defined = execute(root, state, 'define_structure', {
                'name': 'PVC segment', 'mapped_smiles': PVC, 'assumptions': ['dark'],
                'photons': 0}, 'define')
            self.assertEqual(defined['status'], 'accepted')
            before = deepcopy(state['material_pool'])
            accepted = _accept_step(root, state, 'radical.sigma_homolysis', {'a': 2, 'b': 3}, 's1')
            self.assertEqual(accepted['status'], 'accepted', accepted.get('problems'))
            self.assertEqual(state['n'], 2)
            self.assertNotEqual(state['material_pool'], before)

            withdrawn = execute(root, state, 'withdraw_steps', {'k': 1}, 'back')
            self.assertEqual(withdrawn['status'], 'accepted')
            self.assertEqual(withdrawn['k'], 1)
            self.assertEqual(withdrawn['n'], 1)
            self.assertTrue(withdrawn['pool_established'])
            self.assertEqual(state['n'], 1)
            self.assertEqual(state['material_pool'], before)
            self.assertEqual(state['model_conditions'].get('light'), 'dark')
            self.assertEqual(state['model_conditions'].get('max_photons'), 0)
            self.assertEqual(withdrawn['withdrawn_steps'][0]['step'], 1)
            self.assertEqual(state['exploration_log'], [])
