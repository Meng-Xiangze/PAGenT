"""Each live five-part rule is executed on named atoms and must change the structure the way its ③ says.

Not a syntax check. Maps are chosen by structure, never by the first ② assignment.
Does not call the model. Does not run a live case.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))

from rdkit import Chem

from disk_backend.src.chemical_state import parse_molecule
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.rule_object import execute_rule, find_rule, load_library, _hydrogen_count


def _token_mol(network, smiles, o2=None):
    token = network.initial(smiles)
    states = {}
    if token.startswith('O|'):
        arr = json.loads(token.split('|', 1)[1])
        mol = parse_molecule(arr[-1])
        term = o2 or arr[1]
        for atom in mol.GetAtoms():
            if atom.GetAtomMapNum():
                states[atom.GetAtomMapNum()] = {'oxygen_term': term}
    else:
        mol = parse_molecule(token.split('|', 1)[-1])
        if o2:
            heavy = [a for a in mol.GetAtoms() if a.GetAtomicNum() > 1]
            if len(heavy) == 2 and all(a.GetSymbol() == 'O' for a in heavy):
                for atom in mol.GetAtoms():
                    if atom.GetAtomMapNum():
                        states[atom.GetAtomMapNum()] = {'oxygen_term': o2}
    return mol, states


def load(*smiles, o2=None):
    return add_mols(UnifiedReactionNetwork(), *smiles, o2=o2)


def add_mols(network, *smiles, o2=None):
    mols, states = [], {}
    for s in smiles:
        mol, st = _token_mol(network, s, o2=o2)
        mols.append(mol)
        states.update(st)
    return mols, states


def atoms(mols):
    return [a for m in mols for a in m.GetAtoms()]


def amap(atom):
    return atom.GetAtomMapNum()


def by_map(mols):
    return {a.GetAtomMapNum(): a for a in atoms(mols)}


def heavy(mols, symbol=None):
    out = [a for a in atoms(mols) if a.GetAtomicNum() > 1]
    if symbol:
        out = [a for a in out if a.GetSymbol() == symbol]
    return out


def order(mols, i, j):
    lookup = {}
    for m in mols:
        for a in m.GetAtoms():
            lookup[a.GetAtomMapNum()] = (m, a.GetIdx())
    if i not in lookup or j not in lookup:
        return 0.0
    mi, ii = lookup[i]
    mj, jj = lookup[j]
    if mi is not mj:
        return 0.0
    bond = mi.GetBondBetweenAtoms(ii, jj)
    return 0.0 if bond is None else bond.GetBondTypeAsDouble()


def rad(mols, i):
    return by_map(mols)[i].GetNumRadicalElectrons()


def chg(mols, i):
    return by_map(mols)[i].GetFormalCharge()


def hcount(mols, i):
    return _hydrogen_count(by_map(mols)[i])


def h_on(mols, i):
    atom = by_map(mols)[i]
    return sorted(n.GetAtomMapNum() for n in atom.GetNeighbors() if n.GetAtomicNum() == 1)


def snapshots(mols):
    return [Chem.MolToSmiles(m) for m in mols]


def run(rule_id, mols, roles, states=None):
    before = snapshots(mols)
    result = execute_rule(rule_id, mols, roles, states or {})
    if not result['ok']:
        raise AssertionError('%s failed: %s' % (rule_id, result['errors']))
    if snapshots(mols) != before:
        raise AssertionError('%s mutated the input molecules' % rule_id)
    return result


def carbon_of(atom, exclude=()):
    hits = [n for n in atom.GetNeighbors()
            if n.GetSymbol() == 'C' and n.GetIdx() not in exclude]
    if len(hits) != 1:
        raise AssertionError('expected one carbon on %s, got %s' % (atom.GetSymbol(), len(hits)))
    return hits[0]


class RuleObjectRuns(unittest.TestCase):
    def test_library_is_five_parts_and_sixty_one_live(self):
        library = load_library()
        self.assertEqual(len(library['entries']), 61)
        self.assertEqual(len({e['rule_id'] for e in library['entries']}), 61)
        for entry in library['entries']:
            self.assertEqual(
                set(entry),
                {'rule_id', 'atom_roles', 'structural_edits',
                 'model_description', 'display'})
            self.assertTrue(entry['atom_roles'])
            self.assertTrue(entry['structural_edits'])
        retired = set(library['catalog_retired_rule_ids'])
        live = {e['rule_id'] for e in library['entries']}
        self.assertFalse(retired & live)
        for name in ('oxygen connectivity search policy',
                     'real polymer continuation expansion',
                     'photon absorption'):
            self.assertIsNone(find_rule(name))
        self.assertIsNotNone(find_rule('photo.absorption.carbon_halogen'))
        self.assertIsNotNone(find_rule('photo.absorption.disulfide'))

    def test_wrong_map_does_not_change_structure(self):
        mols, states = load('CC=O', '[OH-]')
        oxygen = heavy(mols, 'O')
        carbonyl_o = [a for a in oxygen if a.GetFormalCharge() == 0][0]
        nu = [a for a in oxygen if a.GetFormalCharge() == -1][0]
        methyl = [a for a in heavy(mols, 'C') if _hydrogen_count(a) == 3][0]
        before = snapshots(mols)
        result = execute_rule(
            'nucleophilic_carbonyl_addition', mols,
            {'a': amap(nu), 'b': amap(methyl), 'c': amap(carbonyl_o)}, states)
        self.assertFalse(result['ok'])
        self.assertEqual(snapshots(mols), before)

    def test_carbon_halogen_photohomolysis(self):
        mols, states = load('CCl')
        c, cl = heavy(mols, 'C')[0], heavy(mols, 'Cl')[0]
        r = run('photo.absorption.carbon_halogen', mols,
                {'a': amap(c), 'b': amap(cl)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c), amap(cl)), 0)
        self.assertEqual((rad(p, amap(c)), rad(p, amap(cl))), (1, 1))

    def test_halogen_halogen_photohomolysis(self):
        mols, states = load('ClCl')
        a, b = heavy(mols, 'Cl')
        r = run('photo.absorption.halogen_halogen', mols,
                {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 0)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(b))), (1, 1))

    def test_sigma_homolysis(self):
        mols, states = load('CC')
        a, b = heavy(mols, 'C')
        r = run('radical.sigma_homolysis', mols, {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 0)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(b))), (1, 1))

    def test_h_atom_abstraction(self):
        mols, states = load('C[O]', 'CC')
        o = heavy(mols, 'O')[0]
        eth_c = [a for a in mols[1].GetAtoms() if a.GetSymbol() == 'C'][0]
        h_before = h_on(mols, amap(eth_c))
        r = run('radical.H_atom_abstraction', mols,
                {'a': amap(o), 'b': amap(eth_c)}, states)
        p = r['mols']
        self.assertEqual(rad(p, amap(o)), 0)
        self.assertEqual(rad(p, amap(eth_c)), 1)
        self.assertEqual(hcount(p, amap(o)), 1)
        self.assertEqual(hcount(p, amap(eth_c)), 2)
        moved = set(h_before) - set(h_on(p, amap(eth_c)))
        self.assertEqual(len(moved), 1)
        self.assertEqual(h_on(p, amap(o)), sorted(moved))

    def test_atom_abstraction(self):
        mols, states = load('[O-][O]', 'CBr')
        o = [a for a in heavy(mols, 'O') if a.GetNumRadicalElectrons() == 1][0]
        br = heavy(mols, 'Br')[0]
        c = carbon_of(br)
        r = run('radical.atom_abstraction', mols,
                {'a': amap(o), 'b': amap(c), 'c': amap(br)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(o), amap(br)), 1)
        self.assertEqual(order(p, amap(c), amap(br)), 0)
        self.assertEqual(rad(p, amap(c)), 1)
        self.assertEqual(rad(p, amap(o)), 0)

    def test_alkoxy_beta_scission(self):
        mols, states = load('CC[O]')
        o = heavy(mols, 'O')[0]
        b = carbon_of(o)
        c = carbon_of(b, exclude=(o.GetIdx(),))
        r = run('radical.alkoxy_beta_scission', mols,
                {'a': amap(o), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(b), amap(c)), 0)
        self.assertEqual(order(p, amap(o), amap(b)), 2)
        self.assertEqual(rad(p, amap(c)), 1)
        self.assertEqual(rad(p, amap(o)), 0)

    def test_acyloxy_decarboxylation(self):
        mols, states = load('[O]C(=O)C')
        o_rad = [a for a in heavy(mols, 'O') if a.GetNumRadicalElectrons() == 1][0]
        b = carbon_of(o_rad)
        o_d = [a for a in b.GetNeighbors() if a.GetSymbol() == 'O' and a.GetIdx() != o_rad.GetIdx()][0]
        methyl = carbon_of(b, exclude=(o_rad.GetIdx(), o_d.GetIdx()))
        r = run('radical.acyloxy_decarboxylation', mols,
                {'a': amap(o_rad), 'b': amap(b), 'c': amap(methyl), 'd': amap(o_d)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(b), amap(methyl)), 0)
        self.assertEqual(order(p, amap(b), amap(o_rad)), 2)
        self.assertEqual(order(p, amap(b), amap(o_d)), 2)
        self.assertEqual(rad(p, amap(methyl)), 1)
        self.assertEqual(rad(p, amap(o_rad)), 0)

    def test_beta_scission(self):
        mols, states = load('[CH2]CC')
        a = [a for a in heavy(mols, 'C') if a.GetNumRadicalElectrons() == 1][0]
        b = carbon_of(a)
        c = carbon_of(b, exclude=(a.GetIdx(),))
        r = run('radical.beta_scission', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 2)
        self.assertEqual(order(p, amap(b), amap(c)), 0)
        self.assertEqual(rad(p, amap(a)), 0)
        self.assertEqual(rad(p, amap(c)), 1)

    def test_beta_scission_of_trichloromethoxy(self):
        mols, states = load('[O]C(Cl)(Cl)Cl')
        oxygen = [a for a in heavy(mols, 'O') if a.GetNumRadicalElectrons() == 1][0]
        carbon = carbon_of(oxygen)
        chlorine = next(a for a in carbon.GetNeighbors() if a.GetSymbol() == 'Cl')
        r = run('radical.beta_scission', mols,
                {'a': amap(oxygen), 'b': amap(carbon), 'c': amap(chlorine)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(oxygen), amap(carbon)), 2)
        self.assertEqual(order(p, amap(carbon), amap(chlorine)), 0)
        self.assertEqual(rad(p, amap(oxygen)), 0)
        self.assertEqual(rad(p, amap(chlorine)), 1)

    def test_radical_addition_to_pi_bond(self):
        mols, states = load('[CH2]C', 'C=C')
        a = [a for a in mols[0].GetAtoms() if a.GetNumRadicalElectrons() == 1][0]
        b, c = [a for a in mols[1].GetAtoms() if a.GetSymbol() == 'C']
        r = run('radical.radical_addition_to_pi_bond', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(rad(p, amap(a)), 0)
        self.assertEqual(rad(p, amap(c)), 1)

    def test_radical_recombination(self):
        mols, states = load('[CH3]', '[CH3]')
        a, b = heavy(mols, 'C')
        r = run('radical.radical_recombination', mols,
                {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(b))), (0, 0))

    def test_radical_disproportionation(self):
        mols, states = load('[CH2]C', '[CH2]C')
        a = [a for a in mols[0].GetAtoms() if a.GetNumRadicalElectrons() == 1][0]
        b = [a for a in mols[1].GetAtoms() if a.GetNumRadicalElectrons() == 1][0]
        c = carbon_of(b)
        r = run('radical.radical_disproportionation', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(hcount(p, amap(a)), 3)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(rad(p, amap(a)), 0)
        self.assertEqual(rad(p, amap(b)), 0)

    def test_acyl_radical_decarbonylation(self):
        mols, states = load('C[C]=O')
        o = heavy(mols, 'O')[0]
        b = carbon_of(o)
        a = carbon_of(b, exclude=(o.GetIdx(),))
        r = run('radical.acyl_radical_decarbonylation', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(o)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 0)
        self.assertEqual(order(p, amap(b), amap(o)), 3)
        self.assertEqual(rad(p, amap(a)), 1)
        self.assertEqual(rad(p, amap(b)), 0)
        self.assertEqual((chg(p, amap(b)), chg(p, amap(o))), (-1, 1))

    def test_triplet_o2_radical_capture_does_not_keep_x3(self):
        mols, states = load('[CH3]', 'O=O')
        a = heavy(mols, 'C')[0]
        b, c = heavy(mols, 'O')
        self.assertTrue(states)
        r = run('radical.triplet_O2_radical_capture', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(rad(p, amap(c)), 1)
        self.assertEqual(rad(p, amap(a)), 0)
        self.assertFalse(any(v.get('oxygen_term') for v in r['states'].values()))

    def test_singlet_o2_radical_capture_consumes_a1(self):
        mols, states = load('[CH3]', 'O=O', o2='a1Delta_g')
        a = heavy(mols, 'C')[0]
        b, c = heavy(mols, 'O')
        r = run('ros.singlet_O2_radical_capture', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(rad(p, amap(c)), 1)
        self.assertFalse(any(v.get('oxygen_term') == 'a1Delta_g' for v in r['states'].values()))

    def test_triplet_o2_h_abstraction(self):
        mols, states = load('CC', 'O=O')
        a = heavy(mols, 'C')[0]
        b, c = heavy(mols, 'O')
        r = run('radical.triplet_O2_H_abstraction', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(rad(p, amap(a)), 1)
        self.assertEqual(hcount(p, amap(a)), 2)
        self.assertEqual(hcount(p, amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(rad(p, amap(c)), 1)

    def test_proton_transfer_hetero(self):
        mols, states = load('C[O-]', '[OH3+]')
        donor = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == 1][0]
        acc = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        r = run('proton_transfer_hetero', mols, {'a': amap(donor), 'b': amap(acc)}, states)
        p = r['mols']
        self.assertEqual(hcount(p, amap(acc)), 1)
        self.assertEqual(hcount(p, amap(donor)), 2)
        self.assertEqual(chg(p, amap(acc)), 0)
        self.assertEqual(chg(p, amap(donor)), 0)

    def test_sn2(self):
        mols, states = load('CCBr', '[OH-]')
        nu = heavy(mols, 'O')[0]
        br = heavy(mols, 'Br')[0]
        c = carbon_of(br)
        r = run('sp3_nucleophilic_substitution', mols,
                {'a': amap(nu), 'b': amap(c), 'c': amap(br)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(nu), amap(c)), 1)
        self.assertEqual(order(p, amap(c), amap(br)), 0)
        self.assertEqual(chg(p, amap(nu)), 0)
        self.assertEqual(chg(p, amap(br)), -1)

    def test_nucleophilic_carbonyl_addition(self):
        mols, states = load('CC=O', '[OH-]')
        nu = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        o = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == 0][0]
        c = carbon_of(o)
        r = run('nucleophilic_carbonyl_addition', mols,
                {'a': amap(nu), 'b': amap(c), 'c': amap(o)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(nu), amap(c)), 1)
        self.assertEqual(order(p, amap(c), amap(o)), 1)
        self.assertEqual(chg(p, amap(o)), -1)
        self.assertEqual(chg(p, amap(nu)), 0)

    def test_carbonyl_forming_elimination(self):
        mols, states = load('CC([O-])O')
        om = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        c = carbon_of(om)
        oh = [n for n in c.GetNeighbors() if n.GetSymbol() == 'O' and n.GetIdx() != om.GetIdx()][0]
        r = run('carbonyl_forming_elimination', mols,
                {'a': amap(c), 'b': amap(om), 'c': amap(oh)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c), amap(om)), 2)
        self.assertEqual(order(p, amap(c), amap(oh)), 0)
        self.assertEqual(chg(p, amap(om)), 0)
        self.assertEqual(chg(p, amap(oh)), -1)

    def test_e2(self):
        mols, states = load('CCBr', '[OH-]')
        nu = heavy(mols, 'O')[0]
        br = heavy(mols, 'Br')[0]
        c_lg = carbon_of(br)
        c_h = carbon_of(c_lg, exclude=(br.GetIdx(),))
        r = run('beta_elimination_e2', mols,
                {'a': amap(nu), 'b': amap(c_h), 'c': amap(c_lg), 'd': amap(br)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c_h), amap(c_lg)), 2)
        self.assertEqual(order(p, amap(c_lg), amap(br)), 0)
        self.assertEqual(hcount(p, amap(nu)), 2)
        self.assertEqual(chg(p, amap(br)), -1)
        self.assertEqual(chg(p, amap(nu)), 0)

    def test_silicon_addition_then_ligand_departure(self):
        mols, states = load('[SiH3]OC', '[OH-]')
        si = heavy(mols, 'Si')[0]
        existing_o = heavy(mols, 'O')[0]
        nu = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        r = run('tetracoordinate_silicon_addition', mols,
                {'a': amap(si), 'b': amap(nu), 'c': amap(existing_o)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(si), amap(nu)), 1)
        self.assertEqual(chg(p, amap(si)), -1)
        self.assertEqual(si_coord(p, amap(si)), 5)
        r2 = run('pentacoordinate_silicon_ligand_departure', p,
                 {'a': amap(si), 'b': amap(existing_o)}, r['states'])
        p2 = r2['mols']
        self.assertEqual(order(p2, amap(si), amap(existing_o)), 0)
        self.assertEqual(chg(p2, amap(si)), 0)
        self.assertEqual(chg(p2, amap(existing_o)), -1)
        self.assertEqual(order(p2, amap(si), amap(nu)), 1)

    def test_sulfide_peroxide_oxygen_transfer(self):
        mols, states = load('CSC', 'OO')
        s = heavy(mols, 'S')[0]
        b, c = [a for a in mols[1].GetAtoms() if a.GetSymbol() == 'O']
        r = run('sulfide_peroxide_oxygen_transfer', mols,
                {'a': amap(s), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(s), amap(b)), 2)
        self.assertEqual(order(p, amap(b), amap(c)), 0)
        self.assertEqual(hcount(p, amap(c)), 2)
        self.assertEqual(hcount(p, amap(b)), 0)

    def test_phosphite_hydroperoxide_two_step_denney_path(self):
        mols, states = load('COP(OC)OC', 'COO')
        phosphorus = heavy(mols, 'P')[0]
        b = [a for a in mols[1].GetAtoms()
             if a.GetSymbol() == 'O' and hcount(mols, amap(a)) == 1][0]
        c = [a for a in mols[1].GetAtoms()
             if a.GetSymbol() == 'O' and amap(a) != amap(b)][0]
        r1 = run('phosphite_hydroperoxide_ion_pair', mols,
                 {'a': amap(phosphorus), 'b': amap(b), 'c': amap(c)}, states)
        mid = r1['mols']
        self.assertEqual(order(mid, amap(phosphorus), amap(b)), 1)
        self.assertEqual(order(mid, amap(b), amap(c)), 0)
        self.assertEqual(chg(mid, amap(phosphorus)), 1)
        self.assertEqual(chg(mid, amap(c)), -1)
        self.assertEqual(hcount(mid, amap(b)), 1)
        r2 = run('hydroxyphosphonium_alkoxide_proton_transfer', mid,
                 {'a': amap(phosphorus), 'b': amap(b), 'c': amap(c)}, r1['states'])
        p = r2['mols']
        self.assertEqual(order(p, amap(phosphorus), amap(b)), 2)
        self.assertEqual(hcount(p, amap(c)), 1)
        self.assertEqual(hcount(p, amap(b)), 0)
        self.assertEqual(chg(p, amap(phosphorus)), 0)
        self.assertEqual(chg(p, amap(c)), 0)

    def test_co_peroxy_addition(self):
        mols, states = load('CCO[O]', '[C-]#[O+]')
        a = [a for a in heavy(mols, 'O') if a.GetNumRadicalElectrons() == 1][0]
        b = [a for a in heavy(mols, 'C') if a.GetFormalCharge() == -1][0]
        c = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == 1][0]
        r = run('radical.CO_peroxy_addition', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(rad(p, amap(b)), 1)
        self.assertEqual(rad(p, amap(a)), 0)

    def test_carbonyl_and_alkene_excitation_then_alpha_and_beta(self):
        mols, states = load('CC=O')
        o = heavy(mols, 'O')[0]
        a = carbon_of(o)
        methyl = carbon_of(a, exclude=(o.GetIdx(),))
        r = run('photo.absorption.carbonyl', mols, {'a': amap(a), 'b': amap(o)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(o)), 1)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(o))), (1, 1))
        self.assertEqual(r['states'][amap(a)].get('excited_state'), 'S1/T1')

        r2 = run('photo.excited_carbonyl_alpha_cleavage', p,
                 {'a': amap(a), 'b': amap(o), 'c': amap(methyl)}, r['states'])
        p2 = r2['mols']
        self.assertEqual(order(p2, amap(a), amap(methyl)), 0)
        self.assertEqual(order(p2, amap(a), amap(o)), 2)
        self.assertEqual(rad(p2, amap(methyl)), 1)
        self.assertEqual(rad(p2, amap(o)), 0)
        self.assertFalse(any(v.get('excited_state') for v in r2['states'].values()))

        mols, states = load('C=CC=C')
        cs = [a for a in heavy(mols, 'C')]
        ends = [a for a in cs if sum(n.GetSymbol() == 'C' for n in a.GetNeighbors()) == 1]
        a, d = ends
        b = carbon_of(a)
        r = run('photo.absorption.alkene', mols, {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(b))), (1, 1))
        self.assertEqual(r['states'][amap(a)].get('excited_state'), 'S1/T1')

        mols, states = load('CCC=O')
        o = heavy(mols, 'O')[0]
        a = carbon_of(o)
        c = carbon_of(a, exclude=(o.GetIdx(),))
        d = carbon_of(c, exclude=(a.GetIdx(),))
        r = run('photo.absorption.carbonyl', mols, {'a': amap(a), 'b': amap(o)}, states)
        r2 = run('photo.excited_carbonyl_beta_cleavage', r['mols'],
                 {'a': amap(a), 'b': amap(o), 'c': amap(c), 'd': amap(d)}, r['states'])
        p2 = r2['mols']
        self.assertEqual(order(p2, amap(a), amap(c)), 2)
        self.assertEqual(order(p2, amap(c), amap(d)), 0)
        self.assertEqual(rad(p2, amap(a)), 0)
        self.assertEqual(rad(p2, amap(d)), 1)
        self.assertEqual(rad(p2, amap(o)), 1)

    def test_perepoxide_addition_then_allylic_h(self):
        mols, states = load('C=CC', 'O=O', o2='a1Delta_g')
        ch3 = [a for a in heavy(mols, 'C') if _hydrogen_count(a) == 3][0]
        ch = carbon_of(ch3)
        ch2 = carbon_of(ch, exclude=(ch3.GetIdx(),))
        o1, o2 = heavy(mols, 'O')
        r = run('singlet_oxygen_perepoxide_addition', mols,
                {'a': amap(ch2), 'b': amap(ch), 'c': amap(o1), 'd': amap(o2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(ch2), amap(o1)), 1)
        self.assertEqual(order(p, amap(ch), amap(o1)), 1)
        self.assertEqual(chg(p, amap(o1)), 1)
        self.assertEqual(chg(p, amap(o2)), -1)
        self.assertFalse(any(v.get('oxygen_term') == 'a1Delta_g' for v in r['states'].values()))

        r2 = run('perepoxide_allylic_hydrogen_abstraction', p,
                 {'a': amap(ch2), 'b': amap(o1), 'c': amap(ch),
                  'd': amap(ch3), 'e': amap(o2)}, r['states'])
        p2 = r2['mols']
        self.assertEqual(order(p2, amap(ch2), amap(o1)), 0)
        self.assertEqual(order(p2, amap(ch), amap(ch3)), 2)
        self.assertEqual(hcount(p2, amap(o2)), 1)
        self.assertEqual(chg(p2, amap(o1)), 0)
        self.assertEqual(chg(p2, amap(o2)), 0)

    def test_thermal_6pi_closure(self):
        mols, states = load(r'C=C/C=C\C=C')
        cs = heavy(mols, 'C')
        ends = [a for a in cs if sum(n.GetSymbol() == 'C' for n in a.GetNeighbors()) == 1]
        a, f = ends[0], ends[1]
        b = carbon_of(a)
        c = carbon_of(b, exclude=(a.GetIdx(),))
        d = carbon_of(c, exclude=(b.GetIdx(),))
        e = carbon_of(d, exclude=(c.GetIdx(),))
        r = run('concerted.thermal_6pi_electrocyclic', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c),
                 'd': amap(d), 'e': amap(e), 'f': amap(f)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(f)), 1)
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(order(p, amap(c), amap(d)), 1)

    def test_1_5_hydrogen_shift(self):
        mols, states = load('C=CC=CC')
        cs = heavy(mols, 'C')
        ends = [a for a in cs if sum(n.GetSymbol() == 'C' for n in a.GetNeighbors()) == 1]
        ch3 = [a for a in ends if _hydrogen_count(a) == 3][0]
        a = [a for a in ends if a.GetIdx() != ch3.GetIdx()][0]
        b = carbon_of(a)
        c = carbon_of(b, exclude=(a.GetIdx(),))
        d = carbon_of(c, exclude=(b.GetIdx(),))
        r = run('thermal 1,5 hydrogen sigmatropic shift', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c),
                 'd': amap(d), 'e': amap(ch3)}, states)
        p = r['mols']
        self.assertEqual(hcount(p, amap(a)), 3)
        self.assertEqual(hcount(p, amap(ch3)), 2)
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(order(p, amap(d), amap(ch3)), 2)

    def test_1_3_tautomerization(self):
        mols, states = load('C=CO')
        o = heavy(mols, 'O')[0]
        b = carbon_of(o)
        c = carbon_of(b, exclude=(o.GetIdx(),))
        r = run('legacy.1,3-hydrogen_tautomerization', mols,
                {'a': amap(o), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(o), amap(b)), 2)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(hcount(p, amap(c)), 3)
        self.assertEqual(hcount(p, amap(o)), 0)

    def test_1_4_h2_elimination(self):
        mols, states = load('C1C=CCC=C1')
        ch2 = [a for a in heavy(mols, 'C') if _hydrogen_count(a) == 2]
        a = ch2[0]
        b = [n for n in a.GetNeighbors() if n.GetSymbol() == 'C'][0]
        c = carbon_of(b, exclude=(a.GetIdx(),))
        d = carbon_of(c, exclude=(b.GetIdx(),))
        r = run('concerted.thermal_1,4_molecular_H2_elimination', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c), 'd': amap(d)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 2)
        self.assertEqual(order(p, amap(b), amap(c)), 1)
        self.assertEqual(order(p, amap(c), amap(d)), 2)
        h_atoms = [a for a in atoms(p) if a.GetAtomicNum() == 1]
        h2 = None
        for x in h_atoms:
            ys = [n for n in x.GetNeighbors() if n.GetAtomicNum() == 1]
            if ys:
                h2 = (x, ys[0])
                break
        self.assertIsNotNone(h2)
        self.assertEqual(h2[0].GetOwningMol().GetBondBetweenAtoms(
            h2[0].GetIdx(), h2[1].GetIdx()).GetBondTypeAsDouble(), 1)

    def test_qooh_cyclic_ether(self):
        mols, states = load('[CH2]CCOO')
        a = [a for a in heavy(mols, 'C') if a.GetNumRadicalElectrons() == 1][0]
        oo = heavy(mols, 'O')
        b = [a for a in oo if any(n.GetSymbol() == 'C' for n in a.GetNeighbors())][0]
        c = [n for n in b.GetNeighbors() if n.GetSymbol() == 'O'][0]
        d = carbon_of(b)
        r = run('legacy.QOOH_cyclic_ether_/_OH_concerted', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c), 'd': amap(d)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 0)
        self.assertEqual(rad(p, amap(a)), 0)
        self.assertEqual(rad(p, amap(c)), 1)

    def test_korcek_cyclization(self):
        mols, states = load('O=CCCOO')
        oa = [a for a in heavy(mols, 'O') if any(
            bond.GetBondTypeAsDouble() == 2 for bond in a.GetBonds())][0]
        c1 = carbon_of(oa)
        c2 = carbon_of(c1, exclude=(oa.GetIdx(),))
        c3 = carbon_of(c2, exclude=(c1.GetIdx(),))
        ob = [n for n in c3.GetNeighbors() if n.GetSymbol() == 'O'][0]
        oc = [n for n in ob.GetNeighbors() if n.GetSymbol() == 'O'][0]
        r = run('legacy.Korcek_gamma-ketohydroperoxide_cyclization', mols,
                {'a': amap(oa), 'b': amap(c1), 'c': amap(c2),
                 'd': amap(c3), 'e': amap(ob), 'f': amap(oc)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(oa), amap(c1)), 1)
        self.assertEqual(order(p, amap(c1), amap(oc)), 1)
        self.assertEqual(hcount(p, amap(oa)), 1)
        self.assertEqual(hcount(p, amap(oc)), 0)

    def test_korcek_fragmentation(self):
        mols, states = load('OC1OOCC1')
        oh = [a for a in heavy(mols, 'O') if any(n.GetAtomicNum() == 1 for n in a.GetNeighbors())][0]
        c1 = carbon_of(oh)
        f = [n for n in c1.GetNeighbors() if n.GetSymbol() == 'O' and n.GetIdx() != oh.GetIdx()][0]
        e = [n for n in f.GetNeighbors() if n.GetSymbol() == 'O'][0]
        d = carbon_of(e, exclude=(f.GetIdx(),))
        c = carbon_of(c1, exclude=(oh.GetIdx(), f.GetIdx()))
        r = run('legacy.Korcek_cyclic_peroxide_concerted_fragmentation', mols,
                {'a': amap(c1), 'b': amap(oh), 'c': amap(c),
                 'd': amap(d), 'e': amap(e), 'f': amap(f)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c1), amap(f)), 2)
        self.assertEqual(order(p, amap(f), amap(e)), 0)
        self.assertEqual(order(p, amap(e), amap(d)), 2)
        self.assertEqual(order(p, amap(d), amap(c)), 0)
        self.assertEqual(hcount(p, amap(c)), 3)

    def test_singlet_diene_diradical_then_closure(self):
        mols, states = load('C=CC=C', 'O=O', o2='a1Delta_g')
        ends = [a for a in heavy(mols, 'C')
                if sum(n.GetSymbol() == 'C' for n in a.GetNeighbors()) == 1]
        a = ends[0]
        b = carbon_of(a)
        c = carbon_of(b, exclude=(a.GetIdx(),))
        d = carbon_of(c, exclude=(b.GetIdx(),))
        o1, o2 = heavy(mols, 'O')
        r = run('ros.singlet_O2_diene_diradical_addition', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c), 'd': amap(d),
                 'o1': amap(o1), 'o2': amap(o2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(o1)), 1)
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(o1), amap(o2)), 1)
        self.assertEqual(rad(p, amap(b)), 1)
        self.assertEqual(rad(p, amap(o2)), 1)

        mols, states = load('[O]OC[CH]C=C')
        o2 = [a for a in heavy(mols, 'O') if a.GetNumRadicalElectrons() == 1][0]
        o1 = [n for n in o2.GetNeighbors() if n.GetSymbol() == 'O'][0]
        a = carbon_of(o1)
        b = [x for x in heavy(mols, 'C') if x.GetNumRadicalElectrons() == 1][0]
        c = carbon_of(b, exclude=(a.GetIdx(),))
        d = carbon_of(c, exclude=(b.GetIdx(),))
        r = run('ros.diene_peroxide_diradical_ring_closure', mols,
                {'o1': amap(o1), 'o2': amap(o2), 'a': amap(a),
                 'b': amap(b), 'c': amap(c), 'd': amap(d)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(o2), amap(d)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(order(p, amap(c), amap(d)), 1)
        self.assertEqual((rad(p, amap(o2)), rad(p, amap(b))), (0, 0))

    def test_singlet_diene_4_2(self):
        mols, states = load('C=CC=C', 'O=O', o2='a1Delta_g')
        ends = [a for a in heavy(mols, 'C')
                if sum(n.GetSymbol() == 'C' for n in a.GetNeighbors()) == 1]
        a, d = ends
        b = carbon_of(a)
        c = carbon_of(d)
        o1, o2 = heavy(mols, 'O')
        r = run('singlet_oxygen_diene_4_2_cycloaddition', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c),
                 'd': amap(d), 'o1': amap(o1), 'o2': amap(o2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(o1)), 1)
        self.assertEqual(order(p, amap(d), amap(o2)), 1)
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)

    def test_persulfoxide_addition_then_outer_transfer(self):
        network = UnifiedReactionNetwork()
        mols, states = add_mols(network, 'CSC', 'O=O', o2='a1Delta_g')
        s = heavy(mols, 'S')[0]
        o1, o2 = heavy(mols, 'O')
        r = run('ros.singlet_O2_sulfide_persulfoxide_addition', mols,
                {'s': amap(s), 'o1': amap(o1), 'o2': amap(o2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(s), amap(o1)), 1)
        self.assertEqual(chg(p, amap(s)), 1)
        self.assertEqual(chg(p, amap(o2)), -1)

        extra, extra_st = add_mols(network, 'CSC')
        t_s = heavy(extra, 'S')[0]
        r2 = run('ros.persulfoxide_outer_oxygen_transfer', p + extra,
                 {'s': amap(s), 'o1': amap(o1), 'o2': amap(o2), 't': amap(t_s)},
                 {**r['states'], **extra_st})
        p2 = r2['mols']
        self.assertEqual(order(p2, amap(s), amap(o1)), 2)
        self.assertEqual(order(p2, amap(o1), amap(o2)), 0)
        self.assertEqual(order(p2, amap(t_s), amap(o2)), 2)
        self.assertEqual(chg(p2, amap(s)), 0)
        self.assertEqual(chg(p2, amap(o2)), 0)

    def test_hydroperoxysulfonium_alkoxide_addition(self):
        mols, states = load('C[S+](C)OO', '[OH-]')
        s = heavy(mols, 'S')[0]
        nu = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        r = run('hydroperoxysulfonium_alkoxide_addition', mols,
                {'s': amap(s), 'o': amap(nu)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(s), amap(nu)), 1)
        self.assertEqual(chg(p, amap(s)), 0)
        self.assertEqual(chg(p, amap(nu)), 0)

    def test_superoxide_o_alkyl_and_protonation(self):
        mols, states = load('[O-][O]', 'CBr')
        a = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        x = [n for n in a.GetNeighbors() if n.GetSymbol() == 'O'][0]
        br = heavy(mols, 'Br')[0]
        b = carbon_of(br)
        r = run('superoxide O-alkyl substitution', mols,
                {'a': amap(a), 'x': amap(x), 'b': amap(b), 'c': amap(br)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(br)), 0)
        self.assertEqual(chg(p, amap(a)), 0)
        self.assertEqual(chg(p, amap(br)), -1)

        mols, states = load('[O-][O]', '[OH3+]')
        b = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        x = [n for n in b.GetNeighbors() if n.GetSymbol() == 'O'][0]
        donor = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == 1][0]
        r = run('superoxide protonation', mols,
                {'a': amap(donor), 'b': amap(b), 'x': amap(x)}, states)
        p = r['mols']
        self.assertEqual(hcount(p, amap(b)), 1)
        self.assertEqual(chg(p, amap(b)), 0)
        self.assertEqual(rad(p, amap(x)), 1)

    def test_six_center_elimination_on_phenyl_acetate(self):
        mols, states = load('CC(=O)Oc1ccccc1')
        co = [a for a in heavy(mols, 'O') if any(
            bond.GetBondTypeAsDouble() == 2 for bond in a.GetBonds())][0]
        cd = carbon_of(co)
        ester = [n for n in cd.GetNeighbors() if n.GetSymbol() == 'O' and n.GetIdx() != co.GetIdx()][0]
        ipso = [n for n in ester.GetNeighbors() if n.GetSymbol() == 'C' and n.GetIsAromatic()][0]
        ortho = [n for n in ipso.GetNeighbors() if n.GetSymbol() == 'C' and n.GetIsAromatic()][0]
        r = run('legacy.closed-shell_six-center_elimination', mols,
                {'a': amap(ortho), 'b': amap(ipso), 'c': amap(ester),
                 'd': amap(cd), 'e': amap(co)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(ortho), amap(ipso)), 2)
        self.assertEqual(order(p, amap(ipso), amap(ester)), 0)
        self.assertEqual(order(p, amap(ester), amap(cd)), 2)
        self.assertEqual(order(p, amap(cd), amap(co)), 1)
        self.assertEqual(hcount(p, amap(co)), 1)

    def test_singlet_oxygen_physical_deactivation(self):
        mols, states = load('O=O', o2='a1Delta_g')
        a, b = heavy(mols, 'O')
        r = run('singlet_oxygen.physical_deactivation', mols,
                {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 2)
        self.assertEqual(r['states'][amap(a)].get('oxygen_term'), 'X3Sigma_g-')

    def test_hydroperoxyl_disproportionation_and_electron_transfer(self):
        mols, states = load('O[O]', 'O[O]')
        def ends(m):
            t = [a for a in m.GetAtoms() if a.GetSymbol() == 'O' and a.GetNumRadicalElectrons()][0]
            h = [n for n in t.GetNeighbors() if n.GetSymbol() == 'O'][0]
            return h, t
        a, b = ends(mols[0])
        d, c = ends(mols[1])
        r = run('ros.hydroperoxyl_H-atom_disproportionation', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c), 'd': amap(d)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 2)
        self.assertEqual(hcount(p, amap(c)), 1)
        self.assertEqual((rad(p, amap(b)), rad(p, amap(c))), (0, 0))
        self.assertEqual(r['states'][amap(a)].get('oxygen_term'), 'X3Sigma_g-')

        mols, states = load('O[O]', '[O-][O]')
        t = [a for a in mols[0].GetAtoms() if a.GetSymbol() == 'O' and a.GetNumRadicalElectrons()][0]
        h = [n for n in t.GetNeighbors() if n.GetSymbol() == 'O'][0]
        b = [a for a in mols[1].GetAtoms() if a.GetSymbol() == 'O' and a.GetFormalCharge() == -1][0]
        c = [n for n in b.GetNeighbors() if n.GetSymbol() == 'O'][0]
        r = run('ros.hydroperoxyl_superoxide_electron_transfer', mols,
                {'a': amap(t), 'h': amap(h), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(chg(p, amap(t)), -1)
        self.assertEqual(chg(p, amap(b)), 0)
        self.assertEqual(r['states'][amap(b)].get('oxygen_term'), 'X3Sigma_g-')

    def test_c_halogen_heterolysis_and_halide_beta_h(self):
        mols, states = load('C=CCCl')
        cl = heavy(mols, 'Cl')[0]
        c = carbon_of(cl)
        r = run('c_halogen_heterolysis', mols, {'a': amap(c), 'b': amap(cl)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c), amap(cl)), 0)
        self.assertEqual(chg(p, amap(c)), 1)
        self.assertEqual(chg(p, amap(cl)), -1)

        mols, states = load('C[CH2+]', '[Cl-]')
        a = [a for a in heavy(mols, 'C') if a.GetFormalCharge() == 1][0]
        b = carbon_of(a)
        cl = heavy(mols, 'Cl')[0]
        r = run('halide_beta_h_abstraction', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(cl)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 2)
        self.assertEqual(hcount(p, amap(cl)), 1)
        self.assertEqual(chg(p, amap(a)), 0)
        self.assertEqual(chg(p, amap(cl)), 0)

    def test_peroxide_and_disulfide_photohomolysis(self):
        mols, states = load('COO')
        o_c, o_h = None, None
        for a in heavy(mols, 'O'):
            if any(n.GetSymbol() == 'C' for n in a.GetNeighbors()):
                o_c = a
            else:
                o_h = a
        r = run('photo.absorption.peroxide', mols,
                {'a': amap(o_c), 'b': amap(o_h)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(o_c), amap(o_h)), 0)
        self.assertEqual((rad(p, amap(o_c)), rad(p, amap(o_h))), (1, 1))

        mols, states = load('CSSC')
        s1, s2 = heavy(mols, 'S')
        r = run('photo.absorption.disulfide', mols,
                {'a': amap(s1), 'b': amap(s2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(s1), amap(s2)), 0)
        self.assertEqual((rad(p, amap(s1)), rad(p, amap(s2))), (1, 1))

    def test_ozone_cycloaddition_cycloreversion_dioxirane(self):
        mols, states = load('C=C', '[O-][O+]=O')
        a, b = heavy(mols, 'C')
        os_ = heavy(mols, 'O')
        minus = [a for a in os_ if a.GetFormalCharge() == -1][0]
        plus = [a for a in os_ if a.GetFormalCharge() == 1][0]
        terminal = [a for a in os_ if a.GetFormalCharge() == 0][0]
        r = run('dipolar_3_2_cycloaddition', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(minus),
                 'd': amap(plus), 'e': amap(terminal)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(a), amap(minus)), 1)
        self.assertEqual(order(p, amap(b), amap(terminal)), 1)
        self.assertEqual(order(p, amap(plus), amap(terminal)), 1)
        self.assertEqual(chg(p, amap(plus)), 0)
        self.assertEqual(chg(p, amap(minus)), 0)

        mols, states = load('C1COOO1')
        cs = heavy(mols, 'C')
        os_ = heavy(mols, 'O')
        c1, c2 = cs
        o_on_c1 = [n for n in c1.GetNeighbors() if n.GetSymbol() == 'O'][0]
        o_on_c2 = [n for n in c2.GetNeighbors() if n.GetSymbol() == 'O'][0]
        central = [a for a in os_ if a.GetIdx() not in (o_on_c1.GetIdx(), o_on_c2.GetIdx())][0]
        r = run('primary_ozonide_cycloreversion', mols,
                {'a': amap(c1), 'b': amap(c2), 'c': amap(o_on_c1),
                 'd': amap(central), 'e': amap(o_on_c2)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c1), amap(c2)), 0)
        self.assertEqual(order(p, amap(central), amap(o_on_c1)), 0)
        self.assertEqual(order(p, amap(central), amap(o_on_c2)), 1)
        self.assertEqual(order(p, amap(c1), amap(o_on_c1)), 2)
        self.assertEqual(order(p, amap(c2), amap(o_on_c2)), 2)

        mols, states = load('C=[O+][O-]')
        c = heavy(mols, 'C')[0]
        o_plus = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == 1][0]
        o_minus = [a for a in heavy(mols, 'O') if a.GetFormalCharge() == -1][0]
        r = run('carbonyl_oxide_dioxirane_closure', mols,
                {'a': amap(c), 'b': amap(o_plus), 'c': amap(o_minus)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(c), amap(o_minus)), 1)
        self.assertEqual(chg(p, amap(o_plus)), 0)
        self.assertEqual(chg(p, amap(o_minus)), 0)

    def test_double_hydrogen_shift(self):
        mols, states = load('O=CCCC(=O)OO')
        cho_o = None
        for o in heavy(mols, 'O'):
            if not any(bond.GetBondTypeAsDouble() == 2 for bond in o.GetBonds()):
                continue
            carbon = o.GetNeighbors()[0]
            if any(n.GetAtomicNum() == 1 for n in carbon.GetNeighbors()) and not any(
                    n.GetSymbol() == 'O' and n.GetIdx() != o.GetIdx() for n in carbon.GetNeighbors()):
                cho_o = o
        b = carbon_of(cho_o)
        c = carbon_of(b, exclude=(cho_o.GetIdx(),))
        ooh = [a for a in heavy(mols, 'O') if any(n.GetAtomicNum() == 1 for n in a.GetNeighbors())][0]
        r = run('concerted.double_hydrogen_shift', mols,
                {'d1': amap(ooh), 'a1': amap(cho_o), 'd2': amap(c), 'a2': amap(ooh)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(cho_o), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(c)), 2)
        self.assertEqual(hcount(p, amap(cho_o)), 1)
        self.assertEqual(hcount(p, amap(c)), 1)
        self.assertEqual(hcount(p, amap(ooh)), 1)

    def test_alder_ene(self):
        mols, states = load('C=CC', 'C=C')
        ch3 = [a for a in mols[0].GetAtoms() if a.GetSymbol() == 'C' and _hydrogen_count(a) == 3][0]
        b = carbon_of(ch3)
        a = carbon_of(b, exclude=(ch3.GetIdx(),))
        d, e = [x for x in mols[1].GetAtoms() if x.GetSymbol() == 'C']
        r = run('concerted.alder_ene', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(ch3),
                 'd': amap(d), 'e': amap(e)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(b), amap(ch3)), 2)
        self.assertEqual(order(p, amap(a), amap(d)), 1)
        self.assertEqual(order(p, amap(d), amap(e)), 1)
        self.assertEqual(hcount(p, amap(e)), 3)

    def test_hydride_transfer(self):
        mols, states = load('CC(C)C', 'C[CH+]C')
        a = [x for x in mols[0].GetAtoms() if x.GetSymbol() == 'C'
             and sum(n.GetSymbol() == 'C' for n in x.GetNeighbors()) == 3][0]
        b = [x for x in mols[1].GetAtoms() if x.GetSymbol() == 'C' and x.GetFormalCharge() == 1][0]
        r = run('hydride_transfer', mols, {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(hcount(p, amap(a)), 0)
        self.assertEqual(hcount(p, amap(b)), 2)
        self.assertEqual(chg(p, amap(a)), 1)
        self.assertEqual(chg(p, amap(b)), 0)

    def test_photo_fries_recombination(self):
        mols, states = load('[CH3]', '[CH2]C')
        a = heavy(mols, 'C')[0]
        b = [x for x in mols[1].GetAtoms() if x.GetSymbol() == 'C' and x.GetNumRadicalElectrons()][0]
        r = run('radical.photo_fries_recombination', mols,
                {'a': amap(a), 'b': amap(b)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual((rad(p, amap(a)), rad(p, amap(b))), (0, 0))

    def test_pi_xy_addition(self):
        mols, states = load('C=C', 'O')
        a, b = heavy(mols, 'C')
        c = heavy(mols, 'O')[0]
        r = run('concerted.pi_xy_addition_elimination', mols,
                {'a': amap(a), 'b': amap(b), 'c': amap(c)}, states)
        p = r['mols']
        self.assertEqual(order(p, amap(a), amap(b)), 1)
        self.assertEqual(order(p, amap(c), amap(b)), 1)
        self.assertEqual(hcount(p, amap(a)), 3)
        self.assertEqual(hcount(p, amap(c)), 1)


def si_coord(mols, i):
    return by_map(mols)[i].GetTotalDegree()


def covered_rule_ids():
    return {
        'photo.absorption.carbon_halogen', 'photo.absorption.halogen_halogen',
        'radical.sigma_homolysis', 'radical.H_atom_abstraction',
        'radical.atom_abstraction', 'radical.alkoxy_beta_scission',
        'radical.acyloxy_decarboxylation', 'radical.beta_scission',
        'radical.radical_addition_to_pi_bond', 'radical.radical_recombination',
        'radical.radical_disproportionation', 'radical.acyl_radical_decarbonylation',
        'radical.triplet_O2_radical_capture', 'ros.singlet_O2_radical_capture',
        'radical.triplet_O2_H_abstraction', 'proton_transfer_hetero',
        'sp3_nucleophilic_substitution', 'nucleophilic_carbonyl_addition',
        'carbonyl_forming_elimination', 'beta_elimination_e2',
        'tetracoordinate_silicon_addition', 'pentacoordinate_silicon_ligand_departure',
        'sulfide_peroxide_oxygen_transfer', 'phosphite_hydroperoxide_ion_pair', 'hydroxyphosphonium_alkoxide_proton_transfer', 'radical.CO_peroxy_addition',
        'photo.absorption.carbonyl', 'photo.absorption.alkene',
        'photo.excited_carbonyl_alpha_cleavage', 'singlet_oxygen_perepoxide_addition',
        'perepoxide_allylic_hydrogen_abstraction', 'concerted.thermal_6pi_electrocyclic',
        'thermal 1,5 hydrogen sigmatropic shift', 'legacy.1,3-hydrogen_tautomerization',
        'concerted.thermal_1,4_molecular_H2_elimination',
        'legacy.QOOH_cyclic_ether_/_OH_concerted',
        'legacy.Korcek_gamma-ketohydroperoxide_cyclization',
        'legacy.Korcek_cyclic_peroxide_concerted_fragmentation',
        'ros.singlet_O2_diene_diradical_addition',
        'singlet_oxygen_diene_4_2_cycloaddition',
        'ros.diene_peroxide_diradical_ring_closure',
        'ros.singlet_O2_sulfide_persulfoxide_addition',
        'hydroperoxysulfonium_alkoxide_addition',
        'ros.persulfoxide_outer_oxygen_transfer',
        'superoxide O-alkyl substitution', 'superoxide protonation',
        'legacy.closed-shell_six-center_elimination',
        'singlet_oxygen.physical_deactivation',
        'ros.hydroperoxyl_H-atom_disproportionation',
        'ros.hydroperoxyl_superoxide_electron_transfer',
        'photo.excited_carbonyl_beta_cleavage', 'c_halogen_heterolysis',
        'halide_beta_h_abstraction', 'photo.absorption.peroxide',
        'photo.absorption.disulfide', 'dipolar_3_2_cycloaddition',
        'primary_ozonide_cycloreversion', 'carbonyl_oxide_dioxirane_closure',
        'concerted.double_hydrogen_shift', 'concerted.alder_ene',
        'hydride_transfer', 'radical.photo_fries_recombination',
        'concerted.pi_xy_addition_elimination',
    }


class EveryLiveRuleIsCovered(unittest.TestCase):
    def test_every_live_rule_has_a_run(self):
        live = {e['rule_id'] for e in load_library()['entries']}
        self.assertEqual(live, covered_rule_ids())


if __name__ == '__main__':
    unittest.main()


def mapped_with_explicit_h(smiles):
    """A mapped molecule with explicit H atoms, as the pool hands it to execute_rule."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    next_map = max(a.GetAtomMapNum() for a in mol.GetAtoms()) + 1
    for atom in mol.GetAtoms():
        if not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map)
            next_map += 1
    return mol


