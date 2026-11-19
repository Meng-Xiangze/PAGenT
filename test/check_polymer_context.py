"""Regression checks for real, transactional polymer continuation windows.

Run: python outputs/check_polymer_context.py
The ring is an actual methylcyclohexane graph with mapped explicit H, rather
than a collection of invented capping atoms. No electronic energies or DFT.
"""
import json
import unittest

import networkx as nx
from rdkit import Chem

from acceptance import setup
setup()

from polymer_context import (PolymerContext, PolymerContextError,
                             RepeatingChainProvider, StaticBlockProvider,
                             WindowInsufficient, graph_from_mol, graph_to_mol,
                             serialize_provider, deserialize_provider)


def methylcyclohexane():
    mol = Chem.AddHs(Chem.MolFromSmiles('CC1CCCCC1'))
    for i, atom in enumerate(mol.GetAtoms(), 1):
        atom.SetAtomMapNum(i)
    # A specific source H is labelled to verify that expansion preserves it.
    next(a for a in mol.GetAtoms() if a.GetSymbol() == 'H').SetIsotope(2)
    return mol, graph_from_mol(mol)


def two_port_fragment():
    mol, full = methylcyclohexane()
    ring = [mol.GetAtomWithIdx(i).GetAtomMapNum() for i in mol.GetRingInfo().AtomRings()[0]]
    hidden_heavy = set(ring[2:4])
    hidden = set(hidden_heavy)
    hidden.update(v for u in hidden_heavy for v in full.neighbors(u)
                  if full.nodes[v]['element'] == 'H')
    partial = full.subgraph(set(full) - hidden).copy()
    cuts = [(a, b) for a in partial for b in full.neighbors(a) if b in hidden]
    assert len(cuts) == 2
    ports, connections = [], {}
    for i, (anchor, internal) in enumerate(sorted(cuts)):
        port_id = 'shared-port-' + str(i)
        ports.append({'id': port_id, 'anchor_map': anchor,
                      'external_id': 'shared-real-ring-fragment', 'bond_order': full[anchor][internal]['order']})
        connections[port_id] = internal
    provider = StaticBlockProvider({'shared-real-ring-fragment':
        {'graph': full.subgraph(hidden).copy(), 'connections': connections}})
    return mol, full, partial, ports, provider, ring, hidden


def local_repeat_a():
    graph = nx.Graph()
    graph.add_node('C', element='C', formal_charge=0, radical_electrons=0)
    for h in ('Ha', 'Hb'):
        graph.add_node(h, element='H', formal_charge=0, radical_electrons=0)
        graph.add_edge('C', h, order=1)
    return {'graph': graph, 'left': 'C', 'right': 'C'}


def local_repeat_b():
    graph = nx.Graph()
    graph.add_node('C', element='C', formal_charge=0, radical_electrons=0)
    graph.add_node('side', element='C', formal_charge=0, radical_electrons=0)
    graph.add_node('H0', element='H', formal_charge=0, radical_electrons=0)
    graph.add_edge('C', 'side', order=1)
    graph.add_edge('C', 'H0', order=1)
    for h in ('H1', 'H2', 'H3'):
        graph.add_node(h, element='H', formal_charge=0, radical_electrons=0)
        graph.add_edge('side', h, order=1)
    return {'graph': graph, 'left': 'C', 'right': 'C'}


def atom_match(a, b):
    return all(a.get(k, 0) == b.get(k, 0) for k in
               ('element', 'isotope', 'formal_charge', 'radical_electrons'))


