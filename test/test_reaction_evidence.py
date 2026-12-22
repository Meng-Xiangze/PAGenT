"""No paid calls. Exercise real session transitions and the numerical admission boundary."""
from copy import deepcopy
import json
import math
import sqlite3
import os
from pathlib import Path
from contextlib import nullcontext
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_session import simulate, ui, local_evidence, evidence, ROOT
from polymer_mechanism_agent import reaction_model

RULE = 'primitive.cyclic_4center'
PROTOTYPE = dict(mapped_smiles='[CH2:1]=[O:2].[OH2:3]', rule_id=RULE,
                 atom_roles=dict(v1=3, v2=1, v3=2, v4='H@3'))
BASE = dict(action='compute', template='addition', question='private question')
QUERY = dict(action='read', rule_id=RULE)


class ReactionEvidence(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name, PAGENT_EVIDENCE='on',
                         POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json'))
        env.start()
        self.addCleanup(env.stop)

    def test_independent_model_respects_the_supplied_rule_direction(self):
        from polymer_mechanism_agent import calculations, session
        state = {'evidence': evidence.snapshot()}
        def job(direction):
            _, args, _ = session._resolve_call(state, 'evidence', dict(
                BASE, model=dict(PROTOTYPE, direction=direction)))
            return calculations.job(args, state)
        self.assertEqual(job('forward'), calculations.job({**BASE, **PROTOTYPE}, state))
        with self.assertRaises(ValueError):
            job('reverse')

    def test_double_bond_stereo_survives_mapping_and_is_checked_against_xyz(self):
        from rdkit import Chem
        from rdkit.Chem import AllChem
        from dft.protocol import molecule

        def exchange(smiles, **roles):
            return reaction_model.model(reaction_model.proposed(dict(mapped_smiles=smiles,
                rule_id='primitive.polar_3center_relay', atom_roles=roles)))

        trans = exchange('F/C=C/CCl.[Cl-]', a=6,b=4,c=5)
        cis = exchange(r'F/C=C\CCl.[Cl-]', a=6,b=4,c=5)
        renumbered = exchange('[F:21]/[CH:32]=[CH:15]/[CH2:6][Cl:9].[Cl-:1]', a=1,b=6,c=9)
        self.assertEqual(trans, renumbered)
        self.assertNotEqual(trans, cis)
        for side in ('reactants', 'products'):
            source = molecule(trans, side)
            other = molecule(cis, side)
            self.assertNotEqual(Chem.MolToSmiles(source), Chem.MolToSmiles(other))
            self.assertEqual(AllChem.EmbedMolecule(source,randomSeed=998), 0)
            xyz = source.GetConformer().GetPositions()
            # Embedding separate components puts their centroids at the origin.
            for atom in source.GetAtoms():
                if not atom.GetDegree():
                    xyz[atom.GetIdx()] += 12.
            self.assertTrue(reaction_model._matches(source, xyz))
            self.assertFalse(reaction_model._matches(other, xyz))
            self.assertEqual(reaction_model._assign(trans, xyz)[0], side)
            with self.assertRaises(ValueError):
                reaction_model._assign(cis, xyz)

    def test_one_job_from_pool_and_independent_model(self):
        start = dict(name='Model', mapped_smiles=PROTOTYPE['mapped_smiles'], endpoint=None, repeat_units=None,
                     assumptions=['Gas phase'])
        _, s, _ = simulate(self.root / 'check', [
            ('define_structure', start),
            ('check_steps', dict(rule_id=RULE, atom_roles=PROTOTYPE['atom_roles'])),
            ('commit_step', dict(reason='Closed shell.')),
            ('evidence', dict(action='compute', step=1, question=BASE['question'])),
            ('evidence', dict(BASE, **PROTOTYPE)),
            ('withdraw_steps', dict(k=1)),
            ('evidence', dict(BASE, step=1))])
        calls = s['journal']
        job = calls['check4']['result']
        self.assertEqual(job.get('state'), 'queued', job)
        self.assertEqual(job, calls['check5']['result'])
        self.assertEqual(calls['check7']['result']['status'], 'rejected')
        self.assertEqual(len(ui.records()), 1)
        self.assertEqual(ui.record(job['id'])['request']['template'], 'C=O + O → OCO')
        self.assertEqual(evidence.handle(dict(action='compute', **PROTOTYPE)), job)
        self.assertEqual(evidence.handle(QUERY)['records'], [])
        renumbered = dict(mapped_smiles='[OH2:7].[O:5]=[CH2:4]', rule_id=RULE,
                          atom_roles=dict(v1=7, v2=4, v3=5, v4='H@7'))
        self.assertEqual(evidence.handle(dict(BASE, **renumbered)), job)
        self.assertNotIn('private question', json.dumps(evidence.handle(
            dict(action='read', id=job['id']), session={})))

    def test_new_reactions_need_the_question_at_any_size(self):
        request = dict(PROTOTYPE, action='compute', mapped_smiles='[CH3:4][C:1]([CH3:5])=[O:2].[OH2:3]')
        for proposal in (dict(PROTOTYPE, action='compute'), request):
            self.assertIn('question', evidence.handle(proposal)['reason'])
        self.assertEqual(ui.records(), [])
        job = evidence.handle(dict(request, question='Does substitution on both sides of the ketone matter?'))
        self.assertEqual(job['state'], 'queued')
        self.assertEqual(evidence.handle(request), job)
        self.assertEqual(len(ui.records()), 1)

    def test_no_invalid_jobs(self):
        for change in (dict(smiles='O'), dict(step=1), dict(rule_id='invalid'),
                       dict(mapped_smiles='[CH2:1]=[O:2].[OH2:3].C'), dict(atom_roles={'v1': 1})):
            result = evidence.handle(dict(BASE, **dict(PROTOTYPE, **change)))
            self.assertEqual(result['status'], 'rejected', result)
        self.assertEqual(ui.records(), [])

    def fixture(self):
        path = ROOT / 'evidence/self-computed/25af40aa3b3bce16fdda.json'
        return json.loads(path.read_text(encoding='utf-8'))

    def test_revalidate_real_calculation_and_query_in_another_session(self):
        fixture = self.fixture()
        self.assertNotEqual(reaction_model.PROTOCOL, fixture['result']['protocol'])
        with patch('dft.protocol.REACTION', fixture['result']['protocol']):
            job = ui.submit(dict(BASE, **PROTOTYPE))
        self.assertEqual(job['id'], fixture['id'])
        raw = fixture['result']
        expected = raw.pop('entry')
        self.assertLess(expected['products_minus_reactants_kJ_mol'], 0)
        self.assertEqual(len(expected['forward_edits_local_ids']['formed']), 2)
        raw['endpoints'].reverse()
        # Mock the new admission check separately from legacy energy validation.
        for point in [raw['stationary'], *raw['endpoints']]:
            point['stability'] = dict(internal=True, rks_to_uks=True, restarts=0)
        args = SimpleNamespace(threads=1, memory=1024, seconds=1, watch=False)
        with patch.object(local_evidence.calculations, 'available', return_value=True), \
                patch.object(local_evidence, 'capacity', return_value=(1, 1024)), \
                patch.object(local_evidence, 'compute_slot', nullcontext), \
                patch.object(local_evidence, 'run_child', return_value=raw):
            self.assertEqual(local_evidence.work(args), 0)
        _, s, _ = simulate(self.root / 'read', [('evidence', QUERY)])
        records = s['journal']['read1']['result']['records']
        record, = records
        self.assertEqual(record['entry']['reaction'], expected['reaction'])
        self.assertEqual(record['entry'], ui.record(job['id'])['result']['entry'])
        self.assertEqual(record['entry']['gibbs_free_energy_kJ_mol'], {
            'optimized_endpoints': dict(forward=150.46, reverse=177.16, products_minus_reactants=-26.70)})
        self.assertEqual(record['entry']['enthalpy_kJ_mol']['optimized_endpoints']['forward'], 134.66)
        self.assertNotIn('separated_molecules', record['entry']['electronic_only_kJ_mol'])
        self.assertNotIn('No rate or free-energy barrier', record['entry']['reference'])
        self.assertEqual(record['entry']['electronic_only_kJ_mol']['optimized_endpoints']['forward'],
                         expected['forward_kJ_mol'])
        zpe = record['entry']['with_unscaled_zpe_kJ_mol']['optimized_endpoints']
        self.assertEqual(zpe['forward'], expected['with_unscaled_zpe_kJ_mol']['forward'])
        self.assertAlmostEqual(zpe['products_minus_reactants'], zpe['forward'] - zpe['reverse'], delta=0.011)
        self.assertEqual(record['state'], 'computed')
        self.assertEqual(record['id'], job['id'])
        self.assertEqual(len(record['energies']), 3)
        self.assertAlmostEqual(record['energies'][0]['zpe_Eh'], 0.05004511316)
        self.assertEqual(expected['with_unscaled_zpe_kJ_mol'], {'forward': 141.29, 'reverse': 178.77})
        self.assertEqual(record['thermochemistry']['pressure_Pa'], 100000)
        self.assertEqual(record['thermochemistry']['temperature_K'], 298.15)
        self.assertEqual(record['thermochemistry']['standard_state'], 'ideal gas')
        self.assertIn('1 bar', record['conditions'])
        self.assertNotIn('xyz_angstrom', json.dumps(record))
        for row in record['energies']:
            self.assertEqual(row['zpe_scale'], 1)
            self.assertGreater(row['u_Eh'], row['corrected_Eh'])
            self.assertAlmostEqual((row['h_Eh'] - row['u_Eh']) * 2625.49964, 2.47896, places=5)
            self.assertLess(row['g_Eh'], row['h_Eh'])
            self.assertAlmostEqual(row['corrected_Eh'], row['single_point_Eh'] + row['zpe_Eh'])
        self.assertNotIn('private question', json.dumps(records))
        labeled = dict(QUERY, template='a different label', question='query context')
        self.assertEqual(evidence.handle(labeled, session={})['records'], records)
        self.assertEqual(evidence.handle(dict(labeled, id=job['id']))['status'], 'rejected')
        self.assertEqual(evidence.handle(dict(QUERY, rule_id='primitive.other'))['records'], [])

    def test_reject_wrong_ends_modes_and_missing_irc(self):
        fixture = self.fixture()
        raw = fixture['result']
        for fault in ('same', 'frequency', 'mode', 'identity', 'missing', 'uphill'):
            data = deepcopy(raw)
            a, b = data['endpoints']
            if fault == 'same':
                a.update(b, direction=a['direction'])
            elif fault == 'frequency':
                b['frequencies_cm1'][0] = -1
            elif fault == 'mode':
                data['stationary']['imaginary_mode'] = [[0, 0, 0]] * 7
            elif fault == 'identity':
                for k in ('xyz_angstrom', 'irc_endpoint_angstrom'):
                    b[k][0], b[k][3] = b[k][3], b[k][0]
            elif fault == 'missing':
                data['endpoints'].pop()
            else:
                b['energy_Eh'] = data['stationary']['energy_Eh'] + 1
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                reaction_model.verify(fixture['calculation'], data)

    def simulated_descent(self):
        """Synthetic minima on the older hydration geometry, never used as data."""
        fixture = self.fixture()
        raw = fixture['result']
        raw.pop('entry')
        raw['protocol'] = reaction_model.PROTOCOL
        start, end = raw['endpoints']
        original, other = deepcopy(end), deepcopy(end)
        original['energy_Eh'] += 0.003
        original['frequencies_cm1'][0] = -100.
        original['imaginary_mode'] = raw['stationary']['imaginary_mode']
        other['energy_Eh'] += 0.001
        end['relaxation'] = dict(original=original, alternative=other,
                                 selected_sign=1, max_displacement_angstrom=0.18)
        raw['fragments'] = [
            dict(indices=ids, xyz_angstrom=[start['xyz_angstrom'][i] for i in ids],
                 frequencies_cm1=[200.] * (3 * len(ids) - 6), max_gradient_Eh_per_bohr=0.,
                 energy_Eh=(start['energy_Eh'] + 0.01) / 2)
            for ids in ([0, 3, 5], [1, 2, 4, 6])]
        return fixture['calculation'], raw

    def test_descent_and_separate_references_in_both_directions(self):
        spec, raw = self.simulated_descent()
        for reverse in (False, True):
            if reverse:
                spec['reactants'], spec['products'] = spec['products'], spec['reactants']
            entry = reaction_model.verify(spec, raw)
            self.assertIn('reactants' if reverse else 'products', entry['endpoint_relaxations'])
            sep = entry['separated_kJ_mol']
            self.assertEqual(sep['side'], 'products' if reverse else 'reactants')
            self.assertAlmostEqual(sep['reverse' if reverse else 'forward'], 143.42 - 26.255, delta=0.01)
            self.assertAlmostEqual(sep['products_minus_reactants'], sep['forward'] - sep['reverse'], delta=0.011)
            raw['energies'] = local_evidence.calculations.energy_table(raw)
            self.assertEqual(len(raw['energies']), 5)
            summary = evidence._reaction_summary(dict(raw, entry=deepcopy(entry)))
            self.assertEqual(summary['electronic_only_kJ_mol']['complex_minus_separated'], -26.25)
            self.assertEqual(set(summary['optimized_endpoint_lowest_frequency_cm1']), {'reactants', 'products'})
            self.assertEqual(summary['electronic_only_kJ_mol']['separated_molecules'], sep)
            relaxation, = summary['endpoint_relaxations'].values()
            self.assertNotIn('minima_cm1', relaxation)
            self.assertIn('selected_minimum_lowest_frequency_cm1', relaxation)
            self.assertIn('alternative_minimum_lowest_frequency_cm1', relaxation)

    def test_both_references_use_unrounded_totals_in_chemical_direction(self):
        # A duplicate fragment must contribute twice. Deliberately shuffle the endpoints.
        def point(name, base):
            return dict(point=name, **{k+'_Eh': (base+i*.001) for i, k in
                                       enumerate(('single_point', 'u', 'h', 'g', 'corrected'))})
        rows = [point('products', -10.032), point('isolated C=C', -5.002), point('saddle', -9.95),
                point('reactants', -10.003), point('isolated C=C', -5.002)]
        calculate = local_evidence.calculations.reaction_differences
        forward = calculate(rows, 'C=C.C=C>>C1CCC1')
        rows[0]['point'], rows[3]['point'] = 'reactants', 'products'
        backward = calculate(rows, 'C1CCC1>>C=C.C=C')
        for i, name in enumerate(('electronic_only', 'internal_energy', 'enthalpy',
                                  'gibbs_free_energy', 'with_unscaled_zpe')):
            data = forward[name+'_kJ_mol']
            rev = backward[name+'_kJ_mol']
            self.assertEqual(data['separated_molecules']['side'], 'reactants')
            self.assertEqual(rev['separated_molecules']['side'], 'products')
            for ref, gap in [('optimized_endpoints', .053), ('separated_molecules', .054-i*.001)]:
                f, b = data[ref], rev[ref]
                self.assertEqual(f['forward'], round(gap*2625.49964, 2))
                self.assertEqual(f['reverse'], round(.082*2625.49964, 2))
                self.assertEqual(f['products_minus_reactants'], round((gap-.082)*2625.49964, 2))
                self.assertEqual(f['forward'], b['reverse'])
                self.assertEqual(f['reverse'], b['forward'])
                self.assertEqual(f['products_minus_reactants'], -b['products_minus_reactants'])
            self.assertEqual(data['complex_minus_separated'], round((.001-i*.001)*2625.49964, 2))
            self.assertEqual(data['complex_minus_separated'], rev['complex_minus_separated'])

    def test_missing_thermal_or_isolated_data_is_not_zero(self):
        calculate = local_evidence.calculations.reaction_differences
        rows = self.fixture()['result']['energies']
        rows.extend([dict(point='isolated C=O', single_point_Eh=-114.0, g_Eh=-114.1),
                     dict(point='isolated O', single_point_Eh=-76.0, g_Eh=None)])
        data = calculate(rows, 'C=O.O>>OCO')
        self.assertIn('separated_molecules', data['electronic_only_kJ_mol'])
        self.assertNotIn('separated_molecules', data['gibbs_free_energy_kJ_mol'])
        self.assertIn('optimized_endpoints', data['gibbs_free_energy_kJ_mol'])
        rows[0]['h_Eh'] = None
        incomplete = calculate(rows[:-1], 'C=O.O>>OCO')
        self.assertNotIn('enthalpy_kJ_mol', incomplete)
        self.assertNotIn('separated_molecules', incomplete['electronic_only_kJ_mol'])

    def test_invalid_descent_or_fragment_cannot_be_admitted(self):
        for fault in ('unstable', 'uphill', 'wrong_graph', 'extra_mode', 'bad_gradient',
                      'missing_part', 'wrong_atom', 'zero', 'wrong_sign', 'wrong_minimum'):
            spec, raw = self.simulated_descent()
            start, end = raw['endpoints']
            r = end['relaxation']
            other = r['alternative']
            if fault == 'unstable':
                other['frequencies_cm1'][0] = -0.01
            elif fault == 'uphill':
                other['energy_Eh'] = r['original']['energy_Eh']
            elif fault == 'wrong_graph':
                other['xyz_angstrom'] = start['xyz_angstrom']
            elif fault == 'extra_mode':
                r['original']['frequencies_cm1'][1] = -0.1
            elif fault == 'bad_gradient':
                other['max_gradient_Eh_per_bohr'] = 0.01
            elif fault == 'missing_part':
                raw['fragments'].pop()
            elif fault == 'wrong_atom':
                raw['fragments'][0]['indices'][0] = 1
            elif fault == 'zero':
                raw['fragments'][1]['frequencies_cm1'][0] = 0
            elif fault == 'wrong_sign':
                r['selected_sign'] = 0
            else:
                other['energy_Eh'] = end['energy_Eh'] - 0.001
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                reaction_model.verify(spec, raw)

    def test_rrho_backfill_is_atomic_and_only_updates_old_computed_jobs(self):
        fixture = self.fixture()
        result = fixture['result']
        old = deepcopy(result)
        del old['thermochemistry']
        for p in [old['stationary'], *old['endpoints']]:
            del p['thermal']
        for p in old['energies']:
            for k in ('u_Eh', 'h_Eh', 'g_Eh'):
                del p[k]
        old['conditions'] = 'Legacy'
        with evidence.inbox() as db:
            db.executemany('INSERT INTO evidence VALUES (?,?,?,?,?,?)', [
                ('a', 'a', '{}', 'computed', json.dumps(old), 7),
                ('b', 'b', '{}', 'computed', json.dumps(old), 8),
                ('c', 'c', '{}', 'computed', json.dumps(result), 9),
                ('d', 'd', '{}', 'queued', None, 10),
                ('e', 'e', '{}', 'unverified_theory', None, 11)])
        def read():
            with evidence.inbox() as db:
                return [tuple(row) for row in db.execute('SELECT * FROM evidence ORDER BY id')]
        before = read()
        rec, = evidence.handle(dict(action='read', id='a'), session={})['records']
        self.assertIsNone(rec['energies'][0]['g_Eh'])
        self.assertNotIn('gibbs_free_energy_kJ_mol', rec['entry'])
        self.assertEqual(before, read())
        # A truncated batch must not commit even its first row.
        with patch.object(local_evidence, 'derive_totals', return_value=[result]), self.assertRaises(ValueError):
            local_evidence.postprocess()
        self.assertEqual(before, read())
        with patch.object(local_evidence, 'derive_totals', return_value=[result, result]) as derive:
            local_evidence.postprocess()
            local_evidence.postprocess()
        derive.assert_called_once_with([old, old])
        after = read()
        for prev, now in zip(before, after):
            self.assertEqual(prev[:4]+prev[5:], now[:4]+now[5:])
        self.assertEqual(before[2:], after[2:])
        self.assertEqual(json.loads(after[0][4]), result)
        backups = list(self.root.glob('evidence.before-rrho-*.sqlite3'))
        self.assertTrue(backups)
        for path in backups:
            db = sqlite3.connect(path)
            try:
                self.assertEqual(db.execute('SELECT * FROM evidence ORDER BY id').fetchall(), before)
            finally:
                db.close()

    @unittest.skipUnless(os.environ.get('PAGENT_DFT_PYTHON'), 'Requires the optional DFT environment')
    def test_rrho_from_geometry_and_modes_without_scf(self):
        records = [json.loads(p.read_bytes())['result'] for p in
                   (ROOT / 'evidence/self-computed').glob('*.json')]
        raw = deepcopy(records)
        for r in raw:
            for k in ('energies', 'thermochemistry', 'conditions'):
                del r[k]
            for p in [r['stationary'], *r.get('endpoints', [])]:
                del p['thermal']
        # Vary only the excluded imaginary mode. Include an exactly linear molecule.
        ts = next(r for r in raw if r['kind'] == 'reaction')['stationary']
        ts['frequencies_cm1'][0] = -2500
        co2 = dict(kind='minimum', spin=0, charge=0, start_angstrom=[['O', []], ['C', []], ['O', []]],
                   stationary=dict(energy_Eh=-188.0, frequencies_cm1=[650, 650, 1350, 2400],
                                   xyz_angstrom=[[-1.16, 0, 0], [0, 0, 0], [1.16, 0, 0]]))
        derived = local_evidence.derive_totals(raw + [co2])
        for record, expected in zip(derived[:-1], records, strict=True):
            for row, target in zip(record['energies'], expected['energies'], strict=True):
                for k in ('u_Eh', 'h_Eh', 'g_Eh'):
                    self.assertAlmostEqual(row[k], target[k], places=7)
        self.assertEqual(derived[-1]['stationary']['thermal']['symmetry_number'], 2)
        self.assertTrue(math.isfinite(derived[-1]['energies'][0]['g_Eh']))
        co2['stationary']['frequencies_cm1'].pop()
        with self.assertRaisesRegex(RuntimeError, 'Incomplete frequency list'):
            local_evidence.derive_totals([co2])

    def test_literature_energy_provenance(self):
        findings = [f for e in ui.catalog() for f in e['findings']]
        self.assertEqual(len(findings), 75)  # Separate singlet and triplet H-transfer references.
        for f in findings:
            self.assertIn('zpe_scale', f['optional'])
            self.assertIn('conditions_evidence', f)
            if f['energies']:
                self.assertTrue(f['energy_source'].startswith('https://'))
                self.assertTrue(f['conditions_evidence'])
        columns = set(self.fixture()['result']['energies'][0])
        for f in findings:
            self.assertIn('pressure', f)
            for r in f['energies']:
                self.assertEqual(set(r), columns)
        source = {f['reference']['doi']: f for f in findings}
        decarb = source['10.1021/acs.joc.9b03052']
        self.assertIsNone(decarb['pressure'])
        self.assertIsNone(decarb['optional']['standard_state'])
        reactant, saddle = decarb['energies'][:2]
        self.assertAlmostEqual((saddle['h_Eh'] - reactant['h_Eh']) * 2625.49964, 5.4, places=1)
        self.assertAlmostEqual((saddle['g_Eh'] - reactant['g_Eh']) * 2625.49964, 8.7, places=1)
        path = source['10.1021/acsomega.1c06375']
        hcho, o2, _, ts = path['energies'][:4]
        self.assertIsNone(ts['u_Eh'])
        self.assertAlmostEqual((ts['g_Eh'] - hcho['g_Eh'] - o2['g_Eh']) * 2625.49964, 201.83, places=2)
        self.assertIn('201.6', path['barrier']['value'])
        self.assertIn('201.83', path['conditions_evidence'])
        self.assertTrue(all(row['g_Eh'] is None for row in source['10.1021/acs.jpca.2c01321']['energies']))
        phenol = next(f for f in findings if f['reference']['doi'] == '10.1021/jz3011817')
        self.assertIn('CH₃OO', phenol['system'])
        _, ts, separated = phenol['energies']
        self.assertAlmostEqual((ts['single_point_Eh'] - separated['single_point_Eh']) * 627.509, 7.42, 2)
        self.assertIsNone(ts['zpe_scale'])
        self.assertIsNone(ts['corrected_Eh'])

    def test_paper_columns_do_not_enter_verified_results(self):
        theory = dict(doi='10.0000/test', location='SI', method='DFT', system_conditions='T unknown',
                      finding_and_reference='mock', energies=[dict(point='TS', single_point_Eh=-20.0,
                                                                  u_Eh=-19.95, h_Eh=-19.94, g_Eh=-20.01),
                                                              dict(point='R', g_Eh=-20.09)])
        data = dict(BASE, action='paper', theory=theory)
        key = ui.submit(data)['id']
        self.assertEqual(ui.record(key)['request']['theory'], theory)
        self.assertEqual(evidence.handle(QUERY)['records'], [])
        theory['energies'][0]['zpe_scale'] = 0
        from fastapi import HTTPException
        with self.assertRaises(HTTPException):
            ui.submit(data)
