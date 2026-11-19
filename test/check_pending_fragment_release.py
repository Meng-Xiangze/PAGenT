"""Regression checks for pending-state release and its mapped replay."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from rdkit import Chem

ROOT = (Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0, str(ROOT))

from disk_backend.src.chemical_state import assign_global_maps, atom_inventory, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


PENDING = {'kind': 'separated_fragment_pending', 'spin': 'unknown',
           'manifold': 'product_surface_pending', 'source_excitation_consumed': True}


def digest(event):
    return hashlib.sha256(json.dumps(event, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def paired_polymer(*, active=True):
    ctx = context_from_repeat_smiles('[*:1]CC(=O)CC[*:2]', minimum_repeats=1, atom_budget=180)
    for a, b, attrs in ctx.graph.edges(data=True):
        if attrs['order'] == 2 and {ctx.graph.nodes[a]['element'], ctx.graph.nodes[b]['element']} == {'C', 'O'}:
            attrs['order'] = 1
            ctx.graph.nodes[a]['radical_electrons'] = ctx.graph.nodes[b]['radical_electrons'] = 1
            if not active:
                ctx.active.difference_update((a, b))
            return ctx, (a, b)
    raise AssertionError('The fixture carbonyl is missing')


class PendingFragmentRelease(unittest.TestCase):
    def test_molecular_pair_is_normalized_recorded_and_replayed(self):
        network = UnifiedReactionNetwork()
        graph = assign_global_maps(['[13CH2:1][18O:2]'])[0]
        source = network.register_pending_fragment(graph)
        edge = network.state_channels((source,))[0]
        target = network.graph(edge['product_tokens'][0])
        molecule = parse_molecule(target)
        self.assertEqual(atom_inventory((graph,)), atom_inventory((target,)))
        self.assertEqual({a.GetAtomMapNum(): a.GetIsotope() for a in molecule.GetAtoms() if a.GetIsotope()}, {1: 13, 2: 18})
        self.assertEqual(sum(a.GetNumRadicalElectrons() for a in molecule.GetAtoms()), 0)
        self.assertTrue(any(b.GetBondTypeAsDouble() == 2 for b in molecule.GetBonds()))
        self.assertEqual(edge['physical_edits'], [])
        self.assertEqual(edge['photons'], 0)
        self.assertEqual([(e['before'], e['after']) for e in edge['electronic_representation_edits']], [(1, 2)])
        self.assertEqual(len(edge['radical_edits']), 2)
        self.assertTrue(edge['ordinary_pairing_adjustments'])
        saved = json.loads(json.dumps(edge))
        resumed = UnifiedReactionNetwork()
        resumed.descriptors.update(json.loads(json.dumps(network.descriptors)))
        self.assertTrue(resumed.validate_event(saved)['valid'])

    def test_correlated_fragments_do_not_pair_across_species(self):
        network = UnifiedReactionNetwork()
        graphs = assign_global_maps(['[CH3]', '[CH3]'])
        source = network.register_correlated(graphs)
        separation = network.state_channels((source,))[0]
        self.assertTrue(network.validate_event(json.loads(json.dumps(separation)))['valid'])
        self.assertEqual(len(separation['product_tokens']), 2)
        for token in separation['product_tokens']:
            edge = network.state_channels((token,))[0]
            target = parse_molecule(network.graph(edge['product_tokens'][0]))
            self.assertEqual(sum(a.GetNumRadicalElectrons() for a in target.GetAtoms()), 1)
            self.assertEqual(edge['electronic_representation_edits'], [])
            self.assertTrue(network.validate_event(json.loads(json.dumps(edge)))['valid'])

    def test_pending_mma_pair_closes_within_the_existing_state_event(self):
        network = UnifiedReactionNetwork()
        graph = assign_global_maps(['[CH2:38][C:39]([CH3:40])[C:41](=[O:42])[O:43][CH3:44]'])[0]
        source = network.register_pending_fragment(graph)
        event = network.state_channels((source,))[0]
        product = parse_molecule(network.graph(event['product_tokens'][0]))
        mapped = {a.GetAtomMapNum(): a.GetIdx() for a in product.GetAtoms()}
        self.assertEqual(product.GetBondBetweenAtoms(mapped[38], mapped[39]).GetBondTypeAsDouble(), 2)
        self.assertEqual(sum(a.GetNumRadicalElectrons() for a in product.GetAtoms()), 0)
        self.assertEqual(event['physical_edits'], [])
        self.assertEqual(event['photons'], 0)
        self.assertTrue(network.validate_event(json.loads(json.dumps(event)))['valid'])

    def test_existing_molecular_event_is_unchanged(self):
        network = UnifiedReactionNetwork()
        source = network.register_pending_fragment(assign_global_maps(['[CH3]'])[0])
        event = network.state_channels((source,))[0]
        self.assertEqual(digest(event), 'f7901fff24fb0caa1c4e771fe9316da17613245fdcb7e4a3d4e2076d44a23575')
        self.assertTrue(network.validate_event(event)['valid'])

    def test_context_pair_records_adjustment_and_preserves_ports(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork())
        context, _ = paired_polymer()
        token = bridge.initial(context, electronic=PENDING)
        event = bridge.state_channels((token,))[0]
        target = event['product_tokens'][0]
        self.assertEqual(bridge.inventory((token,)), bridge.inventory((target,)))
        self.assertEqual(bridge.context(token).open_ports, bridge.context(target).open_ports)
        self.assertEqual(event['physical_edits'], [])
        self.assertEqual([(e['before'], e['after']) for e in event['electronic_representation_edits']], [(1, 2)])
        self.assertEqual(len(event['radical_edits']), 2)
        self.assertNotEqual(event['context_before'], event['context_after'])
        saved = json.loads(json.dumps(event))
        resumed = ContextEventBridge(UnifiedReactionNetwork())
        resumed.descriptors.update(json.loads(json.dumps(bridge.descriptors)))
        resumed.restore_runtime_state(json.loads(json.dumps(bridge.export_runtime_state())))
        self.assertTrue(resumed.validate_event(saved)['valid'])

    def test_inactive_context_pair_activates_then_releases(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork())
        context, _ = paired_polymer(active=False)
        token = bridge.initial(context, electronic=PENDING)
        activation = bridge.state_channels((token,))[0]
        self.assertEqual(activation['event_kind'], 'context_expansion')
        self.assertTrue(bridge.validate_event(json.loads(json.dumps(activation)))['valid'])
        released = bridge.state_channels(activation['product_tokens'])[0]
        self.assertEqual(released['family'], 'product electronic relaxation')
        self.assertTrue(bridge.validate_event(json.loads(json.dumps(released)))['valid'])

    def test_context_disconnected_radicals_are_not_joined(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork())
        context = context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=1, atom_budget=180)
        a, b = next((a, b) for a, b in context.graph.edges()
                    if context.graph.nodes[a]['element'] == context.graph.nodes[b]['element'] == 'C')
        context.graph.remove_edge(a, b)
        context.graph.nodes[a]['radical_electrons'] = context.graph.nodes[b]['radical_electrons'] = 1
        token = bridge.initial(context, electronic=PENDING)
        event = bridge.state_channels((token,))[0]
        product = bridge.graph(event['product_tokens'][0])
        self.assertEqual(len(Chem.GetMolFrags(product)), 2)
        self.assertEqual(sum(a.GetNumRadicalElectrons() for a in product.GetAtoms()), 2)
        self.assertEqual(event['electronic_representation_edits'], [])
        self.assertTrue(bridge.validate_event(json.loads(json.dumps(event)))['valid'])

    def test_existing_context_event_is_unchanged(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork())
        context = context_from_repeat_smiles('[*:1]CC([O])CC[*:2]', minimum_repeats=1, atom_budget=180)
        token = bridge.initial(context, electronic=PENDING)
        event = bridge.state_channels((token,))[0]
        self.assertEqual(digest(event), '07fbf94f3f64ad4795266dc7990e2cc1285f45312453222534841325935aab93')
        self.assertTrue(bridge.validate_event(event)['valid'])

    def test_rejected_state_is_deferred_and_other_states_continue(self):
        network = UnifiedReactionNetwork(policy='neutral_only')
        rejected = network.register_pending_fragment(assign_global_maps(['[OH-]'])[0])
        self.assertEqual(network.state_channels((rejected,)), [])
        self.assertEqual(network.deferred[-1]['status'], 'ordinary_state_policy_rejected')
        accepted = network.register_pending_fragment(assign_global_maps(['[CH3]'])[0])
        self.assertEqual(len(network.state_channels((accepted,))), 1)

    def test_unexpected_errors_are_not_suppressed(self):
        network = UnifiedReactionNetwork()
        token = network.register_pending_fragment(assign_global_maps(['[CH3]'])[0])
        with patch('disk_backend.src.reaction_engine.normalize_ordinary_pairs', side_effect=RuntimeError('unexpected')):
            with self.assertRaisesRegex(RuntimeError, 'unexpected'):
                network.state_channels((token,))
        bridge = ContextEventBridge(UnifiedReactionNetwork())
        context, _ = paired_polymer()
        token = bridge.initial(context, electronic=PENDING)
        with patch('disk_backend.src.context_event_bridge.normalize_ordinary_pairs', side_effect=RuntimeError('unexpected')):
            with self.assertRaisesRegex(RuntimeError, 'unexpected'):
                bridge.state_channels((token,))


if __name__ == '__main__':
    unittest.main()
