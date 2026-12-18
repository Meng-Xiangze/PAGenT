"""Local structure tests, independent of the historical benchmark and model."""
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_session import START, CHECK, DECIDE, CONFIRM, simulate, ui
from polymer_mechanism_agent import endpoints, pathway, session
from polymer_mechanism_agent import continuations as ct
from pagent_engine.material_pool import pool_from_store, pool_to_store
from rdkit import Chem

CUT = ('check_steps', dict(CHECK[1], atom_roles=dict(a=1, b=2)))
GOAL = 'C[O;D1]'
CELL = '[*:1]C([*:2])C([*:3])[*:4]'
LINKS = [dict(a='s1', b='s2', offset=[1, 0, 0]), dict(a='s3', b='s4', offset=[1, 0, 0])]


def start(smiles='*OCC*', goal=GOAL, repeat=True):
    args = dict(START[1], name='Input', mapped_smiles=smiles, endpoint={'chain': [goal]})
    if repeat:
        spec = dict(component=1, **({} if repeat is True else repeat))
        if 'connections' not in spec and 'junction' not in spec:
            unit = Chem.MolFromSmiles(spec.get('smiles', smiles))
            spec['junction'] = ct.junction_bond(unit) if len(ct._ports(unit)) == 2 else 'C-C'
        args['repeat_units'] = [spec]
    return START[0], args