def plain_products(mols):
    out = []
    for mol in mols:
        copy = Chem.RemoveHs(Chem.Mol(mol))
        for atom in copy.GetAtoms():
            atom.SetAtomMapNum(0)
        out.append(Chem.MolToSmiles(copy))
    return sorted(out)


class PiXYAdditionRunsBothWays(unittest.TestCase):
    """concerted.pi_xy_addition_elimination is one reversible X-Y / pi-bond family: addition and 1,2-elimination."""

    def test_rule_is_reversible_and_library_has_no_new_rule(self):
        library = load_library()
        self.assertEqual(len(library['entries']), 70)
        self.assertFalse(any(e['rule_id'] == 'concerted.pi_xy_elimination' for e in library['entries']))
        self.assertTrue(find_rule('concerted.pi_xy_addition_elimination')['structural_edits'].get('reversible'))

    def check(self, mols, roles, products):
        result = run('concerted.pi_xy_addition_elimination', mols, roles)
        self.assertEqual(plain_products(result['mols']), sorted(products))

    def test_chloroethane_eliminates_hcl(self):
        mols, _ = load('CCCl')
        self.check(mols, {'a': 1, 'b': 2, 'c': 3}, ['C=C', 'Cl'])

    def test_pvc_segment_eliminates_hcl(self):
        mol = mapped_with_explicit_h('[*:1][CH2:2][CH:3]([Cl:5])[*:4]')
        self.check([mol], {'a': 2, 'b': 3, 'c': 5}, ['*C=C*', 'Cl'])

    def test_ethanol_eliminates_water(self):
        mols, _ = load('CCO')
        self.check(mols, {'a': 1, 'b': 2, 'c': 3}, ['C=C', 'O'])

    def test_vinyl_chloride_eliminates_hcl(self):
        mols, _ = load('C=CCl')
        self.check(mols, {'a': 1, 'b': 2, 'c': 3}, ['C#C', 'Cl'])

    def test_ethylene_plus_hcl_adds_to_chloroethane(self):
        mols, _ = load('C=C', 'Cl')
        a, b = heavy(mols, 'C')
        c = heavy(mols, 'Cl')[0]
        self.check(mols, {'a': amap(a), 'b': amap(b), 'c': amap(c)}, ['CCCl'])


