"""Regression for the explicitly drawn ring pi bond in Flash-low case 70."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'mechanism'), str(ROOT / 'mechanism_agent')]
sys.path.insert(0, str(ROOT / 'scripts'))

from polymer_mechanism_agent.pool_step import check_written_step
from polymer_mechanism_agent.pathway import caption
from flash_targets import graph, hits, targets


def orders(view):
    return {tuple(sorted(b['atoms'])): b['order']
            for m in view['molecules'] for b in m['bonds']}


class RingBondOrders(unittest.TestCase):
    def setUp(self):
        archive = ROOT / 'cases' / 'live-cases' / 'deepseek-v4.1-flash_low_no-notes'
        session = json.loads(next(archive.glob('70-*/session.json')).read_text(encoding='utf-8'))
        self.state = {k: session[k] for k in ('material_pool', 'n', 'model_conditions')}
        self.proposal = {'rule_id': 'primitive.radical_3center_relay',
                         'atom_roles': {'a': 16, 'b': 24, 'c': 19}}

    def test_only_named_bond_orders_change(self):
        original = deepcopy(self.state)
        expected = orders(self.state['material_pool'])
        self.assertEqual(expected[19, 24], 2)
        expected[19, 24] = 1
        expected[16, 24] = 1
        for committed in (False, True):
            result = check_written_step(self.state, dict(self.proposal, committed=committed))
            self.assertEqual(result['status'], 'accepted', result.get('reason'))
            self.assertEqual(orders(result['pool']), expected)
            self.assertEqual(self.state, original)

    def test_pairing_and_restoring_ring(self):
        pairing = {'bonds': [{'atoms': [18, 19], 'order': 2}],
                   'atoms': [{'atom': a, 'unpaired_electrons': 0} for a in (18, 19)]}
        proposal = dict(self.proposal, committed=True, electron_rearrangement=pairing)
        result = check_written_step(self.state, proposal)
        self.assertEqual(result['status'], 'accepted', result.get('reason'))
        self.assertEqual(orders(result['pool'])[18, 19], 2)
        self.assertIn('O18–C19 1→2', caption(result)['summary'])
        self.assertEqual(orders(result['pool'])[19, 24], 1)
        state = dict(self.state, material_pool=result['pool_store'], n=3)
        transfer = {'rule_id': 'primitive.cyclic_4center', 'committed': True,
                    'atom_roles': {'v1': 18, 'v2': 'H@24', 'v3': 24, 'v4': 19}}
        result = check_written_step(state, transfer)
        self.assertEqual(result['status'], 'accepted', result.get('reason'))
        after = orders(result['pool'])
        self.assertEqual((after[16, 24], after[18, 19], after[19, 24]), (1, 1, 2))
        target, = targets()[70]['chain']
        for pool, expected in ((self.state['material_pool'], False), (result['pool'], True)):
            products = [(graph(m), bool(m['open_sites'])) for m in pool['molecules']]
            self.assertEqual(bool(hits(products, target, True)), expected)

    def test_unbalanced_electron_change_still_rejected(self):
        invalid = {'bonds': [{'atoms': [18, 19], 'order': 2}],
                   'atoms': [{'atom': 18, 'unpaired_electrons': 0},
                             {'atom': 19, 'unpaired_electrons': 1},
                             {'atom': 24, 'unpaired_electrons': 1}]}
        original = deepcopy(self.state)
        result = check_written_step(self.state, dict(self.proposal, committed=True,
                                                     electron_rearrangement=invalid))
        self.assertEqual(result['status'], 'rejected')
        self.assertEqual(result['reason_code'], 'rearrangement_atom_not_conserved')
        self.assertEqual(self.state, original)


if __name__ == '__main__':
    unittest.main()
