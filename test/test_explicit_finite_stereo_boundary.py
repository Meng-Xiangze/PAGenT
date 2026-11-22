"""Replay an explicit finite input partition on both sides of original cuts."""
import unittest

from rdkit import Chem
from disk_backend.src.polymer_context import (
    PolymerContext, StaticBlockProvider, deserialize_provider, graph_from_mol,
    graph_to_mol, serialize_provider,
)


def partition(smiles, anchor, neighbor):
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    for i, atom in enumerate(mol.GetAtoms(), 1):
        atom.SetAtomMapNum(i)
    full = graph_from_mol(mol)
    import networkx as nx
    divided = full.copy()
    divided.remove_edge(anchor, neighbor)
    outer = nx.node_connected_component(divided, neighbor)
    graph = full.subgraph(outer).copy()
    partial = full.subgraph(set(full) - outer).copy()
    blocks = {'outside': {'graph':graph,'connections':{'boundary':neighbor}}}
    port = {'id':'boundary','external_id':'outside','anchor_map':anchor,
            'bond_order':full[anchor][neighbor]['order']}
    return mol, partial, blocks, port, outer


def view_smiles(mol):
    mol = Chem.Mol(mol)
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    Chem.SanitizeMol(mol)
    return Chem.MolToSmiles(mol, isomericSmiles=True)


class FiniteStereoBoundary(unittest.TestCase):
    def exercise(self, smiles, anchor, neighbor):
        mol, graph, blocks, port, outer = partition(smiles, anchor, neighbor)
        provider = StaticBlockProvider(blocks)
        source = PolymerContext(graph,set(graph),open_ports=[port],provider=provider,
                                atom_budget=60,reserved_maps=outer,
                                metadata={'model':'explicit_finite_context'})
        snapshot = source.snapshot()
        old = PolymerContext.from_snapshot(snapshot, provider=deserialize_provider(serialize_provider(provider)))
        result = old.materialize([anchor],0)
        self.assertEqual(result['status'],'ready',result.get('reason'))
        expanded = result['context']
        self.assertEqual(source.snapshot(),snapshot)
        self.assertFalse(expanded.open_ports)
        self.assertEqual(len(expanded.graph),mol.GetNumAtoms())
        self.assertNotEqual(expanded.instances['outside'][neighbor],neighbor)
        actual = graph_to_mol(expanded)
        self.assertEqual(view_smiles(actual),view_smiles(mol))
        self.assertFalse(any(a.HasProp('_PolymerStereoPending') for a in actual.GetAtoms()))
        self.assertFalse(any(b.HasProp('_PolymerStereoPending') for b in actual.GetBonds()))

    def test_stereocenters_on_both_sides_of_cut_keep_parity(self):
        self.exercise('N[C@H](F)[C@@H](Cl)Br',2,4)

    def test_double_bond_keeps_ez_when_neighbor_is_across_port(self):
        self.exercise('F/C=C/Cl',3,4)

    def test_missing_unattached_reference_still_rejected(self):
        _, graph, blocks, port, outer = partition('N[C@H](F)[C@@H](Cl)Br',2,4)
        attrs = blocks['outside']['graph'].nodes[4]
        attrs['stereo_neighbors'] = [999 if n==2 else n for n in attrs['stereo_neighbors']]
        context = PolymerContext(graph,set(graph),open_ports=[port],provider=StaticBlockProvider(blocks),
                                 atom_budget=60,reserved_maps=outer,
                                 metadata={'model':'explicit_finite_context'})
        self.assertEqual(context.materialize([2],0)['status'],'window_insufficient')

    def test_composite_uses_exact_namespaced_source_not_unrelated_atoms(self):
        from disk_backend.src.context_merge import merge_contexts
        import networkx as nx
        original, graph, blocks, port, outer = partition('N[C@H](F)[C@@H](Cl)Br',2,4)
        a = PolymerContext(graph, set(graph), open_ports=[port], provider=StaticBlockProvider(blocks),
                           atom_budget=60, reserved_maps=outer,
                           metadata={'model':'explicit_finite_context'})
        # An unrelated real atom may have the same numeric global ID as the
        # not-yet-instantiated exterior local ID. It is not a stereo neighbor.
        graph = nx.Graph()
        graph.add_node(4, element='Cl', atom_map=4, formal_charge=-1)
        b = PolymerContext(graph,{4},atom_budget=60)
        merged, _ = merge_contexts([a,b], ['real-source','unrelated'])
        stats = merged.materialize([2],0)
        self.assertEqual(stats['status'],'ready',stats.get('reason'))
        expanded = stats['context']
        self.assertFalse(expanded.graph.has_edge(2,4))
        actual, only_ion = sorted(Chem.GetMolFrags(graph_to_mol(expanded),asMols=True),
                                 key=lambda m:-m.GetNumAtoms())
        self.assertEqual(only_ion.GetNumAtoms(),1)
        self.assertEqual(view_smiles(actual),view_smiles(original))
