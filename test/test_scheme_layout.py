"""Projection tests use only display graphs. No model calls or reaction examples."""
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'workbench'))
from polymer_pathway_ui import transition_state as ts


class SchemeLayoutTests(unittest.TestCase):
    def test_crossing_and_incident_bonds(self):
        points = [(0, 0), (80, 80), (0, 80), (80, 0)]
        self.assertEqual(ts._crowding(points, [(0, 1), (2, 3)]), (1, 0, 0))
        self.assertEqual(ts._crowding(points, [(0, 1), (1, 2)]), (0, 0, 0))
        points[2] = (40, 41)
        self.assertEqual(ts._crowding(points, [(0, 1)]), (0, 1, 0))

    def test_bridged_graph_retains_all_edges(self):
        graph = ts.G()
        for i in range(10):
            graph.node(str(i), 'C')
        for i in range(8):
            graph.bond(str(i), str((i+1) % 8), 1, 1)
        graph.bond('0', '8', 1, 0)
        graph.bond('8', '9', 1, 1)
        graph.bond('9', '4', 0, 1)
        original = dict(graph.bonds)
        pts, _ = ts.layout_ts(graph)
        self.assertEqual(graph.bonds, original)
        self.assertEqual(set(pts), set(graph.nodes))
        edges = [tuple(map(int, b)) for b in original]
        self.assertEqual(ts._crowding([pts[str(i)] for i in range(10)], edges), (0, 0, 0))

    def test_order_changes_leave_the_common_line_solid(self):
        patterns = {}
        for before, after, kind in [(1, 2, 'forming'), (2, 1, 'breaking')]:
            graph = ts.G()
            for k in 'ab':
                graph.node(k, 'O')
            graph.bond('a', 'b', before, after)
            svg, _ = ts.draw_graph(graph, {'a': (0, 0), 'b': (ts.L, 0)})
            lines = ElementTree.fromstring('<svg>' + svg + '</svg>').findall('line')
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[0].get('stroke'), ts.INK)
            self.assertIsNone(lines[0].get('stroke-dasharray'))
            self.assertEqual(lines[1].get('data-change'), kind)
            patterns[kind] = lines[1].get('stroke-dasharray')
        self.assertNotEqual(patterns['forming'], patterns['breaking'])
