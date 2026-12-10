"""Optional electron rearrangement on a rule step: checked, merged into that step, never chosen by the engine."""
import tempfile
import unittest
from pathlib import Path

from polymer_mechanism_agent.session import execute

PVC = '*CC(Cl)CC(Cl)CC(Cl)*'
PAIR = {'bonds': [{'atoms': [2, 4], 'order': 2}],
        'atoms': [{'atom': 2, 'unpaired_electrons': 0}, {'atom': 4, 'unpaired_electrons': 0}]}


def _atoms(pool):
    return {a['number']: a for m in pool['molecules'] for a in m['atoms']}


def _bonds(pool):
    return {tuple(b['atoms']): b['order'] for m in pool['molecules'] for b in m['bonds']}


class ElectronRearrangement(unittest.TestCase):
    def _pvc_after_homolysis(self, root):
        state = {'language': 'en', 'journal': {}, 'messages': []}
        defined = execute(root, state, 'define_structure', {
            'name': 'PVC segment', 'mapped_smiles': PVC, 'assumptions': ['dark'], 'photons': 0}, 'define')
        self.assertEqual(defined['status'], 'accepted')
        step1 = execute(root, state, 'verify_step', {'rule_id': 'radical.sigma_homolysis', 'atom_roles': {'a': 2, 'b': 3}}, 's1')
        self.assertEqual(step1['status'], 'accepted')
        return state

    def test_adjacent_radicals_pair_in_the_same_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = self._pvc_after_homolysis(Path(tmp))
            out = execute(Path(tmp), state, 'verify_step', {
                'rule_id': 'radical.H_atom_abstraction', 'atom_roles': {'a': 3, 'b': 4},
                'electron_rearrangement': PAIR}, 's2')
            self.assertEqual(out['status'], 'accepted')
            self.assertEqual(state['n'], 3)
            atoms, bonds = _atoms(out['pool']), _bonds(out['pool'])
            self.assertEqual(bonds[(2, 4)], 2)
            self.assertEqual((atoms[2]['unpaired_electrons'], atoms[4]['unpaired_electrons']), (0, 0))
            record = out['electron_rearrangement']
            raw = {a['number']: a for m in record['rule_product'] for a in m['atoms']}
            self.assertEqual((raw[2]['unpaired_electrons'], raw[4]['unpaired_electrons']), (1, 1))
            self.assertEqual([m['mol_id'] for m in record['rule_product']],
                             [m['mol_id'] for m in record['rearranged_product']])
            self.assertEqual(state['exploration_log'][-1]['electron_rearrangement'], PAIR)

    def test_without_rearrangement_nothing_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = self._pvc_after_homolysis(Path(tmp))
            out = execute(Path(tmp), state, 'verify_step', {
                'rule_id': 'radical.H_atom_abstraction', 'atom_roles': {'a': 3, 'b': 4}}, 's2')
            self.assertEqual(out['status'], 'accepted')
            self.assertNotIn('electron_rearrangement', out)
            atoms = _atoms(out['pool'])
            self.assertEqual((atoms[2]['unpaired_electrons'], atoms[4]['unpaired_electrons']), (1, 1))

    def test_bad_rearrangements_reject_the_whole_step(self):
        cases = {
            'rearrangement_forms_sigma': {'bonds': [{'atoms': [2, 5], 'order': 1}]},
            'rearrangement_breaks_sigma': {'bonds': [{'atoms': [2, 4], 'order': 0}]},
            'rearrangement_moves_hydrogen': {'atoms': [{'atom': 2, 'hydrogen': 0}]},
            'rearrangement_radical_count': {'atoms': [{'atom': 2, 'unpaired_electrons': 0},
                                                      {'atom': 4, 'unpaired_electrons': 0}]},
            'rearrangement_charge_not_conserved': {'bonds': [{'atoms': [2, 4], 'order': 2}],
                                                   'atoms': [{'atom': 2, 'unpaired_electrons': 0},
                                                             {'atom': 4, 'unpaired_electrons': 0, 'formal_charge': 1}]},
            'rearrangement_outside_product': {'atoms': [{'atom': 99, 'unpaired_electrons': 0}]},
        }
        with tempfile.TemporaryDirectory() as tmp:
            state = self._pvc_after_homolysis(Path(tmp))
            pool, n = state['material_pool'], state['n']
            for code, rearr in cases.items():
                out = execute(Path(tmp), state, 'verify_step', {
                    'rule_id': 'radical.H_atom_abstraction', 'atom_roles': {'a': 3, 'b': 4},
                    'electron_rearrangement': rearr}, 'bad_' + code)
                self.assertEqual(out['status'], 'rejected', code)
                self.assertIn(code, [p['code'] for p in out['problems']])
                self.assertEqual((state['material_pool'], state['n']), (pool, n))

    def test_excited_carbonyl_without_rearrangement_keeps_both_radicals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'journal': {}, 'messages': []}
            execute(root, state, 'define_structure', {
                'name': 'acetone', 'mapped_smiles': 'CC(=O)C', 'assumptions': ['UV light'], 'photons': 1}, 'define')
            out = execute(root, state, 'verify_step', {
                'rule_id': 'photo.absorption.carbonyl', 'atom_roles': {'a': 2, 'b': 3}}, 'hv')
            self.assertEqual(out['status'], 'accepted')
            atoms, bonds = _atoms(out['pool']), _bonds(out['pool'])
            self.assertEqual(bonds[(2, 3)], 1)
            self.assertEqual((atoms[2]['unpaired_electrons'], atoms[3]['unpaired_electrons']), (1, 1))

    def test_phenoxyl_radical_moves_to_para_carbon(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'journal': {}, 'messages': []}
            execute(root, state, 'define_structure', {
                'name': 'phenol and a chlorine atom', 'mapped_smiles': 'Oc1ccccc1.[Cl]',
                'assumptions': ['dark'], 'photons': 0}, 'define')
            pool = state['material_pool']
            atoms = _atoms(pool)
            o = next(n for n, a in atoms.items() if a['element'] == 'O')
            cl = next(n for n, a in atoms.items() if a['element'] == 'Cl')
            bonds = _bonds(pool)
            ring = {}
            for (a, b), order in bonds.items():
                if atoms[a]['element'] == 'C' and atoms[b]['element'] == 'C':
                    ring.setdefault(a, []).append((b, order)); ring.setdefault(b, []).append((a, order))
            ipso = next(c for (a, b) in bonds for c in (a, b) if o in (a, b) and c != o)
            # Walk the ring from ipso along its double bond to para.
            first = next(c for c, order in ring[ipso] if order == 2)
            meta = next(c for c, order in ring[first] if c != ipso)
            para = next(c for c, order in ring[meta] if c != first)
            key = lambda a, b: [min(a, b), max(a, b)]
            rearr = {'bonds': [{'atoms': key(o, ipso), 'order': 2}, {'atoms': key(ipso, first), 'order': 1},
                               {'atoms': key(first, meta), 'order': 2}, {'atoms': key(meta, para), 'order': 1}],
                     'atoms': [{'atom': o, 'unpaired_electrons': 0}, {'atom': para, 'unpaired_electrons': 1}]}
            out = execute(root, state, 'verify_step', {
                'rule_id': 'radical.H_atom_abstraction', 'atom_roles': {'a': cl, 'b': o},
                'electron_rearrangement': rearr}, 'hat')
            self.assertEqual(out['status'], 'accepted', out.get('problems'))
            after = _atoms(out['pool'])
            self.assertEqual((after[o]['unpaired_electrons'], after[para]['unpaired_electrons']), (0, 1))

    def test_enolate_charge_moves_with_lone_pair_bookkeeping(self):
        from disk_backend.src.material_pool import pool_from_store
        from polymer_mechanism_agent import electron_rearrangement as er
        store = {'established': True, 'max_atom_number': 3, 'next_mol_number': 2, 'molecules': [{
            'mol_id': 'mol_1',
            'atoms': [{'number': 1, 'element': 'O', 'formal_charge': -1, 'unpaired_electrons': 0, 'hydrogen': 0},
                      {'number': 2, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 1},
                      {'number': 3, 'element': 'C', 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 2}],
            'bonds': [{'atoms': [1, 2], 'order': 1}, {'atoms': [2, 3], 'order': 2}], 'open_sites': []}]}
        pool = pool_from_store(store)
        replaced = {'new_molecules': [{'mol_id': 'mol_1'}]}
        good = {'bonds': [{'atoms': [1, 2], 'order': 2}, {'atoms': [2, 3], 'order': 1}],
                'atoms': [{'atom': 1, 'formal_charge': 0}, {'atom': 3, 'formal_charge': -1}]}
        self.assertEqual(er.check(pool, replaced, good)[0], [])
        bad = {'bonds': [{'atoms': [1, 2], 'order': 2}, {'atoms': [2, 3], 'order': 1}],
               'atoms': [{'atom': 1, 'formal_charge': 0}, {'atom': 3, 'formal_charge': 1}]}
        self.assertTrue(er.check(pool, replaced, bad)[0])


if __name__ == '__main__':
    unittest.main()
