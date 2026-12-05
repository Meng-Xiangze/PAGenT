"""A search focus limits which real rule events are tried. It adds none."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))
sys.path.insert(0, str(ROOT / 'mechanism_agent'))

from mechanism_api import verify_result
from disk_backend.src.mechanism_search import (
    _focus_maps, _initial_session, _make_network, enumerate_legal_events,
    event_signature, normalize_job, run_job)


LIMITS = {
    'depth': 1, 'budget': 1, 'beam': 8, 'family_cap': 32, 'local': 96, 'atom_limit': 80,
    'max_paths': 4, 'stop_after_paths': 1, 'time_budget_seconds': None,
    'checkpoint_every': 10**9, 'min_photons': 0, 'strategy': 'adaptive',
}
ESTER = '[C:1]([C:2](=[O:3])[O:4][C:5]([H:10])([H:11])[H:12])([H:7])([H:8])[H:9]'
HYDROXIDE = '[O-:6][H:13]'


def _ester_job(**extra):
    job = {
        'mode': 'network',
        'reactants': [{'smiles': ESTER, 'count': 1, 'role': 'reactant'},
                      {'smiles': HYDROXIDE, 'count': 1, 'role': 'explicit_reagent'}],
        'conditions': {'allow_thermal': False, 'max_photons': 0, 'enable_ionic': True,
                       'policy': 'restricted_ions'},
        'search': dict(LIMITS),
    }
    job.update(extra)
    return job


def _signatures(result):
    return {event_signature(event) for event in result['network']['events'].values()}


class SearchFocus(unittest.TestCase):
    def test_no_focus_still_admits_every_legal_event(self):
        job = _ester_job()
        normalized = normalize_job(job)
        self.assertNotIn('focus', normalized)
        self.assertNotIn('focus', normalize_job({**job, 'focus': []}))
        self.assertNotIn('focus', normalize_job({**job, 'focus': None}))
        network = _make_network(normalized)
        session = _initial_session(normalized, network)
        self.assertNotIn('focus_windows', session['nodes'][session['root_id']])
        legal = enumerate_legal_events(network, normalized, session['start'], 0)
        result = run_job(job)
        self.assertGreater(len(legal), 1)
        self.assertEqual(_signatures(result), {event_signature(event) for event in legal})
        self.assertTrue(all('focus_windows' not in node for node in result['network']['mixtures'].values()))

    def test_focus_narrows_enumeration_to_the_spot_and_named_families(self):
        plain = run_job(_ester_job())
        focused = run_job(_ester_job(focus=[{
            'atom_maps': [6], 'families': ['nucleophilic carbonyl addition']}]))
        focused_events = list(focused['network']['events'].values())
        self.assertTrue(focused_events)
        self.assertTrue(_signatures(focused) < _signatures(plain))
        for event in focused_events:
            self.assertIn(6, _focus_maps(event))
            self.assertEqual(event['family'], 'nucleophilic carbonyl addition')
        self.assertTrue(any(event['family'] != 'nucleophilic carbonyl addition'
                            for event in plain['network']['events'].values()))

    def test_a_second_step_can_use_atoms_changed_at_the_focus(self):
        # Hydroxide oxygen 6 is in the addition and not in the forward elimination.
        # The elimination is reached only because the first step widens the spot.
        result = run_job(_ester_job(
            mode='paths',
            target={'smiles': 'C[O-]', 'scope': 'molecule'},
            focus=[{'atom_maps': [6], 'families': [
                'nucleophilic carbonyl addition', 'carbonyl-forming elimination']}],
            search={**LIMITS, 'depth': 3, 'budget': 6, 'stop_after_paths': 1},
        ))
        self.assertEqual(verify_result(result)['status'], 'passed')
        steps = [step for step in result['paths'][0]['steps']
                 if step.get('event_kind') == 'chemical_reaction']
        self.assertEqual([step['family'] for step in steps], [
            'nucleophilic carbonyl addition', 'carbonyl-forming elimination'])
        self.assertIn(6, _focus_maps(steps[0]))
        self.assertNotIn(6, _focus_maps(steps[1]))
        grown = [set(node['focus_windows'][0]['atom_maps'])
                 for node in result['network']['mixtures'].values()
                 if node.get('focus_windows') and set(node['focus_windows'][0]['atom_maps']) - {6}]
        self.assertTrue(any(set(_focus_maps(steps[1])) & maps for maps in grown))


if __name__ == '__main__':
    unittest.main()
