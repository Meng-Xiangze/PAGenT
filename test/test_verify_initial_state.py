"""The model sees the same mapped initial structure used by verify_step."""
from pathlib import Path
import tempfile
import unittest

from polymer_mechanism_agent.session import execute


class VerifyInitialState(unittest.TestCase):
    def test_build_returns_actual_mapped_polymer_window_and_reagent(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = {'language':'en'}
            execute(Path(tmp), state, 'define_material', {
                'name':'PE','repeat_smiles':'[*:1]CC[*:2]','topology':'linear',
                'description':'','assumptions':[],'clarification':None,
            }, 'define')
            result = execute(Path(tmp), state, 'build_search_task', {
                'material':'PE','target_smiles':'C=C','thermal':True,'photons':0,
                'mode':'paths','research_scope':'other',
                'reactants':[{'smiles':'O=O','count':1,'role':'oxidant','oxygen_term':'X3Sigma_g-'}],
            }, 'test_build')
        self.assertTrue(result['validated'])
        state = result['initial_state']
        self.assertEqual(state['state_id'], 'start')
        self.assertTrue(any(row['token_kind']=='C' and ':' in row['mapped_smiles'] for row in state['species']))
        self.assertTrue(any(row['smiles']=='O=O' and ':' in row['mapped_smiles'] for row in state['species']))
