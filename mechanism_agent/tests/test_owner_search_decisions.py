"""Owner decisions: unbounded search with stop, catalog repeat check, summary count."""
import tempfile
import unittest

from polymer_mechanism_agent import session
from polymer_mechanism_agent.provider import progress_sink, stop_check
from polymer_mechanism_agent.reporting import pathway_report
from polymer_mechanism_agent.search_policy import search_limits
from polymer_mechanism_agent.session import align_named_repeat, execute, stopped_search_payload
from polymer_mechanism_agent.store import read


def _repeat_key(smiles):
    return session._repeat_identity(smiles)


class OwnerSearchDecisions(unittest.TestCase):
    def test_default_search_is_unbounded_and_stop_returns_partial_paths(self):
        self.assertIsNone(search_limits()['time_budget_seconds'])
        with tempfile.TemporaryDirectory() as directory:
            state = {'language': 'en'}
            execute(directory, state, 'build_search_task', {
                'material': 'PE', 'target_smiles': 'C=C', 'thermal': True, 'photons': 0,
                'reactants': [], 'path_count': 1, 'depth': 2,
            }, 'build')
            self.assertIsNone(read(state['job_path'])['search']['time_budget_seconds'])
            events = []
            sink = progress_sink.set(events.append)
            stop = stop_check.set(lambda: True)
            try:
                result = execute(directory, state, 'search_paths', {}, 'search')
            finally:
                progress_sink.reset(sink)
                stop_check.reset(stop)
            self.assertEqual(result['stop_reason'], 'user_stopped')
            self.assertIsInstance(result['candidates'], list)
            self.assertEqual(result['path_count'], len(result['candidates']))
            self.assertTrue(any(event.get('kind') == 'search_progress' for event in events))
            state['journal'] = {'search': {'tool': 'search_paths', 'result': result}}
            payload = stopped_search_payload(state)
            self.assertEqual(payload['status'], 'paused')
            self.assertEqual(payload['path_count'], result['path_count'])
            self.assertEqual(payload['candidates'], result['candidates'])

    def test_named_polymer_repeat_is_replaced_when_it_does_not_match_the_catalog(self):
        submitted = '[*:1]OCC(=O)c1ccc(cc1)C(=O)[*:2]'
        canonical = session.known_repeat_smiles('PET')
        self.assertNotEqual(_repeat_key(submitted), _repeat_key(canonical))
        with tempfile.TemporaryDirectory() as directory:
            state = {'language': 'en'}
            result = execute(directory, state, 'define_material', {
                'name': 'PET', 'repeat_smiles': submitted, 'topology': 'linear',
                'description': 'polyethylene terephthalate', 'assumptions': [], 'clarification': None,
            }, 'define')
            self.assertEqual(_repeat_key(result['repeat_smiles']), _repeat_key(canonical))
            self.assertTrue(any('catalog' in note.lower() for note in result['assumptions']))
            self.assertIn(submitted, result['assumptions'][0])
            alias, note = align_named_repeat('polyethylene terephthalate', submitted, 'en')
            self.assertEqual(_repeat_key(alias), _repeat_key(canonical))
            self.assertIn('catalog', note.lower())

    def test_formatted_summary_uses_the_actual_path_count(self):
        empty = pathway_report({'paths': [], 'job': {}}, [1], 'en')
        self.assertIn('No pathway was found', empty)
        self.assertNotIn('were found', empty)
        chinese = pathway_report({'paths': [], 'job': {}}, [], 'zh')
        self.assertIn('未找到', chinese)
        self.assertNotIn('已找到', chinese)


if __name__ == '__main__':
    unittest.main()
