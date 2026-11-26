"""Offline regression coverage for tool intent flags versus natural-language text."""
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
for folder in ('mechanism_agent', 'mechanism', 'workbench'):
    sys.path.insert(0, str(ROOT / folder))

from jsonschema import ValidationError, validate
from polymer_mechanism_agent import conversation_title, session


class TestSemanticIntent(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_continuation_requires_model_action_not_a_matching_quote(self):
        root = self.root
        state = {'intent': {'mode': 'paths'}, 'job_path': str(root / 'job.json'),
                 'search_directory': str(root), 'task_digest': 'current',
                 'last_user_text': 'Do not run again; e.g. “continue the search”.'}
        quote = {'approval_quote': 'continue the search'}
        with patch.object(session, 'load_kernel'):
            assert session.execute(root, state, 'continue_search', quote, 'a')['reason'] == 'resume_not_requested'
            with self.assertRaisesRegex(ValueError, 'current task_digest'):
                session.execute(root, state, 'continue_search',
                                {'resume_requested': True, 'task_digest': 'stale'}, 'b')
            session.write(root / 'job.json', {'search': {'depth': 2, 'stop_after_paths': 1}})
            state['last_user_text'] = 'Pick up from the checkpoint, please.'
            result = session.execute(root, state, 'continue_search',
                                     {'resume_requested': True, 'task_digest': 'current'}, 'c')
            assert result['reason'] == 'no_resumable_state'
        schema = next(t['function']['parameters'] for t in session.tool_definitions({'language':'en'})
                      if t['function']['name'] == 'continue_search')
        with self.assertRaises(ValidationError):
            validate({'resume_requested': True, 'task_digest': 'current', 'depth': 0}, schema)


    def test_aging_target_requires_affirmation_not_a_matching_quote(self):
        tmp_path = self.root
        state = {'messages': [{'role': 'user', 'content': 'Do not target ethane.'}], 'language': 'en'}
        with patch.object(session, 'load_kernel'):
            result = session.execute(tmp_path, state, 'build_search_task',
                                     {'research_scope':'aging_mechanism','target_smiles':'CC',
                                      'target_quote':'ethane'}, 'a')
            assert result['reason_code'] == 'target_not_affirmed'
            assert result['status'] == 'rejected'
            assert 'question' not in state or state.get('question') is None
            # A genuine contextual affirmation advances to the ordinary structured task checks.
            state['messages'].append({'role':'user','content':'Yes, the second product instead.'})
            state.pop('question', None)
            with self.assertRaisesRegex(ValueError, 'Choose either target_smiles or target_smarts'):
                session.execute(tmp_path, state, 'build_search_task',
                                {'research_scope':'aging_mechanism','target_smiles':'CO',
                                 'target_smarts':'CO', 'photons':0, 'user_target_affirmed':True}, 'b')


    def test_confirmed_canvas_no_edit_from_matching_text(self):
        text = 'Do not edit the drawing.'
        state = {'last_user_text': text, 'drawing_document': {'atoms': []},
                 'material_draft': {'source': 'hand_drawing', 'confirmed': True}}
        assert session._confirmed_canvas_edit_needs_request(state, 'resolve_drawn_structure',
                                                            {'edit_request_quote': 'edit the drawing'})
        assert not session._confirmed_canvas_edit_needs_request(state, 'resolve_drawn_structure',
                                                                {'edit_requested': True})


    def test_title_intent_and_manual_race(self):
        tmp_path = self.root
        state = {'title_context': {'allow_auto': False}, 'turn_started': 5,
                 'last_user_text': 'Do not rename this to New title.'}
        assert conversation_title.apply(tmp_path, state, {'title':'New title','request_quote':'rename'})['status']=='unchanged'
        state['last_user_text'] = 'Let’s call this “New title”.'
        assert conversation_title.apply(tmp_path, state, {'title':'New title','rename_requested':True})['status']=='updated'
        session.write(tmp_path / 'archive.json', {'title':'Manual','title_updated_at':6})
        assert conversation_title.apply(tmp_path, state, {'title':'Old','rename_requested':True})['reason']=='newer_manual_title'

if __name__ == "__main__":
    unittest.main()
