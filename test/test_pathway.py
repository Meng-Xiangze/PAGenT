"""Exercise the real research loop offline with small, unrelated structures."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_session import START, CHECK, DECIDE, CONFIRM, simulate, snapshot, ui
from polymer_mechanism_agent import endpoints, pathway, session


def start(smiles, **target):
    return START[0], dict(START[1], name='Input', mapped_smiles=smiles, repeat_units=[] if '*' in smiles else None,
                          endpoint=target or None)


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

    def test_endpoint_cannot_demand_impossible_local_bond_counts(self):
        for pattern in ('[C;H2;D2]#N', '[#7+;D3;H1]=C', 'C[CH2;X3]N', 'C[O;D1]C'):
            with self.subTest(pattern=pattern), self.assertRaises(ValueError):
                endpoints.validate(dict(formed=[pattern]))
        for pattern in ('[C;H2;D1]=O', '[C;H1;X2]#N', '[#7+;D3;H1]C', '[S;D3](=O)(=O)O',
                        '[#6;H1;D1,D3]=C', '[C;!D3;H2]=O', '[$([C;D3]),$([CH2])]=O'):
            with self.subTest(pattern=pattern):
                endpoints.validate(dict(formed=[pattern]))

    def test_mapped_h_follows_transfer_and_return_without_changing_ordinary_queries(self):
        # Both the donor and the product still have an X-H bond. Follow the
        # particular hydrogen, including a C-H first numbered on transfer.
        for j, (smiles, kind, donor, acceptor, h, extra) in enumerate([
                ('N.O', 'polar', 'O', 'N', 6, {'formed': ['[O-;D0;H1]']}),
                ('[OH].C', 'radical', 'C', 'O', 4, {'free': ['O']}),
                ('[CH3].CO', 'radical', 'C', 'C', 5, {'free': ['C']})]):
            def step(a, b, c):
                return 'check_steps', dict(rule_id=f'primitive.{kind}_3center_relay',
                                           atom_roles=dict(a=a, b=b, c=c))
            broken = f'[{donor}:1]-[H:2]'
            formed = f'[{acceptor}:1]-[H:2]'
            target = dict(extra, cleaved=[broken], formed=[formed] + extra.get('formed', []))
            ops = [start(smiles, **target), step(1, 'H@2', 2), DECIDE]
            _, s, _ = simulate(self.root/f'h{j}', ops + [CONFIRM])
            self.assertTrue(pathway.confirmed(s))
            verdict = endpoints.assess(s, target)
            self.assertEqual(verdict['checks'][0]['broken_bond'], [2, h])
            self.assertEqual(verdict['checks'][1]['atoms'], [1, h])
            self.assertEqual(endpoints.assess(s, target), verdict)
            self.assertEqual(endpoints.missing(s, dict(cleaved=[broken]*2)), ['cleaved ' + broken])
            _, back, _ = simulate(self.root/f'back{j}', ops + [step(2, h, 1), DECIDE])
            self.assertEqual(len(back['exploration_log']), 2)
            self.assertEqual(endpoints.missing(back, dict(cleaved=[broken], formed=[formed], same=True)),
                             ['cleaved ' + broken, 'formed ' + formed])

    def test_two_hydrogens_released_together_keep_separate_origins(self):
        target = dict(cleaved=['[C:1]-[H:2]']*2, free=['[H][H]'])
        step = 'check_steps', dict(rule_id='primitive.cyclic_4center',
                                   atom_roles=dict(v1='H@1', v2='H@2', v3=2, v4=1))
        _, s, _ = simulate(self.root/'pair', [start('CC', **target), step, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s))
        pairs = [v['broken_bond'] for v in endpoints.assess(s, target)['checks'] if 'broken_bond' in v]
        self.assertEqual({c for c, h in pairs}, {1, 2})
        self.assertEqual({h for c, h in pairs}, {3, 4})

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

    def test_long_chain_reordering_and_terminal_scission(self):
        # More matches than RDKit returns by default. No benchmark inputs or step labels.
        n = 4200
        atoms = [dict(number=i, element='C', hydrogen=3 if i in (1, n) else 2) for i in range(1, n + 1)]
        bonds = [dict(atoms=[i, i+1], order=1) for i in range(1, n)]
        before = dict(molecules=[dict(atoms=atoms, bonds=bonds)])
        after = dict(molecules=[dict(atoms=atoms[::-1], bonds=bonds[::-1])])
        state = dict(exploration_log=[dict(kind='step', pool_before=before)], material_pool=after)
        cut = '[C:1]-[C:2]'
        check = endpoints.assess(state, dict(formed=['CC'], cleaved=[cut], same=True, free=['C']))
        self.assertEqual(check['missing'], ['cleaved ' + cut, 'formed CC', 'net release C'])
        self.assertEqual(check['unresolved'], [])
        after['molecules'] = [dict(atoms=atoms[:-1], bonds=bonds[:-1]), dict(atoms=atoms[-1:], bonds=[])]
        self.assertEqual(endpoints.missing(state, dict(cleaved=[cut], free=['[CH3]'])), [])
        self.assertEqual(endpoints.missing(state, dict(same=True)), ['initial species restored'])

    def test_excessive_embeddings_do_not_certify_a_partial_result(self):
        # Each internal branch point contributes more directed paths than directed bonds.
        atoms = [dict(number=i, element='C') for i in range(1, 22)]
        bonds = [dict(atoms=[i, i + 1], order=1) for i in range(1, 7)]
        bonds.extend(dict(atoms=[i, j], order=1) for i in range(1, 8) for j in (6+2*i, 7+2*i))
        pool = dict(molecules=[dict(atoms=atoms, bonds=bonds)])
        state = dict(exploration_log=[dict(kind='step', pool_before=pool)], material_pool=pool)
        with patch('polymer_mechanism_agent.continuations.MAX_CONTEXT_ATOMS', 32):
            result = endpoints.assess(state, dict(cleaved=['[C:1]-[C:2]-C']))
        self.assertEqual(result['limited'], result['unresolved'])
        self.assertTrue(result['limited'])
        self.assertEqual(result['missing'], [])

    def test_repeated_structural_requirements_need_distinct_evidence(self):
        # Two diatomic molecules. Each dissociation makes two separate atoms.
        def diatomic(i, cut):
            atoms = [dict(number=n, element='Cl', unpaired_electrons=int(cut)) for n in (i, i+1)]
            return ([dict(atoms=[a], bonds=[]) for a in atoms] if cut else
                    [dict(atoms=atoms, bonds=[dict(atoms=[i, i+1], order=1)])])
        def pool(n):
            return dict(molecules=diatomic(1, n>0)+diatomic(3, n>1))
        before = pool(0)
        goal = dict(cleaved=['[Cl:1]-[Cl:2]']*2, formed=['[Cl;D0]']*3,
                    free=['[Cl]']*3, present=['[Cl]']*3)
        state = dict(exploration_log=[dict(kind='step',pool_before=before)], material_pool=pool(1))
        checks = endpoints.assess(state,goal)
        self.assertEqual(len(checks['missing']),4)
        self.assertEqual([c['matched'] for c in checks['checks'][:2]], [True,False])
        state['material_pool'] = pool(2)
        checks = endpoints.assess(state,goal)
        self.assertFalse(checks['missing'] or checks['unresolved'])
        self.assertEqual({tuple(c['broken_bond']) for c in checks['checks'][:2]}, {(1,2),(3,4)})
        self.assertEqual(len({tuple(c['atoms']) for c in checks['checks'][2:5]}),3)
        # Other predicates can describe a previously counted site.
        state['material_pool'] = pool(1)
        self.assertFalse(endpoints.missing(state, dict(formed=['[Cl;D0]','[Cl;D0;+0]'])))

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

    def test_free_products_each_need_an_original_phrase_before_locking(self):
        for i, item in enumerate(['N', dict(quote=' ', smiles='N'), dict(quote='absent', smiles='N')]):
            goal = dict(free=[dict(quote='Test', smiles='O'), item])
            _, s, _ = simulate(self.root / f'quote{i}', [(START[0], dict(START[1], endpoint=goal))], raw_targets=True)
            self.assertFalse(s.get('endpoint'))
            self.assertFalse(s.get('material_pool', {}).get('established'))

    def test_open_draft_can_gain_a_quoted_target_and_omitted_conditions_only(self):
        question = 'Break a bond in water in the dark.'
        draft = START[0], dict(START[1], endpoint={'open':dict(quote=question,reason='Preliminary input.')})
        goal = dict(cleaved=[dict(quote='Break a bond', pattern='[C:1]-[O:2]')])
        def update(**kw):
            return START[0], dict(dict(START[1], medium='water', endpoint=goal), **kw)
        _, state, _ = simulate(self.root / 'fill', [draft,
            update(endpoint=dict(formed=[dict(quote='not requested', pattern='C=C')])),
            update(), ('withdraw_steps', dict(k=0)),
            update(medium='gas'), draft, update(), CHECK, DECIDE, CONFIRM],
            raw_targets=True, question=question)
        results = [e['result'] for e in state['journal'].values()]
        self.assertIn('requirement_quote_missing', str(results[1]))
        self.assertEqual(results[2]['status'], 'accepted')
        self.assertEqual(results[4]['reason_code'], 'conditions_unchanged')
        self.assertEqual(results[5]['reason_code'], 'endpoint_changed')
        self.assertEqual(state['model_conditions']['max_photons'], 0)
        self.assertEqual(state['endpoint_quotes'], {'cleaved':['Break a bond']})
        self.assertEqual(state['endpoint_source'], question)
        self.assertFalse(state['open_question'])
        self.assertTrue(pathway.confirmed(state))

    def test_inference_cannot_be_promoted_after_a_committed_step(self):
        _, state, _ = simulate(self.root / 'open', [
            START, CHECK, DECIDE, ('withdraw_steps', dict(k=0)), start('CC', formed=['O'])])
        self.assertIsNone(state['endpoint'])
        self.assertEqual(state['journal']['open5']['result']['reason_code'], 'initial_pool_locked')

    def test_every_motif_requires_original_wording(self):
        for field in ('chain', 'formed', 'cleaved', 'same'):
            value = 'absent' if field == 'same' else [dict(quote='absent', pattern='CC')]
            args = dict(START[1], endpoint={field: value})
            _, state, _ = simulate(self.root / field, [('define_structure', args)], raw_targets=True)
            self.assertNotIn('endpoint_source', state)
            self.assertIn('requirement_quote_missing', str(state['journal']))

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

    def test_refinement_can_only_strengthen_an_unmet_motif_on_the_same_path(self):
        edit = dict(field='formed', pattern='O', atom=1, property='hydrogens', value=3, quote='Test')
        fix = 'confirm_path', dict(refinement=edit)
        ops = [start('O.O', formed=['O'], free=['[OH-]']), relay(), DECIDE]
        result, state, _ = simulate(self.root / 'correct', [*ops, fix, CONFIRM, fix])
        journal = state['journal']
        self.assertEqual(state['endpoint_quotes'], {'formed': ['Test'], 'free': ['Test']})
        self.assertEqual(journal['correct4']['result']['reason_code'], 'no_unmet_endpoint')
        rejected = journal['correct5']['result']
        self.assertEqual(rejected['missing'], ['formed O'])
        self.assertTrue(result['endpoint_verified'])
        self.assertEqual(state['endpoint']['free'], ['[OH-]'])
        self.assertEqual(state['endpoint']['formed'], ['[O&H3]'])
        from pagent_engine.material_pool import pool_on
        self.assertEqual(pool_on(state).complete(), journal['correct3']['result']['pool'])
        self.assertEqual(ui.session_info(state)['refinement'], edit)
        self.assertNotEqual(pathway.path_id(state), rejected['path_id'])
        self.assertEqual(pathway.confirm(state, rejected['path_id'], edit)['reason_code'], 'stale_path')
        session.execute(self.root, state, 'withdraw_steps', dict(k=1), 'undo')
        self.assertFalse(pathway.confirmed(state))
        self.assertEqual(state['endpoint']['formed'], ['[O&H3]'])

    def test_failed_or_unrelated_edits_leave_the_locked_goal_untouched(self):
        goal = dict(formed=['O'], free=['N'])
        _, state, _ = simulate(self.root / 'locked', [start('O.O', **goal), relay(), DECIDE, CONFIRM])
        original = pathway.path_id(state)
        edit = dict(field='formed', pattern='O', atom=1, property='charge', value=1, quote='Test')
        for change in [dict(quote='not in question'), dict(pattern='N'), dict(field='free'),
                       dict(field='chain'), dict(atom=2), dict(property='hydrogens', value=-1), {}]:
            with self.subTest(change=change):
                r = pathway.confirm(state, original, dict(edit, **change))
                self.assertFalse(r['confirmed'])
                self.assertEqual(state['endpoint'], goal)
                self.assertEqual(pathway.path_id(state), original)
                self.assertFalse(pathway.confirmed(state))
                if not change:
                    self.assertEqual(r['missing'], ['net release N'])
        with self.assertRaises(ValueError):
            session._resolve_call(state, 'confirm_path', dict(path_id=original, refinement=dict(edit, endpoint=None)))

    def test_atomic_corrections_keep_clause_identity_and_original_pool(self):
        quotes = [['Test', 'donor'], 'acceptor']
        target = {'formed': [dict(pattern='O', quote=q) for q in quotes]}
        setup = start('O.O', **target)
        edit = dict(field='formed', pattern='O', atom=1, property='charge', value=-1,
                    index=1, quote='donor')
        second = dict(edit, index=2, value=1, quote='acceptor')
        def fix(*changes):
            return 'confirm_path', dict(refinement=list(changes))
        result, state, _ = simulate(self.root / 'group', [setup, relay(), DECIDE, CONFIRM,
            fix(edit, dict(second, quote='donor')), fix(edit, dict(second, value=2)),
            fix(edit, second)], raw_targets=True, question='Test donor and acceptor')
        journal = state['journal']
        self.assertEqual(journal['group5']['result']['reason_code'], 'invalid_refinement')
        self.assertEqual(journal['group6']['result']['path_id'], journal['group4']['result']['path_id'])
        self.assertTrue(result['endpoint_verified'])
        self.assertEqual(state['endpoint_quotes']['formed'], quotes)
        checks = ui.session_info(state)['checks']
        self.assertEqual([row['index'] for row in checks], [1, 2])
        self.assertNotEqual(checks[0]['atoms'], checks[1]['atoms'])
        self.assertEqual(state['endpoint_refinement'], [edit, second])
        self.assertEqual(pathway.record(state)['operations']['steps'], 1)

    def test_duplicate_clauses_and_two_constraints_on_one_pattern(self):
        edit = dict(field='formed', pattern='O', atom=1, property='charge', value=1, quote='Test')
        fix = 'confirm_path', dict(refinement=[edit, dict(edit, property='hydrogens', value=3)])
        # Two descriptions of one product share one clause and one witness.
        goal = [dict(pattern='O', quote=['Test', 'acceptor'])]
        _, single, _ = simulate(self.root / 'single', [start('O.O', formed=goal),
                                                       relay(), DECIDE, CONFIRM, fix],
                                raw_targets=True, question='Test acceptor')
        self.assertTrue(pathway.confirmed(single))
        _, short, _ = simulate(self.root / 'short', [start('O.O', formed=['O', 'O']),
                                                      relay(), DECIDE, CONFIRM, fix])
        self.assertFalse(pathway.confirmed(short))
        other = relay()[0], dict(relay()[1], atom_roles=dict(a=3, b='H@4', c=4))
        _, state, _ = simulate(self.root / 'paired', [start('O.O.O.O', formed=['O', 'O']),
                                                       relay(), DECIDE, other, DECIDE, CONFIRM, fix])
        self.assertTrue(pathway.confirmed(state))
        witnesses = [row['atoms'] for row in state['path_confirmation']['checks']]
        self.assertEqual(sorted(witnesses), [[1], [3]])
        first, second = state['endpoint']['formed']
        self.assertEqual(first, second)
        self.assertIn('H3', first)
        self.assertIn('+', first)

    @staticmethod
    def split(a, b):
        return 'check_steps', dict(rule_id='primitive.homolysis_recombination', atom_roles=dict(a=a, b=b))

    @staticmethod
    def excite(a, b):
        return 'check_steps', dict(rule_id='photo.absorb', transition='n_sigma', atom_roles=dict(a=a, b=b))

    def test_same_chain_does_not_connect_independent_edits(self):
        # Opposite ends of a single molecule, with a common, unchanged backbone.
        goal = start('ClCCCCBr', cleaved=['[Cl:1]-[C:2]'], free=['[Br]'])
        ops = [goal, self.excite(1, 2), DECIDE, self.split(1, 2), DECIDE, self.split(5, 6), DECIDE, CONFIRM]
        _, state, _ = simulate(self.root/'ends', ops, question='Absorb one photon.')
        verdict = pathway.last_check(state)
        self.assertTrue(verdict['endpoint_verified'])
        self.assertFalse(pathway.confirmed(state))
        self.assertEqual(verdict['reason_code'], 'unlinked_process')
        self.assertEqual(verdict['product_steps'], [3])
        self.assertEqual(verdict['unlinked_cleavages'], [1])
        self.assertEqual(verdict['unlinked_photon_steps'], [1])
        self.assertEqual(state['endpoint']['cleaved'], ['[Cl:1]-[C:2]'])

    def test_transferred_radical_connects_photon_to_another_molecule(self):
        goal = start('ClCl.C.[OH]', cleaved=['[Cl:1]-[Cl:2]'], free=['CO'])
        transfer = 'check_steps', dict(rule_id='primitive.radical_3center_relay',
                                      atom_roles=dict(a=1, b='H@3', c=3))
        ops = [goal, self.excite(1, 2), DECIDE, self.split(1, 2), DECIDE, transfer, DECIDE, self.split(3, 4), DECIDE, CONFIRM]
        _, state, _ = simulate(self.root/'carrier', ops, question='Absorb one photon.')
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(pathway.last_check(state)['product_steps'], [1, 2, 3, 4])

    def test_late_side_reaction_cannot_link_an_earlier_product(self):
        # Recombining the two leftover chain radicals happens after bromine release.
        goal = start('CCl.CBr', cleaved=['[Cl:1]-[C:2]'], free=['[Br]'])
        ops = [goal, self.split(3, 4), DECIDE, self.split(1, 2), DECIDE, self.split(1, 3), DECIDE]
        _, state, _ = simulate(self.root/'late', ops+[CONFIRM])
        self.assertEqual(pathway.last_check(state)['product_steps'], [1])
        self.assertEqual(pathway.last_check(state)['reason_code'], 'unlinked_process')

    def test_choose_a_productive_cut_without_counting_it_twice(self):
        cut = '[Cl:1]-[C:2]'
        for count in (1, 2):
            ops = [start('CCl.CCCl', cleaved=[cut]*count, free=['C[CH2]']),
                   self.split(1, 2), DECIDE, self.split(4, 5), DECIDE, CONFIRM]
            _, state, _ = simulate(self.root/f'choice{count}', ops)
            verdict = pathway.last_check(state)
            self.assertEqual(verdict['checks'][0]['broken_bond'], [4, 5])
            self.assertEqual(verdict['unlinked_cleavages'], [] if count==1 else [2])
            self.assertEqual(pathway.confirmed(state), count==1)

    def test_absorption_budget_follows_committed_steps_only(self):
        question = 'Absorb one photon.'
        photon = self.excite(3, 4)
        _, state, _ = simulate(self.root / 'light', [START, photon, DECIDE, photon,
            ('withdraw_steps', dict(k=1)), photon, DECIDE, CHECK, DECIDE, CONFIRM], question=question)
        self.assertEqual(state['journal']['light4']['result']['reason_code'], 'photon_limit')
        facts = ui.session_info(state)
        self.assertEqual(facts['operations'], dict(steps=2, withdrawals=1, rejected_step_checks=1,
                                                  expansions=0, supplies=0))
        self.assertEqual(facts['light']['recorded'], 1)
        self.assertFalse(facts['light']['absorption_verified'])
        self.assertFalse(facts['light']['electronic_evolution_verified'])
        _, state, _ = simulate(self.root / 'dark', [START, photon])
        self.assertEqual(state['journal']['dark2']['result']['reason_code'], 'light_forbidden')
        _, state, _ = simulate(self.root / 'plain', [START, CHECK, DECIDE, CONFIRM], question=question)
        self.assertEqual(ui.session_info(state)['light']['recorded'], 0)
        self.assertEqual(state['journal']['plain2']['result']['reason_code'], 'excitation_required')

    def test_counterexample_free_product_cannot_witness_a_chain_requirement(self):
        _, state, _ = simulate(self.root / 'location', [
            start('O.O.*CC*', formed=['[O-]'], free=['[OH-]']), relay(), DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        checks = state['path_confirmation']['checks']
        self.assertEqual(checks[0]['atoms'], [2])
        self.assertEqual((checks[1]['before'], checks[1]['after']), (0, 1))
        self.assertEqual(endpoints.missing(state, {'chain': ['[O-]']}), ['chain [O-]'])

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
        self.assertEqual(state['journal']['ions2']['result']['status'], 'waiting_for_commit')
        step = state['journal']['ions3']['result']
        self.assertEqual(step['reason_code'], 'product_coordination_out_of_range')
        self.assertEqual(step['problems'][0]['actual']['after'], 4)
        self.assertEqual(step['pool'], state['journal']['ions1']['result']['pool'])
        self.assertFalse(state['exploration_log'])
        self.assertEqual(state['n'], 1)