def expand(piece):
    return 'expand_chain', dict(at='s1', mol_id='mol_2', insert='s1', segment_smiles='[*:1]' + piece)


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, dict(POLYMER_UI_DATA=tmp.name,
                                          POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')))
        env.start()
        self.addCleanup(env.stop)

    def run_path(self, name, initial, *extra, cut=CUT):
        _, state, _ = simulate(self.root / name, [initial, cut, DECIDE, *extra, CONFIRM])
        return state

    def test_off_window_atoms_can_prove_a_motif_but_cannot_react_or_be_released(self):
        state = self.run_path('declared', start())
        pool = deepcopy(state['material_pool'])
        self.assertEqual(pool_to_store(pool_from_store(pool)), pool)
        self.assertEqual(pool['max_assigned_atom_number'], 3)
        self.assertEqual(ui.session_info(state)['across_units'], ['chain ' + GOAL])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual([m['open_sites'][0]['boundary'] for m in pool['molecules']], ['1:s1', '1:s2'])
        goals = dict(formed=[GOAL, 'CC'], free=['CCO'], same=True,
                     cleaved=['C[O:1][C:2]C', '[O:1][C:2]CO'])
        check = endpoints.assess(state, goals)
        self.assertEqual(check['across_units'], ['cleaved C[O:1][C:2]C', 'cleaved [O:1][C:2]CO',
                                                 'formed ' + GOAL])
        self.assertEqual(check['missing'], ['formed CC', 'net release CCO', 'initial species restored'])
        self.assertEqual(state['material_pool'], pool)
        self.assertTrue(all(a['number'] > 0 for m in pool['molecules'] for a in m['atoms']))

    def test_random_sequence_requires_evidence_of_the_local_neighbour(self):
        unknown = self.run_path('unknown', start(repeat=False))
        self.assertNotIn('report', unknown)
        self.assertIsNone(pathway.last_check(unknown)['endpoint_verified'])
        self.assertEqual(ui.session_info(unknown)['unresolved'], ['chain ' + GOAL])
        self.assertEqual(endpoints.assess(unknown, dict(cleaved=['C[O:1][C:2]C']))['unresolved'],
                         ['cleaved C[O:1][C:2]C'])
        self.assertEqual(endpoints.assess(unknown, dict(chain=['C=[O;D1]']))['missing'], ['chain C=[O;D1]'])
        wrong = self.run_path('wrong', start(repeat=False), expand('N*'))
        self.assertEqual(pathway.last_check(wrong)['missing'], ['chain ' + GOAL])
        self.assertFalse(pathway.last_check(wrong)['endpoint_verified'])
        known = self.run_path('known', start('*COCC*', repeat=False),
                              cut=(CHECK[0], dict(CHECK[1], atom_roles=dict(a=2, b=3))))
        self.assertTrue(pathway.confirmed(known))
        self.assertFalse(pathway.last_check(known)['across_units'])
        self.assertNotIn('repeat_units', known['material_pool'])

    def grow_twice_and_restore(self, name, initial, grow):
        # Root undo must restore the actual committed input, not reject an
        # attempt to undo an expansion as if it were a chemical step.
        _, state, _ = simulate(self.root/name, [
            initial, *grow, CUT, DECIDE, ('withdraw_steps', dict(k=0)), *grow])
        results = [e['result'] for e in state['journal'].values()]
        self.assertEqual([e.get('status') for e in results], [
            'accepted', 'accepted', 'accepted', 'waiting_for_rearrangement_decision',
            'accepted', 'accepted', 'accepted', 'accepted'])
        self.assertEqual(results[0]['pool'], results[5]['pool'])
        self.assertEqual(results[2]['pool'], results[7]['pool'])
        return state

    def test_adjacent_double_bonds_survive_simultaneous_joins_and_drawing(self):
        from polymer_mechanism_agent.drawing_tools import _assemble

        def read(mol):
            ends = sorted(ct._ports(mol), key=ct._site)
            axis = Chem.GetShortestPath(mol, *(p.GetIdx() for p in ends))
            states = []
            for i, j in zip(axis, axis[1:]):
                b = mol.GetBondBetweenAtoms(i, j)
                if b.GetBondType() != Chem.BondType.DOUBLE:
                    continue
                left, right = b.GetStereoAtoms()
                self.assertIsNotNone(mol.GetBondBetweenAtoms(b.GetBeginAtomIdx(), left))
                self.assertIsNotNone(mol.GetBondBetweenAtoms(b.GetEndAtomIdx(), right))
                self.assertNotIn(left, (i, j))
                self.assertNotIn(right, (i, j))
                states.append(b.GetStereo())
            return states

        e, z = Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOZ
        for unit, expected in [('*/C=C/*', [e]), (r'*/C=C\*', [z]), (r'*/C=C\C=C\*', [z, e])]:
            tiled = ct._tile(unit, 5)
            self.assertEqual(read(tiled), expected * 5)
            Chem.AssignStereochemistry(tiled, cleanIt=True, force=True)
            self.assertEqual(read(tiled), expected * 5)
        units = [dict(repeat_smiles=x) for x in (r'[*:1]/C=C\[*:2]', '[*:1]/C=C/[*:2]')] * 2
        doc = _assemble({}, dict(units=units))
        self.assertEqual(read(Chem.MolFromMolBlock(doc['molfile'])), [z, e, z, e])

    def test_flanks_match_the_declared_double_bond_in_both_directions(self):
        parent = '*/C=C/*'
        for mismatch in (r'*/C=C\N/C=C/*', r'*/C=C/N/C=C\*', '*C=CN/C=C/*', r'*/C=C\C'):
            with self.subTest(mismatch=mismatch), self.assertRaises(ValueError):
                ct._align(Chem.MolFromSmiles(mismatch), parent, declared=True)
        tails = ct._align(Chem.MolFromSmiles('*/C=C/N/C=C/*'), parent, declared=True)
        self.assertEqual(len(tails), 2)
        for tail in tails:
            self.assertEqual([b.GetStereo() for b in Chem.MolFromSmiles(tail).GetBonds() if b.GetStereo()],
                             [Chem.BondStereo.STEREOE])

    def test_stereo_ports_keep_their_sides_through_growth_and_undo(self):
        for i, (unit, stereo) in enumerate([('*/C=C/*', Chem.BondStereo.STEREOE),
                                              (r'*/C=C\*', Chem.BondStereo.STEREOZ)]):
            for ports in (('s1','s2'),('s2','s1')):
                grow = [('expand_chain',dict(at=p)) for p in ports]
                state = self.grow_twice_and_restore(f'axis{i}{ports[0]}', start(unit), grow)
                molecule, = state['material_pool']['molecules']
                actual = endpoints.graph(molecule)
                self.assertEqual([b.GetStereo() for b in actual.GetBonds() if b.GetStereo()], [stereo]*3)
                self.assertEqual(len(molecule['atoms']), 6)
                self.assertEqual(len({a['number'] for a in molecule['atoms']}), 6)

    def test_double_bond_identity_tracks_local_edits_only(self):
        for i, (smiles, rule, roles, preserved) in enumerate([
                (r'F/C=C\CCO', CHECK[1]['rule_id'], dict(a=4,b=5), True),
                ('F/C=C/C.[H]', 'primitive.radical_3center_relay', dict(a=5,b=2,c=3), False)]):
            spec = START[0], dict(START[1],mapped_smiles=smiles,repeat_units=None)
            _, s, _ = simulate(self.root/f'change{i}', [spec, ('check_steps',
                dict(rule_id=rule,atom_roles=roles)), DECIDE, CONFIRM])
            self.assertTrue(pathway.confirmed(s))
            mol = next(m for m in s['material_pool']['molecules'] if any(a['number']==1 for a in m['atoms']))
            actual = endpoints.graph(mol)
            self.assertEqual(sum('double_stereo' in a for a in mol['atoms']), 2*int(preserved))
            if preserved:
                expected = Chem.MolFromSmiles(r'F/C=C\[CH2]')
                opposite = Chem.MolFromSmiles('F/C=C/[CH2]')
                self.assertEqual(endpoints._species(actual), endpoints._species(expected))
                self.assertNotEqual(endpoints._species(actual), endpoints._species(opposite))
                self.assertTrue(actual.HasSubstructMatch(expected, useChirality=True))
                self.assertFalse(actual.HasSubstructMatch(opposite, useChirality=True))

    def test_explicit_boundary_choice_matches_the_input(self):
        for i, (smiles, choice) in enumerate([('CC', []), ('*CC*', None), ('CC', 'omitted')]):
            args = dict(START[1], mapped_smiles=smiles, repeat_units=choice)
            if choice == 'omitted':
                del args['repeat_units']
            _, state, _ = simulate(self.root / f'extent{i}', [('define_structure', args)])
            self.assertNotIn('endpoint_source', state)
            self.assertIn('repeat_units', str(state['journal']))

    def test_independent_period_counts_exclude_the_window_caps_and_supplies(self):
        counts = dict(C=3, H=6, O=1)
        bad = start('*OCC*.CC', repeat=dict(expected_counts=counts))
        good = start('*OC(F)CC*.CC', repeat=dict(smiles='*OCCC*', expected_counts=counts))
        _, state, _ = simulate(self.root/'counts', [bad, good, ('expand_chain', dict(at='s1'))])
        first, second, grow = [e['result'] for e in state['journal'].values()]
        self.assertEqual(first['reason_code'], 'repeat_invalid')
        self.assertIn('2 C, declared 3', first['message'])
        self.assertEqual(second['status'], 'accepted', second)
        self.assertEqual(grow['status'], 'accepted', grow)
        self.assertEqual(state['material_pool']['repeat_units'][0]['element_counts'], counts)
        for i, (smiles, spec, expected) in enumerate([
                ('*N([H])C*', dict(expected_counts=dict(N=1)), dict(C=1,H=3,N=1)),
                (CELL, dict(connections=LINKS, expected_counts=dict(H=2)), dict(C=2,H=2))]):
            _, s, _ = simulate(self.root/f'count{i}', [start(smiles, repeat=spec)])
            self.assertEqual(s['material_pool']['repeat_units'][0]['element_counts'], expected)

    def test_junction_checks_the_parent_cut_without_blacklisting_any_element_pair(self):
        for i, (window, intended, actual) in enumerate([
                ('*OCCO*', 'C-O', 'O-O'), ('*NCCN*', 'C-N', 'N-N'), ('*CSC*', 'S-C', 'C-C')]):
            with self.subTest(window=window):
                wrong = start(window, repeat=dict(junction=intended))
                right = start(window, repeat=dict(junction=actual))
                _, s, _ = simulate(self.root / f'bond{i}', [wrong, right, ('expand_chain', dict(at='s1'))])
                first, second, grow = [e['result'] for e in s['journal'].values()]
                self.assertEqual(first['reason_code'], 'repeat_invalid')
                self.assertIn(actual, first['message'])
                self.assertEqual(second['status'], 'accepted')
                self.assertEqual(grow['status'], 'accepted')
                mol, = s['material_pool']['molecules']
                symbols = {a['number']: a['element'] for a in mol['atoms']}
                new = set(grow['added']['atoms'])
                joins = [sorted([symbols[i], symbols[j]]) for b in mol['bonds']
                         for i, j in [b['atoms']] if (i in new) != (j in new)]
                self.assertEqual(joins, [sorted(actual.split('-'))])

    def test_linker_overlap_keeps_both_window_atoms_but_never_joins_them(self):
        seed = start('*OCCO*', repeat=dict(smiles='*OCC*', junction='C-O'))
        _, s, _ = simulate(self.root / 'overlap', [seed, ('expand_chain', dict(at='s1')),
                                                    ('expand_chain', dict(at='s2'))])
        mol, = s['material_pool']['molecules']
        self.assertEqual(len(mol['atoms']), 10)
        self.assertFalse(endpoints.graph(mol).HasSubstructMatch(Chem.MolFromSmarts('O-O')))

    def test_period_cut_at_a_different_phase_does_not_join_the_written_ends(self):
        state = self.run_path('phase', start('*OCCO*', repeat=dict(smiles='*OCC*')))
        self.assertEqual(pathway.last_check(state)['across_units'], ['chain ' + GOAL])
        self.assertEqual(endpoints.assess(state, dict(chain=['O[O;D1]']))['missing'], ['chain O[O;D1]'])
        self.assertEqual(endpoints.assess(state, dict(chain=['OCCOCC[O;D1]']))['across_units'],
                         ['chain OCCOCC[O;D1]'])

    def test_reference_repeat_does_not_tile_a_local_charge_or_spin(self):
        for window, repeat in [('*CC[CH]CC*', '*CC*'), ('*C[NH2+]C*', '*CNC*')]:
            with self.subTest(window=window):
                state = {}
                def build(spec):
                    return session.execute(self.root, state, 'define_structure', start(window, repeat=spec)[1], 'start')
                self.assertEqual(build(True)['reason_code'], 'repeat_invalid')
                self.assertEqual(build(dict(smiles='*CO*'))['reason_code'], 'repeat_invalid')
                self.assertEqual(build(dict(smiles=repeat))['status'], 'accepted')
                for site in ('s1', 's2'):
                    result = session.execute(self.root, state, 'expand_chain', dict(at=site), site)
                    self.assertEqual(result['status'], 'accepted', result)
                mol, = state['material_pool']['molecules']
                active = [a for a in mol['atoms'] if a['formal_charge'] or a['unpaired_electrons']]
                self.assertEqual(len(active), 1)
                self.assertIn(active[0]['number'], [2, 3])

    def test_local_branches_remain_local_at_both_cuts_and_after_undo(self):
        for plain, modified, parent in [('*OCCO*', '*OC(F)CO*', '*OCC*'),
                                        ('*CCCC*', '*CC(=O)CC*', '*CC*'),
                                        ('*CCCC*', '*CC=CC*', '*CC*'),
                                        ('*CCCC*', '*CC#CC*', '*CC*'),
                                        ('*OCCCN*', '*OC=CCN*', '*OCCCN*'),
                                        ('*CCO*', '*CC(OO)O*', '*CCO*'),
                                        ('*CC(C)*', '*C(Cl)C(C)*', '*CC(C)*')]:
            with self.subTest(modified=modified):
                state = {'journal': {}}
                args = start(modified, repeat=dict(smiles=parent))[1]
                result = session.execute(self.root, state, 'define_structure', args, 'init')
                self.assertEqual(result['status'], 'accepted', result)
                initial = deepcopy(state['material_pool'])
                tails = initial['repeat_units'][0]['tails']
                self.assertEqual(tuple(tails.values()), ct._align(Chem.MolFromSmiles(plain), parent))
                mol, = initial['molecules']
                original = {a['number']: a for a in mol['atoms']}
                for site in ('s1', 's2'):
                    r = session.execute(self.root, state, 'expand_chain', dict(at=site), site)
                    self.assertEqual(r['status'], 'accepted', r)
                    state['journal'][site] = dict(result=r)
                final, = state['material_pool']['molecules']
                ids = {a['number'] for a in final['atoms']}
                # The pool also writes proton donors' H explicitly.
                new_heavy = [a for a in final['atoms'] if a['number'] not in original and a['element'] != 'H']
                self.assertEqual(len(new_heavy), 2 * Chem.MolFromSmiles(parent).GetNumHeavyAtoms())
                self.assertEqual(len(ids), len(final['atoms']))
                self.assertEqual([b for b in final['bonds'] if b['order'] != 1],
                                 [b for b in mol['bonds'] if b['order'] != 1])
                self.assertEqual({a['number']: a for a in final['atoms'] if a['number'] in original}, original)

        grow = 'expand_chain', dict(at='s1', mol_id='mol_2')
        state = self.run_path('local', start('*OC(F)C*', repeat=dict(smiles='*OCC*')),
                              grow, ('withdraw_steps', dict(k=1)), CUT, DECIDE, grow)
        self.assertTrue(pathway.confirmed(state))
        log = state['journal']
        self.assertEqual(log['local4']['result']['status'], 'accepted')
        self.assertEqual(log['local5']['result']['pool'], log['local1']['result']['pool'])
        self.assertEqual(log['local8']['result']['pool'], log['local4']['result']['pool'])

    def test_complete_flanks_allow_a_unique_nonperiodic_insert(self):
        for i, (window, parent, once) in enumerate([
                ('*CCNCC*', '*CC*', 'N'), ('*OCCP(=O)(O)OCC*', '*OCC*', 'P')]):
            for a, b in (('s1','s2'), ('s2','s1')):
                grow = [('expand_chain', dict(at=site)) for site in (a, b)]
                s = self.grow_twice_and_restore(f'insert{i}{a}', start(window, repeat=dict(smiles=parent)), grow)
                mol, = s['material_pool']['molecules']
                heavy = [x['element'] for x in mol['atoms'] if x['element'] != 'H']
                self.assertEqual(heavy.count(once), 1)
                self.assertEqual(len(heavy), Chem.MolFromSmiles(window).GetNumHeavyAtoms()
                                 + 2 * Chem.MolFromSmiles(parent).GetNumHeavyAtoms())
        for mismatch in ['*COCCCC*', '*CCCCOC*', '*C(C)ONCC*', '*C1CCCC1NCC*', '*[CH]CNCC*']:
            with self.subTest(mismatch=mismatch), self.assertRaises(ValueError):
                ct._align(Chem.MolFromSmiles(mismatch), '*CC*', declared=True)

    def test_only_an_explicit_parent_allows_internal_bond_order_changes(self):
        with self.assertRaises(ValueError):
            ct._align(Chem.MolFromSmiles('*CC=CC*'), '*CC*')
        for window, parent in [('*C=CCC*', '*CC*'), ('*C1CCC=C1C*', '*C1CCCC1C*'),
                               (r'*O/C=C\CN*', '*O/C=C/CN*'),
                               ('*O[C@H](F)CCN*', '*O[C@@H](F)CCN*')]:
            with self.subTest(window=window), self.assertRaises(ValueError):
                ct._align(Chem.MolFromSmiles(window), parent, declared=True)
        same = '*O/C=C/CN*'
        self.assertEqual(ct._align(Chem.MolFromSmiles(same), same, declared=True),
                         ct._align(Chem.MolFromSmiles(same), same))

    def test_a_local_branch_does_not_authorize_another_backbone_or_modified_extension(self):
        for window, parent in [('*CONC*', '*CC*'), ('*CC*', '*CC(C)*'), ('*C(O)*', '*CCO*'),
                               ('*C1CCC1*', '*CC*'), ('*CC*', '**C')]:
            with self.subTest(window=window, parent=parent), self.assertRaises(ValueError):
                ct._align(Chem.MolFromSmiles(window), parent, declared=True)
        with self.assertRaises(ValueError):
            ct._align(Chem.MolFromSmiles('*CC(Cl)C*'), '*CC*')
        with self.assertRaises(ValueError):
            ct._align(Chem.MolFromSmiles('[*:1]CC(Cl)C*'), '*CC*', entry=0)

    def test_reveal_from_saved_linear_phase_uses_the_same_neighbour_as_verification(self):
        state = self.run_path('automatic', start('*OCCO*', repeat=dict(smiles='*OCC*')))
        before = deepcopy(state['material_pool'])
        for mol in before['molecules']:
            site, = mol['open_sites']
            cid = mol['mol_id']
            result = session.execute(self.root, state, 'expand_chain', dict(at=site['site'], mol_id=cid), cid)
            self.assertEqual(result['status'], 'accepted', result)
            state['journal'][cid] = dict(result=result)
            self.assertEqual(len(result['added']['atoms']), 3)
        assessed = endpoints.assess(state, state['endpoint'])
        self.assertEqual([assessed[k] for k in ('missing', 'unresolved', 'across_units')], [[], [], []])
        self.assertTrue(all(row['matched'] for row in assessed['checks']))
        self.assertEqual(state['material_pool']['max_assigned_atom_number'], 10)
        self.assertFalse(pathway.confirmed(state))
        session.execute(self.root, state, 'withdraw_steps', dict(k=1), 'undo')
        self.assertEqual(state['material_pool']['max_assigned_atom_number'], 4)
        self.assertEqual(state['material_pool']['repeat_units'], before['repeat_units'])

    def test_expand_moves_only_the_correct_boundary_and_withdraw_restores_it(self):
        add = ('supplement_pool', dict(kind='another_chain', mapped_smiles='*CN*',
                                        repeat_units=[dict(component=1, junction='C-N')]))
        state = self.run_path('expand', start(), expand('OCC*'), expand('C*'), add)
        before = state['exploration_log'][0]['pool_before']
        self.assertEqual(state['journal']['expand4']['result']['reason_code'], 'repeat_invalid')
        self.assertEqual(state['journal']['expand5']['result']['status'], 'accepted')
        self.assertTrue(pathway.confirmed(state))
        self.assertFalse(pathway.last_check(state)['across_units'])
        pool = state['material_pool']
        self.assertEqual(pool['molecules'][0]['open_sites'][0]['boundary'], '1:s1')
        self.assertEqual(pool['molecules'][-1]['open_sites'][0]['boundary'], '2:s1')
        self.assertNotEqual(pool['repeat_units'][0]['tails']['s1'], before['repeat_units'][0]['tails']['s1'])
        session.execute(self.root, state, 'withdraw_steps', {'k': 1}, 'undo')
        self.assertFalse(pathway.confirmed(state))
        self.assertEqual(state['material_pool'], before)

    def test_network_keeps_shared_cell_and_stable_ports_through_scission(self):
        state = self.run_path('ladder', start(CELL, '[CH;D2]~[CH;D3]', dict(connections=LINKS)), expand('C*'))
        self.assertTrue(pathway.last_check(state)['across_units'])
        self.assertEqual(state['journal']['ladder4']['result']['reason_code'], 'repeat_invalid')
        pool = state['material_pool']
        self.assertEqual([s['boundary'] for s in pool['molecules'][1]['open_sites']], ['1:s3', '1:s4'])
        view = ct.contextual([(endpoints.graph(m), True) for m in pool['molecules']], pool['repeat_units'], 2)
        self.assertEqual(len(view), 1)
        self.assertEqual(sum(bool(a.GetAtomicNum()) for a in view[0][0].GetAtoms()), 6)
        self.assertEqual(len(Chem.GetMolFrags(view[0][0])), 1)

    def test_irregular_branch_uses_drawn_neighbours_only(self):
        state = self.run_path('branched', start(CELL, '[CH;D2]~[CH;D3]', repeat=False))
        self.assertEqual(pathway.last_check(state)['reason_code'], 'endpoint_context_unknown')
        self.assertNotIn('repeat_units', state['material_pool'])
        visible = self.run_path('explicit', start('*C(*)OCC*', GOAL, repeat=False),
                                cut=(CHECK[0], dict(CHECK[1], atom_roles=dict(a=2, b=3))))
        self.assertTrue(pathway.confirmed(visible))
        self.assertNotIn('repeat_units', visible['material_pool'])

    def test_drawing_port_labels_match_the_mapped_input(self):
        atoms = [dict(id=str(n), element=x, x=n, y=0) for n, x in enumerate('*C*C**')]
        bonds = [dict(a=str(a), b=str(b)) for a, b in [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5)]]
        pairs = [dict(a='0', b='2', offset=[1, 0, 0]), dict(a='4', b='5', offset=[0, 1, 0])]
        drawing = dict(version='pagent-drawing-v1', mode='periodic', atoms=atoms, bonds=bonds, connections=pairs)
        view = session.model_state(dict(language='en', drawing_document=drawing))['Visible canvas']
        self.assertEqual(view['connections'], pairs)
        mapped = view['repeat_units'][0]['connections']
        self.assertEqual(mapped, [dict(a='s1', b='s3', offset=[1, 0, 0]),
                                               dict(a='s5', b='s6', offset=[0, 1, 0])])
        setup = start(view['mapped_smiles'], repeat=dict(connections=mapped))
        _, state, _ = simulate(self.root / 'drawing', [setup])
        self.assertEqual(state['material_pool']['repeat_units'][0]['connections'], mapped)

    def test_network_two_routes_to_one_diagonal_cell(self):
        links = [LINKS[0], dict(LINKS[1], offset=[0, 1, 0])]
        unit = dict(smiles='[*:1]C([*:2])([*:3])[*:4]', connections=links)
        cells = {offset: mates for offset, _, mates in ct._network(unit, 3)}
        self.assertEqual(len(cells), 12)
        self.assertEqual(cells[1, 0, 0]['s3'][0], cells[0, 1, 0]['s1'][0])
        state = self.run_path('grid', start(CELL, '[CH;D2]~[CH;D3]~[CH;D3]', dict(connections=links)))
        self.assertTrue(pathway.last_check(state)['across_units'])
        with patch.object(ct, 'MAX_CONTEXT_ATOMS', 10):
            self.assertEqual(endpoints.assess(state, state['endpoint'])['unresolved'],
                             ['chain [CH;D2]~[CH;D3]~[CH;D3]'])

    def test_invalid_declarations_never_change_the_original_pool(self):
        bad = [start(repeat=dict(smiles='*NCC*')), start(CELL),
               start(CELL, repeat=dict(connections=LINKS[:1])),
               start(CELL, repeat=dict(connections=[LINKS[0], LINKS[0]])),
               start(CELL, repeat=dict(connections=[LINKS[0], dict(LINKS[1], offset=[0, 0, 0])])),
               start('[*:1]C([*:3])C([*:4])[*:2]', repeat=dict(connections=LINKS))]
        _, state, _ = simulate(self.root / 'invalid', [start()] + bad)
        for n in range(2, len(bad) + 2):
            self.assertEqual(state['journal']['invalid' + str(n)]['result']['reason_code'], 'repeat_invalid')
        self.assertEqual(state['material_pool']['max_assigned_atom_number'], 3)
        self.assertEqual(len(state['material_pool']['repeat_units']), 1)
