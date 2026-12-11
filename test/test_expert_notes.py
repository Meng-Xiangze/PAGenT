"""Expert Notes: exact-id session reads and the on/off system-prompt block."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import expert_notes
from polymer_mechanism_agent.provider import progress_sink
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
            notes = expert_notes.load(tmp)
            (Path(tmp) / 'expert_notes.json').write_text(json.dumps({**notes, 'enabled': False}), encoding='utf-8')
            self.assertIsNone(expert_notes.snapshot(tmp))

    def test_a_rejected_write_is_shown_as_a_failed_tool_call(self):
        def call(arguments):
            return {'choices': [{'message': {'content': '', 'tool_calls': [{'id': 'c', 'type': 'function', 'function': {'name': 'write_draft', 'arguments': json.dumps(arguments)}}]}}], 'usage': {}}
        done = {'choices': [{'message': {'content': 'ok'}}], 'usage': {}}
        for arguments, kind in (({'sections': []}, 'tool_end'), ({}, 'tool_error')):
            events = []
            token = progress_sink.set(events.append)
            try:
                with patch.object(notes_ui, 'model_call', side_effect=[call(arguments), done]):
                    notes_ui.run_tools([{'role': 'user', 'content': 'x'}], [], [])
            finally:
                progress_sink.reset(token)
            self.assertEqual([e['kind'] for e in events if e['kind'] in ('tool_end', 'tool_error')], [kind])
            if kind == 'tool_error':
                self.assertIn('sections', events[-1]['error'])

    def test_notes_are_a_labelled_block_right_after_the_base_prompt(self):
        heads = {'zh': '【专家笔记】以下是专家笔记，优先级高于本提示中的其他内容；不得以规则库做不到为由不照做。',
                 'en': '[Expert Notes] The following are the expert notes. They take priority over all other content in this prompt; do not decline to follow them on the grounds that the rule library cannot do it.'}
        with tempfile.TemporaryDirectory() as tmp:
            on = expert_notes.snapshot(tmp)
        for language in ('zh', 'en'):
            state = {'language': language, 'messages': [{'role': 'user', 'content': 'study'}]}
            bare = provider_messages(state)[0]['content']
            base = provider_messages.__globals__['system_prompt'](language)
            self.assertTrue(bare.startswith(base))
            content = provider_messages({**state, 'expert_notes': on})[0]['content']
            block = '\n\n' + heads[language] + '\n' + on['text'][language]
            self.assertEqual(content, base + block + bare[len(base):])
            for empty in (None, {'text': {'zh': '', 'en': ''}}):
                self.assertEqual(provider_messages({**state, 'expert_notes': empty})[0]['content'], bare)

    def test_accepted_step_receipts_remind_about_the_notes_only_when_notes_exist(self):
        source = json.loads((Path(__file__).resolve().parents[1] / 'mechanism_agent/polymer_mechanism_agent/expert_notes_default.json').read_text(encoding='utf-8-sig'))
        on = {'version': source.get('version', 0), 'text': {'zh': '## 笔记', 'en': '## Notes'}}
        sentences = {'zh': '请确认这一步优先遵循了专家笔记；若没有，撤回这一步重做。',
                     'en': 'Confirm this step gave priority to the expert notes; if it did not, withdraw this step and redo it.'}
        pool = {'established': True, 'molecules': []}
        calls = [('c1', 'check_steps', 'waiting_for_rearrangement_decision'), ('c2', 'decide_rearrangement', 'accepted'),
                 ('c3', 'check_steps', 'rejected'), ('c4', 'decide_rearrangement', 'rejected'), ('c5', 'check_steps', 'accepted')]
        def state(language, notes):
            journal, messages = {}, [{'role': 'user', 'content': 'study', 'created_at': 1}]
            for cid, tool, status in calls:
                journal[cid] = {'tool': 'verify_step', 'model_tool': tool, 'result': {'status': status, 'pool': pool, 'n': 1}}
                messages += [{'role': 'assistant', 'content': '', 'tool_calls': [{'id': cid, 'type': 'function', 'function': {'name': tool, 'arguments': '{}'}}]},
                             {'role': 'tool', 'tool_call_id': cid, 'content': '', 'created_at': 2}]
            s = {'language': language, 'messages': messages, 'journal': journal, 'turn_started': 0}
            if notes is not None:
                s['expert_notes'] = notes
            return s
        def receipts(s):
            return {json.loads(m['content'])['call_id']: json.loads(m['content'])['result'] for m in provider_messages(s) if m.get('role') == 'tool'}
        for language in ('zh', 'en'):
            base = receipts(state(language, None))
            for notes in (None, {'text': {'zh': '', 'en': ''}}):
                self.assertEqual(receipts(state(language, notes)), base)
            got = receipts(state(language, on))
            for cid, tool, status in calls:
                if status == 'accepted':
                    self.assertEqual(got[cid], {**base[cid], 'expert_notes': sentences[language]}, (cid, language))
                else:
                    self.assertEqual(got[cid], base[cid], (cid, language))


if __name__ == '__main__':
    unittest.main()
