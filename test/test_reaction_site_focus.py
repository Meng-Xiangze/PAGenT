"""A model-chosen reaction focus narrows search enumeration only.

The molecule has an ester and a separate alcohol. Focus on the ester carbonyl
must leave the alcohol, and a later step may still use atoms that focus step
changed. With no focus, the search enumerates the same events as before.
"""
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))

from disk_backend.src.mechanism_search import (
    _reacting_maps, enumerate_legal_events, normalize_job, run_job)
from polymer_mechanism_agent.session import execute, tool_definitions
from polymer_mechanism_agent.step_check import check_step, describe_event, open_ledger
from polymer_mechanism_agent.store import read


ESTER = '[CH3:1][C:2](=[O:3])[O:4][CH2:5][CH2:6][OH:7]'
CARBONYL = (2, 3)
ALCOHOL = 7


def _search(**limits):
    return {'depth': 2, 'budget': 4, 'beam': 8, 'family_cap': 32, 'local': 16,
            'atom_limit': 80, 'max_paths': 2, 'stop_after_paths': 1, 'min_photons': 0,
            'strategy': 'adaptive', 'checkpoint_every': 1000000, 'time_budget_seconds': None,
            **limits}


def _job(focus=None, **limits):
    job = {'mode': 'paths',
           'reactants': [{'smiles': ESTER, 'count': 1, 'role': 'reactant'},
                         {'smiles': '[OH2:8]', 'count': 1, 'role': 'reactant'},
                         {'smiles': '[OH3+:9]', 'count': 1, 'role': 'explicit_reagent'}],
           'target': {'smiles': 'C1CCCCC1', 'scope': 'molecule'},
           'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': True,
                          'policy': 'restricted_ions'},
           'search': _search(**limits)}
    if focus is not None:
        job['reaction_focus'] = focus
    return job


def _families(result):
    return Counter(event.get('family') for event in result['network']['events'].values())


def _alcohol_only(event):
    reacting = _reacting_maps(event)
    return ALCOHOL in reacting and not (reacting & set(CARBONYL))


def _carbonyl_focus(**extra):
    site = {'atom_maps': list(CARBONYL), 'families': ['proton transfer']}
    site.update(extra)
    return {'sites': [site]}


