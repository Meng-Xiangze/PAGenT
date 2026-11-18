import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import session
from polymer_mechanism_agent.session import confirm_task, execute
from polymer_mechanism_agent.store import read, write


def material():
    return {
        'name': 'new polyester',
        'repeat_smiles': '[*:1]OCCCC(=O)[*:2]',
        'topology': 'linear',
        'description': 'linear polyester',
        'expected_backbone_elements': ['O', 'C', 'C', 'C', 'C'],
        'assumptions': [],
        'clarification': None,
    }


def task(material_name):
    return {
        'material': material_name,
        'target_smiles': 'O=C=O',
        'thermal': True,
        'photons': 0,
        'reactants': [],
        'path_count': 1,
        'depth': 2,
    }


class MaterialFlow(unittest.TestCase):
    def test_described_structure_searches_despite_old_drawing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            state = {
                'drawing_pending': True,
                'drawing_proposal': {'document': {'name': 'old sketch'}},
                'drawing_document': {'name': 'old drawing'},
                'job_path': str(Path(directory) / 'old-job.json'),
                'result_path': str(Path(directory) / 'old-result.json'),
                'require_task_review': True,
            }
            old_result = state['result_path']
            defined = execute(directory, state, 'define_material', material(), 'define')
            self.assertFalse(defined['requires_confirmation'])
            self.assertEqual(state['result_path'], old_result)
            built = execute(directory, state, 'build_search_task', task('CUSTOM'), 'build')
            self.assertEqual(built['structure_source'], 'described_repeat')
            job = read(state['job_path'])
            self.assertEqual(job['polymer_definition']['repeat_smiles'], state['material_draft']['repeat_smiles'])
            self.assertFalse(job['reactants'])
            self.assertEqual(state['task_history'][-1]['result_path'], old_result)
            self.assertTrue(confirm_task(state, built['task_digest'], source='test')['confirmed'])

    def test_incomplete_current_drawing_is_not_silently_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            state = {}
            execute(directory, state, 'define_material', material(), 'define')
            with self.assertRaisesRegex(ValueError, 'no current drawing'):
                execute(directory, state, 'build_search_task', task('CURRENT'), 'build')

    def test_unresolved_new_material_cannot_start_search(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, 'connections'):
                execute(directory, {'material_draft': {'name': 'unknown'}}, 'build_search_task', task('CUSTOM'), 'build')

    def test_explicit_repeat_needs_no_redundant_backbone_array(self):
        with tempfile.TemporaryDirectory() as directory:
            described = material()
            described['expected_backbone_elements'] = None
            result = execute(directory, {}, 'define_material', described, 'define')
            self.assertEqual(result['status'], 'structure_ready')

    def test_search_after_clarification_uses_current_task(self):
        with tempfile.TemporaryDirectory() as directory:
            request = '研究 PE 无光无氧热解生成乙烯的路径'
            state = {'require_task_review': True, 'last_user_text': '单线态氧'}
            arguments = {'material': 'PE', 'target_smiles': 'C=C', 'thermal': True,
                         'photons': 0, 'reactants': [], 'path_count': 1, 'depth': 2}
            prepared = execute(directory, state, 'build_search_task', arguments, 'build')
            result = execute(directory, state, 'search_paths', {
                'task_digest': prepared['task_digest'], 'authorization_quote': request + '/单线态氧',
            }, 'search')
            self.assertEqual(result['verification']['status'], 'passed')
            self.assertTrue(Path(state['result_path']).exists())

    def test_ask_resumes_saved_search_without_model_or_duplicate_start(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state = {'schema': 'mechanism-generation-session-v1', 'api_calls': 0,
                     'messages': [{'role': 'user', 'content': 'Find PE pyrolysis to ethylene'}],
                     'journal': {}, 'limits': {'max_api_calls': 6}, 'language': 'en',
                     'last_user_text': 'Find PE pyrolysis to ethylene', 'turn_started': time.time()}
            arguments = {'material': 'PE', 'target_smiles': 'C=C', 'thermal': True,
                         'photons': 0, 'reactants': [], 'path_count': 1, 'depth': 5}
            execute(root, state, 'build_search_task', arguments, 'build')
            api = session.load_kernel()
            original = api.run_task
            stop = threading.Event()
            def interrupted(*args, **kwargs):
                kwargs.pop('progress_callback', None)
                kwargs.pop('stop_requested', None)
                return original(*args, **kwargs, progress_callback=lambda _: stop.set(),
                                stop_requested=stop.is_set)
            with patch.object(api, 'run_task', side_effect=interrupted):
                partial = execute(root, state, 'search_paths', {}, 'initial')
            self.assertEqual(partial['stop_reason'], 'user_stopped')
            state['journal']['initial'] = {'tool': 'search_paths', 'status': 'complete',
                                           'result': partial, 'completed_at': time.time()}
            state['status'] = 'paused'
            write(root / 'session.json', state)
            with patch('polymer_mechanism_agent.connection.api_settings') as settings:
                result = session.ask('', root)
            settings.assert_not_called()
            resumed = read(root / 'session.json')
            self.assertEqual(result['status'], 'generation_reviewed')
            self.assertTrue(resumed['search_summary']['continued_from_checkpoint'])
            self.assertEqual(resumed['inspection']['verification']['status'], 'passed')
            self.assertEqual(len([x for x in resumed['journal'].values()
                                  if x['tool'] == 'search_paths']), 2)


if __name__ == '__main__':
    unittest.main()
