"""A focused inspection shows selectable current events; plain reads cost no engine work."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent.candidate_lookup import inspect_candidates
from polymer_mechanism_agent.session import _save_current_mixture, execute
from polymer_mechanism_agent.step_check import _events_for, _mol, check_step, open_ledger, species_view
from polymer_mechanism_agent.store import digest, write


class CandidateLookup(unittest.TestCase):
    def test_read_requires_focus_before_enumerating_and_never_advances(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = {'reactants': ['CCC'], 'mode': 'paths', 'target': {'smiles': 'C'},
                   'conditions': {'allow_thermal': True}, 'search': {'depth': 2}}
            ledger = open_ledger(job)
            start_node = ledger['node_id']
            mol = _mol(ledger['network'], ledger['session']['start'][0])
            site = next(bond.GetBeginAtom().GetAtomMapNum() for bond in mol.GetBonds()
                        if all(a.GetSymbol() == 'C' for a in (bond.GetBeginAtom(), bond.GetEndAtom())))
            job = ledger['job']
            path = Path(tmp) / 'job.json'
            write(path, job)
            s = {'task_digest': digest(job), 'job_path': str(path)}
            _save_current_mixture(s, species_view(ledger['network'], ledger['session']['start']))
            with patch('polymer_mechanism_agent.step_check.ledger_for', return_value=ledger) as service:
                plain = execute(tmp, s, 'inspect_current_mixture', {}, 'read')
                self.assertEqual(plain['status'], 'recorded')
                service.assert_not_called()
                wrong = execute(tmp, s, 'inspect_current_mixture', {'atom_maps': [999]}, 'wrong')
                self.assertEqual(wrong['unknown_atom_maps'], [999])
                self.assertFalse(ledger['event_cache'])
                focused = execute(tmp, s, 'inspect_current_mixture',
                                  {'atom_maps': [site], 'family': 'sigma homolysis', 'candidate_limit': 1}, 'focus')
            self.assertEqual(focused['candidate_status'], 'matched')
            self.assertEqual(len(focused['legal_candidates']), 1)
            self.assertEqual(ledger['node_id'], start_node)
            self.assertFalse(ledger['saved_signatures'])
            item = focused['legal_candidates'][0]
            self.assertEqual(item['family'], 'sigma homolysis')
            self.assertIn(site, item['bond_changes'][0]['atom_maps'])
            self.assertIn(item['event_id'], _events_for(ledger))
            accepted = check_step(ledger, {'event_id': item['event_id']})
            self.assertEqual(accepted['status'], 'accepted')

    def test_unknown_o2_drawn_double_has_precise_term_blocker(self):
        ledger = open_ledger({'reactants': [{'smiles': '[CH3]'}, {'smiles': 'O=O', 'oxygen_term': 'unknown'}],
                              'mode': 'paths', 'conditions': {'allow_thermal': True},
                              'target': {'smiles': 'COO'}, 'search': {'depth': 2}})
        start = ledger['session']['start']
        oxygen = next(token for token in start if token.startswith('O|'))
        before = ledger['network'].descriptor(oxygen).copy()
        result = inspect_candidates(ledger, family='triplet O2 radical capture')
        self.assertEqual(result['candidate_status'], 'deferred')
        self.assertEqual(result['legal_candidates'], [])
        self.assertEqual(result['deferred_candidates'][0]['reason'], 'oxygen_surface_pending')
        self.assertEqual(result['deferred_candidates'][0]['oxygen_term'], 'unknown')
        self.assertEqual(ledger['network'].descriptor(oxygen), before)
        self.assertFalse(ledger['edges'])
        unrelated = inspect_candidates(ledger, family='radical recombination')
        self.assertFalse(unrelated['deferred_candidates'])
