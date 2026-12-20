"""Offline public tool calls on small structures, without model requests or numerical jobs."""
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from rdkit import Chem
from rdkit.Chem import AllChem

from test_session import CONFIRM, DECIDE, simulate, session, evidence
from test_pathway import start
from polymer_mechanism_agent import endpoints, fragments, jobs
from polymer_mechanism_agent.structure_definition import define_structure


ADD = ('check_steps', dict(rule_id='primitive.cyclic_4center',
                            atom_roles=dict(v1=5, v2=3, v3=4, v4='H@5')))
BRANCH = dict(atoms=['[CH]', 'C', '[OH]', '[OH]'], bonds=['1-2', '1-3', '1-4'])
PREVIEW = dict(action='preview', step=1, keep=[3, 4, 5])


class Fragments(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, POLYMER_UI_DATA=str(self.root), PAGENT_EVIDENCE='on'))
        self.enterContext(patch.object(jobs, 'launch', side_effect=AssertionError('No worker')))

    def test_branched_goal_and_mapped_cleavage_use_normal_target_lock(self):
        pattern = endpoints.compile_pattern(BRANCH)
        self.assertTrue(Chem.MolFromSmiles('CC(O)O').HasSubstructMatch(Chem.MolFromSmarts(pattern)))
        self.assertFalse(Chem.MolFromSmiles('CCOO').HasSubstructMatch(Chem.MolFromSmarts(pattern)))
        result, state, turns = simulate(self.root/'target', [
            ('inspect', dict(what='motif', pattern=BRANCH)), start('*CCC=O.O', chain=[BRANCH]),
            start('*CCC=O.O', chain=[dict(BRANCH, bonds=['1-2','2-3','3-4'])]), ADD, DECIDE, CONFIRM])
        self.assertEqual(state['journal']['target3']['result']['reason_code'], 'endpoint_changed')
        self.assertEqual(state['endpoint'], dict(chain=[pattern]))
        self.assertEqual(state['endpoint_quotes']['chain'], ['Test'])
        self.assertTrue(result['endpoint_verified'])
        preview = json.loads(turns[1][-2]['content'])['result']
        self.assertEqual(preview['bonds'], [[1,'-',2],[1,'-',3],[1,'-',4]])
        loss = dict(atoms=['[C:1]', '[O:2]'], bonds=['1-2'])
        endpoints.validate(dict(cleaved=[endpoints.compile_pattern(loss)]))

    def test_invalid_motifs(self):
        for bonds in (['1-1'], ['1-5'], ['1-2'], ['1-2','2-1','2-3','3-4']):
            with self.subTest(bonds=bonds), self.assertRaises(ValueError):
                endpoints.compile_pattern(dict(BRANCH, bonds=bonds))
        for atom in ('CO','[C@@H]','[CH4]'):
            with self.subTest(atom=atom), self.assertRaises(ValueError):
                endpoints.inspect_pattern(dict(atoms=[atom,'O'], bonds=['1-2']))

    def test_preview_and_geometry_are_read_only_and_submission_matches_manual_model(self):
        _, state, turns = simulate(self.root/'cap', [start('*CCC=O.O', chain=[BRANCH]), ADD, DECIDE,
            ('evidence', PREVIEW), ('inspect', dict(what='geometry', pair=[2,4], step=1, keep=[2,3,4])), CONFIRM])
        self.assertFalse(state.get('pending_jobs'))
        self.assertFalse((self.root/'evidence.sqlite3').exists())
        self.assertTrue(state['path_confirmation']['endpoint_verified'])
        preview = json.loads(turns[4][-2]['content'])['result']
        model = preview['prototype']
        self.assertEqual(model['atom_count'], 7)
        self.assertEqual(model['caps'], [dict(host=3, replaced=2, cap_H=8)])
        self.assertIn(8, model['atom_order'])
        for side in ('before','after'):
            self.assertIn('[H:8]', ''.join(model[side]))
        geom = json.loads(turns[5][-2]['content'])['result']
        self.assertEqual(geom['force_field'], 'MMFF94s')
        self.assertGreaterEqual(geom['converged'], geom['usable'])
        self.assertGreater(geom['usable'], 0)
        self.assertLessEqual(geom['distance_A']['min'], geom['distance_A']['max'])
        self.assertNotIn('5', geom['closest_xyz_A'])  # oxygen of the separate water molecule
        before = deepcopy(state)
        args = dict(action='compute', id=preview['id'], question='Test hydration of the truncated carbonyl')
        name, data, _ = session._resolve_call(state, 'evidence', args)
        submitted = session.execute(self.root, state, name, data, 'submit')
        self.assertEqual(submitted['state'], 'queued')
        manual = evidence.handle(dict(action='compute', mapped_smiles='C=O.O',
            rule_id=ADD[1]['rule_id'], atom_roles=dict(v1=3,v2=1,v3=2,v4='H@3')), session=state)
        self.assertEqual(submitted['id'], manual['id'])
        self.assertEqual(state, before)
        self.assertEqual(evidence.handle(dict(args, medium='water'), session=state)['status'], 'rejected')
        state['journal']['replacement'] = state['journal']['cap3']
        state['exploration_log'][0]['call_id'] = 'replacement'
        self.assertEqual(evidence.handle(args, session=state)['status'], 'rejected')
        state['exploration_log'].clear()
        self.assertEqual(evidence.handle(args, session=state)['status'], 'rejected')

    def test_numbered_h_transfer_keeps_spin_and_no_excited_surface_is_invented(self):
        move = ('check_steps', dict(rule_id='primitive.radical_3center_relay',
                                    atom_roles=dict(a=3, b='H@2', c=2)))
        preview = ('evidence', dict(action='preview', step=1))
        _, s, _ = simulate(self.root/'rad', [start('*CC*.[OH]'), move, DECIDE, preview])
        model = s['journal']['rad4']['result']['prototype']
        self.assertEqual(model['multiplicity'], 2)
        self.assertIn(5, model['atom_order'])
        self.assertEqual(len(set(model['atom_order'])), 10)
        self.assertEqual({c['cap_H'] for c in model['caps']}, {6,7})
        _, s, _ = simulate(self.root/'spin', [start('*CC*.O=O'), move, DECIDE, preview])
        self.assertIn('Electronic terms', s['journal']['spin4']['result']['reason'])
        self.assertFalse((self.root/'evidence.sqlite3').exists())

    def test_ports_and_charged_or_disconnected_fragments(self):
        _, s, _ = simulate(self.root/'poly', [start('*CCC=O.O'), ADD, DECIDE])
        old = deepcopy(s)
        for keep in ([2,4,5],[3,4],[1,3,4,5],[3,4,5,999]):
            self.assertEqual(evidence.handle(dict(PREVIEW, keep=keep), session=s)['status'], 'rejected')
        preview = evidence.handle(dict(action='preview', step=1), session=s)
        self.assertEqual(preview, evidence.handle(dict(PREVIEW, keep=[1,2,3,4,5]), session=s))
        full = preview['prototype']
        self.assertEqual(full['caps'][0]['replaced'], 'port')
        self.assertEqual(s, old)
        for smiles, keep in [('CC=C',[1,2]), ('C1CC1',[1,2]), ('[NH3+]CC',[2,3]),
                             ('[CH2]CC',[2,3]), ('*C/C=C/*',[1,2,3]), ('*C[C@@](C)(Br)F',[1,2,3,4,5])]:
            with self.subTest(smiles=smiles), self.assertRaises(ValueError):
                fragments.geometry(self.pool(smiles), keep[:2], keep=keep)

    @staticmethod
    def pool(smiles):
        s = {}
        _, errors = define_structure(s, dict(name='input', mapped_smiles=smiles))
        if errors:
            raise AssertionError(errors)
        return s

    def test_conformer_scope_and_stereo(self):
        for smiles in ('*C[C@H](F)Cl','*C/C=C/Cl'):
            s = self.pool(smiles)
            view = fragments.geometry(s,[1,4])
            self.assertEqual(view, fragments.geometry(s,[1,4],keep=[1,2,3,4]))
            self.assertRegex(view['mapped_smiles'], r'[@/\\]')
            self.assertEqual(view['caps'][0]['host'], 1)
        with self.assertRaises(ValueError):
            fragments.geometry(self.pool('C.C'), [1,2])
        simple = self.pool('CCO')
        self.assertEqual(fragments.geometry(simple,[1,3]), fragments.geometry(simple,[1,3]))

    def test_auto_fragment_and_manual_override(self):
        s = self.pool('*CCCCCCCCCC*')
        original = deepcopy(s)
        auto = fragments.geometry(s, [4,6])
        self.assertEqual(auto, fragments.geometry(s, [4,6], keep=list(range(2,9))))
        self.assertEqual(auto['distance_A'], fragments.geometry(s, [6,4])['distance_A'])
        self.assertNotEqual(auto['caps'], fragments.geometry(s, [4,6], keep=[4,5,6])['caps'])
        self.assertEqual(s, original)
        self.assertTrue(fragments.geometry(self.pool('C'*55), [20,22])['caps'])
        with self.assertRaisesRegex(ValueError, 'stereo'):
            fragments.geometry(self.pool('*C/C=C/*'), [1,2])

    def test_keep_whole_rings_and_remote_charge(self):
        s = self.pool('*CCCc1ccccc1CCCC[NH3+]')
        m = s['material_pool']['molecules'][0]
        self.assertEqual(fragments._local_atoms(m, {1,2}), list(range(1,15)))
        model = Chem.MolFromSmiles(fragments.geometry(s, [1,2])['mapped_smiles'])
        self.assertEqual(Chem.GetFormalCharge(model), 1)

    def test_uff_before_commit_and_on_readback(self):
        move = ('check_steps', dict(rule_id='primitive.homolysis_recombination', atom_roles=dict(a=1, b=6)))
        read = ('inspect', dict(what='geometry', pair=[1,6], step=1))
        with patch.object(AllChem, 'MMFFOptimizeMoleculeConfs', side_effect=AssertionError('No partial FF')):
            _, state, turns = simulate(self.root/'uff', [start('[CH2]CCCO[O]'), move, DECIDE, read])
        facts = json.loads(turns[2][-2]['content'])['result']['step_facts']
        self.assertEqual(state['journal']['uff3']['result']['status'], 'accepted')
        result = state['journal']['uff4']['result']
        self.assertEqual(result['force_field'], 'UFF')
        self.assertIn('incomplete MMFF94s', result['method'])
        self.assertIn(result['method'], str(facts))
        self.assertIn(f"C1···O6 {result['distance_A']['min']:.2f}/", str(facts))
        self.assertGreater(result['usable'], 0)
        self.assertFalse((self.root/'evidence.sqlite3').exists())

    def test_no_parameters_is_embedding_only(self):
        s = self.pool('C[C@@H](F)O[O]')
        old = deepcopy(s)
        with patch.object(AllChem, 'UFFHasAllMoleculeParams', return_value=False), \
                patch.object(AllChem, 'UFFOptimizeMoleculeConfs', side_effect=AssertionError('No partial FF')):
            result = fragments.geometry(s, [1,5])
            lines = fragments.contact_facts(s['material_pool'], {(1,5)})
        self.assertIsNone(result['force_field'])
        self.assertIsNone(result['converged'])
        self.assertIn('no force-field optimization', result['method'])
        self.assertIn(result['method'], str(lines))
        self.assertGreater(result['usable'], 0)
        self.assertLessEqual(result['usable'], result['embedded'])
        self.assertIn('@', result['mapped_smiles'])
        self.assertIn('1', result['closest_xyz_A'])
        self.assertEqual(s, old)

    def test_failed_optimization_is_not_an_embedding(self):
        s = self.pool('CCO[O]')
        with patch.object(AllChem, 'UFFOptimizeMoleculeConfs',
                          side_effect=lambda mol, **kw: [(1, 0.)] * mol.GetNumConformers()):
            with self.assertRaisesRegex(ValueError, 'No converged UFF'):
                fragments.geometry(s, [1,4])
            self.assertIn('unavailable', str(fragments.contact_facts(s['material_pool'], {(1,4)})))
        with patch.object(AllChem, 'EmbedMultipleConfs', return_value=[]):
            with self.assertRaisesRegex(ValueError, 'No conformers embedded'):
                fragments.geometry(s, [1,4])

    def test_stereo_check_applies_even_without_optimization(self):
        s = self.pool('C/C=C/B(O)O')
        self.assertEqual(fragments.geometry(s, [1,4])['force_field'], 'UFF')
        with patch('dft.protocol.matches_geometry', return_value=False):
            with self.assertRaisesRegex(ValueError, 'stereochemistry'):
                fragments.geometry(s, [1,4])
            with patch.object(AllChem, 'UFFHasAllMoleculeParams', return_value=False):
                with self.assertRaisesRegex(ValueError, 'stereochemistry'):
                    fragments.geometry(s, [1,4])

    def test_shared_measurement_before_commit_including_implicit_h(self):
        move = ('check_steps', dict(rule_id='primitive.cyclic_4center',
                                     atom_roles=dict(v1=1, v2=5, v3=6, v4='H@1')))
        ops = [start('OCCCC=O'), move, DECIDE]
        with patch.object(fragments, 'sample', wraps=fragments.sample) as sampler:
            _, state, turns = simulate(self.root/'intra', ops)
            sampler.assert_called_once()
        facts = json.loads(turns[2][-2]['content'])['result']['step_facts']
        distances = next(line for line in facts if 'MMFF94s' in line)
        self.assertIn('O1···C5', distances)
        self.assertIn('O1···O6', distances)
        self.assertEqual(state['journal']['intra3']['result']['status'], 'accepted')
        self.assertFalse((self.root/'evidence.sqlite3').exists())
        with patch.object(fragments, 'sample', side_effect=ValueError('Missing parameters')):
            _, state, _ = simulate(self.root/'missing', ops)
            r = state['journal']['missing3']['result']
            self.assertIn('unavailable', str(r['step_facts']))
            self.assertEqual(r['status'], 'accepted')
        with patch.object(fragments, 'sample', side_effect=AssertionError('Intermolecular')):
            simulate(self.root/'inter', [start('*CCC=O.O'), ADD, DECIDE])
