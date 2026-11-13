"""Independent regression tests for the full-graph A/F/port contract.

Run: python outputs/check_region_graph.py
No thermochemistry, DFT, or preselected reaction intermediates are involved.
"""
import copy
import unittest

import networkx as nx

from region_graph import RegionGraph


def branched_ring():
    """One cyclic backbone with one branch: node 4 is the junction."""
    graph = nx.Graph()
    graph.add_edges_from([(1, 2), (2, 3), (3, 4), (4, 5),
                          (5, 6), (6, 1), (4, 7)], order=1)
    for atom in graph:
        graph.nodes[atom].update(element="C", hydrogens=4 - graph.degree(atom),
                                 radical_electrons=0)
    return graph


def graph_snapshot(graph):
    """Capture topology and all attributes, including explicit H counts."""
    nodes = sorted((node, copy.deepcopy(attrs)) for node, attrs in graph.nodes(data=True))
    edges = sorted((min(a, b), max(a, b), copy.deepcopy(attrs))
                   for a, b, attrs in graph.edges(data=True))
    return nodes, edges, copy.deepcopy(graph.graph)


def components(view):
    return {frozenset(component) for component in view["full_components"]}


def assert_port_view(test, graph, active, view):
    test.assertEqual(set(view["active_atoms"]), set(active))
    fragments = {f["id"]: set(f["atoms"]) for f in view["frozen_fragments"]}
    frozen_union = set().union(*fragments.values()) if fragments else set()
    test.assertEqual(frozen_union, set(graph) - set(active))
    test.assertEqual(sum(map(len, fragments.values())), len(frozen_union))
    test.assertEqual(len(fragments), len(view["frozen_fragments"]))
    ports = view["ports"]
    test.assertEqual(len({p["id"] for p in ports}), len(ports))
    observed = set()
    for p in ports:
        test.assertIn(p["active_atom"], active)
        test.assertIn(p["frozen_atom"], fragments[p["fragment"]])
        test.assertTrue(graph.has_edge(p["active_atom"], p["frozen_atom"]))
        test.assertEqual(p["order"], graph[p["active_atom"]][p["frozen_atom"]]["order"])
        observed.add((p["active_atom"], p["frozen_atom"]))
    expected = {(a, b) for a in active for b in graph.neighbors(a) if b not in active}
    test.assertEqual(observed, expected)
    test.assertEqual(components(view), {frozenset(c) for c in nx.connected_components(graph)})


