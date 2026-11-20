"""The Results tab may describe only the exact saved pathway that passed replay."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from polymer_pathway_ui import server
from polymer_pathway_ui.common import digest, load_result, write


class WrittenMechanism(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = Path(__file__).resolve().parents[1] / 'workbench/examples/PMMA.json.gz'
        cls.result = load_result(cls.source)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.task_id = '1acabe123456'
        self.task = self.root / 'tasks' / self.task_id
        self.task.mkdir(parents=True)
        write(self.task / 'task.json', {'id': self.task_id, 'status': 'reported'})
        write(self.task / 'session.json', {
            'result_path': str(self.source),
            'review': {'report': 'Invented prose not from a recorded event.'},
        })
        replacement = patch.object(server, 'DATA', self.root)
        replacement.start()
        self.addCleanup(replacement.stop)
        self.signature = digest(self.result)

    def record(self, **overrides):
        write(self.task / 'verification.json', {
            'status': 'passed', 'result_sha256': self.signature,
            'paths_replayed': len(self.result['paths']), **overrides,
        })

    def test_reports_same_rank_in_either_language_without_model_prose(self):
        self.record()
        en = server.written_mechanism(self.task_id, rank=1, language='en', result_sha256=self.signature)
        zh = server.written_mechanism(self.task_id, rank=1, language='zh', result_sha256=self.signature)
        self.assertEqual(en['status'], 'verified')
        self.assertEqual(zh['status'], 'verified')
        self.assertEqual(en['rank'], 1)
        self.assertEqual(zh['result_sha256'], self.signature)
        self.assertIn('Break $C_{38}—C_{31}$', en['markdown'])
        self.assertIn('断开 $C_{38}—C_{31}$', zh['markdown'])
        self.assertNotIn('Invented prose', en['markdown'] + zh['markdown'])

    def test_pending_failed_stale_or_partial_replay_never_produce_formal_report(self):
        for overrides in (
            {'status': 'pending'}, {'status': 'failed'},
            {'result_sha256': 'other-result'}, {'paths_replayed': 0},
        ):
            with self.subTest(overrides=overrides):
                self.record(**overrides)
                self.assertEqual(server.written_mechanism(self.task_id), {'status': 'not_verified'})
        self.record()
        self.assertEqual(server.written_mechanism(self.task_id, result_sha256='stale-view'),
                         {'status': 'not_verified'})

    def test_no_saved_path_and_unknown_rank(self):
        self.record()
        with self.assertRaises(HTTPException) as raised:
            server.written_mechanism(self.task_id, rank=len(self.result['paths']) + 1)
        self.assertEqual(raised.exception.status_code, 404)
        write(self.task / 'session.json', {'review': {'report': 'Not a pathway'}})
        self.assertEqual(server.written_mechanism(self.task_id), {'status': 'no_path'})


if __name__ == '__main__':
    unittest.main()
