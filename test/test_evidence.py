"""Offline checks for the single-model prompt and optional evidence channel."""
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from contextlib import nullcontext
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / x) for x in ('mechanism', 'mechanism_agent', 'scripts')]
from polymer_mechanism_agent import evidence, expert_notes, facade, session, prompts
from polymer_mechanism_agent.tool_feedback import feedback
import local_evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(local_evidence, "compute_slot", nullcontext))
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, {'POLYMER_UI_DATA': tmp.name, 'PAGENT_EVIDENCE': 'on'})
        env.start()
        self.addCleanup(env.stop)
        self.s = dict(evidence=evidence.snapshot(), messages=[], expert_notes=expert_notes.snapshot(),
                      enabled_added_rule_ids=[], custom_rules=[])
        self.job = dict(action='compute', template='carbonyl hydration', question='Minimum?', smiles='C=O')

    def call(self, **args):
        name, data, _ = session._resolve_call(self.s, 'evidence', args)
        return session.execute(self.root, self.s, name, data, 'test')

    def test_no_reviewer_or_suggestions(self):
        for lang in ('zh', 'en'):
            self.s['language'] = lang
            content = session.provider_messages(self.s)[0]['content']
            tools = prompts.localized_tools(session.tool_definitions(self.s), lang)
            self.assertIn('evidence', {t['function']['name'] for t in tools})
            for key in self.s['evidence']['rows']:
                self.assertEqual(content.count('\n' + key + ' '), 1)
            for old in ('reviewer', '审查员', 'justification', 'propose_added_rule', 'expert_notes_review'):
                self.assertNotIn(old, content + json.dumps(tools, ensure_ascii=False))
        specialized = {t['function']['name'] for t in session.tool_definitions(dict(self.s, rule_intake=True))}
        self.assertIn('propose_added_rule', specialized)
        self.assertNotIn('evidence', specialized)
        receipt = feedback(dict(tool='verify_step', result={'status': 'accepted', 'next_action': 'advice',
                                                            'step_facts': ['fact']}), 'id')
        self.assertNotIn('next_action', json.dumps(receipt))
        self.assertEqual(receipt['result']['step_facts'], ['fact'])

    def test_optional_preview_and_independent_model_share_one_input_contract(self):
        spec = next(t['function'] for t in session.tool_definitions(self.s) if t['function']['name']=='evidence')
        params = spec['parameters']
        self.assertEqual(params['required'], ['action'])
        self.assertNotIn('geometry', params['properties'])
        self.assertFalse(facade.schema_problems(dict(action='preview'), params))
        request = dict(action='compute', question='Minimum?', template='carbonyl hydration', model=dict(smiles='C=O'))
        self.assertFalse(facade.schema_problems(request, params))
        self.assertEqual(self.call(**request), self.call(**self.job))
        with self.assertRaises(ValueError):
            self.call(**request, smiles='O')
        with self.assertRaises(ValueError):
            self.call(action='preview', model=dict(smiles='O'))
        self.assertEqual(self.call(action='preview')['status'], 'rejected')

    def test_notes_and_cards_separate(self):
        (self.root / 'expert_notes.json').write_text('{"enabled":false}', encoding='utf-8')
        self.assertIsNone(expert_notes.snapshot())
        self.assertEqual(self.call(action='read', id='A1')['card']['doi'], '10.3390/polym13132143')
        os.environ['PAGENT_EVIDENCE'] = 'off'
        self.assertIsNone(evidence.snapshot())
        self.assertIn('A1 ', session.provider_messages(self.s)[0]['content'])
        state = dict(self.s, evidence=None)
        self.assertNotIn('A1 ', session.provider_messages(state)[0]['content'])
        self.assertNotIn('evidence', {t['function']['name'] for t in session.tool_definitions(state)})

    def test_local_card_points_to_a_minimum_not_a_barrier(self):
        card = self.call(action='read', id='L1')['card']
        record = json.loads((ROOT / card['location']).read_text(encoding='utf-8'))
        calc = record['result']
        self.assertEqual(record['id'], card['id'])
        self.assertEqual(calc['method'], card['method'])
        self.assertEqual(calc['kind'], 'minimum')
        self.assertNotIn('delta_E_from_each_minimum_kJ_mol', calc)
        pos = calc['stationary']['xyz_angstrom']
        freq = calc['stationary']['frequencies_cm1']
        self.assertEqual(len(freq), 3 * len(pos) - 6)
        self.assertGreater(min(freq), 0)
        self.assertAlmostEqual(math.dist(pos[1], pos[6]), 1.392667, places=5)

    def test_literal_condition_and_provenance(self):
        path = ROOT / 'evidence/catalog.json'
        entries = {r['id']: r for r in json.loads(path.read_text(encoding='utf-8'))['entries']}
        for card in self.s['evidence']['rows'].values():
            if 'doi' in card:
                self.assertIn(card['template'], entries)
                self.assertTrue(card['doi'].startswith('10.'))
                self.assertTrue(card['location'])
        item = entries['ROOH_OO_homolysis']['findings'][1]
        self.assertIn('孤立分子', item['phase_solvent'])
        self.assertEqual(item['barrier']['value'], '2.09 eV')

    def test_comparison_keeps_spin_and_energy_references_separate(self):
        data = json.loads((ROOT / 'evidence/catalog.json').read_text(encoding='utf8'))
        card = self.call(action='read', id='A5')['card']
        entry, = [row for row in data['entries'] if row['id'] == card['template']]
        wu = [f for f in entry['findings'] if f['reference']['doi'] == card['doi']]
        self.assertEqual(len(wu), 4)
        triplet, = [f for f in wu if f['spin']['value'] == '三重态势能面']
        levels = triplet['relative_E_ZPE_kcal_mol']
        self.assertAlmostEqual(levels['³TS1'] - levels['³IM1'], 0.7)
        self.assertNotIn('P16', levels)
        self.assertIn('³IM1', triplet['barrier']['reference_point'])
        self.assertTrue(all(not f['energies'] for f in wu))
        for lang in ('zh', 'en'):
            for val in ('−3.8', '−3.1', '0.7', '11.7', '15.3', '−68.7'):
                self.assertIn(val, card[lang])
        abstract, = [f for f in entry['findings'] if f['reference']['year'] == '2019']
        self.assertIsNone(abstract['barrier']['value'])
        self.assertEqual(abstract['spin']['value'], '三重态')

    def test_open_shell_contract_and_cache(self):
        job = dict(self.job, smiles='O[O]', multiplicity=2)
        for sm, mult in [('O', 2), ('O[O]', 3), ('[CH2]', 1), ('O.[O]', 3), ('[O][O]', 2)]:
            self.assertEqual(self.call(**dict(job, smiles=sm, multiplicity=mult))['status'], 'rejected')
        self.assertEqual(self.call(action='compute', step=1, multiplicity=2)['status'], 'rejected')
        self.assertEqual(self.call(**self.job), self.call(**dict(self.job, multiplicity=1)))
        self.assertEqual(self.call(**job), self.call(**dict(job, smiles='[O]O')))
        self.assertEqual(self.call(**dict(job, smiles='[O][O]', multiplicity=3))['state'], 'queued')
        self.assertEqual(self.call(**dict(job, smiles='[CH3]'))['state'], 'queued')

    def test_single_minimum_keeps_declared_isomer(self):
        from rdkit.Chem import AllChem
        from polymer_mechanism_agent import calculations
        for a, b in [(r'F/C=C\F', 'F/C=C/F'), ('C[C@H](F)Cl', 'C[C@@H](F)Cl')]:
            first, second = [calculations.calculation(dict(smiles=s)) for s in (a, b)]
            self.assertNotEqual(first, second)
            m = calculations.model(first['smiles'])
            self.assertEqual(AllChem.EmbedMolecule(m, randomSeed=163), 0)
            xyz = m.GetConformer().GetPositions().tolist()
            # Synthetic observations isolate the geometry check from the solver.
            result = dict(kind='minimum', spin=0, multiplicity=1, charge=0, thermochemistry={},
                          start_angstrom=[[atom.GetSymbol(), pos] for atom, pos in zip(m.GetAtoms(), xyz)],
                          stationary=dict(xyz_angstrom=xyz, energy_Eh=-1., max_gradient_Eh_per_bohr=0.,
                                          frequencies_cm1=[1.] * (3 * len(xyz) - 6)))
            calculations.check_minimum(first, result)
            with self.assertRaisesRegex(ValueError, 'stereo'):
                calculations.check_minimum(second, result)

    def test_uks_minimum_verification_and_agent_readback(self):
        from polymer_mechanism_agent import calculations
        from copy import deepcopy
        record = json.loads((ROOT / 'evidence/self-computed/65f8c050aa557c7cd193.json').read_text(encoding='utf8'))
        spec, result = record['calculation'], record['result']
        job = self.call(**dict(self.job, **spec))
        self.assertNotEqual(job['id'], record['id'])
        self.assertNotIn('stability', result['stationary'])
        # Simulate a current worker on the archived geometry. Never change the archive.
        result['protocol'] = calculations.OPEN_PROTOCOL
        result['stationary']['stability'] = dict(internal=True, rks_to_uks=None, restarts=0)
        for field, value in [('s2', 1.5), ('s2', float('nan')), ('frequencies_cm1', [-1., 2., 3.]),
                             ('xyz_angstrom', [[0.,0.,0.], [3.,0.,0.], [0.,3.,0.]])]:
            bad = deepcopy(result)
            bad['stationary'][field] = value
            with self.assertRaises(ValueError):
                calculations.check_minimum(spec, bad)
        with patch.object(calculations, 'available', return_value=True), \
                patch.object(local_evidence, 'capacity', return_value=(1,1024)), \
                patch.object(local_evidence, 'run_child', return_value=deepcopy(result)):
            local_evidence.work(SimpleNamespace(threads=1, memory=1024, seconds=10, watch=False))
        row, = self.call(action='read', id=job['id'])['records']
        self.assertEqual(row['state'], 'computed')
        self.assertTrue(row['scf_stability']['internal'])
        self.assertEqual(row['spin_check']['expected_s2'], 0.75)
        self.assertIn('multiplicity 2', row['conditions'])
        self.assertEqual(row['thermochemistry']['electronic_degeneracy'], 2)
        self.assertNotIn('entry', row)
        self.assertNotIn('xyz_angstrom', str(row))
        self.assertTrue(all(math.isfinite(v) for k,v in row['energies'][0].items() if k!='point'))

    def test_staging_does_not_publish_or_commit(self):
        fields = dict(template='ester hydrolysis', question='unknown comparison')
        gap = self.call(action='gap', **fields)
        self.assertEqual(gap['state'], 'open')
        self.assertEqual(self.call(action='gap', **fields), gap)
        self.assertEqual(self.call(action='paper', **fields)['status'], 'rejected')
        paper = dict(doi='10.0000/test', location='mock table', method='test DFT', system_conditions='gas',
                     finding_and_reference='mock theory evidence')
        row = self.call(action='paper', theory=paper, **fields)
        self.assertEqual(row['state'], 'unverified_theory')
        self.assertNotIn('mock theory', session.provider_messages(self.s)[0]['content'])
        self.assertEqual(len(self.call(action='read', template=fields['template'])['records']), 2)
        self.assertNotIn('material_pool', self.s)
        self.assertNotIn('n', self.s)

    def test_canonical_cache_and_atomic_claim(self):
        job = self.call(**self.job)
        self.assertEqual(job['state'], 'queued')
        self.assertEqual(job, self.call(**dict(self.job, smiles='O=C', question='changed')))
        with ThreadPoolExecutor(2) as pool:
            claims = list(pool.map(local_evidence.claim, (100, 100)))
        self.assertEqual(sum(x is not None for x in claims), 1)
        self.assertEqual(self.call(action='read', id=job['id'])['records'][0]['state'], 'running')

    def test_interrupted_worker_visible_to_agent_without_opening_gui(self):
        job = self.call(**self.job)
        local_evidence.claim(100)
        other = self.call(**dict(self.job, smiles='O'))
        # Same PID, different creation time. A reused PID cannot own this job.
        with evidence.inbox() as db:
            self.assertIsNone(evidence.next_job(db))
            db.execute("UPDATE evidence SET result=? WHERE id=?",
                       (json.dumps(dict(owners=[[os.getpid(), 0]])), job['id']))
        record, = self.call(action='read', id=job['id'])['records']
        self.assertEqual(record['state'], 'failed')
        self.assertIn('interrupted', record['result']['error'])
        self.assertEqual(self.call(**self.job)['state'], 'failed')
        self.assertEqual(local_evidence.claim(101)['id'], other['id'])

    def test_optional_solver_does_not_block_submission_or_consume_the_job(self):
        with patch.object(local_evidence.calculations, 'WORKER', self.root / 'absent.py'):
            job = self.call(**self.job)
            self.assertEqual(job['state'], 'queued')
            with self.assertRaisesRegex(SystemExit, 'No compatible DFT worker'):
                local_evidence.work(None)
            self.assertEqual(self.call(action='read', id=job['id'])['records'][0]['state'], 'queued')

    def test_isolated_dft_request_rejects_a_mismatched_reply(self):
        calc = local_evidence.calculations
        with patch.dict(os.environ, DEEPSEEK_API_KEY='unused', POLYMER_MECHANISM_CONNECTION='secret'):
            self.assertFalse(set(calc.environment()) & {
                'DEEPSEEK_API_KEY', 'POLYMER_UI_DATA', 'POLYMER_MECHANISM_CONNECTION'})
        job = self.call(**self.job)
        args = SimpleNamespace(threads=1, memory=1024, seconds=10, watch=False)
        with patch.object(calc, 'available', return_value=True), \
                patch.object(local_evidence, 'capacity', return_value=(1, 1024)), \
                patch.object(local_evidence, 'run_child', return_value=dict(protocol='wrong', method=calc.METHOD)) as run:
            self.assertEqual(local_evidence.work(args), 1)
        run.assert_called_once_with(dict(protocol=calc.PROTOCOL, method=calc.METHOD,
                                         calculation={'smiles': 'C=O'}), 1, 1024, 10, job['id'])
        record, = self.call(action='read', id=job['id'])['records']
        self.assertEqual(record['state'], 'failed')
        self.assertIn('protocol', record['result']['error'])

    def test_compute_boundaries(self):
        with self.assertRaises(facade.ToolProblems):
            self.call(**dict(self.job, command='untrusted command'))
        for smiles in ('[CH3]', '*CC*', 'O.O', '[Fe]', '[18OH2]', 'C=O arbitrary'):
            with self.subTest(smiles=smiles):
                self.assertEqual(self.call(**dict(self.job, smiles=smiles))['status'], 'rejected')
        geom = [{'element': 'H', 'xyz': [i, 0, 0]} for i in range(3)]
        self.assertEqual(self.call(action='compute', template='test', question='odd electron count',
                                   geometry=geom, charge=0)['status'], 'rejected')
        self.assertFalse((self.root / 'evidence.sqlite3').exists())

    def test_stationary_models_preserve_the_input_above_the_old_cutoff(self):
        calc = local_evidence.calculations
        smiles = 'C1CCCCCCC1'
        minimum = self.call(**dict(self.job, smiles=smiles, question='Preserve the full ring to study strain.'))
        self.assertEqual(minimum['state'], 'queued')
        mol = calc.model(smiles)
        self.assertEqual(mol.GetNumAtoms(), 24)
        from rdkit.Chem import AllChem
        self.assertEqual(AllChem.EmbedMolecule(mol, randomSeed=1), 0)
        xyz = [dict(element=a.GetSymbol(), xyz=point.tolist())
               for a,point in zip(mol.GetAtoms(), mol.GetConformer().GetPositions())]
        saddle = self.call(action='compute', template='Ring inversion', question='Retain the ring.',
                           model=dict(geometry=xyz, charge=0))
        self.assertEqual(saddle.get('state'), 'queued', saddle)
        with evidence.inbox() as db:
            row = db.execute('SELECT request FROM evidence WHERE id=?', (saddle['id'],)).fetchone()
            self.assertEqual(len(json.loads(row['request'])['calculation']['geometry']), 24)

    def test_session_entry_with_scripted_provider(self):
        operations = [self.job, {'action': 'read', 'template': self.job['template']}]
        settings = {'base_url': 'https://offline.invalid', 'api_format': 'chat'}
        seen = []

        def provider(client, config, messages, tools):
            seen.append(messages)
            if len(seen) <= len(operations):
                call = {'id': str(len(seen)), 'type': 'function',
                        'function': {'name': 'evidence', 'arguments': json.dumps(operations[len(seen) - 1])}}
                return {'role': 'assistant', 'content': '', 'tool_calls': [call]}, {}
            return {'role': 'assistant', 'content': 'Recorded a question.'}, {}

        with patch('openai.OpenAI'), \
                patch('polymer_mechanism_agent.connection.api_settings', return_value=(settings, 'test')), \
                patch('polymer_mechanism_agent.provider.invoke', side_effect=provider):
            session.ask('Record this evidence gap.', self.root / 'test', language='en', origin='research',
                        stop_requested=lambda: len(seen) > 3)
        self.assertGreaterEqual(len(seen), 3)
        receipt = json.loads([m for m in seen[2] if m['role'] == 'tool'][-1]['content'])
        self.assertTrue(receipt['ok'], receipt)
        self.assertEqual(receipt['result']['records'][0]['state'], 'queued')
        self.assertNotIn('next_action', receipt)
        with sqlite3.connect(self.root / 'evidence.sqlite3') as db:
            self.assertEqual(db.execute('SELECT count(*) FROM evidence').fetchone()[0], 1)
        db.close()


if __name__ == '__main__':
    unittest.main()