class ReactionSiteFocus(unittest.TestCase):
    def test_focus_restricts_events_to_the_chosen_site(self):
        open_search = run_job(_job(), stop_after=1, include_checkpoint=False)
        focused = run_job(_job(_carbonyl_focus()), stop_after=1, include_checkpoint=False)
        self.assertGreater(_families(open_search)['double hydrogen shift'], 0)
        self.assertTrue(any(_alcohol_only(event) for event in open_search['network']['events'].values()))
        focused_events = list(focused['network']['events'].values())
        self.assertTrue(focused_events)
        self.assertNotIn('double hydrogen shift', _families(focused))
        self.assertNotIn('sigma homolysis', _families(focused))
        self.assertFalse(any(_alcohol_only(event) for event in focused_events))
        self.assertTrue(all(set(_reacting_maps(event)) & set(CARBONYL) for event in focused_events))
        self.assertEqual(_families(focused), Counter({'proton transfer': len(focused_events)}))
        by_smarts = run_job(_job({'sites': [{'smarts': '[C:2]=[O:3]', 'families': ['proton transfer']}]}),
                            stop_after=1, include_checkpoint=False)
        self.assertEqual(_families(by_smarts), _families(focused))
        excluded = run_job(_job({'exclude_families': ['double hydrogen shift']}),
                           stop_after=1, include_checkpoint=False)
        self.assertNotIn('double hydrogen shift', _families(excluded))
        self.assertGreater(_families(excluded)['proton transfer'], _families(focused)['proton transfer'])
        self.assertTrue(any(_alcohol_only(event) for event in excluded['network']['events'].values()))

    def test_followup_on_changed_atoms_is_still_enumerated(self):
        # The site allow-list is only proton transfer. Nucleophilic addition is
        # not allowed there, and it is not legal until the carbonyl is protonated.
        focus = {'sites': [{'atom_maps': list(CARBONYL), 'families': ['proton transfer']}],
                 'exclude_families': ['double hydrogen shift', 'sigma homolysis',
                                      'closed-shell six-center elimination']}
        root = run_job(_job(focus, budget=1, depth=1), stop_after=1, include_checkpoint=False)
        self.assertNotIn('nucleophilic carbonyl addition', _families(root))
        followed = run_job(_job(focus, budget=4, depth=2), include_checkpoint=False)
        events = list(followed['network']['events'].values())
        additions = [event for event in events if event.get('family') == 'nucleophilic carbonyl addition']
        self.assertTrue(additions)
        self.assertTrue(any(set(_reacting_maps(event)) & set(CARBONYL) for event in additions))
        self.assertFalse(any(_alcohol_only(event) for event in events))

    def test_no_focus_matches_unfiltered_enumeration(self):
        job = normalize_job(_job(budget=1, depth=1))
        self.assertNotIn('reaction_focus', job)
        from disk_backend.src.mechanism_search import _initial_session, _make_network
        network = _make_network(job)
        session = _initial_session(job, network)
        root = session['nodes'][session['root_id']]
        enumerated = Counter(event.get('family') for event in enumerate_legal_events(
            network, job, root['tokens'], root['photons']))
        searched = run_job(job, stop_after=1, include_checkpoint=False)
        self.assertEqual(_families(searched), enumerated)
        self.assertIsNone(getattr(network, 'enumeration_focus', None))

    def test_tools_store_focus_and_verification_stays_complete(self):
        english = tool_definitions({'language': 'en'})
        for name in ('build_search_task', 'search_paths'):
            tool = next(item['function'] for item in english if item['function']['name'] == name)
            self.assertIn('keep searches fast', tool['description'])
            self.assertIn('sites', tool['parameters']['properties'])
            self.assertNotIn('sites', tool['parameters']['required'])
        arguments = {'material': None, 'target_smiles': 'CC(=O)O', 'target_scope': 'molecule',
                     'thermal': True, 'photons': 0, 'enable_ionic': True, 'depth': 1,
                     'max_expanded_states': 1, 'reactants': [
                         {'smiles': ESTER, 'count': 1, 'role': 'reactant'},
                         {'smiles': 'O', 'count': 1, 'role': 'reactant'},
                         {'smiles': '[OH3+]', 'count': 1, 'role': 'explicit_reagent'}],
                     'research_scope': 'other',
                     'sites': [{'atom_maps': [2, 3], 'families': ['proton transfer']}]}
        with tempfile.TemporaryDirectory() as directory:
            state = {'language': 'en'}
            built = execute(directory, state, 'build_search_task', arguments, 'build')
            self.assertEqual(built['reaction_focus']['sites'][0]['atom_maps'], [2, 3])
            self.assertEqual(read(state['job_path'])['reaction_focus']['sites'][0]['families'],
                             ['proton transfer'])
            searched = execute(directory, state, 'search_paths', {
                'sites': [{'smarts': '[C:2]=[O:3]', 'families': ['proton transfer']}],
                'exclude_families': ['double hydrogen shift']}, 'search')
            saved = read(state['result_path'])
            families = {event.get('family') for event in saved['network']['events'].values()}
            self.assertNotIn('double hydrogen shift', families)
            self.assertIn('proton transfer', families)
            self.assertGreater(saved['expanded'], 0)
            self.assertEqual(searched['stop_reason'], saved['stop_reason'])
        focused = _job(_carbonyl_focus())
        ledger = open_ledger(focused)
        node = ledger['session']['nodes'][ledger['node_id']]
        events = enumerate_legal_events(ledger['network'], ledger['job'], node['tokens'], node['photons'])
        homolysis = next(event for event in events
                         if event.get('family') == 'sigma homolysis' and _alcohol_only(event))
        accepted = check_step(ledger, {'bond_changes': describe_event(ledger['network'], homolysis)['bond_changes'],
                                       'family': 'sigma homolysis'})
        self.assertEqual(accepted['status'], 'accepted')
        with self.assertRaisesRegex(ValueError, 'not in the starting mixture'):
            normalize_job(_job({'sites': [{'atom_maps': [999]}]}))
            open_ledger(_job({'sites': [{'atom_maps': [999]}]}))


if __name__ == '__main__':
    unittest.main()
