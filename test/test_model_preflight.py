"""Local setup and explicit provider connectivity test; no paid/network calls."""
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

try:
    import httpx
except ImportError:
    import httpx2 as httpx
from fastapi.testclient import TestClient
from openai import APIConnectionError, APITimeoutError, AuthenticationError
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'workbench'))
from polymer_pathway_ui import server


class ModelPreflight(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        p = patch.object(server, 'DATA', self.root)
        p.start()
        self.addCleanup(p.stop)
        p = patch.dict(os.environ, {'DEEPSEEK_API_KEY': '',
                      'POLYMER_MECHANISM_CONNECTION': str(self.root / 'connection.json')})
        p.start()
        self.addCleanup(p.stop)
        self.client = TestClient(server.app)
        self.addCleanup(self.client.close)

    def test_missing_key_declines_task_without_mutation(self):
        readiness = self.client.get('/api/settings').json()
        self.assertFalse(readiness['model_ready'])
        self.assertEqual(readiness['model_issue'], 'pagent_model_key_missing')
        with patch.object(server, 'launch') as launch, patch('openai.OpenAI') as provider:
            response = self.client.post('/api/tasks', json={'text': 'Find pathway'})
            provider.assert_not_called()
            launch.assert_not_called()
        self.assertEqual(response.status_code, 428)
        self.assertEqual(response.json()['detail'], readiness['model_issue'])
        self.assertFalse((self.root / 'tasks').exists())

    def test_existing_task_stays_readable(self):
        task = 'abcde1234567'
        server.write(self.root / 'tasks' / task / 'task.json', {'id': task, 'status': 'ready'})
        response = self.client.get('/api/tasks/' + task)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['live'])

    def test_non_model_drawing_only_is_not_blocked(self):
        with patch.object(server, 'stage_conversation_sketch', return_value={'saved':True}):
            result = self.client.post('/api/tasks', json={'drawing_document': {'name':'Leaf'}})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()['status'], 'drawing_saved')

    def test_valid_local_configuration_creates_task_without_preflight_provider_call(self):
        with patch.dict(os.environ, {'DEEPSEEK_API_KEY': 'fixture-non-secret'}):
            with patch.object(server, 'launch', return_value={'status':'launch-fixture'}) as launch, patch('openai.OpenAI') as provider:
                self.assertTrue(self.client.get('/api/settings').json()['model_ready'])
                result = self.client.post('/api/tasks', json={'text': 'Find pathway'})
                launch.assert_called_once()
                provider.assert_not_called()
                self.assertEqual(result.status_code, 200)
                self.assertNotIn('fixture-non-secret', self.client.get('/api/settings').text)

    def test_explicit_test_never_calls_provider_without_setup(self):
        with patch('openai.OpenAI') as provider:
            response = self.client.post('/api/settings/test')
            provider.assert_not_called()
        self.assertEqual(response.status_code, 428)
        self.assertEqual(response.json()['detail'], 'pagent_model_key_missing')

    def test_explicit_test_uses_only_models_list_and_reports_model_presence(self):
        with patch.dict(os.environ, {'DEEPSEEK_API_KEY': 'fixture-non-secret'}):
            with patch('openai.OpenAI') as provider:
                client = provider.return_value.__enter__.return_value
                for model, expected in [('deepseek-flash', True), ('unrelated', False)]:
                    client.models.list.return_value = SimpleNamespace(data=[SimpleNamespace(id=model)])
                    response = self.client.post('/api/settings/test')
                    self.assertEqual(response.json(), {'model_list_reachable':True,'configured_model_listed':expected})
                self.assertEqual(client.models.list.call_count, 2)
                client.chat.completions.create.assert_not_called()
                client.responses.create.assert_not_called()
                self.assertEqual(provider.call_args.kwargs['max_retries'], 0)
                self.assertEqual(provider.call_args.kwargs['timeout'], 8.0)

    def test_explicit_test_maps_provider_error_without_echo(self):
        request = httpx.Request('GET', 'https://api.deepseek.com/models')
        cases = [
            (AuthenticationError('credential echo sentinel', response=httpx.Response(401, request=request), body=None),
             401, 'pagent_provider_authentication'),
            (APITimeoutError(request=request), 504, 'pagent_provider_timeout'),
            (APIConnectionError(request=request), 502, 'pagent_provider_network'),
        ]
        with patch.dict(os.environ, {'DEEPSEEK_API_KEY': 'fixture-non-secret'}):
            with patch('openai.OpenAI') as provider:
                client = provider.return_value.__enter__.return_value
                for error, status, code in cases:
                    with self.subTest(code=code):
                        client.models.list.side_effect = error
                        response = self.client.post('/api/settings/test')
                        self.assertEqual(response.status_code, status)
                        self.assertEqual(response.json()['detail'], code)
                        self.assertNotIn('credential echo sentinel', response.text)


if __name__ == '__main__':
    unittest.main()
