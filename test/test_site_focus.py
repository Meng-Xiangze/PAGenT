"""Focused enumeration matches a full list filtered to the same site and family."""
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))

from disk_backend.src.mechanism_search import (
    _make_network, enumerate_legal_events, event_signature, normalize_job)
from disk_backend.src.site_focus import event_retained, normalize_maps
from polymer_mechanism_agent.candidate_lookup import inspect_candidates
from polymer_mechanism_agent.session import execute, tool_definitions
from polymer_mechanism_agent.step_check import check_step, describe_event, open_ledger
from polymer_pathway_ui.common import write


ESTER = '[C:1]([C:2](=[O:3])[O:4][C:5]([H:10])([H:11])[H:12])([H:7])([H:8])[H:9]'
HYDROXIDE = '[O-:6][H:13]'
SEARCH = {'depth': 2, 'budget': 4, 'beam': 4, 'family_cap': 8, 'local': 16,
          'atom_limit': 80, 'stop_after_paths': 1, 'min_photons': 0,
          'strategy': 'adaptive', 'checkpoint_every': 1000000, 'time_budget_seconds': None}


def _identity(edge):
    return (event_signature(edge), edge.get('rule_id'),
            tuple(edge.get('source_atom_maps') or ()),
            tuple(sorted(edge.get('required_maps') or ())),
            tuple(sorted(edge.get('activated_atom_maps') or ())))


def _bag(edges):
    return Counter(_identity(edge) for edge in edges)


def _session(job):
    from disk_backend.src.mechanism_search import _initial_session
    normalized = normalize_job(job)
    network = _make_network(normalized)
    return network, normalized, _initial_session(normalized, network)


def _compare(test, network, job, tokens, focus, family=None, photons=0):
    found = enumerate_legal_events(
        network, job, tokens, photons, focus_atom_maps=focus, family=family)
    focused_stats = dict(network._focus_enumeration)
    full = enumerate_legal_events(network, job, tokens, photons)
    full_stats = dict(network._focus_enumeration)
    kept = [edge for edge in full if event_retained(edge, normalize_maps(focus), family)]
    test.assertEqual(_bag(found), _bag(kept))
    test.assertGreaterEqual(full_stats['combinations'], focused_stats['combinations'])
    return full, found, full_stats, focused_stats


