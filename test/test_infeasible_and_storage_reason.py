"""An infeasible conclusion ends the run, and a submit receipt names the storage gate."""
import json
import tempfile
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from polymer_mechanism_agent.mechanism_submission import admission_rejection, storage_rejection, unstored_search_note
from polymer_mechanism_agent.prompts import system_prompt
from polymer_mechanism_agent.receipt_guidance import receipt_guidance
from polymer_mechanism_agent.session import ask, execute, tool_definitions
from polymer_pathway_ui.server import public_messages, state
from polymer_pathway_ui.worker import should_search_now


PHOTON = 'light-driven question requires a photon absorption step'
REASON = ('The target is already present before any photon absorption can occur, '
          'while max_photons is not zero, so the light requirement cannot be met.')


class StorageGateTests(unittest.TestCase):
    def test_known_and_unknown_storage_gates_keep_their_own_reasons(self):
        photon = storage_rejection([
            {'reason': 'local hit; endpoint incomplete', 'endpoint': {'complete': False}},
            {'reason': PHOTON}])
        self.assertEqual(photon['status'], 'rejected')
        self.assertEqual(photon['reason_code'], 'light_required_no_photon_absorption')
        self.assertIn('photon_absorption', photon['message'])
        self.assertNotIn('\n', photon['message'])
        oxygen = storage_rejection([{'reason': 'photo-oxidation requires a step that consumes O2'}])
        self.assertEqual(oxygen['reason_code'], 'photo_oxidation_no_dioxygen_step')
        self.assertIn('O2', oxygen['message'])
        unknown = storage_rejection([{'reason': 'a new storage gate refused the candidate'}])
        self.assertEqual(unknown['reason_code'], 'a_new_storage_gate_refused_the_candidate')
        self.assertTrue(unknown['message'].endswith('.'))
        self.assertIsNone(storage_rejection([{'reason': 'local hit; endpoint incomplete'}]))
        self.assertIsNone(storage_rejection([]))
        empty = {'path_count': 0, 'stop_reason': 'frontier_exhausted'}
        self.assertEqual(unstored_search_note([{'reason': PHOTON}], stored=False)['reason_code'],
                         'light_required_no_photon_absorption')
        self.assertIsNone(unstored_search_note([{'reason': PHOTON}], stored=True))
        self.assertEqual(unstored_search_note([], stored=False), None)
        self.assertNotIn('reason_code', empty)

    def test_admission_traces_keep_separate_reason_codes(self):
        endpoint = {'complete': False, 'product_states': []}
        cases = (
            ('target has no mapped atoms', 'target_never_matched'),
            ('carried from initial state', 'target_already_present'),
            ('constraints not satisfied', 'constraints_unmet'),
            ('intermediate dependency query pending', 'constraints_unmet'),
            ('target dependency analysis pending', 'constraints_unmet'),
            ('replay failed', 'replay_failed'),
            ('local hit; endpoint incomplete', 'endpoint_incomplete'),
        )
        for reason, code in cases:
            item = {'reason': reason, 'endpoint': endpoint}
            note = admission_rejection([item])
            self.assertEqual(note['reason_code'], code, reason)
            self.assertEqual(note['status'], 'rejected')
            self.assertNotIn('\n', note['message'])
            self.assertEqual(note['detail']['endpoint'], endpoint)
            self.assertNotIn('reason', note['detail'])
        self.assertIsNone(admission_rejection([{'reason': PHOTON}]))
        self.assertEqual(storage_rejection([
            {'reason': 'replay failed'}, {'reason': PHOTON}])['reason_code'],
            'light_required_no_photon_absorption')

    def test_light_task_without_absorption_names_the_photon_gate(self):
        from disk_backend.src.mechanism_search import normalize_job
        from polymer_mechanism_agent import session
        lactide = 'C[C@@H]1OC(=O)[C@H](C)OC1=O'
        initial = ('[OH:1][C@@H:2]([CH3:3])[C:4](=[O:5])[O:6][C@@H:7]([CH3:8])'
                   '[C:9](=[O:10])[O:11][C@@H:12]([CH3:13])[C:14](=[O:15])[OH:16]')
        job = normalize_job({
            'mode': 'paths', 'reactants': [initial, {'smiles': '[OH-:60]', 'count': 1, 'role': 'catalyst'}],
            'target': {'smiles': lactide, 'scope': 'molecule'},
            'endpoint': {'level': 'cycle', 'product_states': [{'smiles': 'C[C@H](O)C(=O)O', 'scope': 'molecule'}],
                         'catalysts': [{'smiles': '[OH-]', 'scope': 'molecule'}]},
            'conditions': {'enable_ionic': True, 'allow_thermal': False, 'max_photons': 1},
            'search': {'depth': 6, 'budget': 16}})
        spec = [
            [(1, 17, 1, 0), (60, 17, 0, 1)],
            [(1, 9, 0, 1), (9, 10, 2, 1)],
            [(9, 10, 1, 2), (9, 11, 1, 0)],
            [(60, 17, 1, 0), (11, 17, 0, 1)]]
        steps = [{'bond_changes': [{'atom_maps': [a, b], 'before': x, 'after': y}
                                   for a, b, x, y in edits]} for edits in spec]
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = {'language': 'en', 'job_path': str(root / 'task-job.json'),
                     'task_digest': session.digest(job)}
            session.write(Path(state['job_path']), job)
            blocked = session.execute(root, state, 'submit_mechanism',
                                      {'task_digest': session.digest(job), 'steps': steps}, 'light')
        self.assertEqual(blocked['reason_code'], 'light_required_no_photon_absorption')
        self.assertNotEqual(blocked['reason_code'], 'target_never_matched')
        self.assertNotEqual(blocked['reason_code'], 'endpoint_incomplete')
        self.assertIn('photon_absorption', blocked['message'])
        self.assertNotIn('\n', blocked['message'])
        self.assertEqual(blocked['status'], 'rejected')
        self.assertIn('final_state', blocked['detail'])
        guide = receipt_guidance('submit_mechanism', blocked, 'en')
        self.assertEqual(guide['next_action']['code'], 'read_storage_gate')
        self.assertIn('message', guide['usable_facts'])


