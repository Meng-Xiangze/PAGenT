"""Optional JSON nulls are omitted, and a rejected site focus does not sweep the mixture."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism'))
sys.path.insert(0, str(ROOT / 'mechanism_agent'))

from jsonschema import ValidationError, validate
from polymer_mechanism_agent.session import execute, prepare_tool_arguments, internal_tool_definitions
from polymer_mechanism_agent import step_check
from polymer_mechanism_agent.step_check import _mol, check_step, describe_event, enumerate_legal_events, open_ledger


def _tool(name):
    return next(tool['function'] for tool in internal_tool_definitions({'language': 'en'})
                if tool['function']['name'] == name)


def _prepare(name, arguments):
    spec = _tool(name)
    cleaned = prepare_tool_arguments(name, arguments, spec['parameters'])
    validate(cleaned, spec['parameters'])
    return cleaned


class OptionalNullArguments(unittest.TestCase):
    def test_build_search_task_treats_optional_null_as_omitted(self):
        raw = {
            'material': None, 'target_smiles': 'C', 'photons': 0, 'research_scope': 'other',
            'via': None, 'endpoint': None, 'ordered': None, 'thermal': None, 'enable_ionic': None,
            'focus': [{'atom_maps': [1], 'families': None}],
            'reactants': [{'smiles': 'CC', 'count': 1, 'role': 'reactant', 'oxygen_term': None}],
        }
        cleaned = _prepare('build_search_task', raw)
        self.assertNotIn('via', cleaned)
        self.assertNotIn('endpoint', cleaned)
        self.assertNotIn('ordered', cleaned)
        self.assertNotIn('thermal', cleaned)
        self.assertNotIn('enable_ionic', cleaned)
        self.assertEqual(cleaned['focus'], [{'atom_maps': [1]}])
        self.assertIsNone(cleaned['reactants'][0]['oxygen_term'])
        self.assertIsNone(raw['via'])
        self.assertIsNone(raw['endpoint'])
        kept = _prepare('build_search_task', {**raw, 'photons': None, 'targets': None, 'depth': None})
        self.assertIsNone(kept['photons'])
        self.assertIsNone(kept['targets'])
        self.assertIsNone(kept['depth'])
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            built = execute(tmp, {'language': 'en'}, 'build_search_task', cleaned, 'build')
        self.assertTrue(built.get('validated'), built)
        self.assertNotIn('error', built)
        self.assertEqual(built['search']['depth'], 12)

    def test_verify_step_products_are_optional_with_edits_or_event_id(self):
        edits = {'state_id': None, 'family': None, 'photons': 0, 'consumes_oxygen': None,
                 'bond_changes': [{'atom_maps': [1, 2], 'before': 1, 'after': 0}]}
        omitted = _prepare('verify_step', edits)
        self.assertNotIn('products', omitted)
        nulled = _prepare('verify_step', {**edits, 'products': None})
        self.assertIsNone(nulled['products'])
        by_id = _prepare('verify_step', {
            'state_id': 'start', 'bond_changes': None, 'event_id': 'returned-id',
            'family': None, 'photons': None, 'consumes_oxygen': None})
        self.assertNotIn('products', by_id)
        with self.assertRaises(ValidationError):
            _prepare('verify_step', {
                'state_id': None, 'bond_changes': None, 'family': None,
                'photons': None, 'consumes_oxygen': None})
        ledger = open_ledger({'mode': 'paths', 'reactants': [{'smiles': 'CCC', 'count': 1}],
                              'target': {'smiles': 'C'}, 'conditions': {'allow_thermal': True, 'max_photons': 0},
                              'search': {'depth': 2, 'budget': 4}})
        node = ledger['session']['nodes'][ledger['node_id']]
        homolysis = next(edge for edge in enumerate_legal_events(
            ledger['network'], ledger['job'], node['tokens'], node['photons'])
            if edge.get('family') == 'sigma homolysis')
        proposal = {'bond_changes': describe_event(ledger['network'], homolysis)['bond_changes'],
                    'family': 'sigma homolysis', 'photons': 0}
        accepted = check_step(ledger, proposal)
        self.assertIn(accepted['status'], ('accepted', 'ambiguous'))
        self.assertNotIn('error', accepted)
        again = open_ledger(ledger['job'])
        with_null = check_step(again, {**proposal, 'products': None})
        self.assertEqual(with_null['status'], accepted['status'])


def _mixture():
    return {'mode': 'paths',
            'reactants': [{'smiles': 'CCC', 'count': 1, 'role': 'reactant'},
                          {'smiles': 'CC', 'count': 1, 'role': 'reactant'},
                          {'smiles': 'O', 'count': 1, 'role': 'reactant'}],
            'target': {'smiles': 'C', 'scope': 'molecule'},
            'conditions': {'allow_thermal': True, 'max_photons': 0, 'enable_ionic': False},
            'search': {'depth': 2, 'budget': 4, 'beam': 4, 'family_cap': 8, 'local': 16,
                       'atom_limit': 40, 'stop_after_paths': 1, 'min_photons': 0,
                       'strategy': 'adaptive', 'checkpoint_every': 1000000,
                       'time_budget_seconds': None}}


def _split_site(ledger):
    """One mapped carbon on propane and the oxygen of water: no single event covers both."""
    node = ledger['session']['nodes'][ledger['node_id']]
    network = ledger['network']
    propane = next(token for token in node['tokens']
                   if _mol(network, token).GetNumHeavyAtoms() == 3)
    water = next(token for token in node['tokens']
                 if any(atom.GetSymbol() == 'O' for atom in _mol(network, token).GetAtoms()))
    carbon = next(atom.GetAtomMapNum() for atom in _mol(network, propane).GetAtoms()
                  if atom.GetSymbol() == 'C')
    oxygen = next(atom.GetAtomMapNum() for atom in _mol(network, water).GetAtoms()
                  if atom.GetSymbol() == 'O')
    return [carbon, oxygen]


class FocusedRejectStaysOnSite(unittest.TestCase):
    def test_rejected_site_focus_does_not_sweep_unrelated_species(self):
        ledger = open_ledger(_mixture())
        site = _split_site(ledger)
        focuses = []

        def spy(*args, **kwargs):
            focuses.append(kwargs.get('focus_atom_maps'))
            return enumerate_legal_events(*args, **kwargs)

        with patch.object(step_check, 'enumerate_legal_events', side_effect=spy):
            outcome = check_step(ledger, {'atom_maps': site, 'family': 'sigma homolysis',
                                          'products': ['C'], 'photons': 0})
        self.assertEqual(outcome['status'], 'rejected')
        self.assertTrue(focuses)
        self.assertTrue(all(focus for focus in focuses))
        self.assertNotIn(None, focuses)
        self.assertGreater(ledger['network']._focus_enumeration['combinations_skipped'], 0)
        self.assertTrue(outcome['nearby_legal_events'])
        for event in outcome['nearby_legal_events']:
            touched = {atom for edit in event['bond_changes'] for atom in edit['atom_maps']}
            self.assertTrue(touched & set(site))

    def test_truncated_rejection_reports_the_time_budget(self):
        ledger = open_ledger(_mixture())
        site = _split_site(ledger)
        focuses = []

        def spy(*args, **kwargs):
            focuses.append(kwargs.get('focus_atom_maps'))
            # The strict site is exhausted without a match. The overlap pass then hits the budget.
            args[0].enumeration_truncated = len(focuses) > 1
            return []

        with patch.object(step_check, 'enumerate_legal_events', side_effect=spy):
            outcome = check_step(ledger, {'atom_maps': site, 'family': 'sigma homolysis',
                                          'products': ['C'], 'photons': 0})
        self.assertEqual(outcome['status'], 'rejected')
        self.assertTrue(outcome.get('truncated'))
        self.assertIn('time budget', outcome.get('truncation_note', ''))
        self.assertGreater(len(focuses), 1)
        self.assertTrue(all(focus for focus in focuses))
        self.assertNotIn(None, focuses)
        self.assertTrue(all(set(focus) <= set(site) for focus in focuses))


if __name__ == '__main__':
    unittest.main()
