"""Electronic events through the same public interface used for chemical steps."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_pathway import start, simulate, snapshot, pathway, ui, DECIDE, CONFIRM
from polymer_mechanism_agent import calculations, facade
from polymer_mechanism_agent.pool_step import check_written_step
from polymer_mechanism_agent.structure_definition import illumination, task_condition_receipt


def event(rule, a, b, transition=None):
    args = dict(rule_id='photo.' + rule, atom_roles=dict(a=a, b=b))
    if transition:
        args['transition'] = transition
    return 'check_steps', args


def chemical(rule, **roles):
    return 'check_steps', dict(rule_id='primitive.' + rule, atom_roles=roles)


def split(a, b):
    return chemical('homolysis_recombination', a=a, b=b)


class Photophysics(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.dict(os.environ, POLYMER_UI_DATA=tmp.name, PAGENT_EVIDENCE='off',
                                     POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')))

    def trial(self, ops, question='Under UV light'):
        _, state, self.messages = simulate(self.root / str(len(list(self.root.iterdir()))), ops, question=question)
        self.receipts = [e.get('result', {}) for e in state['journal'].values()]
        return state

    def test_absorb_cross_and_react_with_a_different_bond(self):
        attack = chemical('radical_3center_relay', a=3, b=2, c=4)
        s = self.trial([start('CC(=O)C', free=['[CH3]']), event('absorb', 2, 3, 'n_pi'), DECIDE,
                        event('isc', 2, 3), DECIDE, attack, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s))
        self.assertEqual(pathway.last_check(s)['product_steps'], [1, 2, 3])
        self.assertEqual(pathway.photon_count(s), 1)
        self.assertIn('photo.absorb', self.messages[1][0]['content'])
        self.assertNotIn('active_excitation', snapshot(self.messages[2])['path'])
        self.assertEqual(snapshot(self.messages[5])['path']['active_excitation']['spin'], 'triplet')
        steps = ui.archived_steps(s)
        self.assertIn('hν', steps[0]['title'])
        self.assertFalse(steps[0]['scheme'] or steps[1]['scheme'])
        self.assertIn('<svg', steps[2]['scheme'])
        for n in (1, 2, 3):
            with self.assertRaisesRegex(ValueError, 'excited-state'):
                calculations.job(dict(action='preview', step=n), s)

    def test_cannot_spend_an_excitation_on_a_spectator_or_recombine_it_as_chemistry(self):
        s = self.trial([start('C=O.CCl'), event('absorb', 1, 2, 'n_pi'), DECIDE,
                        split(3, 4), ('check_steps', dict(split(1, 2)[1], direction='reverse')),
                        event('isc', 1, 3), CONFIRM])
        self.assertEqual([r['reason_code'] for r in self.receipts[3:]],
                         ['excitation_not_used'] * 2 + ['optical_site', 'excitation_active'])
        self.assertIsNotNone(pathway.active_excitation(s))

    def test_relaxation_restores_stereo_and_withdrawal_restores_spin(self):
        s = self.trial([start('F/C=C/F', same=True), event('absorb', 2, 3, 'pi_pi'), DECIDE,
                        event('isc', 2, 3), DECIDE, event('relax', 2, 3), DECIDE,
                        ('withdraw_steps', dict(k=3)), ('withdraw_steps', dict(k=2)),
                        event('relax', 2, 3), DECIDE, CONFIRM])
        for i, spin in [(8, 'triplet'), (9, 'singlet')]:
            self.assertEqual(snapshot(self.messages[i])['path']['active_excitation']['spin'], spin)
        self.assertTrue(pathway.confirmed(s))
        self.assertEqual(pathway.photon_count(s), 1)
        self.assertEqual(len(pathway.snapshot(s)['steps']), 2)

    def test_energy_transfer_keeps_one_oxygen_term_and_no_extra_photon(self):
        transfer = chemical('energy_transfer', d1=1, d2=2, a1=3, a2=4)
        s = self.trial([start('C=O.O=O'), event('absorb', 1, 2, 'n_pi'), DECIDE,
                        transfer, event('isc', 1, 2), DECIDE, transfer, DECIDE, CONFIRM])
        self.assertEqual(self.receipts[3]['reason_code'], 'spin_mismatch')
        self.assertTrue(pathway.confirmed(s))
        self.assertIsNone(pathway.active_excitation(s))
        self.assertEqual([m['electronic_state'] for m in s['material_pool']['molecules']
                          if m.get('electronic_state')], ['a1Delta_g'])
        self.assertEqual(pathway.photon_count(s), 1)

    def test_vertical_transfer_preserves_the_sigma_framework(self):
        transfer = chemical('energy_transfer', d1=1, d2=2, a1=3, a2=4)
        for acceptor in ('CC', 'CO', 'OO', 'CCl'):
            with self.subTest(acceptor=acceptor):
                state = self.trial([start('C=O.'+acceptor), event('absorb', 1, 2, 'n_pi'), DECIDE,
                                    event('isc', 1, 2), DECIDE, transfer])
                self.assertEqual(self.receipts[-1]['status'], 'rejected')
                self.assertEqual(pathway.active_excitation(state)['sites'], [1, 2])
                self.assertEqual(len(pathway.snapshot(state)['steps']), 2)
        state = self.trial([start('C=O.C=C'), event('absorb', 1, 2, 'n_pi'), DECIDE,
                            transfer, DECIDE, event('relax', 3, 4), DECIDE, CONFIRM])
        self.assertEqual(self.receipts[4]['photo']['after']['sites'], [3, 4])
        self.assertTrue(pathway.confirmed(state))
        self.assertEqual(pathway.photon_count(state), 1)

    def test_complex_is_not_a_free_ion_pair(self):
        transfer = chemical('single_electron_transfer', donor=2, acceptor=3)
        s = self.trial([start('C=O.O=O'), event('absorb', 2, 3, 'ct'), DECIDE,
                        event('isc', 2, 3), transfer, DECIDE, CONFIRM])
        self.assertEqual(self.receipts[2]['before'], self.receipts[2]['after'])
        self.assertEqual(self.receipts[3]['reason_code'], 'spin_unassigned')
        self.assertTrue(pathway.confirmed(s))

    def test_wavelength_is_not_intensity_and_h_abstraction_is_not_homolysis(self):
        photon = event('absorb', 1, 'H@1', 'sigma_sigma')
        self.trial([start('C'), photon], 'Under intense UV light without vacuum UV')
        self.assertEqual(self.receipts[-1]['reason_code'], 'shortwave_required')
        self.assertIsNone(illumination('日光照射，不含真空紫外').get('shortwave_source'))
        for source in ('193 nm UV light', '真空紫外照射', '波长为193纳米', 'Wavelength of 185 nm'):
            self.assertIn('shortwave_source', illumination(source))
        for source in ('A 150 nm film in sunlight', 'UV light above 193 nm', 'Intensity at λ ≥ 193 nm'):
            self.assertNotIn('shortwave_source', illumination(source))
        s = self.trial([start('C'), photon, DECIDE, split(1, 'H@1'), DECIDE, CONFIRM],
                       'Irradiated at 193 nm')
        self.assertTrue(pathway.confirmed(s))
        attack = chemical('radical_3center_relay', a=2, b='H@3', c=3)
        s = self.trial([start('C=O.C'), event('absorb', 1, 2, 'n_pi'), DECIDE, attack, DECIDE, CONFIRM])
        self.assertTrue(pathway.confirmed(s))

    def test_exposure_is_inferred_once_from_the_source(self):
        for text, label in [('A moist film', 'unspecified'), ('In darkness', 'dark'),
                            ('Under UV', 'open illumination'), ('Absorb one photon', 'up to 1 photon')]:
            state = self.trial([start('C=O')], text)
            self.assertEqual(task_condition_receipt(state)['light'], label)
            self.assertNotIn('photons', self.receipts[0])
            self.assertEqual(self.receipts[0]['light'], label)
        state = self.trial([start('C')], 'Irradiated at 193 nm')
        self.assertIn('193 nm', task_condition_receipt(state)['shortwave_source'])

    def test_darkness_omissions_and_false_orbitals(self):
        schema = facade.define_structure_schema()['function']['parameters']
        self.assertNotIn('photons', schema['properties'])
        for source, expected in [('Exposed to sunlight', None), ('Kept in the dark', 0),
                                 ('Under UV irradiation', None), ('照光时最多吸收两个光子', 2),
                                 ('Heat without exposure to light', 0), ('没有任何光照', 0),
                                 ('Not exposed to UV light', 0), ('Under UV', None), ('紫外辐照', None),
                                 ('Under UV light, up to 12 photons.', 12)]:
            s = self.trial([start('CO')], source)
            self.assertEqual(s['model_conditions']['max_photons'], expected)
        for text in ('A polar solution', 'A lightweight solid in moist air', 'A 150 nm film', '加热后水解'):
            s = self.trial([start('ClCl'), split(1, 2), DECIDE, CONFIRM], text)
            self.assertTrue(pathway.confirmed(s))
            self.assertNotIn('max_photons', s['model_conditions'])
        s = self.trial([start('CC'), event('absorb', 1, 2, 'n_pi'), event('absorb', 1, 2, 'n_sigma'),
                        event('absorb', 1, 2, 'sigma_sigma'), event('absorb', 1, 2)])
        self.assertEqual([r['reason_code'] for r in self.receipts[1:]],
                         ['orbital_bond', 'no_lone_pair', 'shortwave_required', 'optical_transition'])
        old = dict(split(1, 2)[1], absorbed_photons=1)
        self.assertTrue(facade.schema_problems(old, facade.check_steps_schema()['function']['parameters']))
        self.assertEqual(check_written_step(s, old)['reason_code'], 'photon_on_rule')
        self.assertEqual(pathway.photon_count(s), 0)

    def test_light_cannot_be_attached_to_a_ground_state_path_afterwards(self):
        exchange = chemical('radical_3center_relay', a=1, b='H@2', c=2)
        s = self.trial([start('[OH].C'), exchange, DECIDE, CONFIRM])
        self.assertEqual(pathway.last_check(s)['reason_code'], 'missing_absorption')

    def test_unproductive_return_and_unrelated_product_are_not_a_photoreaction(self):
        s = self.trial([start('C=O.CCl', free=['[Cl]']), event('absorb', 1, 2, 'n_pi'), DECIDE,
                        event('relax', 1, 2), DECIDE, split(3, 4), DECIDE, CONFIRM])
        self.assertFalse(pathway.confirmed(s))
        self.assertEqual(pathway.last_check(s)['unlinked_photon_steps'], [1])