class PiXYAdditionBothWaysInThePool(unittest.TestCase):
    """The same five steps through check_written_step and verify_step on a defined pool."""

    CASES = {
        'chloroethane': ('CCCl', {'a': 1, 'b': 2, 'c': 3}, {('C', 'C'): 2}, ['Cl', 'H']),
        'pvc': ('*CC(Cl)*', {'a': 1, 'b': 2, 'c': 3}, {('C', 'C'): 2}, ['Cl', 'H']),
        'ethanol': ('CCO', {'a': 1, 'b': 2, 'c': 3}, {('C', 'C'): 2}, ['H', 'H', 'O']),
        'vinyl_chloride': ('C=CCl', {'a': 1, 'b': 2, 'c': 3}, {('C', 'C'): 3}, ['Cl', 'H']),
        'ethylene_hcl': ('C=C.Cl', {'a': 1, 'b': 2, 'c': 3}, {('C', 'C'): 1, ('C', 'Cl'): 1}, None),
    }

    def pool_shape(self, molecules):
        orders, elements = [], []
        for mol in molecules:
            symbol = {a['number']: a['element'] for a in mol['atoms']}
            for bond in mol['bonds']:
                orders.append((tuple(sorted(symbol[n] for n in bond['atoms'])), bond['order']))
            elements.append(sorted(symbol.values()))
        return orders, elements

    def test_check_written_step_and_verify_step(self):
        import tempfile
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        for extra in (root, root / 'workbench'):
            if str(extra) not in sys.path:
                sys.path.insert(0, str(extra))
        from polymer_mechanism_agent.pool_step import check_written_step
        from polymer_mechanism_agent.session import execute

        for name, (smiles, roles, bonds, leaving) in self.CASES.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                state = {'language': 'en', 'journal': {}, 'messages': []}
                defined = execute(Path(tmp), state, 'define_structure', {
                    'name': name, 'mapped_smiles': smiles, 'assumptions': ['dark'], 'photons': 0}, 'define')
                self.assertEqual(defined['status'], 'accepted', defined)
                proposal = {'rule_id': 'concerted.pi_xy_addition_elimination', 'atom_roles': roles}
                checked = check_written_step(state, proposal)
                self.assertEqual(checked['status'], 'accepted', checked.get('reason'))
                waiting = execute(Path(tmp), state, 'verify_step', dict(proposal), 'check')
                self.assertEqual(waiting['status'], 'waiting_for_rearrangement_decision', waiting.get('reason'))
                done = execute(Path(tmp), state, 'verify_step', dict(
                    proposal, rearrangement_decision='none_needed', reason='closed-shell concerted step'), 'decide')
                self.assertEqual(done['status'], 'accepted', done.get('reason'))
                orders, elements = self.pool_shape(done['pool']['molecules'])
                for pair, order_ in bonds.items():
                    self.assertIn((pair, order_), orders, (name, orders))
                if leaving is not None:
                    self.assertIn(leaving, elements, (name, elements))
                else:
                    self.assertEqual(len(done['pool']['molecules']), 1)
