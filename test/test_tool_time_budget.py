"""The 60 s tool budget stops replay and search, including a search with no job limit."""
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))
sys.path.insert(0, str(ROOT / 'mechanism_agent'))
sys.path.insert(0, str(ROOT / 'workbench'))

from disk_backend.src.mechanism_search import normalize_job, run_job
from polymer_mechanism_agent import step_check
from polymer_mechanism_agent.session import execute
from search_observer import TOOL_TIME_BUDGET_SECONDS, tool_time_budget


SLACK_SECONDS = 45
PET = 'OCCOC(=O)c1ccc(C(=O)O)cc1'
VIA_ERROR = 'via takes species SMILES/SMARTS, not rule or family names'


def _ccc_job():
    return {
        'reactants': [{'smiles': 'CCC', 'count': 1, 'role': 'reactant'}],
        'mode': 'paths', 'target': {'smiles': 'C'},
        'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': False},
        'search': {'depth': 2, 'budget': 20, 'beam': 4, 'family_cap': 8, 'local': 8,
                   'atom_limit': 40, 'max_paths': 1, 'stop_after_paths': 1,
                   'time_budget_seconds': None, 'checkpoint_every': 10, 'min_photons': 0,
                   'strategy': 'adaptive'},
    }


def _path_job(**search):
    job = _ccc_job()
    job['search'].update(search)
    return job


class ToolTimeBudget(unittest.TestCase):
    def setUp(self):
        step_check._LEDGERS.clear()
        step_check._CHOSEN_EDGES.clear()
        self.addCleanup(step_check._LEDGERS.clear)
        self.addCleanup(step_check._CHOSEN_EDGES.clear)

    def test_spent_observer_stops_a_search_whose_job_limit_is_unset(self):
        job = _path_job(depth=4, budget=50)
        with tool_time_budget(0):
            result = run_job(job)
        self.assertEqual(result['stop_reason'], 'wall_time_budget')
        self.assertTrue(result.get('truncated'))
        self.assertIn('truncation_note', result)
        self.assertEqual(result['expanded'], 0)
        self.assertEqual(result['checkpoint']['expanded_ids'], [])

    def test_replay_reuses_a_verified_edge_after_the_budget_is_spent(self):
        ledger = step_check.open_ledger(_ccc_job())
        choices = step_check.check_step(
            ledger, {'products': ['[CH3]', '[CH2]C'], 'family': 'sigma homolysis', 'photons': 0})
        self.assertEqual(choices['status'], 'ambiguous', choices)
        accepted = step_check.check_step(
            ledger, {'event_id': choices['matching_legal_events'][0]['event_id']})
        self.assertEqual(accepted['status'], 'accepted', accepted)
        signature = accepted['signature']
        ledger['event_cache'].clear()
        step_check.rewind_ledger(ledger)
        calls = {'n': 0}
        real = step_check.enumerate_legal_events

        def counting(*args, **kwargs):
            calls['n'] += 1
            return real(*args, **kwargs)

        with patch.object(step_check, 'enumerate_legal_events', side_effect=counting):
            with tool_time_budget(0):
                step_check.replay(ledger, [signature])
        self.assertEqual(calls['n'], 0)
        self.assertFalse(ledger.get('replay_truncated'))
        self.assertEqual(ledger['saved_signatures'], [signature])

        fresh = step_check.open_ledger(_ccc_job())
        with patch.object(step_check, 'enumerate_legal_events', side_effect=counting):
            with tool_time_budget(0):
                step_check.replay(fresh, [signature])
        self.assertEqual(calls['n'], 0)
        self.assertFalse(fresh.get('replay_truncated'))
        self.assertEqual(fresh['saved_signatures'], [signature])

    def test_via_rejects_a_family_name_and_accepts_species_smiles(self):
        job = _path_job()
        job['constraints'] = {'via': ['sigma homolysis'], 'ordered': [], 'scope': 'target_dependency'}
        with self.assertRaises(ValueError) as caught:
            normalize_job(job)
        self.assertEqual(str(caught.exception), VIA_ERROR)
        ordered = _path_job()
        ordered['constraints'] = {'via': [], 'ordered': ['sigma homolysis'], 'scope': 'target_dependency'}
        with self.assertRaises(ValueError) as ordered_caught:
            normalize_job(ordered)
        self.assertEqual(str(ordered_caught.exception),
                         'ordered takes species SMILES/SMARTS, not rule or family names')
        species = _path_job()
        species['constraints'] = {'via': ['O'], 'ordered': [], 'scope': 'target_dependency'}
        parsed = normalize_job(species)
        self.assertEqual(parsed['constraints']['via'][0]['smiles'], 'O')

    def test_pet_fragment_tools_return_inside_the_tool_budget(self):
        reactants = [{'smiles': PET, 'count': 1, 'role': 'reactant'},
                     {'smiles': 'O', 'count': 20, 'role': 'solvent'},
                     {'smiles': '[OH3+]', 'count': 1, 'role': 'explicit_reagent'}]
        arguments = {
            'material': None, 'research_scope': 'other', 'mode': 'paths',
            'target_smiles': 'C1CCCCC1', 'photons': 0, 'thermal': True,
            'timeout_enabled': False, 'depth': 8, 'path_count': 1,
            'reactants': reactants,
        }
        # Same stop as the 60 s tool cap. A short cap exercises the budget
        # without waiting out the production ceiling.
        cap = 8
        ceiling = cap + SLACK_SECONDS
        real_budget = tool_time_budget

        def short_budget(seconds=TOOL_TIME_BUDGET_SECONDS):
            if seconds == TOOL_TIME_BUDGET_SECONDS:
                seconds = cap
            return real_budget(seconds)

        with patch('search_observer.tool_time_budget', side_effect=short_budget), tempfile.TemporaryDirectory() as tmp:
            state = {'language': 'en'}
            started = time.perf_counter()
            built = execute(tmp, state, 'build_search_task', arguments, 'build')
            self.assertTrue(built.get('validated'), built)
            self.assertIsNone(built['search']['time_budget_seconds'])
            inspect_started = time.perf_counter()
            inspected = execute(tmp, state, 'inspect_current_mixture',
                                {'family': 'sigma homolysis', 'candidate_limit': 1}, 'inspect')
            inspect_elapsed = time.perf_counter() - inspect_started
            print(f'inspect_current_mixture: {inspect_elapsed:.2f}s status={inspected.get("candidate_status")} '
                  f'truncated={inspected.get("truncated")}')
            self.assertLess(inspect_elapsed, ceiling)
            self.assertNotEqual(inspected.get('status'), 'error')
            search_started = time.perf_counter()
            found = execute(tmp, state, 'search_paths', {}, 'search')
            search_elapsed = time.perf_counter() - search_started
            print(f'search_paths: {search_elapsed:.2f}s stop={found.get("stop_reason")} '
                  f'expanded={found.get("expanded")} note={bool(found.get("truncation_note"))}')
            self.assertLess(search_elapsed, ceiling)
            self.assertEqual(found.get('stop_reason'), 'wall_time_budget')
            self.assertTrue(found.get('truncation_note'))
            self.assertTrue(found.get('truncated'))
            paths_started = time.perf_counter()
            paths = execute(tmp, state, 'inspect_paths', {'view': 'summary'}, 'paths')
            paths_elapsed = time.perf_counter() - paths_started
            print(f'inspect_paths: {paths_elapsed:.2f}s status={paths.get("status")}')
            self.assertLess(paths_elapsed, ceiling)
            self.assertNotEqual(paths.get('status'), 'error')
            print(f'pet tools total: {time.perf_counter() - started:.2f}s')