class SiteFocusEnumeration(unittest.TestCase):
    def test_multi_species_mixture_prunes_combinations_and_matches_the_filter(self):
        job = {'mode': 'paths',
               'reactants': [{'smiles': 'CCC', 'count': 1}, {'smiles': 'CCO', 'count': 1},
                             {'smiles': 'CC', 'count': 1}, {'smiles': 'C', 'count': 1}],
               'target': {'smiles': 'C', 'scope': 'molecule'},
               'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': False},
               'search': SEARCH}
        normalized = normalize_job(job)
        network = _make_network(normalized)
        from disk_backend.src.mechanism_search import _initial_session, _mol
        tokens = _initial_session(normalized, network)['start']
        propane = next(token for token in tokens if _mol(network, token).GetNumHeavyAtoms() == 3
                       and any(atom.GetSymbol() == 'C' for atom in _mol(network, token).GetAtoms())
                       and not any(atom.GetSymbol() == 'O' for atom in _mol(network, token).GetAtoms()))
        bond = next(bond for bond in _mol(network, propane).GetBonds()
                    if bond.GetBeginAtom().GetSymbol() == 'C' and bond.GetEndAtom().GetSymbol() == 'C')
        focus = [bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()]
        full, found, full_stats, focused_stats = _compare(
            self, network, normalized, tokens, focus, 'sigma homolysis')
        self.assertTrue(found)
        self.assertTrue(all(edge.get('family') == 'sigma homolysis' for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)
        self.assertLess(focused_stats['combinations'], full_stats['combinations'])
        self.assertLess(focused_stats['rule_matches'], full_stats['rule_matches'])

    def test_ester_hydrolysis_site_matches_the_filtered_list(self):
        job = {'mode': 'network',
               'reactants': [{'smiles': ESTER, 'count': 1, 'role': 'reactant'},
                             {'smiles': HYDROXIDE, 'count': 1, 'role': 'explicit_reagent'},
                             {'smiles': 'CC', 'count': 1, 'role': 'reactant'}],
               'conditions': {'allow_thermal': False, 'max_photons': 0, 'enable_ionic': True,
                              'policy': 'restricted_ions'},
               'search': SEARCH}
        network, normalized, session = _session(job)
        full, found, _, focused_stats = _compare(
            self, network, normalized, session['start'], [6], 'nucleophilic carbonyl addition')
        self.assertTrue(found)
        self.assertTrue(all(6 in (edge.get('source_atom_maps') or []) for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)
        self.assertGreater(len(full), len(found))

    def test_photo_fries_pair_matches_the_filtered_list(self):
        job = {'mode': 'paths',
               'reactants': [{'smiles': '[O]c1ccccc1', 'count': 1},
                             {'smiles': 'C[C](=O)', 'count': 1},
                             {'smiles': 'CC', 'count': 1}],
               'target': {'smiles': 'C', 'scope': 'molecule'},
               'conditions': {'allow_thermal': True, 'max_photons': 0},
               'search': {**SEARCH, 'atom_limit': 160}}
        normalized = normalize_job(job)
        network = _make_network(normalized)
        from disk_backend.src.mechanism_search import _initial_session, _mol
        tokens = _initial_session(normalized, network)['start']
        from disk_backend.src.site_focus import changed_maps
        probe, probe_job, probe_session = _session(job)
        preview = enumerate_legal_events(probe, probe_job, probe_session['start'], 0)
        fries = next(edge for edge in preview if edge.get('rule_id') == 'radical.photo_fries_recombination')
        focus = sorted(changed_maps(fries))[:2]
        _, found, _, focused_stats = _compare(self, network, normalized, tokens, focus)
        self.assertTrue(any(edge.get('rule_id') == 'radical.photo_fries_recombination' for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)

    def test_concerted_elimination_matches_the_filtered_list(self):
        job = {'mode': 'paths',
               'reactants': [{'smiles': 'CC(F)(F)CC(F)(F)C', 'count': 1},
                             {'smiles': 'CCC', 'count': 1}],
               'target': {'smiles': 'C', 'scope': 'molecule'},
               'conditions': {'allow_thermal': True, 'max_photons': 0, 'gas_phase_pyrolysis': True},
               'search': {**SEARCH, 'atom_limit': 180}}
        normalized = normalize_job(job)
        network = _make_network(normalized)
        from disk_backend.src.mechanism_search import _initial_session, _mol
        tokens = _initial_session(normalized, network)['start']
        fluoro = max(tokens, key=lambda token: _mol(network, token).GetNumAtoms())
        fluorine = next(atom.GetAtomMapNum() for atom in _mol(network, fluoro).GetAtoms()
                        if atom.GetSymbol() == 'F')
        _, found, _, focused_stats = _compare(
            self, network, normalized, tokens, [fluorine], 'X-Y pi addition/elimination')
        self.assertTrue(any(edge.get('family') == 'X-Y pi addition/elimination' for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)

    def test_oxygen_capture_after_supply_matches_the_filtered_list(self):
        ledger = open_ledger({
            'mode': 'paths',
            'reactants': [{'smiles': '[CH3]', 'count': 1}, {'smiles': 'CC', 'count': 1}],
            'target': {'smiles': 'CO[O]', 'scope': 'molecule'},
            'conditions': {'allow_thermal': True, 'max_photons': 0,
                           'oxygen_reservoir': {'oxygen_term': 'X3Sigma_g-'}},
            'search': SEARCH,
        })
        node = ledger['session']['nodes'][ledger['node_id']]
        supply = next(edge for edge in enumerate_legal_events(
            ledger['network'], ledger['job'], node['tokens'], node['photons'])
            if edge.get('event_kind') == 'oxygen_reservoir_supply')
        from disk_backend.src.mechanism_search import follow_edge
        child = follow_edge(ledger['session'], ledger['network'], ledger['selector'], ledger['node_id'], supply)
        tokens = ledger['session']['nodes'][child]['tokens']
        from disk_backend.src.mechanism_search import _mol
        methyl = next(token for token in tokens if any(
            atom.GetSymbol() == 'C' and atom.GetNumRadicalElectrons()
            for atom in _mol(ledger['network'], token).GetAtoms()))
        carbon = next(atom.GetAtomMapNum() for atom in _mol(ledger['network'], methyl).GetAtoms()
                      if atom.GetSymbol() == 'C' and atom.GetNumRadicalElectrons())
        _, found, _, focused_stats = _compare(
            self, ledger['network'], ledger['job'], tokens, [carbon], 'triplet O2 radical capture')
        self.assertTrue(any(edge.get('family') == 'triplet O2 radical capture' for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)

    def test_polymer_window_matches_the_filtered_list(self):
        job = {'polymer': {'repeat_smiles': '[*:1]CC[*:2]', 'minimum_repeats': 1},
               'mode': 'paths', 'reactants': [{'smiles': 'CC', 'count': 1}],
               'target': {'smiles': 'C=C', 'scope': 'molecule'},
               'conditions': {'allow_thermal': True, 'max_photons': 0},
               'search': SEARCH}
        normalized = normalize_job(job)
        network = _make_network(normalized)
        from disk_backend.src.mechanism_search import _initial_session
        tokens = _initial_session(normalized, network)['start']
        full, found, _, focused_stats = _compare(self, network, normalized, tokens, [1, 2])
        self.assertTrue(any(edge.get('event_kind') == 'context_expansion' for edge in full))
        self.assertTrue(any(edge.get('event_kind') == 'context_expansion' for edge in found))
        self.assertGreater(focused_stats['combinations_skipped'], 0)


class SiteFocusTools(unittest.TestCase):
    def test_verify_step_bond_changes_and_atom_maps_and_inspect(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            job = {'mode': 'paths',
                   'reactants': [{'smiles': 'CCC', 'count': 1}, {'smiles': 'CCO', 'count': 1}],
                   'target': {'smiles': 'C', 'scope': 'molecule'},
                   'conditions': {'allow_thermal': True, 'max_photons': 0},
                   'search': SEARCH}
            write(root / 'job.json', job)
            from polymer_mechanism_agent.store import digest
            from polymer_mechanism_agent.session import _save_current_mixture
            from polymer_mechanism_agent.step_check import species_view
            ledger = open_ledger(job)
            state = {'task_digest': digest(job), 'job_path': str(root / 'job.json'),
                     'search_directory': tmp}
            _save_current_mixture(state, species_view(ledger['network'], ledger['session']['start']))
            node = ledger['session']['nodes'][ledger['node_id']]
            from disk_backend.src.mechanism_search import _mol
            propane = next(token for token in node['tokens']
                           if not any(atom.GetSymbol() == 'O' for atom in _mol(ledger['network'], token).GetAtoms()))
            bond = next(item for item in _mol(ledger['network'], propane).GetBonds()
                        if item.GetBeginAtom().GetSymbol() == 'C' and item.GetEndAtom().GetSymbol() == 'C')
            site = [bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()]
            inspected = execute(root, state, 'inspect_current_mixture',
                                {'atom_maps': site, 'family': 'sigma homolysis', 'candidate_limit': 2}, 'look')
            self.assertEqual(inspected['candidate_status'], 'matched')
            self.assertTrue(inspected['legal_candidates'])
            self.assertTrue(all(item['family'] == 'sigma homolysis' for item in inspected['legal_candidates']))
            from polymer_mechanism_agent.step_check import ledger_for
            live = ledger_for(tmp, job, state.get('verified_signatures') or [])
            self.assertGreater(live['network']._focus_enumeration['combinations_skipped'], 0)
            chosen = inspected['legal_candidates'][0]
            verified = execute(root, state, 'verify_step',
                               {'bond_changes': chosen['bond_changes'], 'family': 'sigma homolysis'}, 'bond')
            self.assertIn(verified['status'], ('accepted', 'ambiguous'))
            if verified['status'] == 'ambiguous':
                verified = execute(root, state, 'verify_step',
                                   {'event_id': chosen['event_id']}, 'pick')
            self.assertEqual(verified['status'], 'accepted')
            ledger = open_ledger(job)
            node = ledger['session']['nodes'][ledger['node_id']]
            events = enumerate_legal_events(ledger['network'], ledger['job'], node['tokens'], node['photons'])
            homolysis = next(edge for edge in events if edge.get('family') == 'sigma homolysis'
                             and set(site) <= set(describe_event(ledger['network'], edge)['bond_changes'][0]['atom_maps']))
            products = describe_event(ledger['network'], homolysis)['products']
            by_site = check_step(ledger, {'atom_maps': site, 'products': products,
                                          'family': 'sigma homolysis', 'photons': 0})
            self.assertEqual(by_site['status'], 'accepted')
            schema = next(tool['function']['parameters'] for tool in tool_definitions({})
                          if tool['function']['name'] == 'verify_step')
            self.assertIn('atom_maps', schema['properties'])
            self.assertNotIn('atom_maps', schema['required'])
            inspect_tool = next(tool['function'] for tool in tool_definitions({})
                                if tool['function']['name'] == 'inspect_current_mixture')
            self.assertIn('atom_maps', inspect_tool['description'])


if __name__ == '__main__':
    unittest.main()
