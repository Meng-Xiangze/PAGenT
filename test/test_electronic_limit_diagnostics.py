"""Multi-radical components are ordinary states: admitted, labelled, and replayed."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))
from disk_backend.src.chemical_state import (canonical_key, connected_metadata, validate_molecule)
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

CHAIN = '[CH2:1][CH2:2][CH:3][CH2:4][CH2:86][CH3:87]'
TETRARADICAL = '[CH2][C]([CH2])([CH2])[CH2]'


def bond_maps(event, edit):
    maps = event['source_atom_maps']
    return {maps[index] for index in edit['atoms']}


def homolysis(events, pair):
    return next(event for event in events
                if any(bond_maps(event, edit) == set(pair) and edit['before'] == 1 and edit['after'] == 0
                       for edit in event.get('physical_edits') or [])
                and not any(edit['after'] != 0 for edit in event.get('physical_edits') or []))


def component_unpaired(network, token):
    if token.startswith('C|'):
        graph = network.context(token).graph
        return [sum(int(atom.get('radical_electrons', 0)) for atom in graph.nodes.values())]
    return [item['formal_unpaired_electrons'] for item in connected_metadata(network.graph(token))]


class MultiRadicalStates(unittest.TestCase):
    def test_four_unpaired_electrons_keep_spin_label_and_canonical_form(self):
        info = validate_molecule(TETRARADICAL)
        self.assertEqual(info['formal_unpaired_electrons'], 4)
        self.assertEqual([item['formal_unpaired_electrons'] for item in info['components']], [4])
        self.assertEqual(info['spin'], 'not_inferred_from_graph')
        key = canonical_key(TETRARADICAL)
        self.assertTrue(key['key'])
        self.assertGreaterEqual(key['forms_count'], 1)
        network = UnifiedReactionNetwork()
        token = network.initial(TETRARADICAL)
        self.assertEqual(network.descriptor(token)['spin'], 'unresolved_for_radicals')
        self.assertEqual(network.candidates((token,)), network.candidates((token,)))

    def test_chain_homolysis_to_three_unpaired_electrons_replays(self):
        network = UnifiedReactionNetwork()
        token = network.initial(CHAIN)
        event = homolysis(network.candidates((token,)), {86, 87})
        checked = network.validate_event(json.loads(json.dumps(event)))
        self.assertTrue(checked['valid'] and checked['mapped_replay'])
        counts = []
        for product in event['product_tokens']:
            counts.extend(component_unpaired(network, product))
        self.assertEqual(sorted(counts), [1, 3])

    def test_peroxy_acid_homolysis_on_diradical_window_replays(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200))
        context = context_from_repeat_smiles('[*:1]CC(C(=O)OO)CC[*:2]', minimum_repeats=1, atom_budget=80)
        for carbon in {port['anchor_map'] for port in context.open_ports.values()}:
            hydrogen = next(neighbor for neighbor in context.graph.neighbors(carbon)
                            if context.graph.nodes[neighbor]['element'] == 'H')
            context.graph.remove_node(hydrogen)
            context.active.discard(hydrogen)
            context.reserved_maps.add(hydrogen)
            context.graph.nodes[carbon]['radical_electrons'] = 1
            for mapping in context.instances.values():
                for local, target in list(mapping.items()):
                    if target == hydrogen:
                        del mapping[local]
        peroxide = next({left, right} for left, right, data in context.graph.edges(data=True)
                        if context.graph.nodes[left]['element'] == context.graph.nodes[right]['element'] == 'O'
                        and data.get('order') == 1)
        self.assertEqual(sum(int(atom.get('radical_electrons', 0))
                             for _, atom in context.graph.nodes(data=True)), 2)
        token = bridge.initial(context)
        event = homolysis(bridge.candidates((token,)), peroxide)
        checked = bridge.validate_event(json.loads(json.dumps(event)))
        self.assertTrue(checked['valid'] and checked['mapped_replay'])
        counts = []
        for product in event['product_tokens']:
            counts.extend(component_unpaired(bridge, product))
        self.assertEqual(sorted(counts), [1, 3])
        again = bridge.candidates((token,))
        self.assertIn(event['product_tokens'], [item['product_tokens'] for item in again])


if __name__ == '__main__':
    unittest.main()
