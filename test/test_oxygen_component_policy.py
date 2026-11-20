"""Default oxygen connectivity gate on generated molecular and context events."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))

from rdkit import Chem
from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.event_policy import oxygen_component_policy
from disk_backend.src.mechanism_search import normalize_job, _make_network
from disk_backend.src.polymer_context import PolymerContext, graph_from_mol
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


class OxygenComponentPolicy(unittest.TestCase):
    def test_pairs_and_disjoint_pairs_are_allowed(self):
        for smiles in ('O=O', 'COOC', 'COOCOOC', 'COOC.COOC'):
            with self.subTest(smiles=smiles):
                self.assertTrue(oxygen_component_policy([smiles])['allowed'])
        self.assertTrue(oxygen_component_policy(['COOC', 'COOC'])['allowed'])

    def test_oxygen_chains_and_cycles_are_rejected(self):
        for smiles in ('COOOC', 'O1OO1', '[O-][O+]=O', 'COOC.COOOC'):
            with self.subTest(smiles=smiles):
                self.assertFalse(oxygen_component_policy([smiles])['allowed'])
        mol = Chem.MolFromSmiles('[O-][O+]=O')
        reverse = Chem.RenumberAtoms(mol, list(reversed(range(mol.GetNumAtoms()))))
        self.assertFalse(oxygen_component_policy([reverse])['allowed'])

    def assert_capture_rejected_but_other_events_accepted(self, engine, reactants):
        events = engine.candidates(reactants)
        self.assertTrue(any(e['family'] == 'triplet O2 H abstraction' for e in events))
        self.assertFalse(any(e['family'] == 'triplet O2 radical capture' for e in events))
        self.assertTrue(any(d['family'] == 'triplet O2 radical capture'
                            and d['status'] == 'deferred_oxygen_component'
                            for d in engine.deferred))

    def test_molecular_generation_and_peroxide_retention(self):
        network = UnifiedReactionNetwork()
        methoxy, oxygen = (network.initial(graph) for graph in ('C[O]', 'O=O'))
        self.assert_capture_rejected_but_other_events_accepted(network, (methoxy, oxygen))
        other_methoxy = network.initial('C[O]')
        self.assertTrue(any(e['family'] == 'radical recombination'
                            for e in network.candidates((methoxy, other_methoxy))))

    def test_typed_context_generation(self):
        network = UnifiedReactionNetwork()
        bridge = ContextEventBridge(network)
        mapped = assign_global_maps(['C[O]'])[0]
        graph = graph_from_mol(parse_molecule(mapped))
        material = bridge.initial(PolymerContext(graph, set(graph), atom_budget=64))
        network.initial_maps.update(graph)
        self.assert_capture_rejected_but_other_events_accepted(bridge, (material, network.initial('O=O')))

    def test_explicit_supplied_oxygen_component_is_still_representable(self):
        network = UnifiedReactionNetwork()
        token = network.initial('COOOC')
        self.assertFalse(oxygen_component_policy([network.graph(token)])['allowed'])


    def test_extended_oxygen_condition_delivers_candidates_in_both_engines(self):
        base = {'mode': 'network', 'reactants': [{'smiles': 'C[O]'}]}
        default = normalize_job(base)
        self.assertEqual(default, normalize_job({**base, 'conditions': {'allow_extended_oxygen': False}}))
        with self.assertRaisesRegex(ValueError, 'boolean'):
            normalize_job({**base, 'conditions': {'allow_extended_oxygen': 'true'}})
        extended = normalize_job({**base, 'conditions': {'allow_extended_oxygen': True}})
        self.assertTrue(extended['conditions']['allow_extended_oxygen'])
        network = _make_network(extended)
        methoxy, oxygen = (network.initial(graph) for graph in ('C[O]', 'O=O'))
        captures = lambda engine, reactants: [edge for edge in engine.candidates(reactants)
                                              if edge['family'] == 'triplet O2 radical capture']
        events = captures(network, (methoxy, oxygen))
        self.assertTrue(events)
        self.assertFalse(oxygen_component_policy(events[0]['products'])['allowed'])

        # Give the actual search factory a context so it wires the same condition
        # into the typed bridge, not just the ordinary reaction network.
        bridge = _make_network({**extended, 'contexts': [{}]})
        mapped = assign_global_maps(['C[O]'])[0]
        graph = graph_from_mol(parse_molecule(mapped))
        material = bridge.initial(PolymerContext(graph, set(graph), atom_budget=64))
        bridge.network.initial_maps.update(graph)
        self.assertTrue(captures(bridge, (material, bridge.network.initial('O=O'))))


if __name__ == '__main__':
    unittest.main()
