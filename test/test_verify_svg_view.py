import unittest
from xml.etree import ElementTree

from fastapi import HTTPException
from polymer_pathway_ui.server import attach_tool_io, draw_species


class VerifySvgView(unittest.TestCase):
    def test_two_dimensional_graph_is_svg_and_invalid_smiles_are_not_drawn(self):
        svg = draw_species('*CC(O)C*')
        self.assertEqual(svg.media_type, 'image/svg+xml')
        node = ElementTree.fromstring(svg.body)
        self.assertTrue(node.tag.endswith('svg'))
        self.assertGreater(len(node.findall('{http://www.w3.org/2000/svg}path')), 3)
        with self.assertRaises(HTTPException) as exc:
            draw_species('invalid')
        self.assertEqual(exc.exception.status_code, 422)

    def test_historical_mixture_never_drops_spectators_from_one_side(self):
        initial = [{'smiles': 'C=C'}, {'smiles': 'O=O'}, {'smiles': 'O=O'}]
        after = [{'smiles': '[CH2]CO[O]'}, {'smiles': 'O=O'}]
        rows = [{'kind': 'tool_end', 'call_id': key} for key in ('initial', 'step')]
        journal = {
            'initial': {'tool': 'build_search_task', 'result': {
                'validated': True, 'initial_state': {'species': initial}}},
            'step': {'tool': 'verify_step', 'arguments': {'state_id': 'start'}, 'result': {
                'status': 'accepted', 'state': after, 'event': {'products': ['[CH2]CO[O]']}}}
        }
        self.assertEqual(attach_tool_io(rows, journal)[1]['result']['reaction_view'], {
            'before': ['C=C', 'O=O', 'O=O'], 'before_kind': 'mixture',
            'after': ['[CH2]CO[O]', 'O=O'],
        })
        self.assertNotIn('reaction_view', journal['step']['result'])