class PolymerContextChecks(unittest.TestCase):
    def test_provider_content_hash_survives_roundtrip_and_rejects_changes(self):
        provider = RepeatingChainProvider({'A': local_repeat_a(), 'B': local_repeat_b()},
                                           ('A', 'B'), chain_id='AB')
        record = serialize_provider(provider)
        restored = deserialize_provider(json.loads(json.dumps(record)))
        self.assertEqual(serialize_provider(restored), record)
        context = provider.seed(index=0, atom_budget=50)
        recovered = PolymerContext.from_snapshot(context.snapshot(), provider=restored)
        self.assertEqual(context.snapshot(), recovered.snapshot())
        other = RepeatingChainProvider({'A': local_repeat_a(), 'B': local_repeat_b()},
                                        ('B', 'A'), chain_id='AB')
        self.assertEqual(other.identifier, provider.identifier)
        with self.assertRaisesRegex(PolymerContextError, 'content'):
            PolymerContext.from_snapshot(context.snapshot(), provider=other)
        record['content']['sequence'].reverse()
        with self.assertRaisesRegex(PolymerContextError, 'SHA-256'):
            deserialize_provider(record)
        _, _, partial, ports, static, _, _ = two_port_fragment()
        encoded = serialize_provider(static)
        decoded = deserialize_provider(json.loads(json.dumps(encoded)))
        self.assertEqual(serialize_provider(decoded), encoded)
        state = PolymerContext(partial, {ports[0]['anchor_map']}, open_ports=ports,
                               provider=static, atom_budget=100)
        copy = PolymerContext.from_snapshot(state.snapshot(), provider=decoded)
        self.assertEqual(copy.materialize({ports[0]['anchor_map']})['status'], 'ready')

    def test_two_ports_materialize_one_shared_ring_fragment(self):
        _, full, partial, ports, provider, _, hidden = two_port_fragment()
        reserved = {max(full) + 1, max(full) + 2}
        context = PolymerContext(partial, {ports[0]['anchor_map']}, open_ports=ports,
                                 provider=provider, atom_budget=len(full), reserved_maps=reserved,
                                 metadata={'spin': 'unresolved', 'photon_count': 0})
        before = context.snapshot()
        self.assertEqual({p['external_id'] for p in context.open_ports.values()},
                         {'shared-real-ring-fragment'})
        self.assertTrue(any(c['kind'] == 'polymer_region' for c in context.components()))
        result = context.materialize({ports[0]['anchor_map']})
        self.assertEqual(result['status'], 'ready', result)
        result_ctx = result['context']
        self.assertEqual(context.snapshot(), before)
        self.assertEqual(len(result['added_atoms']), len(hidden))
        self.assertTrue(reserved.isdisjoint(result_ctx.graph))
        self.assertEqual(len(result['expansion_ledger']), 1)
        self.assertEqual(len(result['expansion_ledger'][0]['attachments']), 2)
        self.assertEqual(len(result_ctx.instances), 1)
        self.assertEqual(result_ctx.open_ports, {})
        self.assertTrue(nx.is_isomorphic(full, result_ctx.graph, node_match=atom_match,
                          edge_match=lambda a,b: a['order'] == b['order']))
        self.assertEqual(sum(a['element'] == 'H' for _,a in full.nodes(data=True)),
                         sum(a['element'] == 'H' for _,a in result_ctx.graph.nodes(data=True)))
        self.assertEqual(sum(a.get('isotope') == 2 for _,a in result_ctx.graph.nodes(data=True)), 1)
        self.assertEqual(result_ctx.metadata, context.metadata)
        Chem.SanitizeMol(graph_to_mol(result_ctx))

    def test_insufficient_budget_and_unknown_provider_leave_no_partial_state(self):
        _, full, partial, ports, provider, _, hidden = two_port_fragment()
        too_small = PolymerContext(partial, {ports[0]['anchor_map']}, open_ports=ports,
                                   provider=provider, atom_budget=len(full) - 1)
        before = too_small.snapshot()
        result = too_small.materialize({ports[0]['anchor_map']})
        self.assertEqual(result['status'], 'window_insufficient')
        self.assertIn('budget', result['reason'])
        self.assertEqual(result['snapshot'], before)
        self.assertEqual(too_small.snapshot(), before)
        self.assertEqual(result['added_atoms'], [])
        unknown = PolymerContext(partial, {ports[0]['anchor_map']}, open_ports=ports,
                                 atom_budget=len(full))
        before = unknown.snapshot()
        result = unknown.materialize({ports[0]['anchor_map']})
        self.assertEqual(result['status'], 'window_insufficient')
        self.assertIn('provider', result['reason'])
        self.assertEqual(unknown.snapshot(), before)
        with self.assertRaises(WindowInsufficient):
            graph_to_mol(unknown)
        view = graph_to_mol(unknown, include_boundary_stubs=True)
        stubs = [a for a in view.GetAtoms() if a.GetSymbol() == '*']
        self.assertEqual(len(stubs), 2)
        self.assertTrue(all(a.GetAtomMapNum() == 0 and a.HasProp('_PolymerBoundaryPort') for a in stubs))
        self.assertEqual(sum(a.GetSymbol() == 'H' for a in view.GetAtoms()),
                         sum(a['element'] == 'H' for _,a in partial.nodes(data=True)))

    def test_previous_real_bond_cleavage_survives_later_expansion(self):
        mol, full, partial, ports, provider, ring, _ = two_port_fragment()
        branch = next(a.GetAtomMapNum() for a in mol.GetAtoms()
                      if a.GetSymbol() == 'C' and not a.IsInRing())
        ring_atom = next(n.GetAtomMapNum() for n in
                         next(a for a in mol.GetAtoms() if a.GetAtomMapNum() == branch).GetNeighbors()
                         if n.GetSymbol() == 'C')
        self.assertFalse(any(p['anchor_map'] in (branch, ring_atom) for p in ports))
        context = PolymerContext(partial, {branch, ring_atom}, open_ports=ports,
                                 provider=provider, atom_budget=len(full))
        before = context.snapshot()
        broken = context.apply([{'a': branch, 'b': ring_atom, 'before': 1, 'after': 0}],
            attrs={branch: {'radical_electrons': 1}, ring_atom: {'radical_electrons': 1}})
        self.assertEqual(broken['status'], 'ready', broken)
        self.assertEqual(context.snapshot(), before)
        changed = broken['context']
        self.assertFalse(changed.graph.has_edge(branch, ring_atom))
        self.assertFalse(any(p['anchor_map'] in (branch, ring_atom) for p in changed.open_ports.values()))
        expanded = changed.materialize({ports[0]['anchor_map']})
        self.assertEqual(expanded['status'], 'ready', expanded)
        after = expanded['context']
        self.assertFalse(after.graph.has_edge(branch, ring_atom))
        self.assertEqual(after.graph.nodes[branch]['radical_electrons'], 1)
        self.assertEqual(after.graph.nodes[ring_atom]['radical_electrons'], 1)
        self.assertEqual(nx.number_connected_components(after.graph), 2)
        Chem.SanitizeMol(graph_to_mol(after))

    def test_one_ring_bond_break_keeps_molecule_connected(self):
        _, full, _, _, _, ring, _ = two_port_fragment()
        context = PolymerContext(full, {ring[0], ring[1]}, atom_budget=len(full))
        broken = context.apply([{'a': ring[0], 'b': ring[1], 'before': 1, 'after': 0}],
            attrs={ring[0]: {'radical_electrons': 1}, ring[1]: {'radical_electrons': 1}})
        self.assertEqual(broken['status'], 'ready', broken)
        graph = broken['context'].graph
        self.assertFalse(graph.has_edge(ring[0], ring[1]))
        self.assertTrue(nx.has_path(graph, ring[0], ring[1]))
        self.assertEqual(nx.number_connected_components(graph), 1)
        Chem.SanitizeMol(graph_to_mol(broken['context']))

    def test_periodic_sequence_grows_real_chemistry_and_preserves_mappings(self):
        provider = RepeatingChainProvider({'A': local_repeat_a(), 'B': local_repeat_b()},
                                           ('A', 'B'), chain_id='AB')
        context = provider.seed(index=0, reserved_maps={50, 51}, atom_budget=50,
                                metadata={'external_feed_maps': [50, 51]})
        before = context.snapshot()
        center = context.instances['AB:0']['C']
        old_ids = set(context.graph)
        self.assertEqual(len(context.graph), 3)
        self.assertEqual(len(context.open_ports), 2)
        result = context.materialize({center})
        self.assertEqual(result['status'], 'ready', result)
        grown = result['context']
        self.assertEqual(context.snapshot(), before)
        self.assertTrue(old_ids <= set(grown.graph))
        self.assertEqual(set(grown.instances), {'AB:-1', 'AB:0', 'AB:1'})
        self.assertEqual(len(grown.graph), 15)
        self.assertEqual(len(grown.open_ports), 2)
        self.assertEqual(grown.instances['AB:0']['C'], center)
        self.assertTrue(set(grown.graph).isdisjoint({50, 51}))
        self.assertEqual(grown.graph.degree(center), 4)
        self.assertEqual(sum(a['element'] == 'H' for _,a in grown.graph.nodes(data=True)), 10)
        # Known periodic continuation remains attached to the real outer atoms;
        # mapped/labelled dummy H atoms have not been inserted.
        self.assertEqual(sum(a.GetSymbol() == '*' for a in
                             graph_to_mol(grown, include_boundary_stubs=True).GetAtoms()), 2)
        roundtrip = PolymerContext.from_snapshot(json.loads(json.dumps(grown.snapshot())), provider=provider)
        self.assertEqual(roundtrip.snapshot(), grown.snapshot())
        next_center = grown.instances['AB:1']['C']
        later = roundtrip.materialize({next_center}, radius=1)
        self.assertEqual(later['status'], 'ready', later)
        self.assertIn('AB:2', later['context'].instances)
        self.assertEqual(later['context'].instances['AB:0']['C'], center)
        self.assertEqual(later['context'].instances['AB:1']['C'], next_center)
        self.assertEqual(grown.snapshot(), roundtrip.snapshot())

    def test_edits_are_atomic_and_charge_identity_is_conserved(self):
        _, full = methylcyclohexane()
        a, b = next(iter(full.edges))
        ctx = PolymerContext(full, {a, b}, atom_budget=len(full))
        before = ctx.snapshot()
        with self.assertRaises(PolymerContextError):
            ctx.apply([{'a': a, 'b': b, 'before': 2, 'after': 0}])
        self.assertEqual(ctx.snapshot(), before)
        with self.assertRaises(PolymerContextError):
            ctx.apply([], attrs={a: {'formal_charge': 1}})
        self.assertEqual(ctx.snapshot(), before)
        with self.assertRaises(PolymerContextError):
            ctx.apply([], attrs={a: {'element': 'O'}})
        self.assertEqual(ctx.snapshot(), before)
        with self.assertRaises(PolymerContextError):
            PolymerContext(full, {a}, reserved_maps={a}, atom_budget=len(full))

    def test_explicit_tetrahedral_and_double_bond_stereo_survive_roundtrip(self):
        for smiles in ('N[C@](F)(Cl)C', 'N[C@@](F)(Cl)C', 'F/C=C/F', 'F/C=C\\F'):
            with self.subTest(smiles=smiles):
                original = Chem.AddHs(Chem.MolFromSmiles(smiles))
                # Scrambled maps change atom/bond insertion order; chirality
                # cannot be preserved by copying the CW/CCW flag alone.
                count = original.GetNumAtoms()
                mappings = list(range(count, 0, -1))
                for atom, mapping in zip(original.GetAtoms(), mappings):
                    atom.SetAtomMapNum(mapping)
                context = PolymerContext(graph_from_mol(original), set(), atom_budget=count)
                restored = PolymerContext.from_snapshot(json.loads(json.dumps(context.snapshot())))
                result = graph_to_mol(restored)
                Chem.SanitizeMol(result)
                self.assertEqual(Chem.MolToSmiles(original, isomericSmiles=True),
                                 Chem.MolToSmiles(result, isomericSmiles=True))

    def test_changed_stereocenter_is_flagged_for_reassignment(self):
        original = Chem.AddHs(Chem.MolFromSmiles('N[C@](F)(Cl)C'))
        for i, atom in enumerate(original.GetAtoms(), 1):
            atom.SetAtomMapNum(i)
        center = next(a.GetAtomMapNum() for a in original.GetAtoms()
                      if a.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED)
        fluorine = next(a.GetAtomMapNum() for a in original.GetAtoms() if a.GetSymbol() == 'F')
        context = PolymerContext(graph_from_mol(original), {center}, atom_budget=original.GetNumAtoms())
        changed = context.apply([{'a': center, 'b': fluorine, 'before': 1, 'after': 0}],
                                 attrs={center: {'radical_electrons': 1},
                                        fluorine: {'radical_electrons': 1}})
        self.assertEqual(changed['status'], 'ready', changed)
        result = changed['context']
        self.assertEqual(result.graph.nodes[center]['chirality'], 'CHI_UNSPECIFIED')
        self.assertTrue(result.graph.nodes[center]['stereo_needs_review'])
        self.assertNotEqual(context.graph.nodes[center]['chirality'], 'CHI_UNSPECIFIED')


if __name__ == '__main__':
    unittest.main(verbosity=2)
