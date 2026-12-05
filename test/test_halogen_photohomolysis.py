"""Conditional halogen bond photon candidates, not spectral assertions."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))

from disk_backend.src.chemical_state import parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from mechanism_api import run_task


class HalogenPhoto(unittest.TestCase):
    def test_single_bond_molecular_rules_and_registered_replay(self):
        for source, family in [('CCl', 'C–halogen photohomolysis'),
                               ('CF', 'C–halogen photohomolysis'),
                               ('ClCl', 'halogen–halogen photohomolysis'),
                               ('BrF', 'halogen–halogen photohomolysis')]:
            with self.subTest(source=source):
                engine = UnifiedReactionNetwork()
                token = engine.initial(source)
                matches = [event for event in engine.excitation(token) if event['family'] == family]
                self.assertEqual(len(matches), 1)
                edge = matches[0]
                self.assertEqual(edge['photons'], 1)
                self.assertEqual(edge['event_kind'], 'photon_absorption')
                self.assertEqual(len(edge['physical_edits']), 1)
                self.assertEqual(edge['physical_edits'][0]['after'], 0)
                self.assertEqual(sorted(x['after'] for x in edge['radical_edits']), [1, 1])
                self.assertEqual(len(edge['products']), 2)
                self.assertTrue(engine.validate_event(edge)['valid'])
                self.assertTrue(all(sum(a.GetFormalCharge() for a in parse_molecule(g).GetAtoms()) == 0
                                    for g in edge['products']))

    def test_dark_excludes_photo_and_retains_same_thermal_events(self):
        def events(photons, light=None):
            conditions = {'max_photons': photons, 'allow_thermal': True}
            if light is not None:
                conditions['light'] = light
            job = {'mode': 'network', 'reactants': [{'smiles': s} for s in ('CCl', 'ClCl', 'CC')],
                   'conditions': conditions,
                   'search': {'depth': 1, 'budget': 40}}
            return list(run_task(job)['network']['events'].values())
        dark, light = events(0, light='dark'), events(1)
        self.assertEqual({e['family'] for e in light if e['photons']},
                         {'C–halogen photohomolysis', 'halogen–halogen photohomolysis'})
        self.assertFalse(any(e['photons'] for e in dark))
        thermal = lambda es: {(e['family'], tuple(e['reactants']), tuple(e['products']))
                              for e in es if not e['photons']}
        self.assertTrue(thermal(dark))
        self.assertEqual(thermal(dark), thermal(light))

    def test_context_candidate_and_replay(self):
        engine = ContextEventBridge(UnifiedReactionNetwork(atom_limit=180))
        context = context_from_repeat_smiles('[*:1]CC(Cl)[*:2]', minimum_repeats=3)
        context.active = set(context.graph)
        token = engine.initial(context)
        matches = [event for event in engine.excitation(token)
                   if event['family'] == 'C–halogen photohomolysis']
        self.assertTrue(matches)
        for edge in matches:
            self.assertEqual(edge['photons'], 1)
            self.assertEqual(len(edge['physical_edits']), 1)
            self.assertTrue(any(token.startswith('C|') for token in edge['product_tokens']))
            self.assertTrue(engine.validate_event(edge)['valid'])


if __name__ == '__main__':
    unittest.main()
