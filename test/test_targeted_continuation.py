"""A pending exact mapped reaction may require an existing nonchemical window step."""
import unittest

from disk_backend.src.mechanism_io import verify_result
from disk_backend.src.polymer_context import context_from_repeat_smiles, serialize_provider
from polymer_mechanism_agent.step_check import check_step, open_ledger


class TargetedContinuation(unittest.TestCase):
    def test_mixed_events_report_only_support_for_exact_decarboxylation(self):
        # Install one acyloxy side group on a neutral repeat-backed chain near
        # a continuation port. The provider adds unmodified PE units.
        ctx = context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=3)
        anchor = next(iter(ctx.open_ports.values()))['anchor_map']
        carbon = next(atom for atom in ctx.graph[anchor] if ctx.graph.nodes[atom]['element'] == 'H')
        for atom, element, radicals in [(carbon, 'C', 0), (201, 'O', 0), (202, 'O', 1)]:
            ctx.graph.add_node(atom, element=element, atom_map=atom,
                               formal_charge=0, radical_electrons=radicals, isotope=0)
        ctx.graph.add_edge(carbon, 201, order=2)
        ctx.graph.add_edge(carbon, 202, order=1)
        ctx.active = set(ctx.graph)
        ledger = open_ledger({
            'mode': 'paths',
            'contexts': [{'id': 'polymer', 'snapshot': ctx.snapshot(),
                          'provider': serialize_provider(ctx.provider)}],
            'reactants': ['CC'], 'target': {'smiles': 'O=C=O', 'scope': 'molecule'},
            'conditions': {'allow_thermal': True}, 'search': {'depth': 3, 'budget': 8},
        })
        changes = [
            {'atom_maps': [carbon, 202], 'before': 1, 'after': 2},
            {'atom_maps': [carbon, anchor], 'before': 1, 'after': 0},
        ]
        proposal = {'family': 'acyloxy radical decarboxylation', 'bond_changes': changes, 'photons': 0}
        pending = check_step(ledger, proposal)
        self.assertEqual(pending['status'], 'rejected')
        # Other families are reported only when they touch the proposed atoms.
        self.assertIn('H atom abstraction', pending['families'])
        self.assertIn('real polymer continuation expansion', pending['families'])
        self.assertNotIn('sigma homolysis', pending['families'])
        self.assertEqual(pending['continuation_reason'], 'exact_edit_needs_window_support')
        self.assertFalse(ledger['edges'])
        [action] = pending['continuation_options']
        from polymer_mechanism_agent.candidate_lookup import inspect_candidates
        focused = inspect_candidates(ledger, atom_maps=[anchor, carbon, 202], family='acyloxy radical decarboxylation')
        self.assertEqual(focused['candidate_status'], 'deferred')
        [deferred] = focused['deferred_candidates']
        self.assertEqual(deferred['continuation_event_id'], action['event_id'])
        self.assertFalse(ledger['edges'])
        self.assertEqual(set(action['required_atom_maps']), {anchor, carbon, 202})
        self.assertTrue(action['materialized_atom_maps'])
        wrong = check_step(ledger, {**proposal, 'family': 'H atom abstraction'})
        self.assertNotIn('continuation_options', wrong)
        wrong = check_step(ledger, {**proposal, 'bond_changes': [{**changes[0], 'after': 3}, changes[1]]})
        self.assertNotIn('continuation_options', wrong)
        self.assertEqual(check_step(ledger, proposal)['continuation_options'], [action])

        expanded = check_step(ledger, {'event_id': action['event_id']})
        self.assertEqual(expanded['step_kind'], 'representation')
        self.assertFalse(expanded['chemical_step'])
        accepted = check_step(ledger, proposal)
        self.assertTrue(accepted['target_reached'])
        self.assertEqual(accepted['status'], 'accepted')
        self.assertIn('O=C=O', accepted['event']['products'])
        self.assertTrue(any('rule_id' in note and note.startswith('family ') for note in accepted['notes']))
        self.assertTrue(any('*' in smiles for smiles in accepted['reaction_view']['after']))
        self.assertTrue(any('new chain end' in note for note in accepted['notes']))
        self.assertEqual(verify_result(accepted['result'])['status'], 'passed')
