"""Exercise generic path inputs, two reference systems and the local waiting boundary."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, Mock

from test_session import simulate, session, evidence
from polymer_mechanism_agent import calculations, jobs, reaction_model
from dft.protocol import molecule
from rdkit import Chem

PROBES = {
    'minimum': dict(smiles='O', template='Water'),
    'cis': dict(smiles=r'F/C=C\F', template='cis-1,2-difluoroethene'),
    'trans': dict(smiles='F/C=C/F', template='trans-1,2-difluoroethene'),
    'radical': dict(smiles='[OH]', multiplicity=2, template='Hydroxyl'),
    'singlet': dict(mapped_smiles='[CH2:1]=[O:2].[NH3:3]', rule_id='primitive.cyclic_4center',
                    atom_roles=dict(v1=3, v2=1, v3=2, v4='H@3')),
    'doublet': dict(mapped_smiles='[OH:1].[OH2:2]', rule_id='primitive.radical_3center_relay',
                    atom_roles=dict(a=1, b='H@2', c=2)),
    'bicarbonate': dict(mapped_smiles='[O-:1][C:2](=[O:3])[OH:4]', rule_id='primitive.polar_3center_relay',
                        atom_roles=dict(a=1, b='H@4', c=4), medium='water'),
    'addition': dict(scan=True, mapped_smiles='[H:1].[CH2:2]=[O:3]', rule_id='primitive.radical_3center_relay',
                     atom_roles=dict(a=1, b=2, c=3)),
    'hydration': dict(scan=True, mapped_smiles='[OH-:1].[CH2:2]=[O:3]', medium='water',
                      rule_id='primitive.polar_3center_relay', atom_roles=dict(a=1, b=2, c=3)),
    'ion': dict(mapped_smiles='[Cl-:1].[CH3:2][Cl:3]', rule_id='primitive.polar_3center_relay',
                atom_roles=dict(a=1, b=2, c=3), medium='water')
}


class CalculationProtocol(unittest.TestCase):
    def model(self, k, **changes):
        return calculations.job(dict(PROBES[k], **changes), {})['calculation']

    def test_hydrogen_identity_and_charge(self):
        roles = dict(a=7, b='H@4', c=4)
        s = self.model('doublet', mapped_smiles='[OH:1].[CH4:2]')
        self.assertEqual(s, self.model('doublet', mapped_smiles='[CH4:4].[OH:7]', atom_roles=roles))
        self.assertEqual((s['multiplicity'], s['charge'], s['elements'].count('H')), (2, 0, 5))
        for side in ('reactants', 'products'):
            self.assertEqual(len(Chem.GetMolFrags(molecule(s, side))), 2)
        left, right = [set(map(tuple, s[k])) for k in ('reactants', 'products')]
        incoming, = right-left
        outgoing, = left-right
        h, = set(incoming[:2]) & set(outgoing[:2])
        self.assertEqual(s['elements'][h], 'H')
        ion = self.model('ion')
        self.assertEqual((ion['medium'], ion['charge'], ion['multiplicity']), ('water', -1, 1))
        self.assertNotEqual(ion, self.model('ion', medium='gas'))
        self.assertEqual(ion, self.model('ion', mapped_smiles='[Cl:4][CH3:7].[Cl-:5]',
                                       atom_roles=dict(a=5, b=7, c=4)))
        with self.assertRaises(ValueError):
            self.model('doublet', medium='mist')

    def test_medium_inherits_without_inspecting_words_or_compounds(self):
        from polymer_mechanism_agent.structure_definition import task_condition_problems, apply_task_conditions
        state = {}
        conditions, problems = task_condition_problems({'medium':'water'})
        self.assertFalse(problems)
        apply_task_conditions(state, conditions)
        for args in (PROBES['singlet'], PROBES['addition'], dict(smiles='C=O',template='Carbonyl',question='Model?')):
            task = calculations.job(args, state)
            self.assertEqual(task['calculation']['medium'], 'water')
            self.assertIn('C-PCM',task['method'])
            with self.assertRaisesRegex(ValueError,'conflicts'):
                calculations.job(dict(args,medium='gas'),state)
        self.assertNotIn('medium',self.model('doublet'))

    def test_distinct_stereo_and_relabeling(self):
        def encode(tag):
            return self.model('singlet', mapped_smiles=f'[CH3:9][C{tag}H:7]([F:8])[CH:1]=[O:2].[NH3:3]')
        s = encode('@')
        self.assertNotEqual(s, encode('@@'))
        self.assertEqual(s, self.model('singlet', mapped_smiles='[NH3:3].[O:2]=[CH:1][C@@H:7]([F:8])[CH3:9]'))
        for side in ('reactants', 'products'):
            self.assertIn('@', Chem.MolToSmiles(Chem.RemoveHs(molecule(s, side))))

    @unittest.skipUnless(__import__('importlib.util').util.find_spec('scipy'), 'Optional numerical environment')
    def test_separated_partitions_and_geometries(self):
        from dft.reaction import guess, fragments
        hat = self.model('doublet', mapped_smiles='[OH:1].[CH4:2]')
        self.assertEqual(len(guess(hat)), 7)
        for name in ('ion', 'doublet'):
            spec = self.model(name)
            self.assertEqual(len(guess(spec)), len(spec['elements']))
            refs = list(fragments(spec))
            for side in ('reactants', 'products'):
                parts = [part for part, _ in refs if part['side'] == side]
                self.assertEqual(sorted(i for p in parts for i in p['indices']), list(range(len(spec['elements']))))
                self.assertEqual(sum(p['charge'] for p in parts), spec['charge'])
                self.assertEqual(sum(p['spin'] for p in parts), spec['multiplicity'] - 1)

    def test_finite_profile_and_scf_evidence(self):
        from dft import audit, scan
        from dft.protocol import EPS_WATER, PCM_ORDER
        spec = self.model('hydration')
        _, _, (i, j), _ = scan.coordinate(spec)
        points = []
        for n in range(9):
            xyz = [[0., float(k), 0.] for k in range(len(spec['elements']))]
            distance = 1.4 + .3*n
            xyz[j] = [distance, float(i), 0.]
            points.append(dict(index=n, xyz_angstrom=xyz, distance_angstrom=distance, energy_Eh=-10 + n/1000,
                               stability=dict(internal=True, rks_to_uks=True), pcm_Eh=-.1))
        data = scan.profile(spec, points)
        self.assertFalse(data['interior_above_both_ends'])
        self.assertNotIn('entry', data)
        self.assertEqual(data['relative_electronic_kJ_mol'][0], 0.)
        points[3]['energy_Eh'] += .01
        self.assertTrue(scan.profile(spec, points)['interior_above_both_ends'])
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            scan.profile(spec, points[:-1])
        start = dict(protocol='test', method='test')
        result = dict(**start, kind='scan', spin=0, samples=points,
                      solvent=dict(model='C-PCM', eps=EPS_WATER, lebedev_order=PCM_ORDER))
        gradient = dict(stage='scan', converged=True, energy_Eh=-10., pcm_Eh=-.1)
        log = [dict(**start, stage='start'), gradient] + [dict(stage='sample', sample=p) for p in points]
        audit.path(spec, result, log)
        gradient.pop('pcm_Eh')
        with self.assertRaisesRegex(ValueError,'Missing C-PCM'):
            audit.path(spec, result, log)
        gradient.update(stage='forward', s2=.75, occupied_overlap_min=.1)
        with self.assertRaisesRegex(ValueError,'Discontinuous'):
            audit.path({'multiplicity':2}, dict(result, spin=1), log)
        gradient.update(s2=2., occupied_overlap_min=.9)
        with self.assertRaisesRegex(ValueError,'Spin not resolved'):
            audit.path({'multiplicity':2}, dict(result, spin=1), log)

    def test_reported_zero_survives_but_missing_stays_missing(self):
        points = [dict(point=label, single_point_Eh=value) for label, value in
                  (('reactants', -2.), ('saddle', -2.), ('products', -2.1))]
        data = calculations.reaction_differences(points, 'X>>Y')
        self.assertEqual(data['electronic_only_kJ_mol']['optimized_endpoints']['forward'], 0.)
        self.assertNotIn('gibbs_free_energy_kJ_mol', data)

    def test_same_formula_either_side_uses_correct_multiplicity_and_reference(self):
        rows = [dict(point=k, single_point_Eh=v) for k, v in
                [('reactants', -3.04), ('saddle', -2.92), ('products', -3.05)]]
        for side, value in [('reactants', -1.0), ('products', -1.01)]:
            rows.extend([dict(point='isolated X', side=side, single_point_Eh=value),
                         dict(point='isolated Y', side=side, single_point_Eh=-2.)])
        def energy():
            return calculations.reaction_differences(rows, 'X.Y>>Y.X')['electronic_only_kJ_mol']
        gaps = energy()
        self.assertEqual(gaps['separated_molecules']['side'], 'both')
        self.assertEqual(gaps['separated_molecules']['forward'], round(.08*2625.49964, 2))
        self.assertEqual(gaps['separated_molecules']['reverse'], round(.09*2625.49964, 2))
        self.assertEqual(gaps['separated_molecules']['products_minus_reactants'], -26.25)
        self.assertEqual(set(gaps['binding_by_side']), {'reactants', 'products'})
        rows.pop()
        self.assertNotIn('separated_molecules', energy())


class WaitingBoundary(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name, PAGENT_EVIDENCE='on')
        env.start()
        self.addCleanup(env.stop)
        self.req = dict(action='compute', template='water', smiles='O', question='State?', wait=True)

    def test_wait_suspends_model_then_returns_exactly_one_receipt(self):
        def finish(_):
            with evidence.inbox() as db:
                db.execute("UPDATE evidence SET state='failed',result=?", (json.dumps({'error': 'test'}),))
        worker = Mock()
        worker.poll.return_value = None
        with patch.object(jobs, 'launch', return_value=worker) as dispatch, patch.object(jobs.time, 'sleep', finish):
            _, state, calls = simulate(self.root / 'wait', [('evidence', self.req)])
        dispatch.assert_called_once()
        self.assertEqual(len(calls), 2)
        entry = state['journal']['wait1']
        self.assertEqual(entry['submitted']['state'], 'queued')
        self.assertEqual(entry['result']['records'][0]['result']['error'], 'test')
        self.assertFalse(state['pending_jobs'])
        self.assertEqual(sum(m['role']=='tool' for m in calls[-1]), 1)

    def test_late_result_never_rewrites_first_answer(self):
        with patch.object(jobs, 'launch', return_value=Mock()), patch.object(jobs.time, 'sleep', side_effect=AssertionError):
            _, state, calls = simulate(self.root / 'late', [('evidence', dict(self.req, wait=False))])
        with evidence.inbox() as db:
            db.execute("UPDATE evidence SET state='failed',result=?", (json.dumps({'error':'late'}),))
        self.assertEqual(state, json.loads((self.root / 'late/session.json').read_text(encoding='utf8')))
        self.assertEqual(len(calls), 2)
        self.assertNotIn('records', state['journal']['late1']['result'])

    def test_stopped_and_isolated(self):
        job = evidence.handle(self.req, session={})
        state = dict(pending_jobs={'call': dict(id=job['id'], wait=True)}, journal={'call':dict(result=job)})
        with patch.object(jobs, 'launch', side_effect=AssertionError):
            self.assertFalse(jobs.settle(state, Mock(), lambda: True, Mock()))
        with patch.dict(os.environ, POLYMER_UI_DATA=str(self.root/'other')):
            self.assertFalse(evidence.handle(dict(action='read', id=job['id']), session={})['records'])
            self.assertEqual(evidence.handle(self.req, session={}), job)
        self.assertEqual(len(state['pending_jobs']), 1)

    def test_only_guided_drawing_can_request_confirmation(self):
        for origin in ('research', 'drawing'):
            names = {t['function']['name'] for t in session.tool_definitions(dict(turn_origin=origin))}
            self.assertEqual('request_user_decision' in names, origin == 'drawing')
