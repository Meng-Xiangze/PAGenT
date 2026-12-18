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
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / x) for x in ('mechanism', 'mechanism_agent', 'scripts')]
from polymer_mechanism_agent import evidence, expert_notes, facade, session, prompts
from polymer_mechanism_agent.tool_feedback import feedback
import local_evidence


class EvidenceTests(unittest.TestCase):
    def setUp(self):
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
        path = ROOT / 'docs/barrier-db-notes/barrier_db_v8.json'
        entries = {r['id']: r for r in json.loads(path.read_text(encoding='utf-8'))['entries']}
        for card in self.s['evidence']['rows'].values():
            if 'doi' in card:
                self.assertIn(card['template'], entries)
                self.assertTrue(card['doi'].startswith('10.'))
                self.assertTrue(card['location'])
        item = entries['ROOH_OO_homolysis']['findings'][1]
        self.assertIn('孤立分子', item['phase_solvent'])
        self.assertEqual(item['barrier']['value'], '2.09 eV')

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
        for smiles in ('[CH3]', '*CC*', 'O.O', 'C' * 30, '[Fe]', '[18OH2]', 'C=O arbitrary'):
            with self.subTest(smiles=smiles):
                self.assertEqual(self.call(**dict(self.job, smiles=smiles))['status'], 'rejected')
        geom = [{'element': 'H', 'xyz': [i, 0, 0]} for i in range(3)]
        self.assertEqual(self.call(action='compute', template='test', question='odd electron count',
                                   geometry=geom, charge=0)['status'], 'rejected')
        self.assertFalse((self.root / 'evidence.sqlite3').exists())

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
