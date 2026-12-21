"""Fresh traversals, saved samples and reaction rollback via the offline session."""
from collections import Counter
from copy import deepcopy
import json
import os
import random
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_continuations import CUT, GOAL
from test_network_expansion import reveal
from test_session import CONFIRM, DECIDE, simulate, ui
from polymer_mechanism_agent import calculations, sample_graph, session, endpoints, pathway
from pagent_engine.material_pool import pool_from_store, pool_to_store

A = dict(name='A', smiles='*OCC*', ports=['L', 'R'])
B = dict(name='B', smiles='*CC*', ports=['L', 'R'])
J = dict(smiles='[*:1]C([*:3])C[*:2]', ports=['L', 'R', 'X'])
LINE = dict(units=[dict(A, ratio=7), dict(name='B', ratio=3, smiles='*CC(C)*', ports=['L', 'R'])],
            pairs=[['L', 'R']], focus=dict(name='A'), seed=7)
NET = dict(units=[dict(A, ratio=3), dict(B, ratio=2, junction=J)], sample_size=100,
           pairs=[['L', 'R'], ['X', 'X']], backbone=dict(ports=['L', 'R']),
           focus=dict(junction=True), junction_fraction=0.1, seed=21)


def setup(recipe, goal=GOAL, **kw):
    return ('define_structure', dict(name='Sample', endpoint=dict(chain=[goal]), statistical=recipe, repeat_units=None,
                                     assumptions=['Seeded finite sample of the incorporated residues.'], **kw))


class SamplingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name,
                         POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json'))
        env.start()
        self.addCleanup(env.stop)

    def test_sample_built_once_and_only_exposed_atoms_enter_the_pool(self):
        with patch.object(sample_graph, 'create', wraps=sample_graph.create) as build:
            _, state, _ = simulate(self.root / 'line', [setup(LINE, mapped_smiles='O=O'), reveal('s2')])
        self.assertEqual(build.call_count, 1)
        pool, sample = state['material_pool'], state['material_sample']
        self.assertEqual(len(sample['nodes']), 100)
        self.assertEqual(sample, sample_graph.create(LINE))
        self.assertEqual(pool['sample']['sample_size'], 100)
        self.assertEqual(pool['sample']['component_size'], 100)
        self.assertEqual(len(pool['sample']['nodes']), 2)
        self.assertEqual(pool['molecule_count'], 2)
        self.assertEqual(pool['molecules'][1]['electronic_state'], 'triplet')
        self.assertEqual(pool_to_store(pool_from_store(pool)), pool)
        self.assertEqual(state['n'], 1)
        visible = session.model_state(state)['Complete pool']
        self.assertNotIn('remaining', visible['sample'])
        self.assertNotIn('links', visible['sample']['nodes'][0])
        self.assertTrue(all(a['number'] > 0 for m in pool['molecules'] for a in m['atoms']))

    def test_expand_after_reaction_and_verify_only_in_this_sample(self):
        result, state, _ = simulate(self.root / 'conditional', [
            setup(LINE), CUT, DECIDE, CONFIRM, reveal('s1', 'mol_2'), CONFIRM])
        before = state['journal']['conditional4']['result']
        self.assertEqual(before['across_units'], ['chain ' + GOAL])
        self.assertTrue(before['endpoint_verified'])
        self.assertEqual(state['journal']['conditional6']['result']['across_units'], [])
        self.assertTrue(result['endpoint_verified'])
        self.assertEqual(result['sample_id'], state['material_sample']['id'])
        self.assertEqual(ui.session_info(state)['sample']['id'], result['sample_id'])
        self.assertFalse(endpoints.missing(state, dict(chain=[GOAL])))
        self.assertTrue(endpoints.missing(state, dict(formed=['CC'])))
        self.assertEqual(len(endpoints._inputs(state)), 1)

    def test_search_can_continue_while_an_optional_calculation_is_queued(self):
        network = dict(NET, focus=dict(name='A'))
        question = dict(action='compute', template='ether', question='Check the capped fragment.', smiles='COC')
        with patch.dict(os.environ, PAGENT_EVIDENCE='on'), \
                patch.object(calculations, 'WORKER', self.root / 'absent.py'), \
                patch.object(calculations, 'available', side_effect=AssertionError('solver checked during search')):
            result, state, _ = simulate(self.root / 'queue', [
                setup(network), ('evidence', question), CUT, DECIDE, CONFIRM,
                ('evidence', dict(action='read', template=question['template']))])
        receipt = state['journal']['queue2']['result']
        record, = state['journal']['queue6']['result']['records']
        self.assertEqual((record['id'], record['state']), (receipt['id'], 'queued'))
        self.assertTrue(result['endpoint_verified'])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(result['sample_id'], sample_graph.create(network)['id'])
        self.assertEqual(pathway.last_check(state)['across_units'], ['chain ' + GOAL])

    def test_step_undo_reverse_order_and_restart_keep_the_same_neighbour(self):
        _, state, _ = simulate(self.root / 'undo', [
            setup(LINE), CUT, DECIDE, reveal('s1', 'mol_2'), ('withdraw_steps', dict(k=1))])
        self.assertEqual(len(state['material_pool']['sample']['nodes']), 1)
        old = state['journal']['undo4']['result']['added']
        previous = deepcopy(state['material_sample']['nodes'])
        state = json.loads((self.root / 'undo' / 'session.json').read_text(encoding='utf8'))
        self.assertEqual(state['material_sample']['nodes'], previous)
        for port in ('s2', 's1'):
            r = session.execute(self.root, state, 'expand_chain', {'at': port}, 'reopen' + port)
            self.assertEqual(r['status'], 'accepted')
        self.assertEqual((r['added']['node'], r['added']['residue']), (old['node'], old['residue']))
        for i, node in enumerate(previous):
            self.assertEqual(state['material_sample']['nodes'][i]['kind'], node['kind'])
            for p, mate in node['links'].items():
                self.assertEqual(state['material_sample']['nodes'][i]['links'][p], mate)

    def test_distant_cleavage_does_not_resample_or_reveal_residues(self):
        spec = {k: v for k, v in NET.items() if k != 'seed'}
        name, args = setup(spec)
        initial = name, dict(args, endpoint=dict(cleaved=['[O:1]-[C:2]CCCCCCCCCCCCO']))
        with patch.object(sample_graph, 'randbits', return_value=21) as seed:
            _, state, _ = simulate(self.root/'defer', [initial, reveal('s1'),
                                                        ('withdraw_steps', dict(k=0)), initial, reveal('s1')])
        self.assertEqual(seed.call_count, 1)
        first, a, _, reset, b = [e['result'] for e in state['journal'].values()]
        self.assertEqual(first['unresolved_cleavages'], [1])
        self.assertEqual(len(first['pool']['sample']['nodes']), 1)
        self.assertEqual(first['pool'], reset['pool'])
        self.assertEqual(a['added'], b['added'])

    def test_root_undo_cannot_refresh_sample_or_drop_constraints(self):
        spec = {k: v for k, v in LINE.items() if k != 'seed'}
        regular = ('define_structure', dict(name='Free', mapped_smiles='*CC*', repeat_units=[],
                                             endpoint=dict(chain=[GOAL]), assumptions=[]))
        with patch.object(sample_graph, 'randbits', return_value=7) as seed:
            _, state, _ = simulate(self.root / 'reset', [
                setup(spec), reveal('s1'), ('withdraw_steps', dict(k=0)),
                setup(dict(spec, seed=88)), regular, setup(spec), reveal('s1')])
        self.assertEqual(seed.call_count, 1)
        result = lambda i: state['journal']['reset' + str(i)]['result']
        self.assertEqual(result(4)['reason_code'], 'sample_locked')
        self.assertEqual(result(5)['reason_code'], 'sample_locked')
        self.assertEqual(result(2)['pool'], result(7)['pool'])
        self.assertEqual(result(2)['added'], result(7)['added'])

    def test_generated_seed_can_be_replayed_explicitly(self):
        no_seed = {k: v for k, v in NET.items() if k != 'seed'}
        with patch.object(sample_graph, 'randbits', return_value=NET['seed']):
            _, first, _ = simulate(self.root / 'fresh', [setup(no_seed), reveal('s3'), reveal('s2')])
        _, replay, _ = simulate(self.root / 'again', [setup(NET), reveal('s3'), reveal('s2')])
        self.assertEqual(first['material_sample'], replay['material_sample'])
        self.assertEqual(first['material_pool'], replay['material_pool'])

    def test_reordered_growth_of_saved_samples(self):
        """Re-open exactly the same set of units via a different traversal, across independent seeds."""
        def snapshot(pool):
            ids = {n: (unit['id'], i) for unit in pool['sample']['nodes'] for i, n in enumerate(unit['atoms'])}
            mol, = pool['molecules']
            self.assertEqual(len(ids), len(mol['atoms']))
            atoms = {ids[a['number']]: (a['element'], a['formal_charge'], a['hydrogen'], a['unpaired_electrons'])
                     for a in mol['atoms']}
            bonds = {tuple(sorted(ids[n] for n in b['atoms'])): b['order'] for b in mol['bonds']}
            ports = {(s['node'], s['sample_port'], ids[s['atom']]) for s in mol['open_sites']}
            self.assertEqual(len(bonds), len(mol['bonds']))
            self.assertEqual(len(ports), len(mol['open_sites']))
            return atoms, bonds, ports

        def grow(state, recipe, seed, target=None):
            rng = random.Random(seed)
            name, args = setup(recipe)
            session.execute(self.root, state, name, args, 'start')
            sequence = [state['material_sample']['root']]
            while len(sequence) < 16:
                options = []
                for m in state['material_pool']['molecules']:
                    for p in m['open_sites']:
                        link = state['material_sample']['nodes'][p['node']]['links'][p['sample_port']]
                        if link and (target is None or link[0] in target):
                            options.append(dict(mol_id=m['mol_id'], at=p['site']))
                if not options:
                    break
                result = session.execute(self.root, state, 'expand_chain', rng.choice(options), str(len(sequence)))
                self.assertEqual(result['status'], 'accepted')
                self.assertNotIn(result['added']['node'], sequence)
                sequence.append(result['added']['node'])
            return sequence, snapshot(state['material_pool'])

        for spec in (LINE, NET):
            for seed in range(64):
                with self.subTest(seed=seed, focus=spec['focus']):
                    state = dict(n=1, journal={}, exploration_log=[])
                    recipe = dict(spec, seed=seed)
                    order, old = grow(state, recipe, seed)
                    saved = deepcopy(state['material_sample'])
                    session.execute(self.root, state, 'withdraw_steps', {'k': 0}, 'reset')
                    state = json.loads(json.dumps(state))
                    rebuilt, new = grow(state, recipe, seed + 2035, set(order))
                    self.assertEqual(set(order), set(rebuilt))
                    self.assertEqual(saved, state['material_sample'])
                    self.assertEqual(old, new)
                    fresh = dict(n=1, journal={}, exploration_log=[])
                    order2, other = grow(fresh, recipe, seed + 806, set(order))
                    self.assertEqual(set(order), set(order2))
                    self.assertEqual(fresh['material_sample'], saved)
                    self.assertEqual(other, old)

    def test_network_preserves_composition_and_rejoins_two_fragments_once(self):
        triangle = dict(units=[dict(B, ratio=1), dict(J, name='J', ratio=2)], sample_size=3,
                        pairs=NET['pairs'], backbone=NET['backbone'], focus=dict(junction=True), seed=1)
        _, state, _ = simulate(self.root / 'branch', [
            setup(triangle), CUT, DECIDE, reveal('s2', 'mol_2'), reveal('s1', 'mol_3')])
        sample = state['material_sample']
        self.assertEqual([t['count'] for t in sample['types']], [1, 2])
        joined = state['journal']['branch5']['result']['added']
        self.assertEqual(len(joined['joins']), 2)
        self.assertEqual(joined['merged_mol_ids'], ['mol_2'])
        pool = state['material_pool']
        self.assertEqual(len(pool['sample']['nodes']), 3)
        mol, = pool['molecules']
        self.assertEqual(len(mol['atoms']), 6)
        self.assertNotIn([1, 2], [b['atoms'] for b in mol['bonds']])
        initial, = endpoints._inputs(state)
        self.assertIn([1, 2], [b['atoms'] for b in initial['bonds']])
        self.assertFalse(endpoints.missing(state, dict(cleaved=['[C:1]-[C:2]'])))
        self.assertTrue(endpoints.missing(state, dict(same=True)))

    def test_no_manual_replacement_or_extra_material_on_exhaustion(self):
        tiny = dict(LINE, units=[dict(A, ratio=1)], sample_size=2, seed=2)
        _, state, _ = simulate(self.root / 'small', [
            setup(tiny), reveal('s1', segment_smiles='*N*', insert='s1'), reveal('s2'), reveal('s1')])
        result = lambda i: state['journal']['small' + str(i)]['result']
        self.assertEqual(result(2)['reason_code'], 'sample_invalid')
        self.assertEqual(result(3)['reason_code'], 'sample_context_unknown')
        self.assertEqual(result(1)['pool'], result(3)['pool'])
        self.assertEqual(result(4)['status'], 'accepted')
        self.assertEqual(len(state['material_sample']['nodes']), 2)
        self.assertEqual(state['material_sample'], sample_graph.create(tiny))

    def test_reject_inconsistent_samples_without_committing_a_draw(self):
        variants = [{k: v for k, v in NET.items() if k != 'backbone'},
                    dict(NET, sample_size=99), dict(NET, backbone={'lengths': [40, 40]}),
                    dict(NET, backbone={'ports': ['L', 'X']}), dict(NET, junction_fraction=0.6), dict(NET, junction_fraction=0.105),
                    dict(NET, pairs=[['L', 'R']]), dict(NET, pairs=[['L', 'R'], ['R', 'X']]),
                    dict(LINE, focus=dict(name='missing')), dict(LINE, junction_fraction=0.1),
                    dict(LINE, units=[dict(LINE['units'][0], smiles='*CC(*)*')])]
        _, s, _ = simulate(self.root / 'bad', [setup(v) for v in variants])
        self.assertTrue(all(v['result'].get('reason_code') == 'sample_invalid' for v in s['journal'].values()))
        self.assertFalse(s['material_pool']['established'])
        self.assertNotIn('material_sample', s)

    def test_ratio_normalization_scale_and_focus(self):
        base = sample_graph.create(NET)
        for a, b in [(60, 40), (600, 400), (0.6, 0.4)]:
            spec = dict(NET, units=[dict(B, junction=J, ratio=b), dict(A, ratio=a)])
            self.assertEqual(sample_graph.create(spec), base)
        scaled = sample_graph.create(dict(NET, sample_size=200))
        self.assertEqual([t['count'] for t in scaled['types']], [120, 60, 20])
        self.assertNotEqual(scaled['id'], base['id'])
        start_a = sample_graph.create(dict(NET, focus={'name': 'A'}))
        self.assertEqual((start_a['id'], start_a['nodes']), (base['id'], base['nodes']))
        self.assertNotEqual(start_a['root'], base['root'])
        self.assertEqual(start_a['nodes'][start_a['root']]['kind'], 0)

    def test_backbones_crosslinks_and_unconstrained_networks(self):
        for cyclic in (False, True):
            spec = dict(NET, backbone=dict(ports=['L', 'R'], lengths=[40, 60], cyclic=cyclic))
            nodes = sample_graph.create(spec)['nodes']
            for a, b in [(0, 40), (40, 100)]:
                for i in range(a, b):
                    nxt = nodes[i]['links']['s2']
                    self.assertEqual(nxt, [i + 1, 's1'] if i < b-1 else [a, 's1'] if cyclic else None)
                self.assertEqual(nodes[a]['links']['s1'], [b-1, 's2'] if cyclic else None)
            edges = [(i, n['links']['s3'][0]) for i, n in enumerate(nodes) if 's3' in n['links']]
            self.assertEqual(len(edges), 10)
            self.assertTrue(any(i < 40 <= j for i, j in edges))
            self.assertTrue(any(i < j < 40 or 40 <= i < j for i, j in edges))

        # Without preformed chains, legitimate small components must survive.
        free = dict(NET, backbone=None)
        graph = sample_graph.create(free)
        self.assertTrue(all(all(n['links'].values()) for n in graph['nodes']))
        _, state, _ = simulate(self.root / 'nochain', [setup(free)])
        self.assertEqual(state['material_sample'], graph)
        self.assertIsNone(state['material_pool']['sample']['backbone'])

    def test_cyclic_and_closed_components_are_not_resampled(self):
        ring = dict(LINE, units=[dict(A, ratio=1)], sample_size=6,
                    backbone=dict(lengths=[3, 3], cyclic=True))
        _, state, _ = simulate(self.root / 'ring', [setup(ring), reveal('s2'), reveal('s1')])
        self.assertEqual(len(state['material_sample']['nodes']), 6)
        pool = state['material_pool']
        self.assertEqual(len(pool['sample']['nodes']), 3)
        self.assertEqual(pool['molecules'][0]['open_sites'], [])
        self.assertEqual(len(state['journal']['ring3']['result']['added']['joins']), 2)
        self.assertEqual(len(pool['molecules'][0]['atoms']), 9)

    def test_unconstrained_pairing_keeps_a_small_closed_component(self):
        # Each traversal starts from a different port on the same three-port residue.
        spec = dict(NET, backbone=None, seed=1438)
        samples = []
        for port in ('s1', 's2', 's3'):
            state = dict(n=1, journal={}, exploration_log=[])
            session.execute(self.root, state, *setup(spec), 'start')
            samples.append(state['material_sample'])
            initial = state['material_pool']['sample']
            self.assertEqual((initial['sample_size'], initial['component_size'], len(initial['nodes'])), (100, 4, 1))
            while port:
                status = session.execute(self.root, state, *reveal(port), port)
                self.assertEqual(status['status'], 'accepted')
                mol, = state['material_pool']['molecules']
                port = next((p['site'] for p in mol['open_sites']), None)
            self.assertEqual(len(state['material_pool']['sample']['nodes']), 4)
            self.assertEqual((len(mol['atoms']), len(mol['bonds'])), (10, 11))
        self.assertEqual(samples[0], samples[1])
        self.assertEqual(samples[1], samples[2])

    def test_sparse_junctions_can_use_every_seed_without_redrawing(self):
        for layout in (NET['backbone'], None):
            for seed in range(128):
                graph = sample_graph.create(dict(NET, junction_fraction=0.02, seed=seed, backbone=layout))
                nodes = graph['nodes']
                i, j = (i for i, node in enumerate(nodes) if 's3' in node['links'])
                self.assertEqual(nodes[i]['links']['s3'], [j, 's3'])
                self.assertNotIn(j, [n[0] for p, n in nodes[i]['links'].items() if n and p != 's3'])

    def test_sample_unknown_boundary_has_no_fabricated_neighbour(self):
        spec = dict(LINE, units=[dict(A, ratio=1)], sample_size=1)
        _, state, _ = simulate(self.root / 'limit', [setup(spec), CUT, DECIDE, CONFIRM])
        self.assertEqual(pathway.last_check(state)['unresolved'], ['chain ' + GOAL])
        self.assertFalse(pathway.confirmed(state))

    def test_all_ports_joined_is_still_a_chain_until_the_backbone_is_broken(self):
        ring = dict(LINE, units=[dict(A, ratio=1)], sample_size=3, backbone=dict(cyclic=True), seed=1)
        for label, ops in [('hidden', [CUT, DECIDE]),
                           ('before', [reveal('s2'), reveal('s1'), CUT, DECIDE]),
                           ('after', [CUT, DECIDE, reveal('s1', 'mol_3'), reveal('s1', 'mol_2')])]:
            result, state, _ = simulate(self.root / label, [setup(ring), *ops, CONFIRM])
            self.assertTrue(result['endpoint_verified'], label)
            self.assertEqual(bool(pathway.last_check(state)['across_units']), label == 'hidden')
            self.assertEqual(len(state['material_pool']['molecules']), 2 if label == 'hidden' else 1)
            self.assertFalse(endpoints.missing(state, dict(cleaved=['[O:1]-[C:2]'])))
            if label != 'hidden':
                self.assertFalse(state['material_pool']['molecules'][0]['open_sites'])

    def test_two_sided_links_in_a_dense_network(self):
        for sides in (['X', 'X'], ['X', 'Y']):
            form = dict(name='J', ratio=1, smiles='[*:1]C([*:3])C([*:4])[*:2]',
                        ports=['L', 'R', *sides])
            for layout in (None, dict(cyclic=True)):
                for seed in range(32):
                    spec = dict(units=[form], sample_size=6, seed=seed,
                                pairs=[['L', 'R'], sides], backbone=layout)
                    nodes = sample_graph.create(spec)['nodes']
                    for i, node in enumerate(nodes):
                        self.assertEqual(len({i, *(v[0] for v in node['links'].values())}), 5)
                        for port, (j, q) in node['links'].items():
                            self.assertEqual(nodes[j]['links'][q], [i, port])

    def test_old_session_does_not_invent_unassigned_links(self):
        old = dict(units=[dict(A, count=2)], seed=7, pairs=[['L', 'R']])
        archived = dict(id='existing', seed=7, spec=old, junction_fraction=0,
                        types=[dict(A, ports=dict(s1='L', s2='R'), count=2)],
                        nodes=[dict(kind=0, links=dict(s1=[1, 's2'], s2=None)),
                               dict(kind=0, links=dict(s2=[0, 's1']))])
        state = dict(n=1, journal={}, material_sample=deepcopy(archived))
        for i, op in enumerate([setup(old), reveal('s1')]):
            result = session.execute(self.root, state, *op, str(i))
            self.assertEqual(result['status'], 'accepted')
        boundary, = result['added']['open_sites']
        result = session.execute(self.root, state, *reveal(boundary), 'unassigned')
        self.assertEqual(result['reason_code'], 'sample_context_unknown')
        self.assertNotIn('component_size', state['material_pool']['sample'])
        self.assertEqual(state['material_sample'], archived)

    def test_reciprocal_links_counts_and_seeds(self):
        for spec in [LINE, NET, dict(NET, backbone=None), dict(NET, backbone=dict(cyclic=True))]:
            for seed in range(12):
                sample = sample_graph.create(dict(spec, seed=seed))
                counts = Counter(n['kind'] for n in sample['nodes'])
                for i, t in enumerate(sample['types']):
                    self.assertEqual(t['count'], counts[i])
                for i, node in enumerate(sample['nodes']):
                    neighbours = set()
                    for port, mate in node['links'].items():
                        if not mate:
                            continue
                        other, p = mate
                        self.assertNotEqual(other, i)
                        self.assertNotIn(other, neighbours)
                        neighbours.add(other)
                        partner = sample['nodes'][other]
                        self.assertEqual(partner['links'][p], [i, port])
                        labels = [sample['types'][n['kind']]['ports'][k] for n, k in ((node, port), (partner, p))]
                        self.assertEqual(sample['partners'][labels[0]], labels[1])
        # Neither the question nor the requested product enters the draw.
        _, a, _ = simulate(self.root / 'target1', [setup(LINE), reveal('s2')])
        _, b, _ = simulate(self.root / 'target2', [setup(LINE, 'N=O'), reveal('s2')])
        self.assertEqual(a['material_sample'], b['material_sample'])
        self.assertEqual(a['material_pool'], b['material_pool'])
