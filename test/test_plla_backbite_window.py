"""Hydroxyl-terminated PLLA backbiting needs the main-chain window, not a methyl cap."""
import time
import unittest

import networkx as nx
from rdkit import Chem

from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider, graph_from_mol, serialize_provider
from polymer_mechanism_agent.step_check import check_step, open_ledger


TETRAMER = ('[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[O:6][C@@H:7]([CH3:8])'
            '[C:9](=[O:10])[O:11][C@@H:12]([CH3:13])[C:14](=[O:15])[O:16]'
            '[C@@H:17]([CH3:18])[C:19](=[O:20])[OH:21]')
LACTIDE = 'C[C@@H]1OC(=O)[C@H](C)OC1=O'
ADDITION = {'family': 'nucleophilic carbonyl addition', 'photons': 0, 'bond_changes': [
    {'atom_maps': [1, 9], 'before': 0, 'after': 1},
    {'atom_maps': [9, 10], 'before': 2, 'after': 1},
]}


def _explicit_window(active):
    """Same cut the explicit-context tool uses: active atoms, their hydrogens, and the rest as blocks."""
    mol = Chem.MolFromSmiles(TETRAMER)
    used = [atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
    next_map = max(used) + 1
    mol = Chem.AddHs(mol)
    for atom in mol.GetAtoms():
        if not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map)
            next_map += 1
    full = graph_from_mol(mol)
    selected = set(active)
    local = set(selected)
    local.update(neighbor for anchor in selected for neighbor in full.neighbors(anchor)
                 if full.nodes[neighbor]['element'] == 'H')
    outside = set(full) - local
    blocks, ports = {}, []
    for number, component in enumerate(nx.connected_components(full.subgraph(outside)), 1):
        external = f'exterior-{number}'
        connections = {}
        for anchor, outer in sorted((left, right) for left in local for right in full.neighbors(left) if right in component):
            port = f'port-{len(ports) + 1}'
            ports.append({'id': port, 'anchor_map': anchor, 'external_id': external,
                          'bond_order': full[anchor][outer]['order']})
            connections[port] = outer
        blocks[external] = {'graph': full.subgraph(component).copy(), 'connections': connections}
    provider = StaticBlockProvider(blocks)
    context = PolymerContext(full.subgraph(local).copy(), selected, open_ports=ports, provider=provider,
                             atom_budget=max(180, len(full)),
                             metadata={'model': 'explicit_finite_context'})
    return context, provider


def _ledger(active):
    context, provider = _explicit_window(active)
    return open_ledger({
        'mode': 'paths',
        'contexts': [{'id': 'PLLA', 'snapshot': context.snapshot(),
                      'provider': serialize_provider(provider)}],
        'reactants': [],
        'target': {'smiles': LACTIDE, 'scope': 'molecule'},
        'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': True,
                       'gas_phase_pyrolysis': True},
        'search': {'depth': 4, 'budget': 8},
    })


def _polymer(ledger):
    token = next(item for item in ledger['session']['nodes'][ledger['node_id']]['tokens']
                 if str(item).startswith('C|'))
    return token, ledger['network'].context(token)


def _methyl_cap(ctx, atoms):
    heavy = [atom for atom in atoms if ctx.graph.nodes[atom]['element'] != 'H']
    if any(ctx.graph.nodes[atom]['element'] != 'C' for atom in heavy) or len(heavy) != 1:
        return False
    hydrogens = [atom for atom in ctx.graph.neighbors(heavy[0]) if ctx.graph.nodes[atom]['element'] == 'H']
    return len(hydrogens) >= 3


