"""A verified context product must survive publication and independent replay."""
import unittest

from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.polymer_context import context_from_repeat_smiles
from polymer_mechanism_agent.step_check import _events_for, check_step, open_ledger


class PublishTypedChain(unittest.TestCase):
    def test_new_context_descriptor_is_available_while_publishing(self):
        context = context_from_repeat_smiles('[*:1]CC(Cl)[*:2]', minimum_repeats=3)
        context.active = set(context.graph)
        ledger = open_ledger({
            'mode': 'paths', 'contexts': [{'id': 'polymer', 'snapshot': context.snapshot()}],
            'target': {'smiles': 'Cl', 'scope': 'molecule'},
            'conditions': {'max_photons': 0, 'allow_thermal': True, 'gas_phase_pyrolysis': True},
            'search': {'depth': 2, 'budget': 4, 'stop_after_paths': 1, 'min_photons': 0},
        })
        events = _events_for(ledger)
        event_id, event = next((key, value) for key, value in events.items()
                               if value['family'] == 'neutral beta-HCl elimination')
        typed = {token for token in event['product_tokens'] if token.startswith('C|')}
        self.assertTrue(typed)
        self.assertTrue(typed.isdisjoint(ledger['initial_session']['start']))
        acceptance = check_step(ledger, {'event_id': event_id})
        self.assertEqual(acceptance['status'], 'accepted')
        self.assertTrue(acceptance['target_reached'])
        result = acceptance['result']
        self.assertTrue(typed <= result['electronic_states'].keys())
        self.assertTrue(typed <= result['network']['species'].keys())
        self.assertEqual(verify_result(result)['status'], 'passed')
        self.assertFalse(ledger['initial_session']['events'])