class RegionGraphChecks(unittest.TestCase):
    def test_ring_branch_and_multiple_ports_preserve_real_connectivity(self):
        graph = branched_ring()
        before = graph_snapshot(graph)
        region = RegionGraph(graph, active={1, 3}, atom_budget=7)
        graph = region.graph
        view = region.view()
        assert_port_view(self, graph, {1, 3}, view)

        # F={2} and F={4,5,6,7} each have two ports. The two active
        # vertices do not touch in the induced active graph but remain in one
        # physical molecule through the frozen fragments.
        frag = {frozenset(x["atoms"]): x["id"] for x in view["frozen_fragments"]}
        self.assertEqual(set(frag), {frozenset({2}), frozenset({4, 5, 6, 7})})
        for fragment_id in frag.values():
            self.assertEqual(sum(p["fragment"] == fragment_id for p in view["ports"]), 2)
        self.assertEqual(components(view), {frozenset(graph.nodes)})
        self.assertFalse(nx.has_path(graph.subgraph({1, 3}), 1, 3))
        self.assertTrue(nx.has_path(graph, 1, 3))
        self.assertEqual(graph_snapshot(graph), before)
        self.assertEqual(region.view(), view)

    def test_expand_required_and_context_without_adding_hydrogens(self):
        graph = branched_ring()
        before = graph_snapshot(graph)
        region = RegionGraph(graph, active={1, 3}, atom_budget=7)
        graph = region.graph
        original_ports = {(p['active_atom'], p['frozen_atom']): p['id'] for p in region.view()['ports']}
        result = region.ensure_support({1, 2, 3}, context_radius=0)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(set(result["added_atoms"]), {2})
        assert_port_view(self, graph, {1, 2, 3}, region.view())
        remaining_ports = {(p['active_atom'], p['frozen_atom']): p['id'] for p in region.view()['ports']}
        self.assertEqual(remaining_ports[(1, 6)], original_ports[(1, 6)])
        self.assertEqual(remaining_ports[(3, 4)], original_ports[(3, 4)])
        self.assertEqual(graph_snapshot(graph), before)

        # Required atom 1 has neighbours 2 and 6; 6 needs one context shell.
        result = region.ensure_support({1}, context_radius=1)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(set(result["added_atoms"]), {6})
        assert_port_view(self, graph, {1, 2, 3, 6}, region.view())
        self.assertEqual(graph_snapshot(graph), before)
        self.assertEqual(len(graph), 7)
        self.assertTrue(all(attrs["element"] == "C" for _, attrs in graph.nodes(data=True)))

    def test_existing_explicit_hydrogens_are_included_not_invented(self):
        graph = nx.Graph()
        graph.add_node(1, element='C')
        graph.add_node(2, element='C')
        graph.add_edge(1, 2, order=1)
        for atom in (101, 102, 103):
            graph.add_node(atom, element='H')
            graph.add_edge(1, atom, order=1)
        region = RegionGraph(graph, active={1}, atom_budget=6)
        before = graph_snapshot(region.graph)
        result = region.ensure_support({1})
        self.assertEqual(result['status'], 'ready')
        self.assertEqual(set(result['added_atoms']), {101, 102, 103})
        self.assertEqual(graph_snapshot(region.graph), before)
        assert_port_view(self, region.graph, {1, 101, 102, 103}, region.view())

        region = RegionGraph(graph, active={1}, atom_budget=3)
        before = graph_snapshot(region.graph)
        view = region.view()
        result = region.ensure_support({1})
        self.assertEqual(result['status'], 'window_insufficient')
        self.assertEqual(graph_snapshot(region.graph), before)
        self.assertEqual(region.view(), view)

    def test_apply_expands_a_frozen_endpoint_before_modifying_it(self):
        region = RegionGraph(branched_ring(), active={1, 3}, atom_budget=7)
        result = region.apply([{'a': 1, 'b': 6, 'before': 1, 'after': 0}],
                              attrs={1: {'radical_electrons': 1}, 6: {'radical_electrons': 1}},
                              required={1}, context_radius=0)
        self.assertEqual(result['status'], 'ready')
        self.assertIn(6, region.view()['active_atoms'])
        self.assertFalse(region.graph.has_edge(1, 6))
        self.assertEqual(region.graph.nodes[6]['radical_electrons'], 1)

    def test_unknown_continuation_and_nonexistent_atom_are_deferred(self):
        graph = branched_ring()
        graph.nodes[6]['unexpanded_boundary'] = True
        region = RegionGraph(graph, active={1, 3}, atom_budget=7)
        before = graph_snapshot(region.graph)
        view = region.view()
        for required in ({6}, {999}):
            result = region.ensure_support(required)
            self.assertEqual(result['status'], 'window_insufficient')
            self.assertEqual(graph_snapshot(region.graph), before)
            self.assertEqual(region.view(), view)

    def test_failed_budget_is_transactional_for_expand_and_reaction(self):
        graph = branched_ring()
        region = RegionGraph(graph, active={1, 3}, atom_budget=3)
        graph = region.graph
        before = graph_snapshot(graph)
        original_view = copy.deepcopy(region.view())
        result = region.ensure_support({1, 2, 3, 4}, context_radius=0)
        self.assertEqual(result["status"], "window_insufficient")
        self.assertEqual(graph_snapshot(graph), before)
        self.assertEqual(region.view(), original_view)

        # Breaking 1--2 while also needing atom 4 needs four active atoms.
        result = region.apply([{"a": 1, "b": 2, "before": 1, "after": 0}],
                              attrs={1: {"radical_electrons": 1}, 2: {"radical_electrons": 1}},
                              required={1, 2, 3, 4}, context_radius=0)
        self.assertEqual(result["status"], "window_insufficient")
        self.assertEqual(graph_snapshot(graph), before)
        self.assertEqual(region.view(), original_view)

    def test_break_ring_bond_does_not_split_connected_full_molecule(self):
        graph = branched_ring()
        region = RegionGraph(graph, active={1, 3}, atom_budget=7)
        graph = region.graph
        before_h = {a: graph.nodes[a]["hydrogens"] for a in graph}
        result = region.apply([{"a": 1, "b": 2, "before": 1, "after": 0}],
                              attrs={1: {"radical_electrons": 1}, 2: {"radical_electrons": 1}},
                              required={1, 2, 3}, context_radius=0)
        self.assertEqual(result["status"], "ready")
        self.assertFalse(graph.has_edge(1, 2))
        self.assertEqual(graph.nodes[1]["radical_electrons"], 1)
        self.assertEqual(graph.nodes[2]["radical_electrons"], 1)
        self.assertEqual({a: graph.nodes[a]["hydrogens"] for a in graph}, before_h)
        self.assertTrue(nx.has_path(graph, 1, 2))
        view = region.view()
        self.assertTrue({1, 2, 3}.issubset(set(view["active_atoms"])))
        assert_port_view(self, graph, set(view["active_atoms"]), view)
        self.assertEqual(components(view), {frozenset(graph.nodes)})

    def test_merge_and_split_two_full_components(self):
        graph = nx.Graph()
        graph.add_edges_from([(1, 2), (3, 4)], order=1)
        for atom in graph:
            graph.nodes[atom].update(element="C", hydrogens=3, radical_electrons=1 if atom in {1, 3} else 0)
        region = RegionGraph(graph, active={1, 3}, atom_budget=4)
        graph = region.graph
        self.assertEqual(components(region.view()), {frozenset({1, 2}), frozenset({3, 4})})
        result = region.apply([{"a": 1, "b": 3, "before": 0, "after": 1}],
                              attrs={1: {"radical_electrons": 0}, 3: {"radical_electrons": 0}},
                              required={1, 3}, context_radius=0)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(components(region.view()), {frozenset({1, 2, 3, 4})})
        assert_port_view(self, graph, {1, 3}, region.view())

        result = region.apply([{"a": 1, "b": 3, "before": 1, "after": 0}],
                              attrs={1: {"radical_electrons": 1}, 3: {"radical_electrons": 1}},
                              required={1, 3}, context_radius=0)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(components(region.view()), {frozenset({1, 2}), frozenset({3, 4})})

    def test_incorrect_before_order_never_mutates_graph(self):
        graph = branched_ring()
        region = RegionGraph(graph, active={1, 2}, atom_budget=7)
        graph = region.graph
        before = graph_snapshot(graph)
        try:
            result = region.apply([{"a": 1, "b": 2, "before": 2, "after": 0}],
                                  attrs={}, required={1, 2}, context_radius=0)
        except (ValueError, KeyError, AssertionError):
            result = None
        else:
            self.assertNotEqual(result["status"], "ready")
        self.assertEqual(graph_snapshot(graph), before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
