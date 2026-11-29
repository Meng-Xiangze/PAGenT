"""A radical-bearing repeat stays one connected species as more units are materialized.

Run with: python -B test/check_continuation_radical_scope.py
Three or four formal unpaired electrons on that species are admitted and replay.
"""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = (Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0, str(ROOT))

from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def bridge():
    return ContextEventBridge(UnifiedReactionNetwork(
        limit=128, atom_limit=200, policy='neutral_only', enable_ionic=False))


class ContinuationRadicalScope(unittest.TestCase):
    def test_periodic_multi_radical_expansion_replays(self):
        repeat = '[*:1]CC(O[O])CC[*:2]'
        for count in (1, 2, 3, 4):
            ctx = context_from_repeat_smiles(repeat, minimum_repeats=count)
            self.assertEqual(sum(atom.get('radical_electrons', 0)
                                 for _, atom in ctx.graph.nodes(data=True)), count)

        admitted = bridge()
        token = admitted.initial(context_from_repeat_smiles(repeat, minimum_repeats=4))
        self.assertEqual(sum(atom.get('radical_electrons', 0)
                             for _, atom in admitted.context(token).graph.nodes(data=True)), 4)
        state = json.loads(json.dumps(admitted.export_runtime_state()))
        recovered = bridge()
        recovered.descriptors.update(deepcopy(admitted.descriptors))
        recovered.restore_runtime_state(state)
        self.assertEqual(recovered.fingerprint(token), admitted.fingerprint(token))

        b = bridge()
        co = b.initial('[C-]#[O+]')
        reserved = {item[2] for item in b.inventory((co,))}
        polymer = b.initial(context_from_repeat_smiles(repeat, minimum_repeats=1, reserved_maps=reserved))
        addition = next(event for event in b.candidates((polymer, co))
                        if event['rule_id'] == 'radical.CO_peroxy_addition')
        self.assertTrue(b.validate_event(addition)['valid'])
        self.assertEqual(b.inventory(addition['reactant_tokens']), b.inventory(addition['product_tokens']))
        token = next(item for item in addition['product_tokens'] if item.startswith('C|'))
        anchors = {port['anchor_map'] for port in b.context(token).open_ports.values()}
        before = json.dumps(b.export_runtime_state(), sort_keys=True)
        expanded = b.expansion(token, required=anchors)
        self.assertIsNotNone(expanded)
        self.assertNotEqual(json.dumps(b.export_runtime_state(), sort_keys=True), before)
        replayed = b.validate_event(json.loads(json.dumps(expanded)))
        self.assertTrue(replayed['valid'] and replayed['provider_replay'])
        grown = expanded['product_tokens'][0]
        self.assertGreaterEqual(sum(atom.get('radical_electrons', 0)
                                    for _, atom in b.context(grown).graph.nodes(data=True)), 1)
        listed = b.candidates(addition['product_tokens'])
        self.assertTrue(any(event.get('event_kind') == 'context_expansion' for event in listed))


if __name__ == '__main__':
    unittest.main(verbosity=2)
