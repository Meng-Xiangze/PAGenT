"""Hydroxyl-terminated PLLA backbiting needs the main-chain window, not a methyl cap."""
import tempfile
import time
import unittest
from pathlib import Path

import networkx as nx
from rdkit import Chem
from rdkit.Chem import rdCIPLabeler

from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider, graph_from_mol, serialize_provider
from polymer_mechanism_agent.session import execute
from polymer_mechanism_agent.step_check import check_step, open_ledger, replay, _mol
from polymer_mechanism_agent.store import read


TETRAMER = ('[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[O:6][C@@H:7]([CH3:8])'
            '[C:9](=[O:10])[O:11][C@@H:12]([CH3:13])[C:14](=[O:15])[O:16]'
            '[C@@H:17]([CH3:18])[C:19](=[O:20])[OH:21]')
PENTAMER = ('[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[O:6][C@@H:7]([CH3:8])'
            '[C:9](=[O:10])[O:11][C@@H:12]([CH3:13])[C:14](=[O:15])[O:16]'
            '[C@@H:17]([CH3:18])[C:19](=[O:20])[O:21][C@@H:22]([CH3:23])'
            '[C:24](=[O:25])[OH:26]')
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

    def test_explicit_pentamer_backbite_releases_ss_lactide(self):
        """The planner path: define the finite pentamer, build the task, verify the three steps.

        The active set omits the C2 methyl. That atom is still part of the molecule,
        so the window must keep it and its stereo, and auto_materialize must accept
        O1 attacking the C9 carbonyl.
        """
        root = Path(tempfile.mkdtemp())
        state = {'language': 'en'}
        defined = execute(root, state, 'define_explicit_context', {
            'name': 'hydroxyl PLLA', 'mapped_smiles': PENTAMER,
            'active_atom_maps': [n for n in range(1, 27) if n != 3], 'assumptions': [],
        }, 'define')
        self.assertEqual(defined['status'], 'structure_ready')
        self.assertEqual(defined['external_components'], [])
        built = execute(root, state, 'build_search_task', {
            'material': 'EXPLICIT_CONTEXT', 'target_smiles': LACTIDE, 'target_scope': 'molecule',
            'reactants': [], 'thermal': True, 'photons': 0, 'enable_ionic': True,
            'gas_phase_pyrolysis': True, 'research_scope': 'other',
        }, 'build')
        self.assertTrue(built['validated'], built.get('message'))
        window = built['initial_state']['species'][0]['smiles']
        self.assertNotIn('*', window)
        self.assertIn('C[C@H](O)', window)
        added = execute(root, state, 'verify_step', {**ADDITION, 'auto_materialize': True}, 'add')
        self.assertEqual(added['status'], 'accepted', added.get('reason_code'))
        self.assertEqual(added['event']['rule_id'], 'nucleophilic_carbonyl_addition')
        self.assertNotIn('*', added['reaction_view']['before'][0])
        ledger = open_ledger(read(state['job_path']))
        replay(ledger, state['verified_signatures'])
        token = ledger['session']['nodes'][ledger['node_id']]['tokens'][0]
        mol = _mol(ledger['network'], token)
        atoms = {atom.GetAtomMapNum(): atom for atom in mol.GetAtoms()}
        def neighbors(number):
            return [(other.GetAtomMapNum(), other.GetSymbol())
                    for other in atoms[number].GetNeighbors()]
        formed = next(row for row in added['event']['bond_changes'] if row['before'] == 0 and row['after'] == 1)
        weakened = next(row for row in added['event']['bond_changes'] if row['before'] == 2 and row['after'] == 1)
        carbonyl = (set(formed['atom_maps']) & set(weakened['atom_maps'])).pop()
        nucleophile = (set(formed['atom_maps']) - {carbonyl}).pop()
        carbonyl_oxygen = (set(weakened['atom_maps']) - {carbonyl}).pop()
        alkoxy = next(number for number, element in neighbors(carbonyl)
                      if element == 'O' and number not in (nucleophile, carbonyl_oxygen))
        hydrogen = next(number for number, element in neighbors(nucleophile) if element == 'H')
        proton = execute(root, state, 'verify_step', {'photons': 0, 'bond_changes': [
            {'atom_maps': [nucleophile, hydrogen], 'before': 1, 'after': 0},
            {'atom_maps': [alkoxy, hydrogen], 'before': 0, 'after': 1},
        ]}, 'proton')
        self.assertEqual(proton['status'], 'accepted', proton.get('reason_code'))
        self.assertEqual(proton['event']['rule_id'], 'proton_transfer_hetero')
        eliminated = execute(root, state, 'verify_step', {'photons': 0, 'bond_changes': [
            {'atom_maps': [carbonyl, carbonyl_oxygen], 'before': 1, 'after': 2},
            {'atom_maps': [carbonyl, alkoxy], 'before': 1, 'after': 0},
        ]}, 'elim')
        self.assertEqual(eliminated['status'], 'accepted', eliminated.get('reason_code'))
        self.assertEqual(eliminated['event']['rule_id'], 'carbonyl_forming_elimination')
        self.assertTrue(eliminated['target_reached'], eliminated.get('reaction_view'))
        lactide = next(smiles for smiles in eliminated['reaction_view']['after'] if '1' in smiles and 'OC' in smiles)
        mol = Chem.MolFromSmiles(lactide)
        rdCIPLabeler.AssignCIPLabels(mol)
        self.assertEqual(sorted(atom.GetProp('_CIPCode') for atom in mol.GetAtoms()
                                if atom.HasProp('_CIPCode')), ['S', 'S'])

    def test_hydroxyl_end_repeat_releases_ss_lactide(self):
        """Planner path: define PLLA with a hydroxyl end, then the three built-in steps."""
        root = Path(tempfile.mkdtemp())
        state = {'language': 'en'}
        defined = execute(root, state, 'define_material', {
            'name': 'hydroxyl PLLA', 'repeat_smiles': '[*:1]O[C@@H](C)C(=O)[*:2]',
            'topology': 'linear', 'description': 'hydroxyl-terminated PLLA',
            'assumptions': [], 'clarification': None,
            'end_groups': [{'port': 1, 'cap': 'H'}],
        }, 'define')
        self.assertEqual(defined['status'], 'structure_ready')
        self.assertEqual(defined['end_groups'], [{'port': 1, 'cap': 'H'}])
        built = execute(root, state, 'build_search_task', {
            'material': 'CUSTOM', 'target_smiles': LACTIDE, 'target_scope': 'molecule',
            'reactants': [], 'thermal': True, 'photons': 0, 'enable_ionic': True,
            'gas_phase_pyrolysis': True, 'research_scope': 'other',
        }, 'build')
        self.assertTrue(built['validated'], built.get('message'))
        window = built['initial_state']['species'][0]['smiles']
        self.assertIn('*', window)
        self.assertNotIn('COC(=O)', window)
        ledger = open_ledger(read(state['job_path']))
        token = next(item for item in ledger['session']['nodes'][ledger['node_id']]['tokens'] if item.startswith('C|'))
        mol = _mol(ledger['network'], token)
        hydroxyl = next(atom.GetAtomMapNum() for atom in mol.GetAtoms()
                        if atom.GetSymbol() == 'O' and any(n.GetSymbol() == 'H' for n in atom.GetNeighbors())
                        and not any(n.GetSymbol() == 'C' and mol.GetBondBetweenAtoms(atom.GetIdx(), n.GetIdx()).GetBondTypeAsDouble() == 2
                                    for n in atom.GetNeighbors()))
        carbonyls = [atom for atom in mol.GetAtoms() if atom.GetSymbol() == 'C' and any(
            bond.GetBondTypeAsDouble() == 2 and bond.GetOtherAtom(atom).GetSymbol() == 'O' for bond in atom.GetBonds())]
        hydroxyl_atom = next(atom for atom in mol.GetAtoms() if atom.GetAtomMapNum() == hydroxyl)
        carbonyl = min((atom for atom in carbonyls if len(Chem.GetShortestPath(mol, hydroxyl_atom.GetIdx(), atom.GetIdx())) >= 5),
                       key=lambda atom: len(Chem.GetShortestPath(mol, hydroxyl_atom.GetIdx(), atom.GetIdx())))
        oxo = next(bond.GetOtherAtom(carbonyl).GetAtomMapNum() for bond in carbonyl.GetBonds()
                   if bond.GetBondTypeAsDouble() == 2)
        added = execute(root, state, 'verify_step', {
            'family': 'nucleophilic carbonyl addition', 'photons': 0, 'auto_materialize': True,
            'bond_changes': [
                {'atom_maps': [hydroxyl, carbonyl.GetAtomMapNum()], 'before': 0, 'after': 1},
                {'atom_maps': [carbonyl.GetAtomMapNum(), oxo], 'before': 2, 'after': 1},
            ]}, 'add')
        self.assertEqual(added['status'], 'accepted', added.get('reason_code'))
        self.assertEqual(added['event']['rule_id'], 'nucleophilic_carbonyl_addition')
        self.assertTrue(any('zwitterionic' in note for note in added['notes']))
        self.assertTrue(any('rule_id' in note and 'family' in note for note in added['notes']))
        replay(ledger, state['verified_signatures'])
        mol = _mol(ledger['network'], ledger['session']['nodes'][ledger['node_id']]['tokens'][0])
        atoms = {atom.GetAtomMapNum(): atom for atom in mol.GetAtoms()}
        nucleophile, carbonyl_map, carbonyl_oxygen = hydroxyl, carbonyl.GetAtomMapNum(), oxo
        alkoxy = next(other.GetAtomMapNum() for other in atoms[carbonyl_map].GetNeighbors()
                      if other.GetSymbol() == 'O' and other.GetAtomMapNum() not in (nucleophile, carbonyl_oxygen))
        hydrogen = next(other.GetAtomMapNum() for other in atoms[nucleophile].GetNeighbors() if other.GetSymbol() == 'H')
        proton = execute(root, state, 'verify_step', {'photons': 0, 'bond_changes': [
            {'atom_maps': [nucleophile, hydrogen], 'before': 1, 'after': 0},
            {'atom_maps': [alkoxy, hydrogen], 'before': 0, 'after': 1},
        ]}, 'proton')
        self.assertEqual(proton['status'], 'accepted', proton.get('reason_code'))
        self.assertEqual(proton['event']['rule_id'], 'proton_transfer_hetero')
        eliminated = execute(root, state, 'verify_step', {'photons': 0, 'bond_changes': [
            {'atom_maps': [carbonyl_map, carbonyl_oxygen], 'before': 1, 'after': 2},
            {'atom_maps': [carbonyl_map, alkoxy], 'before': 1, 'after': 0},
        ]}, 'elim')
        self.assertEqual(eliminated['status'], 'accepted', eliminated.get('reason_code'))
        self.assertEqual(eliminated['event']['rule_id'], 'carbonyl_forming_elimination')
        self.assertTrue(eliminated['target_reached'])
        after = eliminated['reaction_view']['after']
        lactide = next(smiles for smiles in after if '1' in smiles and 'OC' in smiles)
        labeled = Chem.MolFromSmiles(lactide)
        rdCIPLabeler.AssignCIPLabels(labeled)
        self.assertEqual(sorted(atom.GetProp('_CIPCode') for atom in labeled.GetAtoms() if atom.HasProp('_CIPCode')), ['S', 'S'])
        chain = next(smiles for smiles in after if '*' in smiles)
        self.assertIn('O', chain)
        self.assertNotIn('COC(=O)', chain)
        self.assertTrue(any('new chain end' in note for note in eliminated['notes']))

    def test_leaving_ester_oxygen_port_offers_main_chain(self):
        ledger = _ledger([1, 2, 4, 5, 6, 7, 9, 10, 11])
        _token, ctx = _polymer(ledger)
        self.assertIn(11, {port['anchor_map'] for port in ctx.open_ports.values()})
        rejected = check_step(ledger, ADDITION)
        self.assertEqual(rejected['reason_code'], 'window_insufficient')
        self.assertTrue(rejected['continuation_options'])
        self.assertEqual(rejected['continuation_options'][0]['adds'], 'main_chain')
        self.assertTrue(rejected['continuation_options'][0]['materialized_atom_maps'])
        grown = check_step(ledger, {'event_id': rejected['continuation_options'][0]['event_id']})
        self.assertEqual(grown['status'], 'accepted')
        _token, after = _polymer(ledger)
        self.assertTrue(set(rejected['continuation_options'][0]['materialized_atom_maps']) <= set(after.graph))
        self.assertFalse(_methyl_cap(after, set(after.graph) - set(ctx.graph)))

    def test_lock_conditions_is_an_accepted_ignored_field(self):
        from jsonschema import validate
        from polymer_mechanism_agent.session import tool_definitions
        spec = next(tool['function'] for tool in tool_definitions({'language': 'en'})
                    if tool['function']['name'] == 'build_search_task')
        validate({'material': None, 'target_smiles': 'C', 'photons': 0, 'reactants': [],
                  'research_scope': 'other', 'lock_conditions': True}, spec['parameters'])
        self.assertIn('ignored', spec['parameters']['properties']['lock_conditions']['description'])
