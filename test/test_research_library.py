"""Offline UI service tests. No provider requests and no worker launches."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ('workbench', 'mechanism', 'mechanism_agent')]
from fastapi import HTTPException
from polymer_pathway_ui import research_library as lib
from polymer_mechanism_agent import evidence


class LibraryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.env = patch.dict(os.environ, {'POLYMER_UI_DATA': folder.name, 'PAGENT_EVIDENCE': 'on',
                                           'POLYMER_MECHANISM_CONNECTION': str(Path(folder.name) / 'absent')})
        self.env.start()
        self.addCleanup(self.env.stop)
        data = patch.object(lib.common, 'DATA', Path(folder.name))
        data.start()
        self.addCleanup(data.stop)

    def test_fresh_settings_use_flash_low_and_keep_explicit_choices(self):
        fresh = lib.library()
        self.assertEqual((fresh['model'], fresh['effort']), ('deepseek-flash', 'low'))
        Path(os.environ['POLYMER_MECHANISM_CONNECTION']).write_text('{"reasoning_effort":"high"}', encoding='utf8')
        self.assertEqual(lib.library()['effort'], 'high')

    def test_catalog_and_study_snapshot_are_separate(self):
        info = lib.library()
        self.assertTrue(info['enabled'])
        self.assertEqual(len(info['cards']), 11)
        catalog = {row['id'] for row in lib.catalog()}
        self.assertEqual(len(catalog), 61)
        self.assertIn('HCl_six_center_H_transfer', catalog)
        for key, card in info['cards'].items():
            if card.get('doi'):
                self.assertIn(card['template'], catalog)
            else:
                self.assertEqual(lib.local_record(key)['id'], card['id'])
        with self.assertRaises(HTTPException):
            lib.local_record('../A1')
        self.assertEqual(lib.submit(dict(action='read', id='A1'))['card'], info['cards']['A1'])
        original = {'evidence': evidence.snapshot(), 'exploration_log': [{'kind': 'step'}, {'kind': 'expand'}],
                    'pending_step': {'step': 2}}
        os.environ['PAGENT_EVIDENCE'] = 'off'
        self.assertFalse(lib.library()['enabled'])
        self.assertEqual(lib.session_info({})['cards'], {})
        session = lib.session_info(original)
        self.assertEqual(session['cards'], info['cards'])
        self.assertEqual(session['steps'], 1)
        self.assertTrue(session['pending'])

    def test_shared_queue_and_explicit_execution(self):
        job = dict(action='compute', template='Water', question='A minimum?', smiles='O')
        key = lib.submit(job)['id']
        self.assertEqual(evidence.handle(job)['id'], key)
        self.assertEqual(len(lib.records()), 1)
        self.assertEqual(lib.record(key)['state'], 'queued')
        self.assertEqual(lib._next_id(), key)
        with patch.object(lib, 'records', side_effect=AssertionError('Full queue scan')), \
                patch.object(lib.jobs, 'launch') as worker:
            worker.return_value.wait.return_value = 0
            lib._consume(single=True)
            worker.assert_called_once_with(key)
        self.assertFalse(lib._automatic.is_set())
        self.assertFalse(lib._worker)
        with self.assertRaises(HTTPException):
            lib.retry(key)
        with evidence.inbox() as db:
            db.execute("UPDATE evidence SET state='failed' WHERE id=?", (key,))
        self.assertEqual(lib.retry(key)['state'], 'queued')
        with self.assertRaises(HTTPException):
            lib.submit(dict(job, smiles='[OH]'))
        with self.assertRaises(HTTPException):
            lib.configure({'mode': 'unsupported'})

    def test_leads_stay_out_of_the_prompt_and_worker(self):
        prior = evidence.snapshot()
        lead = dict(action='gap', template='Ester hydrolysis', question='Explicit water?')
        key = lib.submit(lead)['id']
        self.assertEqual(lib.record(key)['state'], 'open')
        with self.assertRaises(HTTPException):
            lib.submit(dict(lead, action='paper'))
        self.assertEqual(evidence.snapshot(), prior)
        self.assertEqual([r['state'] for r in lib.records()], ['open'])

    def test_old_receipts_do_not_borrow_another_steps_title(self):
        session = dict(exploration_log=[{'kind': 'step', 'step': 1, 'call_id': 'kept'}],
                       journal={'kept': {'result': {'status': 'accepted'}}},
                       step_summaries={'1': {'step_call_id': 'removed', 'title': 'Old title'}})
        self.assertEqual(lib.archived_steps(session)[0]['title'], '')
        session['journal']['kept']['withdrawn'] = True
        self.assertEqual(lib.archived_steps(session), [])
