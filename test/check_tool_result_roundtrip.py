"""Regression: passive tool receipts go back to the model, including on resume."""
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for folder in ('mechanism_agent', 'mechanism', 'workbench'):
    sys.path.insert(0, str(ROOT / folder))
from polymer_mechanism_agent import connection, session


class Record(dict):
    def model_dump(self, **_):
        return dict(self)


class ToolResultRoundtrip(unittest.TestCase):
    def run_turn(self, api, args, *, resume=None, preceding=None, tool='inspect_structure'):
        call = {'type': 'function', 'id': 'read_1',
                'function': {'name': tool, 'arguments': json.dumps(args)}}
        fn = {'type': 'function_call', 'call_id': 'read_1', 'name': tool,
              'arguments': json.dumps(args)}
        final = 'I used the receipt and finished the user request.'
        invoked = []

        def create(**kwargs):
            invoked.append(kwargs)
            if len(invoked) == 1 and resume is None:
                if api == 'responses':
                    return NS(status='completed', output=[Record(fn)], output_text='', id='first', usage=None)
                return NS(choices=[NS(message=Record(role='assistant', tool_calls=[call]))], id='first', usage=None)
            if api == 'responses':
                receipt, = [m for m in kwargs['input'] if m.get('type') == 'function_call_output']
                self.assertEqual(receipt['call_id'], 'read_1')
                receipt = json.loads(receipt['output'])
            else:
                receipt, = [m for m in kwargs['messages'] if m.get('role') == 'tool']
                self.assertEqual(receipt['tool_call_id'], 'read_1')
                receipt = json.loads(receipt['content'])
            self.assertEqual(receipt['call_id'], 'read_1')
            if preceding is not None:
                self.assertEqual(receipt['evidence'], preceding)
            self.receipt = receipt
            if api == 'responses':
                return NS(status='completed', output=[], output_text=final, id='final', usage=None)
            return NS(choices=[NS(message=Record(role='assistant', content=final))], id='final', usage=None)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            start = time.time() - 10
            state = {'schema': 'mechanism-generation-session-v1', 'api_calls': 0,
                     'status': 'paused', 'language': 'en', 'journal': {}, 'messages': [],
                     'search_summary': {'stop_reason': 'user_stopped'},
                     'material_draft': {'kind': 'explicit_context', 'mapped_smiles': '[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[OH:6]'}}
            if resume:
                state.update(api_format=api, turn_started=start)
                state['messages'] = [{'role': 'user', 'content': 'Study this structure.', 'created_at': start},
                    {'role': 'assistant', 'tool_calls': [call], 'created_at': start + 1,
                     **({'provider_output': [fn]} if api == 'responses' else {})}]
                if preceding is not None:
                    state['journal']['read_1'] = {'status': 'complete', 'tool': tool,
                                                  'result': preceding, 'completed_at': start + 2}
                if resume == 'saved':
                    state['messages'].append({'role': 'tool', 'tool_call_id': 'read_1',
                                              'content': json.dumps(preceding), 'created_at': start + 3})
            session.write(path / 'session.json', state)
            client = NS(chat=NS(completions=NS(create=create)), responses=NS(create=create))
            settings = {**connection.DEFAULTS, 'api_format': api, 'thinking': False}
            with patch.object(connection, 'api_settings', return_value=(settings, 'offline-fixture')), patch('openai.OpenAI', return_value=client):
                result = session.ask(None if resume else 'Study this structure.', path)
            self.assertEqual(result['report'], final)
            self.assertEqual(result['status'], 'reported')
            self.assertEqual(len(invoked), 1 if resume else 2)
            saved = session.read(path / 'session.json')
            self.assertEqual(len([m for m in saved['messages'] if m.get('tool_call_id') == 'read_1']), 1)
        return self.receipt

    def test_native_payloads_for_found_missing_and_error(self):
        for api in ('chat', 'responses'):
            base = {'focus': 'atoms', 'atom_ids': ['a2']}
            with self.subTest(api=api, case='found'):
                receipt = self.run_turn(api, {**base, 'source': 'research'})
                atom, = [a for a in receipt['evidence']['facts']['atoms'] if a['id'] == 'a2']
                self.assertEqual(atom['cip'], 'S')
            with self.subTest(api=api, case='missing'):
                receipt = self.run_turn(api, {**base, 'source': 'drawing'})
                self.assertFalse(receipt['evidence']['facts']['available'])
            with self.subTest(api=api, case='error'):
                receipt = self.run_turn(api, {**base, 'source': 'bogus'})
                self.assertEqual(receipt['outcome'], 'error')
                self.assertEqual(receipt['evidence']['error_code'], 'invalid_arguments')

    def test_missing_saved_path_is_a_receipt_not_a_failure(self):
        for api in ('chat', 'responses'):
            with self.subTest(api=api):
                receipt = self.run_turn(api, {}, tool='inspect_paths')
                self.assertEqual(receipt['outcome'], 'returned')
                self.assertEqual(receipt['evidence']['reason'], 'no_saved_search_result')

    def test_completed_historical_read_is_returned_not_final(self):
        result = {'reply':'Nothing saved.', 'facts':{'available':False}}
        for api in ('chat','responses'):
            for resume in ('saved','restore'):
                with self.subTest(api=api,resume=resume):
                    self.run_turn(api, {'focus':'summary','atom_ids':[]}, resume=resume, preceding=result)

    def test_incomplete_legacy_call_keeps_its_drawing_scope_on_resume(self):
        receipt = self.run_turn('chat', {'focus':'summary','atom_ids':[]}, resume='restore')
        self.assertEqual(receipt['evidence']['facts']['requested_source'], 'drawing')

if __name__ == '__main__':
    unittest.main()
