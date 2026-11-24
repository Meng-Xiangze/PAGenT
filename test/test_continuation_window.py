"""Open continuations survive support-radius materialization and stay one drawing."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in ('mechanism', 'mechanism_agent', 'workbench'):
    sys.path.insert(0, str(ROOT / folder))

import networkx as nx
from rdkit import Chem

from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.mechanism_dependency import in_polymer_fragment
from disk_backend.src.polymer_context import (
    PolymerContext, StaticBlockProvider, graph_from_mol, graph_to_mol,
)
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from polymer_pathway_ui.exporter import standalone_html, step_svg
from polymer_pathway_ui.presentation import view


def explicit_oligomer():
    """Middle carbon explicit; both chain directions sit in static blocks."""
    mol = Chem.AddHs(Chem.MolFromSmiles('CCCCCCC'))
    for number, atom in enumerate(mol.GetAtoms(), 1):
        atom.SetAtomMapNum(number)
    full = graph_from_mol(mol)
    chain = _heavy_chain(full)
    center = chain[len(chain) // 2]
    local = {center}
    local.update(n for n in full.neighbors(center) if full.nodes[n]['element'] == 'H')
    blocks, ports = {}, []
    for number, component in enumerate(nx.connected_components(full.subgraph(set(full) - local)), 1):
        external = f'exterior-{number}'
        connections = {}
        for anchor, outer in sorted((x, y) for x in local for y in full.neighbors(x) if y in component):
            port = f'port-{len(ports) + 1}'
            ports.append({'id': port, 'anchor_map': anchor, 'external_id': external,
                          'bond_order': full[anchor][outer]['order']})
            connections[port] = outer
        blocks[external] = {'graph': full.subgraph(component).copy(), 'connections': connections}
    context = PolymerContext(full.subgraph(local).copy(), {center}, open_ports=ports,
                             provider=StaticBlockProvider(blocks), atom_budget=max(180, len(full)),
                             metadata={'model': 'explicit_finite_context'})
    return context, center, [chain[0], chain[-1]]


def _heavy_chain(full):
    carbons = [node for node, attrs in full.nodes(data=True) if attrs['element'] == 'C']
    ends = [node for node in carbons
            if sum(full.nodes[nbr]['element'] == 'C' for nbr in full.neighbors(node)) == 1]
    order = [ends[0]]
    while len(order) < len(carbons):
        order.append(next(nbr for nbr in full.neighbors(order[-1])
                          if full.nodes[nbr]['element'] == 'C' and nbr not in order))
    return order


def _add_atom(graph, map_id, element, radical=0):
    graph.add_node(map_id, element=element, atom_map=map_id, isotope=0, formal_charge=0,
                   radical_electrons=radical, aromatic=False, chirality='CHI_UNSPECIFIED')


def _bond(graph, left, right):
    graph.add_edge(left, right, order=1, aromatic=False, stereo='STEREONONE',
                   stereo_atoms=[], stereo_begin=left)


def _species(carbons, radical=None, hydrogens=None, extra=()):
    """Linear chain. Hydrogen maps are 10*carbon+offset and stay stable across lengths."""
    graph = nx.Graph()
    assigned = hydrogens or {}
    for index, carbon in enumerate(carbons):
        _add_atom(graph, carbon, 'C', 1 if carbon == radical else 0)
        if index:
            _bond(graph, carbons[index - 1], carbon)
        sites = assigned.get(carbon)
        if sites is None:
            count = 1 if carbon == radical else 2
            sites = tuple(carbon * 10 + offset for offset in range(1, count + 1))
        for site in sites:
            _add_atom(graph, site, 'H')
            _bond(graph, carbon, site)
    for map_id, element, neighbor, unpaired in extra:
        _add_atom(graph, map_id, element, unpaired)
        _bond(graph, neighbor, map_id)
    ports = [
        {'id': 'left', 'anchor_map': carbons[0], 'external_id': 'left', 'bond_order': 1},
        {'id': 'right', 'anchor_map': carbons[-1], 'external_id': 'right', 'bond_order': 1},
    ]
    return PolymerContext(graph, set(carbons), open_ports=ports, atom_budget=80)


def _chain(carbons):
    graph = nx.Graph()
    hydrogen = max(carbons) + 1
    for carbon in carbons:
        graph.add_node(carbon, element='C', atom_map=carbon, isotope=0, formal_charge=0,
                       radical_electrons=0, aromatic=False, chirality='CHI_UNSPECIFIED')
    for left, right in zip(carbons, carbons[1:]):
        graph.add_edge(left, right, order=1, aromatic=False, stereo='STEREONONE',
                       stereo_atoms=[], stereo_begin=left)
    for carbon in carbons:
        for _ in range(2):
            graph.add_node(hydrogen, element='H', atom_map=hydrogen, isotope=0, formal_charge=0,
                           radical_electrons=0, aromatic=False, chirality='CHI_UNSPECIFIED')
            graph.add_edge(carbon, hydrogen, order=1, aromatic=False, stereo='STEREONONE',
                           stereo_atoms=[], stereo_begin=carbon)
            hydrogen += 1
    ports = [
        {'id': 'left', 'anchor_map': carbons[0], 'external_id': 'left', 'bond_order': 1},
        {'id': 'right', 'anchor_map': carbons[-1], 'external_id': 'right', 'bond_order': 1},
    ]
    return PolymerContext(graph, set(carbons), open_ports=ports, atom_budget=80)


def _provider():
    block = {'connections': [{'port_id': 'left', 'local_id': 1}],
             'graph': {'nodes': [{'id': 1, 'attrs': {'element': 'C'}},
                                 {'id': 2, 'attrs': {'element': 'C'}}],
                       'bonds': [{'a': 1, 'b': 2, 'attrs': {'order': 1}}]}}
    return {'content': {'kind': 'static', 'blocks': [
        {**block, 'external_id': 'left'},
        {**block, 'external_id': 'right', 'connections': [{'port_id': 'right', 'local_id': 1}]},
    ]}}


class ContinuationWindow(unittest.TestCase):
    def test_explicit_oligomer_keeps_both_ports_and_polymer_fragment(self):
        context, center, caps = explicit_oligomer()
        self.assertEqual(len(context.open_ports), 2)
        bridge = ContextEventBridge(UnifiedReactionNetwork(limit=64, atom_limit=200))
        token = bridge.initial(context)
        event = bridge.expansion(token, required={center}, radius=1)
        self.assertEqual(event['rule_id'], 'polymer.materialize_real_continuation')
        self.assertFalse(event['physical_event'])
        product = event['product_tokens'][0]
        expanded = bridge.context(product)
        self.assertTrue(product.startswith('C|'))
        self.assertEqual(len(expanded.open_ports), 2)
        self.assertTrue(caps)
        self.assertTrue(set(caps).isdisjoint(expanded.graph))
        self.assertEqual({part['kind'] for part in expanded.components()}, {'polymer_region'})
        mol = bridge.graph(product)
        self.assertTrue(in_polymer_fragment(bridge, product, mol, list(expanded.open_ports.values())))

    def test_continuation_expansion_is_not_a_drawn_step(self):
        short = _chain([2, 3])
        long = _chain([1, 2, 3, 4])
        provider = _provider()
        network = _Network({
            'C|short': graph_to_mol(short, include_boundary_stubs=True),
            'C|long': graph_to_mol(long, include_boundary_stubs=True),
        }, {
            'C|short': {'kind': 'ordinary_polymer', 'snapshot': short.snapshot(), 'provider': provider},
            'C|long': {'kind': 'ordinary_polymer', 'snapshot': long.snapshot(), 'provider': provider},
        })
        physical = {'physical_event': True, 'event_kind': 'chemical_reaction', 'photons': 0,
                    'physical_edits': [], 'source_atom_maps': [], 'family': 'sigma homolysis'}
        expansion = {'rule_id': 'polymer.materialize_real_continuation', 'physical_event': False,
                     'event_kind': 'context_expansion', 'photons': 0, 'physical_edits': [],
                     'source_atom_maps': [], 'family': 'real polymer continuation expansion',
                     'reactant_tokens': ['C|short'], 'product_tokens': ['C|long']}
        path = {'node_id': None, 'photons': 0, 'target_token': 'C|long', 'steps': [
            {**physical, 'rule_id': 'radical.sigma_homolysis',
             'reactant_tokens': ['C|short'], 'product_tokens': ['C|short']},
            expansion,
            {**physical, 'rule_id': 'radical.beta_scission',
             'reactant_tokens': ['C|long'], 'product_tokens': ['C|long']},
        ]}
        result = {'paths': [path], 'initial_tokens': ['C|short'], 'job': {},
                  'network': {'events': {}, 'mixtures': {}, 'transitions': []},
                  'expanded': 1, 'stop_reason': 'fixture', 'input_ledger': [], 'source_sha256': 'fixture'}
        shown = view(result, network=network)['paths'][0]['steps']
        self.assertEqual([step['rule'] for step in shown],
                         ['radical.sigma_homolysis', 'radical.beta_scission'])
        self.assertEqual([step['chemical_index'] for step in shown], [1, 2])
        drawings = [item for step in shown for item in step['reactants'] + step['products'] if item['polymer']]
        self.assertTrue(drawings)
        maps = {frozenset(item['map_ids']) for item in drawings}
        self.assertEqual(len(maps), 1)
        self.assertGreater(len(next(iter(maps))), short.graph.number_of_nodes())
        for item in drawings:
            self.assertIn('data-boundary="finite"', item['svg'])
            self.assertIn('cut-continuation', item['svg'])
        page = step_svg(shown[0], 'en')
        self.assertIn('Step 1', page)
        self.assertIn('cut-continuation', page)
        self.assertNotIn('polymer.materialize_real_continuation', page)

    def test_html_export_aligns_step_after_omitted_expansion(self):
        """One physical step after a materialize step exports that step's products.

        The view omits polymer.materialize_real_continuation. The drawn step
        must be paired by its raw index, including a product that exists only
        on the physical step (the PVC HCl-elimination export failure).
        """
        from collections import Counter
        from unittest.mock import patch
        short = _chain([2, 3])
        long = _chain([1, 2, 3, 4])
        provider = _provider()
        hcl = Chem.AddHs(Chem.MolFromSmiles('Cl'))
        for number, atom in enumerate(hcl.GetAtoms(), 1):
            atom.SetAtomMapNum(number)
        network = _Network({
            'C|short': graph_to_mol(short, include_boundary_stubs=True),
            'C|long': graph_to_mol(long, include_boundary_stubs=True),
            'HCl': hcl,
        }, {
            'C|short': {'kind': 'ordinary_polymer', 'snapshot': short.snapshot(), 'provider': provider},
            'C|long': {'kind': 'ordinary_polymer', 'snapshot': long.snapshot(), 'provider': provider},
            'HCl': {'kind': 'ordinary', 'multiplicity': 1},
        })
        physical = {'physical_event': True, 'event_kind': 'chemical_reaction', 'photons': 0,
                    'physical_edits': [], 'source_atom_maps': [], 'family': 'neutral beta-HCl elimination'}
        expansion = {'rule_id': 'polymer.materialize_real_continuation', 'physical_event': False,
                     'event_kind': 'context_expansion', 'photons': 0, 'physical_edits': [],
                     'source_atom_maps': [], 'family': 'real polymer continuation expansion',
                     'reactant_tokens': ['C|short'], 'product_tokens': ['C|long']}
        elimination = {**physical, 'rule_id': 'closed_shell.beta_hcl_elimination',
                       'reactant_tokens': ['C|long'], 'product_tokens': ['C|long', 'HCl']}
        result = {'paths': [{'node_id': None, 'photons': 0, 'target_token': 'HCl', 'steps': [
            expansion, elimination]}], 'initial_tokens': ['C|short'], 'job': {},
                  'network': {'events': {}, 'mixtures': {}, 'transitions': []},
                  'expanded': 1, 'stop_reason': 'fixture', 'input_ledger': [], 'source_sha256': 'fixture'}
        with patch('disk_backend.src.mechanism_io._network', return_value=network):
            document = standalone_html(result, {'status': 'pending'}, {'language': 'en', 'ranks': [1]})
        data = json.loads(re.search(
            r'<script type="application/json" id="pagent-handoff">(.*?)</script>', document, re.S)[1])
        self.assertEqual([step['rule_id'] for step in data['paths'][0]['steps']],
                         ['closed_shell.beta_hcl_elimination'])
        step = data['paths'][0]['steps'][0]
        self.assertEqual(step['index'], 2)
        self.assertEqual(step['reactants'], ['C|long'])
        self.assertEqual(step['products'], ['C|long', 'HCl'])
        self.assertIn('HCl', data['states'])
        self.assertTrue(data['states']['HCl']['mapped_smiles'])
        unchanged = Counter(step['unchanged_inventory'])
        self.assertEqual(Counter(step['inventory_before']), unchanged + Counter(step['reactants']))
        self.assertEqual(Counter(step['inventory_after']), unchanged + Counter(step['products']))
        self.assertEqual(step['inventory_before'], {'C|long': 1})
        self.assertNotIn('polymer.materialize_real_continuation',
                         [item['rule_id'] for item in data['paths'][0]['steps']])

    def test_described_repeat_keeps_both_outer_cuts_open(self):
        """A two-port linear repeat stays infinite at both outer cuts.

        build_search_task records this window as structure_source
        described_repeat. Cleaving one backbone bond between the cuts yields
        two polymer fragments, each with its own open continuation.
        """
        from polymer_mechanism_agent.session import execute
        from polymer_mechanism_agent.step_check import open_ledger
        from disk_backend.src.polymer_context import boundary_provenance

        session = {}
        defined = {
            'name': 'linear disulfide',
            'repeat_smiles': '[*:1]SSCC[*:2]',
            'topology': 'linear',
            'description': 'two-port disulfide repeat',
            'assumptions': [],
            'clarification': None,
        }
        task = {
            'material': 'CUSTOM', 'target_smiles': 'C=C', 'target_scope': 'molecule',
            'path_count': 1, 'thermal': True, 'photons': 0, 'oxygen_molecules': 0,
            'depth': 1, 'stop_mode': 'min_paths', 'timeout_enabled': True,
            'timeout_seconds': 30, 'via': [], 'ordered': [], 'assumptions': [],
        }
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                execute(directory, session, 'define_material', defined, 'define')['status'],
                'structure_ready')
            built = execute(directory, session, 'build_search_task', task, 'build')
            self.assertEqual(built['structure_source'], 'described_repeat')
            job = json.loads(Path(session['job_path']).read_text())
        self.assertEqual(job['polymer_definition']['minimum_repeats'], 3)
        self.assertEqual(job['polymer_definition']['initial_active'], 'materialized')
        ledger = open_ledger(job)
        bridge = ledger['network']
        token = next(item for item in ledger['session']['start'] if item.startswith('C|'))
        context = bridge.context(token)
        record = job['contexts'][0]
        self.assertEqual(len(context.open_ports), 2)
        self.assertTrue(all(boundary_provenance(record, port)[0] == 'infinite'
                            for port in context.open_ports.values()))
        for node, attrs in context.graph.nodes(data=True):
            self.assertIsNotNone(attrs.get('polymer_origin'))
            if attrs.get('element') == 'H':
                neighbor = next(iter(context.graph.neighbors(node)))
                self.assertNotEqual(context.graph.nodes[neighbor]['element'], 'S')
        anchors = [port['anchor_map'] for port in context.open_ports.values()]
        path = _heavy_path(context.graph, anchors[0], anchors[1])
        self.assertGreaterEqual(len(path), 4)
        middle = len(path) // 2
        bond = frozenset((path[middle - 1], path[middle]))
        self.assertTrue(bond.isdisjoint(anchors))
        split = next(
            edge for edge in bridge.candidates((token,))
            if edge['family'] == 'sigma homolysis' and bond in _cleaved_pairs(edge))
        self.assertEqual(len(split['product_tokens']), 2)
        for product in split['product_tokens']:
            self.assertTrue(product.startswith('C|'))
            fragment = bridge.context(product)
            self.assertEqual(len(fragment.open_ports), 1)
            self.assertEqual({part['kind'] for part in fragment.components()}, {'polymer_region'})
        self.assertTrue(in_polymer_fragment(
            bridge, product, bridge.graph(product), list(fragment.open_ports.values())))

    def test_undo_drops_captured_oxygen_and_keeps_repeat_units(self):
        """A later O2 capture must not leave an isolated oxygen in an earlier frame.

        The drawing starts from the expanded window and undoes the capture.
        The oxygen belongs to the chain that was expanded, so it is not a
        repeat unit. The repeat units added by materialize stay.
        """
        oxygen = 1000000002
        partner = 1000000003
        shared = {2: (21,)}
        early = _species([2, 3], radical=2, hydrogens=shared)
        captured = _species([2, 3], hydrogens=shared, extra=[(oxygen, 'O', 2, 1)])
        window = _species([1, 2, 3, 4], hydrogens=shared, extra=[(oxygen, 'O', 2, 1)])
        provider = _provider()
        network = _Network({
            'C|early': graph_to_mol(early, include_boundary_stubs=True),
            'C|captured': graph_to_mol(captured, include_boundary_stubs=True),
            'C|window': graph_to_mol(window, include_boundary_stubs=True),
        }, {
            'C|early': {'kind': 'ordinary_polymer', 'snapshot': early.snapshot(), 'provider': provider},
            'C|captured': {'kind': 'ordinary_polymer', 'snapshot': captured.snapshot(), 'provider': provider},
            'C|window': {'kind': 'ordinary_polymer', 'snapshot': window.snapshot(), 'provider': provider},
        })
        capture = {'physical_event': True, 'event_kind': 'chemical_reaction', 'photons': 0,
                   'family': 'triplet O2 radical capture', 'rule_id': 'radical.triplet_O2_capture',
                   'reactant_tokens': ['C|early'], 'product_tokens': ['C|captured'],
                   'source_atom_maps': [2, oxygen, partner],
                   'physical_edits': [{'atoms': [0, 1], 'before': 0, 'after': 1},
                                      {'atoms': [1, 2], 'before': 2, 'after': 1}],
                   'radical_edits': [{'map': 2, 'before': 1, 'after': 0},
                                     {'map': oxygen, 'before': 0, 'after': 1}]}
        expansion = {'rule_id': 'polymer.materialize_real_continuation', 'physical_event': False,
                     'event_kind': 'context_expansion', 'photons': 0, 'physical_edits': [],
                     'source_atom_maps': [], 'family': 'real polymer continuation expansion',
                     'reactant_tokens': ['C|captured'], 'product_tokens': ['C|window']}
        result = {'paths': [{'node_id': None, 'photons': 0, 'target_token': 'C|window', 'steps': [
            capture, expansion]}], 'initial_tokens': ['C|early'], 'job': {},
                  'network': {'events': {}, 'mixtures': {}, 'transitions': []},
                  'expanded': 1, 'stop_reason': 'fixture', 'input_ledger': [], 'source_sha256': 'fixture'}
        step = view(result, network=network)['paths'][0]['steps'][0]
        self.assertEqual(step['inventory'], {'C|captured': 1})
        reactant, product = step['reactants'][0], step['products'][0]
        self.assertIn(1, reactant['map_ids'])
        self.assertIn(4, reactant['map_ids'])
        self.assertNotIn(oxygen, reactant['map_ids'])
        self.assertNotIn('O', reactant['condensed']['text'])
        self.assertGreater(len(reactant['map_ids']), early.graph.number_of_nodes())
        self.assertIn(oxygen, product['map_ids'])
        self.assertIn(1, product['map_ids'])
        self.assertIn('O', product['condensed']['text'])


def _heavy_path(graph, start, goal):
    parent = {start: None}
    queue = [start]
    for node in queue:
        if node == goal:
            break
        for neighbor in graph.neighbors(node):
            if graph.nodes[neighbor]['element'] == 'H' or neighbor in parent:
                continue
            parent[neighbor] = node
            queue.append(neighbor)
    if goal not in parent:
        raise AssertionError('the two continuation anchors are not on one backbone')
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def _cleaved_pairs(edge):
    return {
        frozenset(edge['source_atom_maps'][index] for index in edit['atoms'])
        for edit in edge.get('physical_edits', [])
        if edit.get('before') == 1 and edit.get('after') == 0
    }


class ContinuationWindowActivation(unittest.TestCase):
    def test_activation_and_other_representation_steps_are_omitted(self):
        """Window activation and any bond-free representation event are not steps.

        The running inventory still follows them, so the physical step is
        numbered 1 and the HTML handoff stays aligned with the raw index.
        """
        from collections import Counter
        from unittest.mock import patch
        short = _chain([2, 3])
        long = _chain([1, 2, 3, 4])
        provider = _provider()
        network = _Network({
            'C|short': graph_to_mol(short, include_boundary_stubs=True),
            'C|long': graph_to_mol(long, include_boundary_stubs=True),
        }, {
            'C|short': {'kind': 'ordinary_polymer', 'snapshot': short.snapshot(), 'provider': provider},
            'C|long': {'kind': 'ordinary_polymer', 'snapshot': long.snapshot(), 'provider': provider},
        })
        physical = {'physical_event': True, 'event_kind': 'chemical_reaction', 'photons': 0,
                    'physical_edits': [{'atoms': [0, 1], 'before': 1, 'after': 0}],
                    'source_atom_maps': [2, 3], 'family': 'sigma homolysis'}
        activation = {'rule_id': 'polymer.activate_materialized_region', 'physical_event': False,
                      'event_kind': 'context_expansion', 'photons': 0, 'physical_edits': [],
                      'source_atom_maps': [], 'family': 'polymer reaction window activation',
                      'reactant_tokens': ['C|short'], 'product_tokens': ['C|long']}
        redraw = {'rule_id': 'graph.resonance_redraw', 'event_kind': 'resonance_redraw',
                  'photons': 0, 'physical_edits': [], 'source_atom_maps': [],
                  'family': 'resonance redraw', 'reactant_tokens': ['C|long'],
                  'product_tokens': ['C|long']}
        homolysis = {**physical, 'rule_id': 'radical.sigma_homolysis',
                     'reactant_tokens': ['C|long'], 'product_tokens': ['C|long']}
        result = {'paths': [{'node_id': None, 'photons': 0, 'target_token': 'C|long', 'steps': [
            activation, redraw, homolysis]}], 'initial_tokens': ['C|short'], 'job': {},
                  'network': {'events': {}, 'mixtures': {}, 'transitions': []},
                  'expanded': 1, 'stop_reason': 'fixture', 'input_ledger': [], 'source_sha256': 'fixture'}
        shown = view(result, network=network)['paths'][0]['steps']
        self.assertEqual([step['rule'] for step in shown], ['radical.sigma_homolysis'])
        self.assertEqual(shown[0]['chemical_index'], 1)
        self.assertEqual(shown[0]['inventory'], {'C|long': 1})
        page = step_svg(shown[0], 'en')
        self.assertIn('Step 1', page)
        self.assertNotIn('Step 0', page)
        self.assertNotIn('polymer.activate_materialized_region', page)
        self.assertNotIn('graph.resonance_redraw', page)
        with patch('disk_backend.src.mechanism_io._network', return_value=network):
            document = standalone_html(result, {'status': 'pending'}, {'language': 'en', 'ranks': [1]})
        data = json.loads(re.search(
            r'<script type="application/json" id="pagent-handoff">(.*?)</script>', document, re.S)[1])
        self.assertEqual([step['rule_id'] for step in data['paths'][0]['steps']],
                         ['radical.sigma_homolysis'])
        step = data['paths'][0]['steps'][0]
        self.assertEqual(step['index'], 3)
        self.assertEqual(step['chemical_step'], 1)
        self.assertEqual(step['reactants'], ['C|long'])
        self.assertEqual(step['products'], ['C|long'])
        unchanged = Counter(step['unchanged_inventory'])
        self.assertEqual(Counter(step['inventory_before']), unchanged + Counter(step['reactants']))
        self.assertEqual(Counter(step['inventory_after']), unchanged + Counter(step['products']))
        self.assertEqual(step['inventory_before'], {'C|long': 1})
        self.assertEqual(step['inventory_after'], {'C|long': 1})
        self.assertIn('Step 1', document)
        self.assertNotIn('Step 0', document)
        self.assertNotIn('polymer.activate_materialized_region', document)
        self.assertNotIn('graph.resonance_redraw', document)

    def test_supply_and_other_nonchemical_events_are_omitted(self):
        """Only a chemical step is drawn, whatever the bookkeeping event is called.

        Reservoir supply has no reactants. A non-physical chain extension can
        still carry a bond edit. Neither receives a chemical index. The
        following reaction stays step 1, and the HTML handoff keeps its raw index.
        """
        from collections import Counter
        from unittest.mock import patch
        short = _chain([2, 3])
        long = _chain([1, 2, 3, 4])
        provider = _provider()
        oxygen = Chem.MolFromSmiles('O=O')
        for number, atom in enumerate(oxygen.GetAtoms(), 1):
            atom.SetAtomMapNum(number)
        network = _Network({
            'C|short': graph_to_mol(short, include_boundary_stubs=True),
            'C|long': graph_to_mol(long, include_boundary_stubs=True),
            'O2': oxygen,
        }, {
            'C|short': {'kind': 'ordinary_polymer', 'snapshot': short.snapshot(), 'provider': provider},
            'C|long': {'kind': 'ordinary_polymer', 'snapshot': long.snapshot(), 'provider': provider},
            'O2': {'kind': 'ordinary', 'multiplicity': 3},
        })
        physical = {'physical_event': True, 'event_kind': 'chemical_reaction', 'photons': 0,
                    'physical_edits': [{'atoms': [0, 1], 'before': 1, 'after': 0}],
                    'source_atom_maps': [2, 3], 'family': 'sigma homolysis'}
        supply = {'rule_id': 'environment.ambient_dioxygen_supply', 'physical_event': False,
                  'event_kind': 'oxygen_reservoir_supply', 'photons': 0, 'physical_edits': [],
                  'source_atom_maps': [], 'family': 'ambient dioxygen supplied',
                  'reactant_tokens': [], 'product_tokens': ['O2']}
        extension = {'rule_id': 'polymer.extend_chain', 'physical_event': False,
                     'event_kind': 'chain_extension', 'photons': 0,
                     'physical_edits': [{'atoms': [0, 1], 'before': 0, 'after': 1}],
                     'source_atom_maps': [2, 3], 'family': 'chain extension',
                     'reactant_tokens': ['C|short'], 'product_tokens': ['C|long']}
        homolysis = {**physical, 'rule_id': 'radical.sigma_homolysis',
                     'reactant_tokens': ['C|long'], 'product_tokens': ['C|long']}
        result = {'paths': [{'node_id': None, 'photons': 0, 'target_token': 'C|long', 'steps': [
            supply, extension, homolysis]}], 'initial_tokens': ['C|short'], 'job': {},
                  'network': {'events': {}, 'mixtures': {}, 'transitions': []},
                  'expanded': 1, 'stop_reason': 'fixture', 'input_ledger': [], 'source_sha256': 'fixture'}
        shown = view(result, network=network)['paths'][0]['steps']
        self.assertEqual([step['rule'] for step in shown], ['radical.sigma_homolysis'])
        self.assertEqual(shown[0]['chemical_index'], 1)
        self.assertEqual(shown[0]['inventory'], {'C|long': 1, 'O2': 1})
        page = step_svg(shown[0], 'en')
        self.assertIn('Step 1', page)
        self.assertNotIn('ambient dioxygen supplied', page)
        self.assertNotIn('chain extension', page)
        self.assertNotIn('Structure not recorded', page)
        with patch('disk_backend.src.mechanism_io._network', return_value=network):
            document = standalone_html(result, {'status': 'pending'}, {'language': 'en', 'ranks': [1]})
        data = json.loads(re.search(
            r'<script type="application/json" id="pagent-handoff">(.*?)</script>', document, re.S)[1])
        self.assertEqual([step['rule_id'] for step in data['paths'][0]['steps']],
                         ['radical.sigma_homolysis'])
        step = data['paths'][0]['steps'][0]
        self.assertEqual(step['index'], 3)
        self.assertEqual(step['chemical_step'], 1)
        self.assertEqual(step['reactants'], ['C|long'])
        self.assertEqual(step['products'], ['C|long'])
        unchanged = Counter(step['unchanged_inventory'])
        self.assertEqual(Counter(step['inventory_before']), unchanged + Counter(step['reactants']))
        self.assertEqual(Counter(step['inventory_after']), unchanged + Counter(step['products']))
        self.assertEqual(step['inventory_before'], {'C|long': 1, 'O2': 1})
        self.assertNotIn('environment.ambient_dioxygen_supply', document)
        self.assertNotIn('polymer.extend_chain', document)
        self.assertNotIn('External oxygen supply', document)


class _Network:
    def __init__(self, mols, descriptors):
        self.mols = mols
        self.descriptors = descriptors

    def graph(self, token):
        return self.mols[token]

    def descriptor(self, token):
        return self.descriptors[token]


if __name__ == '__main__':
    unittest.main()
