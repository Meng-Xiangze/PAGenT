"""Model settings are plain OpenAI-compatible fields typed as the vendor documents them."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from polymer_mechanism_agent import connection
from polymer_mechanism_agent.provider import invoke

TESTED = [
    ('https://api.deepseek.com', 'deepseek-flash', 'low', '{"thinking": {"type": "enabled"}}'),
    ('https://open.bigmodel.cn/api/paas/v4/', 'glm-5.3-flash', 'max', '{"thinking": {"type": "enabled"}}'),
    ('https://dashscope.aliyuncs.com/compatible-mode/v1', 'qwen3.8-flash', 'xhigh', '{"enable_thinking": true}'),
    ('https://ark.cn-beijing.volces.com/api/v3', 'doubao-seed-2-1-turbo-260628', 'high', '{"thinking": {"type": "enabled"}}'),
]


class Stream:
    def __init__(self, sent):
        self.sent = sent
    def __iter__(self):
        return iter([SimpleNamespace(id='r', model='m', usage=None, choices=[SimpleNamespace(finish_reason='stop', delta=SimpleNamespace(content='ok', reasoning_content=None, tool_calls=None))])])
    def close(self):
        pass


class ModelSettings(unittest.TestCase):
    def test_defaults_unchanged_and_old_switch_still_reads(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'POLYMER_MECHANISM_CONNECTION': str(Path(tmp) / 'connection.json')}):
            c = connection.public_settings()
            self.assertEqual((c['base_url'], c['model'], c['reasoning_effort']), ('https://api.deepseek.com', 'deepseek-flash', 'high'))
            self.assertEqual(connection.extra_body(c), {'thinking': {'type': 'enabled'}})
            (Path(tmp) / 'connection.json').write_text(json.dumps({'base_url': 'https://api.deepseek.com', 'api_format': 'chat', 'model': 'deepseek-flash', 'reasoning_effort': 'low', 'thinking': False}))
            c = connection.public_settings()
            self.assertEqual(connection.extra_body(c), {'thinking': {'type': 'disabled'}})
            self.assertIsNone(connection.reasoning_effort(c))
            self.assertFalse(connection.thinking(c))

    def test_every_tested_vendor_is_one_plain_request(self):
        for base_url, model, effort, extra in TESTED:
            c = {'base_url': base_url, 'api_format': 'chat', 'model': model, 'reasoning_effort': effort, 'extra_body': extra}
            connection.validate(c)
            sent = {}
            def create(**kwargs):
                sent.update(kwargs)
                return Stream(sent)
            client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
            message, receipt = invoke(client, c, [{'role': 'user', 'content': 'hi'}], [])
            self.assertEqual(sent['model'], model)
            self.assertEqual(sent['reasoning_effort'], effort)
            self.assertEqual(sent['extra_body'], json.loads(extra))
            self.assertEqual(receipt['reasoning_effort'], effort)

    def test_blank_fields_send_nothing_and_bad_json_is_rejected(self):
        c = {'base_url': 'https://example.org/any/path', 'api_format': 'chat', 'model': 'm', 'reasoning_effort': '', 'extra_body': ''}
        connection.validate(c)
        self.assertEqual(connection.extra_body(c), {})
        self.assertIsNone(connection.reasoning_effort(c))
        for bad in ({**c, 'extra_body': '{"thinking":'}, {**c, 'extra_body': '["x"]'}, {**c, 'extra_body': '{"model": "x"}'},
                    {**c, 'base_url': 'https://api.deepseek.com/chat/completions'}, {**c, 'base_url': 'ftp://x'}):
            with self.assertRaises(ValueError):
                connection.validate(bad)


if __name__ == '__main__':
    unittest.main()