class PllaBackbiteWindow(unittest.TestCase):
    def test_short_window_offers_the_main_chain_not_only_a_methyl(self):
        ledger = _ledger(range(1, 8))
        _token, before = _polymer(ledger)
        self.assertGreaterEqual(sum(1 for port in before.open_ports.values()
                                    if port['anchor_map'] == 7), 2)
        rejected = check_step(ledger, ADDITION)
        self.assertEqual(rejected['reason_code'], 'window_insufficient')
        self.assertFalse(rejected['continuation_required'])
        self.assertIn(9, rejected['missing_atom_maps'])
        self.assertIn(10, rejected['missing_atom_maps'])
        self.assertIn('legal_event_count is', rejected['event_count_note'])
        self.assertIn('filtered_event_count is', rejected['event_count_note'])
        self.assertIn('A filtered event matches the requested step: no', rejected['event_count_note'])
        self.assertFalse(rejected['filtered_event_matches_requested_step'])
        self.assertIsInstance(rejected['legal_event_count'], int)
        self.assertIsInstance(rejected['filtered_event_count'], int)
        options = rejected['continuation_options']
        self.assertTrue(options)
        self.assertEqual(options[0]['adds'], 'main_chain')
        self.assertTrue(options[0]['materialized_atom_maps'])
        self.assertTrue(all(row['adds'] in ('main_chain', 'side_group') for row in options))
        self.assertNotIn('activation', {row['adds'] for row in options})
        grown = check_step(ledger, {'event_id': options[0]['event_id']})
        self.assertEqual(grown['status'], 'accepted')
        self.assertFalse(grown['chemical_step'])
        _token, after = _polymer(ledger)
        added = set(after.graph) - set(before.graph)
        self.assertTrue(added)
        self.assertFalse(_methyl_cap(after, added))

    def test_auto_materialize_finds_the_three_builtin_steps(self):
        ledger = _ledger(range(1, 8))
        started = time.perf_counter()
        added = check_step(ledger, {**ADDITION, 'auto_materialize': True})
        self.assertLess(time.perf_counter() - started, 5)
        self.assertEqual(added['status'], 'accepted', added.get('reason_code'))
        self.assertEqual(added['event']['rule_id'], 'nucleophilic_carbonyl_addition')
        self.assertTrue(added['filtered_event_matches_requested_step'])
        self.assertIn('A filtered event matches the requested step: yes', added['event_count_note'])
        _token, ctx = _polymer(ledger)
        formed = next(row for row in added['event']['bond_changes'] if row['before'] == 0 and row['after'] == 1)
        weakened = next(row for row in added['event']['bond_changes'] if row['before'] == 2 and row['after'] == 1)
        carbonyl = (set(formed['atom_maps']) & set(weakened['atom_maps'])).pop()
        nucleophile = (set(formed['atom_maps']) - {carbonyl}).pop()
        carbonyl_oxygen = (set(weakened['atom_maps']) - {carbonyl}).pop()
        alkoxy = next(atom for atom in ctx.graph.neighbors(carbonyl)
                      if atom not in (nucleophile, carbonyl_oxygen) and ctx.graph.nodes[atom]['element'] == 'O')
        hydrogen = next(atom for atom in ctx.graph.neighbors(nucleophile)
                        if ctx.graph.nodes[atom]['element'] == 'H')
        proton = check_step(ledger, {'photons': 0, 'bond_changes': [
            {'atom_maps': [nucleophile, hydrogen], 'before': 1, 'after': 0},
            {'atom_maps': [alkoxy, hydrogen], 'before': 0, 'after': 1},
        ]})
        self.assertEqual(proton['status'], 'accepted', proton.get('reason_code'))
        self.assertEqual(proton['event']['rule_id'], 'proton_transfer_hetero')
        eliminated = check_step(ledger, {'photons': 0, 'bond_changes': [
            {'atom_maps': [carbonyl, carbonyl_oxygen], 'before': 1, 'after': 2},
            {'atom_maps': [carbonyl, alkoxy], 'before': 1, 'after': 0},
        ]})
        self.assertEqual(eliminated['status'], 'accepted', eliminated.get('reason_code'))
        self.assertEqual(eliminated['event']['rule_id'], 'carbonyl_forming_elimination')

    def test_a_later_activation_keeps_materialized_chain_atoms(self):
        ledger = _ledger(range(1, 8))
        rejected = check_step(ledger, ADDITION)
        main = next(row for row in rejected['continuation_options'] if row['adds'] == 'main_chain')
        grown = check_step(ledger, {'event_id': main['event_id']})
        self.assertEqual(grown['status'], 'accepted')
        token, ctx = _polymer(ledger)
        kept = set(ctx.graph)
        self.assertTrue(main['materialized_atom_maps'])
        self.assertTrue(set(main['materialized_atom_maps']) <= kept)
        copy = ledger['network'].context(token)
        external = next(iter(copy.instances))
        spec = copy.provider.resolve(external)
        port_id, _local = next(iter(spec['connections'].items()))
        copy.open_ports[port_id] = {'id': port_id, 'anchor_map': 7, 'external_id': external,
                                    'bond_order': 1, 'status': 'open'}
        again = copy.materialize({7}, radius=0)
        self.assertEqual(again['status'], 'ready', again.get('reason'))
        self.assertTrue(kept <= set(again['context'].graph))

    def test_lock_conditions_is_an_accepted_ignored_field(self):
        from jsonschema import validate
        from polymer_mechanism_agent.session import tool_definitions
        spec = next(tool['function'] for tool in tool_definitions({'language': 'en'})
                    if tool['function']['name'] == 'build_search_task')
        validate({'material': None, 'target_smiles': 'C', 'photons': 0, 'reactants': [],
                  'research_scope': 'other', 'lock_conditions': True}, spec['parameters'])
        self.assertIn('ignored', spec['parameters']['properties']['lock_conditions']['description'])
