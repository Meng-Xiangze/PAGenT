"""Regression tests for input identity, query transcription and rule views. No case key."""
from copy import deepcopy
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from rdkit import Chem
from test_session import START, DECIDE, CONFIRM, simulate, snapshot
from polymer_mechanism_agent import continuations, endpoints, pathway, pool_step, session
from polymer_mechanism_agent.rule_cards import rule_card
from pagent_engine.rule_object import find_rule


def setup(smiles, repeat=None, **goal):
    return 'define_structure', dict(START[1], mapped_smiles=smiles, endpoint=goal or None,
                                    repeat_units=repeat if '*' in smiles else None)


def pair(a, b):
    return 'check_steps', dict(rule_id='primitive.homolysis_recombination', atom_roles=dict(a=a, b=b))


class InputContract(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, dict(POLYMER_UI_DATA=tmp.name,
                                         POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')))
        env.start()
        self.addCleanup(env.stop)

    def test_entire_input_is_parsed_or_nothing_is_replaced(self):
        formula = ' [H]Cl \t. N \n. [*:1]CO[*:2] '
        repeat = [dict(component=3, junction='C-O')]
        _, state, _ = simulate(self.root/'dots', [
            setup(formula, repeat), setup('C missing separator'), setup('C\nO'), setup('C . O invalid'),
            setup('*CO*', [dict(component=1, junction='C-O', smiles='*CO* . O')]),
            ('supplement_pool', dict(kind='another_allowed_molecule', mapped_smiles='N . O'))])
        initial, *bad = [e['result'] for e in state['journal'].values()]
        self.assertEqual(initial['written_smiles'], '[H]Cl.N.[*:1]CO[*:2]')
        self.assertEqual(initial['pool']['molecule_count'], 3)
        self.assertEqual(initial['pool']['molecules'][0]['atoms'][0]['element'], 'H')
        for result in bad:
            self.assertEqual(result['status'], 'rejected')
            self.assertEqual(result['pool'], initial['pool'])
        for goal in (dict(free=['C . O']), dict(cleaved=['[C:1]-[C:2] name'])):
            with self.assertRaises(ValueError):
                endpoints.validate(goal)

    def test_only_the_missing_input_clause_is_open_for_repair(self):
        cut, wrong, fix = '[C:1]-[O:2]', '[C:1]-[S:2]', '[C:1]-[N:2]'
        def ask(*cuts, product='C=C'):
            return setup('OCCN', cleaved=list(cuts), formed=[product])
        _, s, _ = simulate(self.root/'repair', [
            ask(cut, wrong), ask(cut), ask(fix, fix), ask(cut, fix, product='CN'),
            ask(cut, fix), ask(cut, wrong)])
        reject, *attempts, accepted, locked = [e['result'] for e in s['journal'].values()]
        self.assertEqual(reject['reason_code'], 'input_bond_missing')
        self.assertFalse(reject['pool_established'])
        self.assertEqual(reject['problems'][0]['field'], 'endpoint/cleaved/1/pattern')
        self.assertEqual(reject['problems'][0]['actual'], wrong)
        for result in [*attempts, locked]:
            self.assertEqual(result['reason_code'], 'endpoint_changed')
        self.assertEqual(accepted['status'], 'accepted')
        self.assertEqual(s['endpoint']['cleaved'], [cut, fix])
        self.assertNotIn('cleavage_draft', s)

    def test_initial_bond_can_be_in_an_unmodified_neighbour_or_a_later_copy(self):
        repeat = [dict(component=1, smiles='*C*', junction='C-C')]
        initial = setup('*C(F)*', repeat, cleaved=['[CH2:1]-[CH2:2]']*2 + ['[C:1]-[H:2]'])
        _, state, _ = simulate(self.root/'local', [initial])
        result = state['journal']['local1']['result']
        self.assertEqual(result['status'], 'accepted')
        self.assertNotIn('unresolved_cleavages', result)
        self.assertEqual(result['pool']['max_assigned_atom_number'], 2)
        self.assertEqual(state['exploration_log'], [])
        # No wildcard can treat a continuation marker as an actual atom.
        _, state, _ = simulate(self.root/'stub', [setup('C*', [], cleaved=['[C:1]-[*:2]'])])
        self.assertEqual(state['journal']['stub1']['result']['unresolved_cleavages'], [1])

    def test_repair_can_correct_the_material_but_not_requote_a_different_request(self):
        def draw(smiles, clause):
            return setup(smiles, cleaved=[dict(pattern='[C:1]-[N:2]', quote=clause)])
        _, s, _ = simulate(self.root/'quote', [draw('CC', 'first'), draw('CN', 'second'), draw('CN', 'first')],
                           question='first and second', raw_targets=True)
        self.assertEqual(s['journal']['quote2']['result']['reason_code'], 'endpoint_changed')
        self.assertEqual(s['journal']['quote3']['result']['status'], 'accepted')
        self.assertEqual(s['endpoint_quotes']['cleaved'], ['first'])

    def test_moved_h_can_change_explicit_degree_without_changing_the_source(self):
        initial = setup('[OH].C', cleaved=['[C;D1:1]-[H:2]'])
        move = 'check_steps', dict(rule_id='primitive.radical_3center_relay',
                                   atom_roles=dict(a=1, b='H@2', c=2))
        _, state, _ = simulate(self.root/'degree', [initial, move, DECIDE, CONFIRM])
        self.assertEqual(state['journal']['degree1']['result']['unresolved_cleavages'], [1])
        self.assertEqual(endpoints.recheck_inputs(state), dict(missing=[], unresolved=[]))
        self.assertTrue(pathway.confirmed(state))

    def test_unresolved_inputs_follow_expansion_supplies_and_undo_only(self):
        initial = setup('C*.[Cl].[Cl]', [], cleaved=['[C:1]-[O:2]', '[N:1]-[H:2]', '[Cl:1]-[Cl:2]'])
        _, state, calls = simulate(self.root/'extend', [
            initial, pair(2, 3), DECIDE, ('expand_chain', dict(at='s1', segment_smiles='[*:1]O*', insert='s1')),
            ('supplement_pool', dict(kind='another_allowed_molecule', mapped_smiles='N')),
            ('withdraw_steps', dict(k=1))])
        current = [snapshot(m)['initial_input']['cleaved']['unresolved'] for m in calls[1:]]
        self.assertEqual(state['journal']['extend4']['result']['status'], 'accepted')
        self.assertEqual(current, [[1, 2, 3]]*3 + [[2, 3], [3], [1, 2, 3]])
        self.assertEqual(state['exploration_log'], [])

    def test_a_context_limit_is_not_evidence_of_absence(self):
        with patch.object(continuations, 'MAX_CONTEXT_ATOMS', 1):
            _, s, _ = simulate(self.root/'bounded', [setup('*CN*', [dict(component=1, junction='N-C')],
                                                          cleaved=['C[N:1][C:2]'])])
        self.assertEqual(s['journal']['bounded1']['result']['unresolved_cleavages'], [1])

    def test_two_legal_directions_require_a_choice_and_commit_exactly_that_choice(self):
        check, args = pair(1, 2)
        start = setup('[CH2][CH2]')
        for direction, order in [('forward', 0), ('reverse', 2)]:
            with self.subTest(direction=direction):
                _, state, _ = simulate(self.root / direction, [
                    start, (check, args), (check, dict(args, direction=direction)), DECIDE, CONFIRM])
                initial, conflict, preview, commit, _ = [e['result'] for e in state['journal'].values()]
                self.assertEqual(conflict['reason_code'], 'ambiguous_direction')
                self.assertEqual(conflict['problems'][0]['expected'], ['forward', 'reverse'])
                self.assertEqual(initial['pool'], conflict['pool'])
                self.assertNotIn('check_id', conflict)
                self.assertEqual(preview['direction'], direction)
                self.assertEqual(commit['direction'], direction)
                self.assertEqual(preview['after'], commit['after'])
                self.assertEqual(state['exploration_log'][-1]['direction'], direction)
                bonds = [b['order'] for m in commit['after']['molecules'] for b in m['bonds']]
                self.assertEqual(bonds, [order] if order else [])

    def test_direction_is_inferred_only_when_omitted(self):
        check, args = pair(1, 2)
        _, state, _ = simulate(self.root / 'inferred', [
            setup('[CH3].[CH3]'), (check, dict(args, direction='forward')), (check, args), DECIDE,
            ('withdraw_steps', {'k': 1}), (check, dict(args, direction='reverse')), DECIDE, CONFIRM])
        results = [e['result'] for e in state['journal'].values()]
        self.assertEqual(results[1]['reason_code'], 'rule_not_applicable')
        self.assertEqual(results[2]['direction'], 'reverse')
        self.assertEqual(results[4]['withdrawn_steps'][0]['direction'], 'reverse')
        self.assertEqual(results[3]['after'], results[6]['after'])

    def test_irreversible_rule_cannot_run_backwards(self):
        rule = dict(rule_id='primitive.single_electron_transfer',
                    atom_roles={'donor': 1, 'acceptor': 2}, direction='reverse')
        _, state, _ = simulate(self.root / 'oneway', [setup('N.O'), ('check_steps', rule)])
        result = state['journal']['oneway2']['result']
        self.assertEqual(result['reason_code'], 'invalid_direction')
        self.assertEqual(result['problems'][0]['expected'], ['forward'])
        self.assertNotIn('pending_step', state)

    def test_builtin_cards_follow_edits_only(self):
        from pagent_engine.rule_object import load_library
        entries = load_library()['entries']
        self.assertEqual(len(entries), 10)
        for item in entries:
            data = {k: item[k] for k in ('rule_id', 'atom_roles', 'structural_edits')}
            actual = rule_card(item, 'en')
            self.assertEqual(actual, rule_card(data))
            self.assertEqual(actual, rule_card(dict(item, display={}, model_description='private prose')))
            self.assertEqual(set(actual) - {'rule_id', 'atom_roles', 'bond_deltas', 'charge_deltas',
                                             'unpaired_deltas', 'primitive', 'reversible'}, set())
            for src, key in [('charges', 'charge_deltas'), ('radicals', 'unpaired_deltas')]:
                edits = item['structural_edits'].get(src, [])
                self.assertEqual(actual.get(key, {}), {e['role']: e['shift'] for e in edits})

    def test_draft_correction_then_no_replacement_even_after_withdrawal(self):
        parent = [dict(component=1, junction='C-C')]
        first = setup('*[C]C*', parent)
        correct = setup('*CC*', parent)
        different = setup('*C(C)C*', [])
        _, state, _ = simulate(self.root / 'lock', [
            first, correct, ('expand_chain', dict(at='s2')), pair(1, 2), DECIDE,
            different, ('withdraw_steps', dict(k=1)), different,
            ('withdraw_steps', dict(k=0)), different, ('expand_chain', dict(at='s2'))])
        results = [e['result'] for e in state['journal'].values()]
        self.assertEqual(results[1]['status'], 'accepted')
        self.assertEqual(results[4]['status'], 'accepted')
        for index in (5, 7, 9):
            self.assertEqual(results[index]['reason_code'], 'initial_pool_locked')
        self.assertEqual(results[8]['pool'], results[1]['pool'])
        self.assertEqual(results[10]['pool'], results[2]['pool'])
        state['exploration_handed_back'] = True
        self.assertEqual(session.execute(self.root, state, *different, 'fresh')['status'], 'accepted')
        self.assertFalse(state.get('input_committed'))

    def test_terminal_alignment_and_real_expansion(self):
        parent = [dict(component=1, junction='C-O', smiles='*OCC*')]
        for k, window in enumerate(('NCCO*', '*OCCN', 'NCOC*')):
            init = setup(window, parent)
            _, state, _ = simulate(self.root / str(k), [init, ('expand_chain', dict(at='s1'))])
            initial, grown = [e['result'] for e in state['journal'].values()]
            self.assertEqual(initial['status'], 'accepted', initial)
            self.assertEqual(grown['status'], 'accepted', grown)
            mol, = grown['pool']['molecules']
            self.assertEqual(len(mol['open_sites']), 1)
            g = endpoints.graph(mol)
            self.assertEqual(sum(a.GetSymbol() == 'N' for a in g.GetAtoms()), 1)
            self.assertFalse(g.HasSubstructMatch(Chem.MolFromSmarts('OO')))
            self.assertEqual(g.GetNumHeavyAtoms(), 7)
        for window in ('*NCCCl', '*OC'):
            with self.assertRaises(ValueError):
                continuations._align(Chem.MolFromSmiles(window), '*OCC*', declared=True)

    def test_tetrahedral_periods_match_both_real_and_virtual_neighbours(self):
        for i, core in enumerate(('C[C@H](C)', 'C[C@@H](C)', 'C[C@H](F)C[C@@H](F)', '[C@](Cl)(F)CO')):
            unit = '[*:1]' + core + '[*:2]'
            parent = [dict(component=1, junction=continuations.junction_bond(Chem.MolFromSmiles(unit)), smiles=unit)]
            expected = Chem.MolToSmiles(Chem.MolFromSmiles('*' + core * 3 + '*'))
            for first, second in [('s1', 's2'), ('s2', 's1')]:
                _, state, _ = simulate(self.root / f'join{i}{first}', [
                    setup(unit, parent), ('expand_chain', dict(at=first)), ('expand_chain', dict(at=second))])
                entries = list(state['journal'].values())
                initial = entries[0]['result']['pool']
                graph = endpoints.graph(initial['molecules'][0])
                (context, _), = continuations.contextual([(graph, True)], initial['repeat_units'], 2)
                self.assertEqual(Chem.MolToSmiles(context), expected)
                final = state['material_pool']['molecules'][0]
                self.assertEqual(Chem.MolToSmiles(endpoints.graph(final)), expected)
                self.assertEqual(Chem.MolToSmiles(endpoints.graph(initial['molecules'][0])),
                                 Chem.MolToSmiles(Chem.MolFromSmiles('*' + core + '*')))

    def test_single_period_is_the_only_source_for_both_neighbours(self):
        # Alternating stereochemistry and a ring must survive the two junctions.
        for i, core in enumerate(('C[C@H](F)C[C@@H](F)', 'O[C@@H]1C[C@H](Cl)C[C@H]1')):
            unit = '[*:1]' + core + '[*:2]'
            junction = continuations.junction_bond(Chem.MolFromSmiles(unit))
            seed = setup(unit, [dict(component=1, junction=junction)])
            _, state, _ = simulate(self.root / f'period{i}', [
                seed, ('expand_chain', dict(at='s2')), ('expand_chain', dict(at='s1'))])
            initial, right, both = [e['result'] for e in state['journal'].values()]
            for copies, result in enumerate((initial, right, both), 1):
                self.assertEqual(result['status'], 'accepted', result)
                pool = result['pool']
                mol, = pool['molecules']
                actual = endpoints.graph(mol)
                expected = Chem.MolFromSmiles('*' + core * copies + '*')
                self.assertEqual(Chem.MolToSmiles(actual), Chem.MolToSmiles(expected))
                self.assertEqual(len(mol['open_sites']), 2)
                tools = session.tool_definitions(dict(material_pool=pool, turn_origin='research'))
                expand = next(t['function'] for t in tools if t['function']['name'] == 'expand_chain')
                self.assertEqual(set(expand['parameters']['properties']), {'at', 'mol_id'})

    def test_unassigned_port_in_mixed_pool_still_accepts_an_explicit_neighbour(self):
        seed = setup('*CC*.*CN*', [dict(component=1, junction='C-C')])
        _, state, _ = simulate(self.root / 'mixed', [
            seed, ('expand_chain', dict(mol_id='mol_2', at='s1', segment_smiles='[*:1]OC'))])
        initial, added = [e['result'] for e in state['journal'].values()]
        self.assertEqual(added['status'], 'accepted', added)
        tools = session.tool_definitions(dict(material_pool=initial['pool'], turn_origin='research'))
        expand = next(t['function'] for t in tools if t['function']['name'] == 'expand_chain')
        self.assertIn('segment_smiles', expand['parameters']['properties'])

    def test_stereo_survives_remote_reaction_and_withdrawal(self):
        unit = '[*:1]O[C@@H](F)C[C@H](Cl)[*:2]'
        parent = [dict(component=1, junction='O-C', smiles=unit)]
        with self.assertRaises(ValueError):
            continuations._align(Chem.MolFromSmiles(unit.replace('@@', '@')), unit, declared=True)
        start = setup(unit, parent)
        _, state, _ = simulate(self.root / 'stereo', [
            start, pair(1, 2), DECIDE, ('expand_chain', dict(at='s1', mol_id='mol_3'))])
        self.assertEqual(list(state['journal'].values())[-1]['result']['status'], 'accepted')
        original, = endpoints._inputs(state)
        expected = Chem.MolFromSmiles('*' + 'O[C@@H](F)C[C@H](Cl)' * 2 + '*')
        self.assertEqual(Chem.MolToSmiles(endpoints.graph(original)), Chem.MolToSmiles(expected))
        centers = [a['number'] for m in state['material_pool']['molecules'] for a in m['atoms'] if 'tetrahedral' in a]
        self.assertNotIn(2, centers)
        self.assertIn(5, centers)
        session.execute(self.root, state, 'withdraw_steps', {'k': 1}, 'undo')
        restored, = state['material_pool']['molecules']
        self.assertEqual(Chem.MolToSmiles(endpoints.graph(restored)), Chem.MolToSmiles(Chem.MolFromSmiles(unit.replace('[*:1]', '*').replace('[*:2]', '*'))))

    def test_stereo_maps_and_queries_do_not_depend_on_bond_ordering(self):
        _, state, _ = simulate(self.root / 'mapped', [setup('[F:7][C@H:8]([Cl:2])[Br:3]')])
        m, = state['material_pool']['molecules']
        g = endpoints.graph(m)
        self.assertTrue(endpoints.hits([(g, False)], 'F[C@H](Cl)Br', False))
        self.assertFalse(endpoints.hits([(g, False)], 'F[C@@H](Cl)Br', False))
        self.assertEqual(endpoints._species(g), endpoints._species(Chem.MolFromSmiles('Br[C@@H](Cl)F')))
        self.assertNotEqual(endpoints._species(g), endpoints._species(Chem.MolFromSmiles('F[C@@H](Cl)Br')))

    def test_open_requires_an_explanation_and_cannot_replace_a_change(self):
        question = 'Explore possible changes.'
        opened = dict(quote=question, reason='No specific change requested.')
        cut = [dict(quote=question, pattern='[C:1]-[O:2]')]
        for i, goal in enumerate((None, {}, {'open': dict(opened, reason=' ')},
                                  {'open': dict(opened, quote='absent')}, {'open': opened, 'cleaved': cut})):
            _, state, _ = simulate(self.root / f'empty{i}', [(START[0], dict(START[1], endpoint=goal))],
                                   question=question, raw_targets=True)
            self.assertNotIn('endpoint_source', state)
        free = (START[0], dict(START[1], endpoint={'open': opened}))
        _, state, _ = simulate(self.root / 'free', [free, pair(3, 4), DECIDE, CONFIRM],
                               question=question, raw_targets=True)
        self.assertEqual(state['open_question'], opened)
        self.assertIsNone(state['path_confirmation']['endpoint_verified'])
        goal = (START[0], dict(START[1], endpoint={'cleaved': cut}))
        _, state, _ = simulate(self.root / 'cut', [goal, free, pair(1, 2), DECIDE, CONFIRM],
                               question=question, raw_targets=True)
        self.assertEqual(state['journal']['cut2']['result']['reason_code'], 'endpoint_changed')
        self.assertEqual(state['journal']['cut5']['result']['reason_code'], 'endpoint_not_met')

    def test_rule_graph_matches_execution_without_rewriting_storage(self):
        start = setup('[CH3].O=O')
        _, state, _ = simulate(self.root / 'triplet', [start, pair(1, 2), DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        pool = state['journal']['triplet1']['result']['pool']
        stored = deepcopy(pool)
        view = session.model_state(dict(language='en', material_pool=pool))['Complete pool']
        oxygen = view['molecules'][1]
        self.assertEqual(oxygen['bonds'][0]['order'], 1)
        self.assertEqual([a['unpaired_electrons'] for a in oxygen['atoms']], [1, 1])
        self.assertEqual(pool, stored)
        singlet = dict(pool['molecules'][1], electronic_state='a1Delta_g')
        self.assertEqual(pool_step.rule_graph(singlet)['bonds'][0]['order'], 2)
        m, = state['material_pool']['molecules']
        self.assertEqual(Chem.MolToSmiles(endpoints.graph(m)), 'CO[O]')
        for rule, edits in [('homolysis_recombination', {'a-b': -1}),
                            ('radical_3center_relay', {'a-b': 1, 'b-c': -1})]:
            self.assertEqual(rule_card(find_rule('primitive.' + rule))['bond_deltas'], edits)

    def test_presence_and_net_production_are_different(self):
        _, state, _ = simulate(self.root / 'ions', [
            setup('CC.[Cl-]', present=['[Cl-]']), pair(1, 2), DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(endpoints.missing(state, dict(free=['[Cl-]'])), ['net release [Cl-]'])
        self.assertEqual(endpoints.missing(state, dict(present=['[Na+]'])), ['present [Na+]'])
        self.assertTrue(endpoints.missing(state, dict(same=True)))
        with self.assertRaises(ValueError):
            endpoints.validate(dict(present=['O.C']))

    def test_ordinary_query_hydrogen_and_atom_identity(self):
        q = endpoints._query('[H]C([H])=C')
        self.assertTrue(Chem.MolFromSmiles('C=C').HasSubstructMatch(q))
        self.assertFalse(Chem.MolFromSmiles('CC=CC').HasSubstructMatch(q))
        self.assertEqual(endpoints._query('[2H]O').GetNumAtoms(), 2)
        self.assertEqual(endpoints._query('[H:1][N:2]').GetNumAtoms(), 2)

    def test_literal_correction_is_atomic_and_bound_to_a_failed_path(self):
        quote = 'Produce –CH2–CH(NH2)–CH2–'
        pattern = 'CC(NN)C'
        fix = 'confirm_path', dict(refinement=dict(property='quoted_chain', field='chain',
                                                   pattern=pattern, quote=quote))
        for name, other in [('ok', {}), ('incomplete', dict(free=['O']))]:
            start = setup('*C[CH]C*.[NH2]', [], chain=[pattern], **other)
            _, state, _ = simulate(self.root / name, [start, pair(2, 4), DECIDE, fix, CONFIRM, fix],
                                   question=quote)
            results = [e['result'] for e in state['journal'].values()]
            self.assertEqual(results[3]['reason_code'], 'no_unmet_endpoint')
            self.assertEqual(results[4]['reason_code'], 'endpoint_not_met')
            self.assertEqual(results[2]['pool'], results[5]['pool'])
            self.assertEqual(pathway.confirmed(state), not other)
            if other:
                self.assertEqual(results[5]['missing'], ['net release O'])
                self.assertEqual(state['endpoint'], start[1]['endpoint'])
                self.assertNotIn('endpoint_refinement', state)
            else:
                self.assertNotEqual(results[4]['path_id'], results[5]['path_id'])
                self.assertEqual(state['endpoint_refinement'], fix[1]['refinement'])

    def test_retranscribe_only_from_bound_clause_and_recheck_other_requirements(self):
        # Changing the transcription must not let the caller supply a replacement graph.
        clause = '保留 –CH₂–CH(NH₂)–CH₂–'
        pattern = 'CC(NN)C'
        edit = dict(field='chain', pattern=pattern, property='quoted_chain', quote=clause)
        goal = dict(chain=[pattern], free=['N'])
        source = clause + '，另一处为 –CH₂–CH₂–'
        missing = ['chain ' + pattern]
        quotes = dict(chain=[clause])
        fixed = endpoints.refine(goal, edit, source, missing, quotes)
        self.assertEqual(fixed['free'], ['N'])
        self.assertEqual(goal['chain'], [pattern])
        q = endpoints._query(fixed['chain'][0])
        self.assertTrue(Chem.MolFromSmiles('*CC(N)C*').HasSubstructMatch(q))
        self.assertFalse(Chem.MolFromSmiles('*CC([NH3+])C*').HasSubstructMatch(q))
        for wrong in ('–CH₂–CH₂–', source, '保留', ''):
            with self.assertRaises(ValueError):
                endpoints.refine(goal, dict(edit, quote=wrong), source, missing, quotes)
        for bad in (source, 'no formula', '–CH₂–N–', '–CH₂–C(R)–'):
            with self.assertRaises(ValueError):
                endpoints._quoted_chain(bad, pattern)
        with self.assertRaises(ValueError):
            session._resolve_call({}, 'confirm_path', dict(path_id='x', refinement=dict(edit, replacement='N')))
