"""A material preview is optional and cannot break task-detail polling."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'workbench'))
from polymer_pathway_ui import presentation, server
from polymer_mechanism_agent.session import execute


class TaskMaterialPreview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.addCleanup(patch.stopall)
        patch.object(server, 'DATA', self.root).start()
        self.client = TestClient(server.app)
        self.addCleanup(self.client.close)
        self.task_id = 'aa1234567890'
        self.task = self.root / 'tasks' / self.task_id
        server.write(self.task / 'task.json', {'id': self.task_id, 'status': 'running', 'run_id': 'fixture'})
        server.write(self.task / 'response.json', {'_run_id': 'fixture', 'status': 'generation_reviewed'})

    def detail(self, draft):
        server.write(self.task / 'session.json', {'material_draft': draft,
                     'messages': [{'role': 'assistant', 'content': 'Replay complete'}]})
        response = self.client.get('/api/tasks/' + self.task_id)
        self.assertEqual(response.status_code, 200, response.text)
        state = response.json()
        self.assertEqual(state['status'], 'generation_reviewed')
        self.assertFalse(state['live'])
        self.assertEqual(state['messages'][0]['content'], 'Replay complete')
        return state

    def test_explicit_finite_context_preview_and_cache(self):
        state = {}
        execute(self.task, state, 'define_explicit_context',
                {'name': 'Finite chlorinated chain', 'mapped_smiles': '[CH3:1][CH2:2][Cl:3]',
                 'active_atom_maps': [1], 'assumptions': []}, 'local')
        draft = state['material_draft']
        self.assertNotIn('repeat_smiles', draft)
        self.assertTrue(draft['model_inputs']['contexts'])
        preview = self.detail(draft)['material_preview']
        self.assertEqual(len(preview), 1)
        with patch.object(presentation, 'draw', side_effect=RuntimeError('unexpected render')):
            self.assertEqual(self.detail(draft)['material_preview'], preview)

    def test_legacy_repeat_has_preview(self):
        draft = {'name': 'PE', 'repeat_smiles': '[*:1]CC[*:2]', 'structure_sha256': 'legacy'}
        self.assertTrue(self.detail(draft)['material_preview'])

    def test_preview_error_does_not_hide_completed_state(self):
        draft = {'name': 'PE', 'repeat_smiles': '[*:1]CC[*:2]', 'structure_sha256': 'legacy'}
        with patch.object(presentation, 'draw', side_effect=RuntimeError('fixture error')):
            self.assertNotIn('material_preview', self.detail(draft))

    def test_invalid_cache_recovers_and_optional_write_failure_is_harmless(self):
        draft = {'name': 'PE', 'repeat_smiles': '[*:1]CC[*:2]', 'structure_sha256': 'legacy'}
        (self.task / 'material_preview.json').write_text('not json', encoding='utf-8')
        write = server.write
        def selective_write(path, value):
            if Path(path).name == 'material_preview.json':
                raise OSError('simulated cache write error')
            return write(path, value)
        with patch.object(server, 'write', side_effect=selective_write):
            self.assertTrue(self.detail(draft)['material_preview'])


if __name__ == '__main__':
    unittest.main()
