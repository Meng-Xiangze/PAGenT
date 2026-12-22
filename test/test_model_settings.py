"""Offline connection tests. Never access a real plan or vendor credential."""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ('mechanism', 'mechanism_agent', 'workbench')]
from polymer_mechanism_agent import connection, chatgpt_auth
from polymer_pathway_ui import model_login, server


class ModelSettings(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, POLYMER_MECHANISM_CONNECTION=str(Path(tmp.name)/'connection.json'),
                         PAGENT_CHATGPT_HOME=tmp.name, DEEPSEEK_API_KEY='')
        env.start()
        self.addCleanup(env.stop)
        self.plan = dict(connection.DEFAULTS, api_format='chatgpt', model='gpt-test', extra_body='')
        self.account = dict(saved_at=time.time(), expires_in=3600, access_token='mock-access',
                            scopes=[chatgpt_auth.PLAN_SCOPE])

    def test_separate_profiles(self):
        chatgpt_auth.credential_path().write_text(json.dumps(self.account))
        with patch.object(connection, 'protect', side_effect=lambda data, **_: data):
            server.set_settings(dict(connection.DEFAULTS, api_key='mock-secret'))
            config = server.set_settings(dict(self.plan, api_key='ignored-secret'))
            self.assertTrue(config['model_ready'])
            self.assertNotIn('secret', json.dumps(config))
            self.assertNotIn('mock-access', json.dumps(config))
            self.assertEqual(connection.api_settings()[1], 'mock-access')
            self.assertEqual(config['profiles']['api'], connection.DEFAULTS)
            server.set_settings(config['profiles']['api'])
            self.assertEqual(connection.api_settings(), (connection.DEFAULTS, 'mock-secret'))
            self.assertEqual(connection.profiles()['chatgpt']['model'], 'gpt-test')
            with self.assertRaises(RuntimeError):
                connection.api_key('https://other.example/v1')

    def test_environment_key(self):
        with patch.dict(os.environ, DEEPSEEK_API_KEY='local'):
            self.assertEqual(connection.api_settings()[1], 'local')
            with self.assertRaises(RuntimeError):
                connection.api_key('https://other.example/v1')

    def test_catalog(self):
        api = model_login.option(dict(id='a', effort=dict(supported_levels=['low','high'],default_level='high')))
        self.assertEqual(api, dict(id='a', name='a', levels=['low','high'], default='high'))
        plan = model_login.option(dict(slug='g', supported_reasoning_levels=[dict(effort='low')],
                                       default_reasoning_level='low', model_messages='private'))
        self.assertEqual(plan, dict(id='g', name='g', levels=['low'], default='low'))
        self.assertEqual(model_login.option(dict(id='unknown'))['levels'], [])

    def test_login(self):
        self.assertFalse(model_login.signed_in())
        with patch.object(chatgpt_auth,'login',side_effect=lambda cancel: cancel.wait(3)) as login:
            self.assertTrue(model_login.login()['pending'])
            self.assertTrue(model_login.login()['pending'])
            model_login.cancel()
            for _ in range(100):
                if not model_login.status()['pending']:
                    break
                time.sleep(.01)
            self.assertFalse(model_login.status()['pending'])
            login.assert_called_once()
        self.assertFalse(model_login.signed_in())
        chatgpt_auth.credential_path().write_text(json.dumps(dict(self.account, scopes=[])))
        self.assertFalse(model_login.signed_in())
