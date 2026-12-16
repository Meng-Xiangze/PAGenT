"""Structural sampling and reaction rollback, driven through the offline session."""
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
from polymer_mechanism_agent import sampling, session, endpoints, pathway
from disk_backend.src.material_pool import pool_from_store, pool_to_store

LINE = dict(units=[dict(name='A', count=70, smiles='*OCC*', ports=['L', 'R']),
                   dict(name='B', count=30, smiles='*CC(C)*', ports=['L', 'R'])],
            pairs=[['L', 'R']], focus=dict(name='A'), seed=7)
NET = dict(units=[dict(name='A', count=60, smiles='*OCC*', ports=['L', 'R']),
                  dict(name='B', count=40, smiles='*CC*', ports=['L', 'R'],
                       junction=dict(smiles='[*:1]C([*:3])C[*:2]', ports=['L', 'R', 'X']))],
           pairs=[['L', 'R'], ['X', 'X']], focus=dict(junction=True), junction_fraction=0.1, seed=21)


def setup(recipe, goal=GOAL, **kw):
    return ('define_structure', dict(name='Sample', endpoint=dict(chain=[goal]), statistical=recipe,
                                     assumptions=['Equal reactivity of compatible ports.'], **kw))


class SamplingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name,
                         POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json'))
        env.start()
        self.addCleanup(env.stop)

    def test_initial_and_later_residues_use_the_same_draw(self):
        with patch.object(sampling, 'reveal', wraps=sampling.reveal) as draw:
            _, state, _ = simulate(self.root / 'line', [setup(LINE, mapped_smiles='O=O'), reveal('s2')])
        self.assertEqual([c.args[1] for c in draw.call_args_list], [0, 2])
        pool, sample = state['material_pool'], state['material_sample']
        self.assertEqual(len(sample['nodes']), 4)  # two visible, two reserved neighbours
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
        self.assertEqual(state['journal']['conditional4']['result']['reason_code'], 'endpoint_context_unknown')
        self.assertTrue(result['endpoint_verified'])
        self.assertEqual(result['sample_id'], state['material_sample']['id'])
        self.assertEqual(ui.session_info(state)['sample']['id'], result['sample_id'])
        self.assertFalse(endpoints.missing(state, dict(chain=[GOAL])))
        self.assertTrue(endpoints.missing(state, dict(formed=['CC'])))
        self.assertEqual(len(endpoints._inputs(state)), 1)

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

    def test_root_undo_cannot_refresh_sample_or_drop_constraints(self):
        spec = {k: v for k, v in LINE.items() if k != 'seed'}
        regular = ('define_structure', dict(name='Free', mapped_smiles='*CC*',
                                             endpoint=dict(chain=[GOAL]), assumptions=[]))
        with patch.object(sampling, 'randbits', return_value=7) as seed:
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
        with patch.object(sampling, 'randbits', return_value=NET['seed']):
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
            sequence = [0]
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

    def test_network_preserves_composition_and_rejoins_two_fragments_once(self):
        _, state, _ = simulate(self.root / 'branch', [
            setup(NET), CUT, DECIDE, reveal('s2', 'mol_2'), reveal('s1', 'mol_3')])
        sample = state['material_sample']
        self.assertEqual([t['count'] for t in sample['types']], [60, 30, 10])
        self.assertEqual(sample['junction_fraction'], 0.1)
        self.assertEqual(sample['nodes'][0]['kind'], 2)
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
        tiny = dict(LINE, units=[dict(LINE['units'][0], count=2)])
        _, state, _ = simulate(self.root / 'small', [
            setup(tiny), reveal('s1', segment_smiles='*N*', insert='s1'), reveal('s2'), reveal('s1')])
        result = lambda i: state['journal']['small' + str(i)]['result']
        self.assertEqual(result(2)['reason_code'], 'sample_invalid')
        self.assertEqual(result(3)['reason_code'], 'sample_context_unknown')
        self.assertEqual(result(1)['pool'], result(3)['pool'])
        self.assertEqual(result(4)['status'], 'accepted')
        self.assertEqual(len(state['material_sample']['nodes']), 2)
        self.assertEqual(state['material_sample']['remaining'], [0])

    def test_reject_inconsistent_samples_without_committing_a_draw(self):
        variants = [dict(NET, junction_fraction=0.6), dict(NET, junction_fraction=0.105),
                    dict(NET, pairs=[['L', 'R']]), dict(NET, pairs=[['L', 'R'], ['R', 'X']]),
                    dict(LINE, focus=dict(name='missing')), dict(LINE, junction_fraction=0.1),
                    dict(LINE, units=[dict(LINE['units'][0], smiles='*CC(*)*')])]
        _, s, _ = simulate(self.root / 'bad', [setup(v) for v in variants])
        self.assertTrue(all(v['result'].get('reason_code') == 'sample_invalid' for v in s['journal'].values()))
        self.assertFalse(s['material_pool']['established'])
        self.assertNotIn('material_sample', s)

    def test_reciprocal_links_counts_and_seeds(self):
        for spec in [LINE, NET]:
            for seed in range(12):
                sample = sampling.create(dict(spec, seed=seed))
                for j in range(30):
                    if j == len(sample['nodes']):
                        break
                    sampling.reveal(sample, j)
                counts = Counter(n['kind'] for n in sample['nodes'])
                for i, t in enumerate(sample['types']):
                    self.assertEqual(t['count'], counts[i] + sample['remaining'][i])
                    self.assertGreaterEqual(sample['remaining'][i], 0)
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
