"""Negative control for periodic radical scope; no model or external service.

Run with: python -B test/check_continuation_radical_scope.py
An explicitly asserted ChemicalStateError is a scope boundary, not a no-path result.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT=(Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0,str(ROOT))

from disk_backend.src.chemical_state import ChemicalStateError
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def bridge():
    return ContextEventBridge(UnifiedReactionNetwork(
        limit=128,atom_limit=200,policy='neutral_only',enable_ionic=False))


class ContinuationRadicalScope(unittest.TestCase):
    def test_periodic_radical_expansion_is_explicitly_outside_current_scope(self):
        repeat='[*:1]CC(O[O])CC[*:2]'
        for count in (1,2):
            ctx=context_from_repeat_smiles(repeat,minimum_repeats=count)
            self.assertEqual(sum(a.get('radical_electrons',0) for _,a in ctx.graph.nodes(data=True)),count)
        with self.assertRaisesRegex(ChemicalStateError,'More than two formal unpaired'):
            context_from_repeat_smiles(repeat,minimum_repeats=3)

        b=bridge();co=b.initial('[C-]#[O+]')
        reserved={k[2] for k in b.inventory((co,))}
        polymer=b.initial(context_from_repeat_smiles(repeat,minimum_repeats=1,reserved_maps=reserved))
        addition=next(e for e in b.candidates((polymer,co)) if e['rule_id']=='radical.CO_peroxy_addition')
        self.assertTrue(b.validate_event(addition)['valid'])
        self.assertEqual(b.inventory(addition['reactant_tokens']),b.inventory(addition['product_tokens']))
        token=next(t for t in addition['product_tokens'] if t.startswith('C|'))
        ctx=b.context(token)
        anchors={port['anchor_map'] for port in ctx.open_ports.values()}
        before=json.dumps(b.export_runtime_state(),sort_keys=True)
        descriptor_count=len(b.descriptors)
        with self.assertRaisesRegex(ChemicalStateError,'More than two formal unpaired'):
            b.expansion(token,required=anchors)
        self.assertEqual(json.dumps(b.export_runtime_state(),sort_keys=True),before)
        self.assertEqual(len(b.descriptors),descriptor_count)
        self.assertEqual(b.context(token).snapshot(),ctx.snapshot())
        # This documents the present boundary failure. Never reinterpret it as an
        # empty candidate list or a chemically meaningful no-path conclusion.
        with self.assertRaisesRegex(ChemicalStateError,'More than two formal unpaired'):
            b.candidates(addition['product_tokens'])


if __name__=='__main__':
    unittest.main(verbosity=2)
