"""Port-driven expansions on periodic graphs. No benchmark molecules or remote model."""
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_continuations import CELL, LINKS, CUT, start
from test_session import CONFIRM, DECIDE, simulate
from polymer_mechanism_agent import continuations, endpoints, pathway, session

SQUARE = '[*:1]C([*:2])([*:3])[*:4]'
AXES = [LINKS[0], dict(LINKS[1], offset=[0, 1, 0])]
FACES = {'s1': (1, 0), 's2': (-1, 0), 's3': (0, 1), 's4': (0, -1)}
LADDER = start(CELL, '[CH;D2]~[CH;D3]', dict(connections=LINKS))
GRID = start(SQUARE, '[C;D3]', dict(connections=AXES))


def reveal(site, mol_id=None, **kw):
    if mol_id:
        kw['mol_id'] = mol_id
    return 'expand_chain', dict(at=site, **kw)


def bonds(mol):
    return {tuple(sorted(b['atoms'])) for b in mol['bonds']}


class NetworkExpansionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name,
                         POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json'))
        env.start()
        self.addCleanup(env.stop)

    def test_ring_membership_may_require_a_larger_neighbourhood_than_the_bond(self):
        name, args = GRID
        initial = name, dict(args, endpoint={'cleaved':['[C;R:1]@[C;R:2]']})
        _, state, _ = simulate(self.root/'boundary', [initial, reveal('s1'), reveal('s3')])
        setup = state['journal']['boundary1']['result']
        self.assertEqual(setup['unresolved_cleavages'], [1])
        self.assertEqual(setup['pool']['max_assigned_atom_number'], 1)
        self.assertEqual(endpoints.recheck_inputs(state), {'missing':[], 'unresolved':[]})
        self.assertEqual(state['material_pool']['max_assigned_atom_number'], 3)

    def call(self, state, op):
        name, args = op
        cid = 'more' + str(len(state['journal']))
        result = session.execute(self.root, state, name, args, cid)
        state['journal'][cid] = dict(tool=name, result=result)
        return result

    def expand_from(self, state, position, port):
        (mol_id, site), = [(m['mol_id'], s['site']) for m in state['material_pool']['molecules']
                           for s in m['open_sites'] if tuple(s['cell']) == position and s['boundary'] == '1:' + port]
        result = self.call(state, reveal(site, mol_id))
        self.assertEqual(result['status'], 'accepted', result.get('reason'))
        return result['added']

    def test_two_ports_rejoin_fragments_without_reversing_chemistry(self):
        _, state, _ = simulate(self.root / 'split', [LADDER, CUT, DECIDE, reveal('s1', 'mol_2'), CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(state['n'], 2)
        added = state['journal']['split4']['result']['added']
        self.assertEqual(added['merged_mol_ids'], ['mol_3'])
        self.assertEqual({s['mol_id'] for s in added['joins']}, {'mol_2', 'mol_3'})
        self.assertEqual(added['atoms'], [3, 4])
        mol, = state['material_pool']['molecules']
        self.assertEqual(bonds(mol), {(1, 3), (2, 4), (3, 4)})
        self.assertEqual([a['unpaired_electrons'] for a in mol['atoms']], [1, 1, 0, 0])
        original, = endpoints._inputs(state)
        self.assertEqual(bonds(original), bonds(mol) | {(1, 2)})
        self.assertFalse(pathway.last_check(state)['across_units'])
        self.assertEqual(endpoints.assess(state, dict(formed=['C1CCC1']))['missing'], ['formed C1CCC1'])
        # The other side can still be opened from either of the old fragments.
        back = self.expand_from(state, (0, 0, 0), 's4')
        self.assertEqual(back['cell'], [-1, 0, 0])
        self.assertEqual(len(back['joins']), 2)
        self.assertFalse(pathway.confirmed(state))
        self.assertFalse(endpoints.missing(state, state['endpoint']))
        initial = state['exploration_log'][0]['pool_before']
        self.call(state, ('withdraw_steps', {'k': 1}))
        self.assertEqual(state['material_pool'], initial)
        self.assertEqual(self.expand_from(state, (0, 0, 0), 's3')['atoms'], [3, 4])

    def test_close_a_hole_from_one_port_without_duplicate_atoms(self):
        _, state, _ = simulate(self.root / 'hole', [GRID])
        ids = {(0, 0): 1}
        # Walk round the perimeter of a 3 x 3 grid, fill its centre last.
        for src, port in [((0, 0), 's1'), ((1, 0), 's1'), ((2, 0), 's3'), ((2, 1), 's3'),
                          ((2, 2), 's2'), ((1, 2), 's2'), ((0, 2), 's4'), ((1, 0), 's3')]:
            added = self.expand_from(state, (*src, 0), port)
            x, y = src
            dx, dy = FACES[port]
            self.assertEqual(added['cell'], [x + dx, y + dy, 0])
            self.assertEqual(len(added['atoms']), 1)
            ids[x + dx, y + dy] = added['atoms'][0]
            # Compare each prefix with the coordinate graph, including every dangling edge.
            mol, = state['material_pool']['molecules']
            expected, open_ends = set(), set()
            for (a, b), atom in ids.items():
                for label, (u, v) in FACES.items():
                    if (a + u, b + v) in ids:
                        expected.add(tuple(sorted((atom, ids[a + u, b + v]))))
                    else:
                        open_ends.add((atom, '1:' + label, (a, b, 0)))
            self.assertEqual(len(mol['bonds']), len(expected))
            self.assertEqual(bonds(mol), expected)
            self.assertEqual(len(mol['open_sites']), len(open_ends))
            self.assertEqual({(s['atom'], s['boundary'], tuple(s['cell'])) for s in mol['open_sites']}, open_ends)
            self.assertEqual(len(mol['atoms']), len(ids))
            self.assertEqual(state['n'], 1)
            state = json.loads(json.dumps(state))
        self.assertEqual(len(added['joins']), 4)
        self.assertEqual(added['open_sites'], [])
        snapshot = deepcopy(state['material_pool'])
        old = added['joins'][1]
        result = self.call(state, reveal(old['site'], old['mol_id']))
        self.assertEqual(result['reason_code'], 'open_site_not_open')
        self.assertEqual(snapshot, state['material_pool'])
        view, = continuations.contextual([(endpoints.graph(mol), True)], snapshot['repeat_units'], 2)
        # Nine actual sites and twelve distinct first neighbours.
        self.assertEqual(sum(bool(a.GetAtomicNum()) for a in view[0].GetAtoms()), 21)

    def test_broken_intercell_bond_does_not_reappear_on_loop_closure(self):
        _, state, _ = simulate(self.root / 'loop', [GRID, reveal('s1'), CUT, DECIDE])
        self.expand_from(state, (0, 0, 0), 's3')
        corner = self.expand_from(state, (1, 0, 0), 's3')
        self.assertEqual(corner['cell'], [1, 1, 0])
        self.assertEqual(len(corner['joins']), 2)
        mol, = state['material_pool']['molecules']
        self.assertEqual(bonds(mol), {(1, 3), (2, 4), (3, 4)})
        initial, = endpoints._inputs(state)
        self.assertEqual(bonds(initial), bonds(mol) | {(1, 2)})
        self.assertFalse(endpoints.missing(state, dict(cleaved=['[C:1]-[C:2]'], chain=['[C;D3]'])))
        view, = continuations.contextual([(endpoints.graph(mol), True)], state['material_pool']['repeat_units'], 3)
        indices = {a.GetIntProp('number'): a.GetIdx() for a in view[0].GetAtoms() if a.GetAtomicNum()}
        self.assertIsNone(view[0].GetBondBetweenAtoms(indices[1], indices[2]))
        self.call(state, ('withdraw_steps', {'k': 1}))
        restored = state['material_pool']
        self.assertEqual(restored['repeat_units'][0]['cells'], [[0, 0, 0], [1, 0, 0]])
        self.assertEqual(bonds(restored['molecules'][0]), {(1, 2)})

    def test_different_networks_can_have_the_same_coordinates(self):
        supply = ('supplement_pool', dict(kind='another_chain', mapped_smiles=CELL,
                                           repeat_units=[dict(component=1, connections=LINKS)]))
        _, state, _ = simulate(self.root / 'two', [LADDER, supply, reveal('s1'), reveal('s1', 'mol_1'),
                                                  reveal('s3', 'mol_2')])
        self.assertEqual(state['journal']['two3']['result']['reason_code'], 'open_site_molecule_ambiguous')
        first, second = state['material_pool']['molecules']
        self.assertEqual(bonds(first), {(1, 2), (5, 6), (1, 5), (2, 6)})
        self.assertEqual(bonds(second), {(3, 4), (7, 8), (3, 7), (4, 8)})
        for unit in state['material_pool']['repeat_units']:
            self.assertEqual(unit['cells'], [[0, 0, 0], [1, 0, 0]])

    def test_negative_offset_and_legacy_seed(self):
        _, state, _ = simulate(self.root / 'old', [LADDER])
        pool = state['material_pool']
        pool['repeat_units'][0].pop('cells')
        for site in pool['molecules'][0]['open_sites']:
            site.pop('cell')
        before = deepcopy(pool)
        for wrong in [dict(segment_smiles='[*:1]N*'), dict(insert='s2')]:
            self.assertEqual(self.call(state, reveal('s2', **wrong))['reason_code'], 'repeat_invalid')
            self.assertEqual(state['material_pool'], before)
        result = self.call(state, reveal('s2', segment_smiles=CELL, insert='s1'))
        self.assertEqual(result['added']['cell'], [-1, 0, 0])
        self.assertEqual(state['material_pool']['repeat_units'][0]['cells'], [[0, 0, 0], [-1, 0, 0]])
        self.assertEqual(state['material_pool']['molecules'][0]['open_sites'][0]['cell'], [0, 0, 0])
        self.assertEqual(self.expand_from(state, (-1, 0, 0), 's4')['cell'], [-2, 0, 0])

    def test_react_on_a_revealed_cell_and_extend_again_from_a_changed_atom(self):
        cut = (CUT[0], dict(CUT[1], atom_roles=dict(a=3, b=4)))
        _, state, _ = simulate(self.root / 'react', [LADDER, reveal('s1'), cut, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(state['n'], 2)
        added = self.expand_from(state, (1, 0, 0), 's1')
        self.assertEqual(added['cell'], [2, 0, 0])
        self.assertEqual(added['atoms'], [5, 6])
        mol, = state['material_pool']['molecules']
        self.assertEqual({a['number'] for a in mol['atoms'] if a['unpaired_electrons']}, {3, 4})
        self.assertEqual(bonds(mol), {(1, 2), (1, 3), (2, 4), (3, 5), (4, 6), (5, 6)})
        self.assertFalse(endpoints.missing(state, state['endpoint']))

    def test_repeated_piece_preserves_written_and_materialized_hydrogens(self):
        cell = '[*:1]C([H])([*:2])NC([*:3])[*:4]'
        _, state, _ = simulate(self.root / 'hydrogen', [
            start(cell, repeat=dict(connections=LINKS)), reveal('s1')])
        mol, = state['material_pool']['molecules']
        self.assertEqual(len(mol['atoms']), 10)
        self.assertEqual(sum(a['element'] == 'H' for a in mol['atoms']), 4)
        self.assertEqual(len(mol['open_sites']), 4)
        endpoints.graph(mol)

    def test_unknown_connectivity_cannot_generate_atoms(self):
        _, state, _ = simulate(self.root / 'random', [start(CELL, repeat=False), reveal('s1')])
        self.assertEqual(state['journal']['random2']['result']['reason_code'], 'segment_smiles_missing')
        self.assertEqual(state['material_pool']['max_assigned_atom_number'], 2)

    def test_six_ports_three_axes_close_a_cube(self):
        cell = '[*:1]C([*:2])([*:3])C([*:4])([*:5])[*:6]'
        links = AXES + [dict(a='s5', b='s6', offset=[0, 0, 1])]
        _, state, _ = simulate(self.root / 'cube', [start(cell, repeat=dict(connections=links))])
        for pos, port in [((0, 0, 0), 's5'), ((0, 0, 0), 's3'), ((0, 0, 0), 's1'),
                          ((0, 1, 0), 's5'), ((1, 0, 0), 's3'), ((1, 0, 0), 's5'), ((1, 1, 0), 's5')]:
            added = self.expand_from(state, pos, port)
        self.assertEqual(added['cell'], [1, 1, 1])
        self.assertEqual(len(added['joins']), 3)
        mol, = state['material_pool']['molecules']
        self.assertEqual((len(mol['atoms']), len(bonds(mol)), len(mol['open_sites'])), (16, 20, 24))
        endpoints.graph(mol)
