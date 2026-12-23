"""Ionizing sources, electron accounting and pathway provenance through the public tools."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_pathway import start, simulate, snapshot, pathway, ui, DECIDE, CONFIRM
from test_photophysics import split, event
from polymer_mechanism_agent.structure_definition import exposure
from polymer_mechanism_agent import calculations


def exchange(name, a, b=None, **options):
    roles = {'a': a}
    if b is not None:
        roles['b'] = b
    return 'check_steps', dict(rule_id='radiation.'+name, atom_roles=roles, **options)


class Radiation(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.dict(os.environ, POLYMER_UI_DATA=tmp.name, PAGENT_EVIDENCE='off',
                                     POLYMER_MECHANISM_CONNECTION=str(self.root/'offline.json')))

    def trial(self, ops, question='Under gamma irradiation'):
        _, s, self.messages = simulate(self.root/str(len(list(self.root.iterdir()))), ops, question=question)
        self.receipts = [e.get('result', {}) for e in s['journal'].values()]
        return s

    def test_source(self):
        for t in ['γ irradiation','gamma-ray irradiation','X-ray irradiation','电离辐射','电子束辐照','radiolysis']:
            self.assertIn('radiation', exposure(t))
            self.assertFalse(exposure(t).get('max_photons', 0) != 0)
        for t in ['Under UV irradiation','visible light','without ionizing radiation','thermal radiation']:
            self.assertNotIn('radiation', exposure(t))
        self.assertNotIn('radiation', exposure('gamma lactone'))

    def test_excitation(self):
        s = self.trial([start('CC', free=['[CH3]']), exchange('excite', 1, 2, transition='sigma_sigma'),
                        DECIDE, split(1, 2), DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s),str(self.receipts[-1])[:200])
        self.assertEqual(pathway.photon_count(s), 0)
        self.assertEqual(pathway.last_check(s)['product_steps'],[1,2])
        self.assertIn('radiation.excite',self.messages[1][0]['content'])
        self.assertIn('Radiation',ui.archived_steps(s)[0]['title'])

    def test_separate_conditions(self):
        s = self.trial([start('CC'), exchange('excite',1,2,transition='sigma_sigma'), exchange('ionize',1,2)],
                       'Under UV irradiation')
        self.assertNotIn('radiation.excite',self.messages[1][0]['content'])
        self.assertEqual([e['reason_code'] for e in self.receipts[1:]], ['radiation_required']*2)
        s = self.trial([start('CC'), event('absorb',1,2,'sigma_sigma'), split(1,2), DECIDE, CONFIRM])
        self.assertEqual(self.receipts[1]['reason_code'],'light_forbidden')
        self.assertEqual(self.receipts[2]['reason_code'],'radiation_required')

    def test_charge_and_rollback(self):
        s = self.trial([start('O.CCl',free=['[Cl-]']), exchange('capture',3,2),
                        exchange('ionize',1),DECIDE,exchange('capture',3,2),DECIDE,
                        exchange('capture',1),('withdraw_steps',dict(k=2)),exchange('capture',3,2),DECIDE,CONFIRM])
        self.assertEqual(self.receipts[1]['reason_code'],'electron_unavailable')
        self.assertEqual(self.receipts[6]['reason_code'],'electron_unavailable')
        self.assertEqual(snapshot(self.messages[8])['path']['radiation']['remaining_electrons'],1)
        self.assertEqual(pathway.last_check(s)['product_steps'],[1,2])
        self.assertEqual(pathway.last_check(s)['radiation']['remaining_electrons'],0)
        self.assertEqual(pathway.snapshot(s)['steps'][1]['electron']['source'],1)
        with self.assertRaisesRegex(ValueError,'electron'):
            calculations.job(dict(action='preview',step=2),s)

    def test_incident(self):
        s = self.trial([start('CBr',free=['[Br-]']),exchange('capture',2,1),DECIDE,CONFIRM],
                       'Electron-beam irradiation')
        self.assertTrue(pathway.confirmed(s))
        self.assertEqual(pathway.last_check(s)['radiation']['incoming_electrons'],1)
        self.assertIn('capture',ui.archived_steps(s)[0]['title'])

    def test_ionization_and_proton_transfer(self):
        relay = 'check_steps', dict(rule_id='primitive.polar_3center_relay', atom_roles=dict(a=2,b='H@1',c=1))
        s = self.trial([start('O.O', free=['[OH]', '[OH3+]']), exchange('ionize',1),DECIDE,relay,DECIDE,CONFIRM],
                       'X-ray irradiation of water')
        self.assertTrue(pathway.confirmed(s),str(self.receipts[-3])[:350])
        self.assertEqual(pathway.last_check(s)['radiation']['remaining_electrons'],1)
        self.assertEqual(pathway.last_check(s)['product_steps'],[1,2])

    def test_spectator(self):
        s = self.trial([start('O.CC',free=['[CH3]']),exchange('ionize',1),DECIDE,split(2,3),DECIDE,CONFIRM])
        self.assertFalse(pathway.confirmed(s))
        self.assertEqual(self.receipts[-1]['unlinked_radiation_steps'],[1])

    def test_sigma_primary_and_reversal(self):
        s = self.trial([start('CC',free=['[H]']), exchange('excite',1,'H@1',transition='sigma_sigma'),
                        DECIDE, split(1,2), split(1,'H@1'), DECIDE, CONFIRM], '电子束辐照')
        self.assertEqual(self.receipts[3]['reason_code'],'excitation_not_used')
        self.assertTrue(pathway.confirmed(s))

    def test_electron_changes_do_not_create_atoms(self):
        s = self.trial([start('C.O'), exchange('capture',1), exchange('ionize',1),exchange('ionize',1,2)],
                       'Under an electron beam')
        self.assertTrue(all(e.get('status')=='rejected' for e in self.receipts[1:]))
        self.assertEqual(pathway.record(s)['radiation']['incoming_electrons'],0)
        self.assertFalse(s['exploration_log'])

    def test_bond_ionization_produces_a_hole_and_a_radical(self):
        s = self.trial([start('C=C',formed=['[C+]-[C]']),exchange('ionize',1,2),DECIDE])
        self.assertEqual(self.receipts[-1]['status'],'accepted')
        atoms = s['material_pool']['molecules'][0]['atoms']
        self.assertEqual([a['formal_charge'] for a in atoms],[1,0])
        self.assertEqual([a['unpaired_electrons'] for a in atoms],[0,1])
        self.assertEqual(pathway.record(s)['radiation']['remaining_electrons'],1)

    def test_hydrogen_exchange_matches_written_h_in_either_role(self):
        for event in ('ionize', 'capture'):
            for charged_h in (False, True):
                with self.subTest(event=event, charged_h=charged_h):
                    def products(smiles, h):
                        roles = (h, 1) if charged_h else (1, h)
                        s = self.trial([start(smiles), exchange(event, *roles), DECIDE],
                                       'Under electron-beam irradiation')
                        self.assertEqual(self.receipts[-1]['status'], 'accepted')
                        return sorted((a['element'], a['hydrogen'], a['formal_charge'], a['unpaired_electrons'])
                                      for m in s['material_pool']['molecules'] for a in m['atoms'])
                    self.assertEqual(products('CC', 'H@1'), products('C([H])C', 2))

    def test_implicit_h_provenance_and_rollback(self):
        setup = start('C', cleaved=['[C:1]-[H:2]'], free=['[H]'])
        step = exchange('ionize', 1, 'H@1')
        s = self.trial([setup, step, DECIDE, ('withdraw_steps', dict(k=1)),
                        step, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s), self.receipts[-1])
        self.assertEqual(pathway.record(s)['radiation']['remaining_electrons'], 1)
        self.assertEqual(pathway.last_check(s)['checks'][0]['broken_bond'], [1, 2])

    def test_invalid_h_does_not_consume_electrons(self):
        s = self.trial([start('O.CC'), exchange('ionize', 1), DECIDE,
                        exchange('capture', 2, 'H@3'), exchange('capture', 'H@2'),
                        exchange('capture', 1, 'H@1')])
        self.assertEqual([t['status'] for t in self.receipts[-3:]], ['rejected']*3)
        self.assertEqual(pathway.record(s)['radiation']['remaining_electrons'], 1)

    def test_electron_sink_is_separate_from_product_ancestry(self):
        s = self.trial([start('C=C.CCl', formed=['[C+]-[C]']),
                        exchange('ionize', 1, 2), DECIDE, exchange('capture', 4, 3), DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s), self.receipts[-1])
        check = pathway.last_check(s)
        self.assertEqual(check['product_steps'], [1])
        self.assertEqual(check['electron_sink_steps'], [2])
        self.assertEqual(check['radiation']['remaining_electrons'], 0)

    def test_unrelated_electron_pair_or_beam_capture_cannot_justify_a_product(self):
        for ops, steps in [([exchange('ionize', 1), DECIDE], [1, 2]), ([], [1])]:
            s = self.trial([start('O.CCl.BrBr', free=['[Br]']), *ops, exchange('capture', 3, 2),
                            DECIDE, split(4, 5), DECIDE, CONFIRM], 'Electron beam')
            self.assertFalse(pathway.confirmed(s))
            self.assertEqual(self.receipts[-1]['unlinked_radiation_steps'], steps)
