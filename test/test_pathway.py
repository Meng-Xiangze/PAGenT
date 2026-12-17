"""Exercise the real research loop offline with small, unrelated structures."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_session import START, CHECK, DECIDE, CONFIRM, simulate, snapshot, ui
from polymer_mechanism_agent import endpoints, pathway, session


def start(smiles, **target):
    return START[0], dict(START[1], name='Input', mapped_smiles=smiles, endpoint=target or None)


def relay():
    return 'check_steps', dict(rule_id='primitive.polar_3center_relay',
                               atom_roles=dict(a=1, b='H@2', c=2))


class PathTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, dict(POLYMER_UI_DATA=tmp.name,
                                          POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')))
        env.start()
        self.addCleanup(env.stop)

    def test_unrelated_cleavage_cannot_release_report(self):
        target = {'cleaved': ['[C:1](=O)[O:2]']}
        result, state, _ = simulate(self.root / 'wrong', [
            start('C(=O)OC', **target), CHECK, DECIDE, CONFIRM])
        self.assertEqual(result['status'], 'needs_attention')
        self.assertNotIn('report', state)
        self.assertTrue(state['messages'][-1]['internal'])
        self.assertFalse(ui.session_info(state)['confirmed'])
        self.assertEqual(state['journal']['wrong4']['result']['missing'], ['cleaved [C:1](=O)[O:2]'])
        self.assertEqual(endpoints.missing(state, {'cleaved': ['C(=O)[O:1][C:2]']}), [])

    def test_change_in_order_or_charge_is_not_cleavage(self):
        def pool(order, charge):
            atoms = [dict(number=n, element='C', formal_charge=charge) for n in (1, 2)]
            return {'molecules': [dict(atoms=atoms, bonds=[dict(atoms=[1, 2], order=order)])]}
        for final in (pool(2, 0), pool(1, 1), pool(1, 0)):
            state = dict(exploration_log=[dict(kind='step', pool_before=pool(1, 0))], material_pool=final)
            self.assertTrue(endpoints.missing(state, {'cleaved': ['[C;+0:1]-[C;+0:2]']}))

    def test_ring_path_is_one_cycle_not_a_branch_or_two_linked_rings(self):
        from rdkit import Chem
        query = endpoints._query({'ring_size': 5, 'path': 'C=N'})
        for smiles, expected in [('C1=NCCC1', True), ('N=C1CCCC1', False), ('C1=NCCCC1', False),
                                 ('C1CCC[N+]1=C1CCCC1', False)]:
            with self.subTest(smiles=smiles):
                self.assertEqual(Chem.MolFromSmiles(smiles).HasSubstructMatch(query), expected)
        for size, path in [(4, 'CCCCO'), (6, 'C(C)N'), (5, 'C.N'), (6, 'C1CC1')]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                endpoints.validate({'chain': [dict(ring_size=size, path=path, from_groups=[])]})

    def test_new_ring_must_still_be_on_the_chain(self):
        goal = dict(ring_size=4, path='C-O', from_groups=['[O]', 'CC'])
        close = ('check_steps', dict(rule_id='primitive.homolysis_recombination',
                                     atom_roles=dict(a=1, b=4)))
        for smiles, ok in [('*[CH]CC[O]', True), ('[CH2]CC[O]', False)]:
            with self.subTest(smiles=smiles):
                result, state, _ = simulate(self.root / str(ok), [
                    start(smiles, chain=[goal]), close, DECIDE, CONFIRM])
                self.assertEqual(result['status'], 'reported' if ok else 'needs_attention')
                self.assertFalse(endpoints.missing(state, {'formed': [goal]}))
                self.assertTrue(endpoints.missing(state, {'formed': [dict(goal, ring_size=5)]}))

    def test_origin_is_the_reacting_group_not_a_spectator_or_another_product(self):
        goal = dict(path='C-O', ring_size=4, from_groups=['O', 'CC'])
        close = ('check_steps', dict(rule_id='primitive.homolysis_recombination',
                                     atom_roles=dict(a=1, b=4)))
        _, state, _ = simulate(self.root / 'origin', [
            start('*[CH]CC[O].N', chain=[goal]), close, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        self.assertTrue(endpoints.missing(state, {'chain': [dict(goal, from_groups=['N', 'CC'])]}))
        with self.assertRaises(ValueError):
            endpoints.validate({'chain': [dict(goal, from_groups=['C.O'])]})
        with self.assertRaises(ValueError):
            session._resolve_call(state, 'define_structure', dict(START[1], endpoint={
                'chain': [dict(path='C-O', from_groups=['N'])]}))

    def test_graph_caption_is_shared_by_confirmation_and_panel(self):
        result, state, calls = simulate(self.root / 'good', [
            start('[*]CCOCC[*]', cleaved=['[O:1]-[C:2]']), CHECK, DECIDE, CONFIRM])
        self.assertTrue(result['endpoint_verified'])
        self.assertTrue(ui.session_info(state)['endpoint_verified'])
        state['step_summaries'] = {'1': dict(step_call_id='good3', title='Wrong', summary='Lost CO2')}
        title = snapshot(calls[-1])['path']['steps'][0]
        panel, = ui.archived_steps(state)
        self.assertIn('Break O3–C4', panel['summary'])
        self.assertIn('unpaired', panel['summary'])
        self.assertEqual(panel['summary'], title['summary'])
        self.assertEqual(panel['title'], title['title'])
        self.assertNotEqual(panel['title'], 'Wrong')
        session.execute(self.root, state, 'withdraw_steps', {'k': 1}, 'undo')
        self.assertFalse(pathway.confirmed(state))
        self.assertEqual(ui.archived_steps(state), [])
        from polymer_pathway_ui.server import attach_tool_io
        event, = attach_tool_io([dict(kind='tool_end', call_id='good3')], state['journal'])
        self.assertTrue(event['result']['step_withdrawn'])

    def test_added_species_and_expansion_are_inputs(self):
        add = ('supplement_pool', dict(kind='another_allowed_molecule', mapped_smiles='O'))
        expand = ('expand_chain', dict(at='s1', segment_smiles='[*]C=C'))
        result, state, _ = simulate(self.root / 'extra', [
            start('[*]CCOCC', free=['O'], formed=['C=C']), CHECK, DECIDE, add, expand, CONFIRM])
        self.assertEqual(result['status'], 'needs_attention')
        self.assertEqual(state['journal']['extra5']['result']['status'], 'accepted')
        self.assertCountEqual(state['journal']['extra6']['result']['missing'], ['formed C=C', 'net release O'])

    def test_endpoint_must_be_explicit_and_cannot_be_erased(self):
        for i, goal in enumerate(({}, {'cleaved': ['CO']}, {'free': ['C.O']})):
            result, state, _ = simulate(self.root / str(i), [(START[0], dict(START[1], endpoint=goal))])
            self.assertEqual(result['status'], 'needs_attention')
            self.assertNotIn('report', state)
        args = dict(START[1])
        del args['endpoint']
        result, _, _ = simulate(self.root / 'missing', [(START[0], args)])
        self.assertEqual(result['status'], 'needs_attention')
        goal = dict(cleaved=['[C:1]-[C:2]'])
        _, state, _ = simulate(self.root / 'reset', [
            start('CC', **goal), ('withdraw_steps', dict(k=0)), START])
        self.assertEqual(state['journal']['reset3']['result']['reason_code'], 'endpoint_changed')
        self.assertEqual(state['endpoint'], goal)

    def test_old_decision_cannot_commit_another_pending_step(self):
        stale = DECIDE[0], dict(DECIDE[1], check_id='bind2')
        result, state, _ = simulate(self.root / 'bind', [
            START, CHECK, ('withdraw_steps', dict(k=1)), CHECK, stale])
        self.assertEqual(result['status'], 'needs_attention')
        self.assertEqual(state['journal']['bind5']['result']['problems'][0]['code'], 'stale_check')
        self.assertEqual(state['pending_step']['call_id'], 'bind4')
        self.assertFalse(state['exploration_log'])

    def test_water_can_take_one_proton_but_hydronium_cannot_take_another(self):
        result, state, _ = simulate(self.root / 'water', [start('O.O'), relay(), DECIDE, CONFIRM])
        self.assertTrue(result['mechanism_confirmed'])
        self.assertIsNone(result['endpoint_verified'])
        self.assertIn('O1 charge 0→1', pathway.snapshot(state)['steps'][0]['summary'])
        _, state, _ = simulate(self.root / 'ions', [start('[OH3+].O'), relay(), DECIDE])
        self.assertEqual(state['journal']['ions2']['result']['status'], 'waiting_for_rearrangement_decision')
        step = state['journal']['ions3']['result']
        self.assertEqual(step['reason_code'], 'product_coordination_out_of_range')
        self.assertEqual(step['problems'][0]['actual']['after'], 4)
        self.assertEqual(step['pool'], state['journal']['ions1']['result']['pool'])
        self.assertFalse(state['exploration_log'])
        self.assertEqual(state['n'], 1)