class InfeasibleExitTests(unittest.TestCase):
    def test_prompt_allows_the_conclusion_only_after_an_attempt(self):
        self.assertIn('report_infeasible', system_prompt('en'))
        self.assertIn('Only after a real attempt', system_prompt('en'))
        self.assertIn('which constraint blocks the task', system_prompt('en'))
        self.assertIn('只有在真实尝试之后', system_prompt('zh'))
        self.assertIn('哪一条约束', system_prompt('zh'))
        for language, needle in (('en', 'real attempt'), ('zh', '真实尝试')):
            tools = {item['function']['name']: item['function']['description']
                     for item in tool_definitions({'language': language})}
            self.assertIn(needle, tools['report_infeasible'])

    def test_without_an_attempt_the_run_does_not_end(self):
        saved = {'language': 'en', 'journal': {}, 'turn_started': 10}
        result = execute(Path('/unused'), saved, 'report_infeasible', {'reason': REASON}, 'early')
        self.assertEqual(result['status'], 'rejected')
        self.assertEqual(result['reason_code'], 'attempt_required')
        self.assertIn('verify_step', result['message'])
        self.assertIn('element_inventory.status is insufficient', result['message'])
        self.assertEqual(result['detail']['qualifying_tools'], [
            'verify_step', 'submit_mechanism', 'search_gap', 'search_paths',
            'continue_search', 'build_search_task'])
        self.assertNotIn('\n', result['message'])
        self.assertNotEqual(saved.get('status'), 'not_achievable')
        self.assertIsNone(saved.get('question'))
        self.assertNotIn('error', result)
        guide = receipt_guidance('report_infeasible', result, 'zh')
        self.assertEqual(guide['next_action']['code'], 'attempt_before_concluding')

    def test_insufficient_inventory_is_a_real_attempt(self):
        built = {'validated': False, 'element_inventory': {'status': 'insufficient', 'not_accounted_for': ['S']}}
        saved = {'language': 'en', 'turn_started': 0, 'journal': {
            'build': {'tool': 'build_search_task', 'status': 'complete', 'completed_at': 1, 'result': built}}}
        result = execute(Path('/unused'), saved, 'report_infeasible', {'reason': REASON}, 'done')
        self.assertEqual(result['status'], 'not_achievable')
        self.assertEqual(saved['status'], 'not_achievable')
        closed = {'validated': True, 'element_inventory': {'status': 'no_missing_element_detected', 'not_accounted_for': []}}
        quiet = {'language': 'en', 'turn_started': 0, 'journal': {
            'build': {'tool': 'build_search_task', 'status': 'complete', 'completed_at': 1, 'result': closed}}}
        blocked = execute(Path('/unused'), quiet, 'report_infeasible', {'reason': REASON}, 'early')
        self.assertEqual(blocked['reason_code'], 'attempt_required')

    def test_a_real_attempt_ends_the_run_as_a_model_conclusion(self):
        calls = []

        def invoke(_client, _settings, messages, tools):
            calls.append(messages)
            names = [item['function']['name'] for item in tools]
            self.assertIn('report_infeasible', names)
            return ({'role': 'assistant', 'content': '', 'tool_calls': [
                {'id': 'step', 'type': 'function', 'function': {
                    'name': 'verify_step', 'arguments': json.dumps({
                        'state_id': None, 'bond_changes': None, 'products': None,
                        'family': None, 'photons': None, 'consumes_oxygen': None})}},
                {'id': 'done', 'type': 'function', 'function': {
                    'name': 'report_infeasible', 'arguments': json.dumps({'reason': REASON})}},
            ]}, {})

        real = execute

        def wrapped(root, session_state, name, args, call_id):
            if name == 'verify_step':
                return {'status': 'rejected', 'reason': 'step_not_accepted', 'step_number': 1}
            return real(root, session_state, name, args, call_id)

        with tempfile.TemporaryDirectory() as tmp, \
                patch('polymer_mechanism_agent.connection.api_settings',
                      return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test-key')), \
                patch('openai.OpenAI'), \
                patch('polymer_mechanism_agent.provider.invoke', side_effect=invoke), \
                patch('polymer_mechanism_agent.session.execute', side_effect=wrapped):
            result = ask('Find one pathway that releases the product.', tmp, language='en')
            saved = json.loads((Path(tmp) / 'session.json').read_text(encoding='utf-8'))
        self.assertEqual(len(calls), 1)
        self.assertEqual(result['status'], 'not_achievable')
        self.assertEqual(result['report'], REASON)
        self.assertNotIn('question', result)
        self.assertNotIn('error', result)
        self.assertEqual(saved['status'], 'not_achievable')
        self.assertIsNone(saved.get('question'))
        self.assertNotEqual(saved['status'], 'waiting_user')
        self.assertNotEqual(saved['status'], 'generation_reviewed')
        shown = public_messages(saved)
        self.assertTrue(any(item['content'] == REASON for item in shown))
        self.assertFalse(should_search_now(
            {'task_review_pending': True, 'job_path': 'job.json', 'turn_started': 1, 'journal': {}},
            {'status': 'not_achievable', 'report': REASON}))

    def test_workbench_labels_the_conclusion_in_both_languages(self):
        source = Path(__file__).resolve().parents[1].joinpath('workbench/frontend/src/i18n.ts').read_text(encoding='utf-8')
        self.assertIn("not_achievable:'模型判断：任务无法完成'", source)
        self.assertIn("not_achievable:'Model concluded: not achievable'", source)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            root.joinpath('task.json').write_text(json.dumps({
                'id': 'task', 'title': 'Blocked', 'status': 'not_achievable', 'language': 'zh'}), encoding='utf-8')
            root.joinpath('session.json').write_text(json.dumps({
                'status': 'not_achievable', 'question': None, 'messages': [], 'journal': {},
                'report': REASON}), encoding='utf-8')
            root.joinpath('response.json').write_text(json.dumps({
                'status': 'not_achievable', 'report': REASON}), encoding='utf-8')
            shown = state(root)
        self.assertEqual(shown['status'], 'not_achievable')
        self.assertIsNone(shown.get('error'))
        self.assertIsNone(shown.get('question'))
        self.assertNotEqual(shown['status'], 'waiting_user')
        self.assertNotEqual(shown['status'], 'error')
        self.assertNotEqual(shown['status'], 'passed')


if __name__ == '__main__':
    unittest.main()
