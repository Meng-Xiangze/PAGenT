"""Expert Notes: exact-id session reads and the on/off system-prompt block."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import expert_notes
from polymer_mechanism_agent.session import provider_messages
from polymer_pathway_ui import common
from polymer_pathway_ui import expert_notes as notes_ui

NOT_FOUND = {'error': 'no such session in the conversation store'}


class ExpertNotes(unittest.TestCase):
    def test_read_session_needs_an_exact_stored_id(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(common, 'DATA', Path(tmp)):
            task = Path(tmp) / 'tasks' / '0123456789ab'
            task.mkdir(parents=True)
            (task / 'task.json').write_text(json.dumps({'id': task.name, 'title': 'PMMA'}), encoding='utf-8')
            (task / 'session.json').write_text(json.dumps({'messages': [{'role': 'user', 'content': 'PMMA pyrolysis'}]}), encoding='utf-8')
            self.assertIn('SESSION 0123456789ab', notes_ui.read_session('0123456789ab')['text'])
            for sid in ('0123456789ac', '0123456789', '23456789ab', 'PMMA', '', '../tasks'):
                self.assertEqual(notes_ui.read_session(sid), NOT_FOUND)
            self.assertEqual([row['id'] for row in notes_ui.list_sessions()['sessions']], ['0123456789ab'])

    def test_default_notes_are_injected_only_when_on(self):
        state = {'language': 'en', 'messages': [{'role': 'user', 'content': 'A fresh study'}]}
        bare = provider_messages(state)[0]['content']
        with tempfile.TemporaryDirectory() as tmp:
            on = expert_notes.snapshot(tmp)
            self.assertEqual(set(on), {'version', 'hash', 'text'})
            self.assertTrue(on['text']['en'].startswith('## '))
            self.assertNotIn('doi', on['text']['en'].lower())
            self.assertEqual(provider_messages({**state, 'expert_notes': on})[0]['content'], bare + '\n\n' + on['text']['en'])
            notes = expert_notes.load(tmp)
            (Path(tmp) / 'expert_notes.json').write_text(json.dumps({**notes, 'enabled': False}), encoding='utf-8')
            self.assertIsNone(expert_notes.snapshot(tmp))


if __name__ == '__main__':
    unittest.main()
