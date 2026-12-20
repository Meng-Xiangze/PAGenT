"""Spin terms, Lewis drawings and local orbital curvature are separate evidence."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from test_session import ROOT, START, DECIDE, simulate
from polymer_mechanism_agent import calculations, chemistry_drawing, reaction_model, pool_step
from polymer_pathway_ui.species_svg import species_svg

sys.path.insert(0, str(ROOT / 'dft'))
from stationary import stable_solution


class ElectronicStateTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, POLYMER_UI_DATA=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def test_redrawing_a_free_product_is_not_electron_creation(self):
        # HO2 + methyl -> O2 + methane. No polymer, original numbering or question.
        start = ('define_structure', dict(START[1], mapped_smiles='[CH3].O[O]', repeat_units=None))
        relay = ('check_steps', dict(rule_id='primitive.radical_3center_relay',
                                     atom_roles=dict(a=1, b='H@2', c=2)))
        redraw = ('commit_step', dict(reason='Keep the same oxygen state under a different notation.', electron_rearrangement=dict(
            bonds=[dict(atoms=[3, 2], order=1)],
            atoms=[dict(atom=n, unpaired_electrons=1) for n in (3, 2)])))
        _, plain, _ = simulate(self.root/'plain', [start, relay, DECIDE])
        _, drawn, _ = simulate(self.root/'drawn', [start, relay, redraw])
        self.assertEqual(plain['material_pool'], drawn['material_pool'])
        r = drawn['journal']['drawn3']['result']
        self.assertEqual(r['status'], 'accepted', r.get('message'))
        self.assertEqual(r['commit_reason'], redraw[1]['reason'])
        self.assertEqual(drawn['exploration_log'][-1]['electron_rearrangement'], redraw[1]['electron_rearrangement'])
        self.assertEqual(drawn['n'], 2)
        self.assertEqual(r['electron_rearrangement']['changes']['notation_only'],
                         [dict(atoms=[2, 3], electronic_state='unknown')])
        mol, = [m for m in r['after']['molecules'] if m.get('electronic_state')]
        self.assertEqual(mol['electronic_state'], 'unknown')
        self.assertEqual(pool_step.rule_graph(mol)['bonds'][0]['order'], 2)
        self.assertIn('unknown', chemistry_drawing.page_reaction_view(r)['after_terms'])
        self.assertNotIn('&#179;', species_svg('O=O', term='unknown'))
        self.assertIn('unassigned', ' '.join(r['step_facts']))
        with self.assertRaises(ValueError):
            reaction_model._side(dict(molecules=[mol]))

    def test_equivalent_inputs_keep_term_and_atom_identity(self):
        from polymer_mechanism_agent.structure_definition import smiles_to_one_species
        for term in ('a1Delta_g', 'X3Sigma_g-', 'unknown'):
            a, problems = smiles_to_one_species('[O:9]=[O:7]', term)
            b, other = smiles_to_one_species('[O:9][O:7]', term)
            self.assertFalse(problems or other)
            self.assertEqual(a, b)
        self.assertEqual(calculations.calculation(dict(smiles='[O:9]=[O:7]', multiplicity=3)),
                         calculations.calculation(dict(smiles='[O][O]', multiplicity=3)))
        for sm in ('OO', 'C=O', '[O-][O]', 'O=O'):
            with self.assertRaises(ValueError):
                calculations.calculation(dict(smiles=sm, multiplicity=1 if sm=='O=O' else 3))

    def test_redraw_is_exact_and_preserves_other_checks(self):
        from polymer_mechanism_agent.electron_rearrangement import check
        for term, elements, charge in [('a1Delta_g','OO',0), ('unknown','CO',0), ('unknown','OO',1)]:
            mol = dict(mol_id='m', electronic_state=term, bonds=[dict(atoms=[1,2],order=2)],
                       atoms=[dict(number=i, element=e) for i,e in enumerate(elements,1)])
            req = dict(bonds=[dict(atoms=[1,2],order=1)],
                       atoms=[dict(atom=i,unpaired_electrons=1,formal_charge=charge) for i in (1,2)])
            problems, *_ = check(SimpleNamespace(molecules=[mol]), {'new_molecules':[mol]}, req)
            self.assertIn('rearrangement_radical_count', [p['code'] for p in problems])


class StabilityTests(unittest.TestCase):
    def test_one_lower_restart_then_reoptimize_and_recheck(self):
        mf = Mock(converged=True, e_tot=-1.)
        mf.stability.side_effect = [('rotated',None,False,None), (None,None,True,None)]
        mf.kernel.side_effect = lambda **kwargs: setattr(mf, 'e_tot', -1.5)
        optimize = Mock(return_value=(SimpleNamespace(base=mf), 'geometry'))
        _, _, audit = stable_solution(optimize, mf, restricted=False, allow_restart=True)
        self.assertEqual(optimize.call_count, 2)
        mf.make_rdm1.assert_called_once_with('rotated', mf.mo_occ)
        self.assertEqual(audit['restart_drop_Eh'], 0.5)

    def test_restart_is_bounded_and_must_lower_energy(self):
        for energy, message in [(-1., 'failed to lower'), (-1.2, 'internally unstable')]:
            mf = Mock(converged=True, e_tot=-1.)
            mf.kernel.side_effect = lambda **kwargs: setattr(mf, 'e_tot', energy)
            mf.stability.return_value = ('mode', None, False, None)
            with self.assertRaisesRegex(RuntimeError, message):
                stable_solution(lambda m: (SimpleNamespace(base=m), None), mf,
                                restricted=False, allow_restart=True)
            mf.kernel.assert_called_once()

    def test_path_or_external_instability_cannot_change_surface(self):
        for internal, external in [(False, True), (True, False)]:
            mf = Mock()
            mf.stability.return_value = (None, None, internal, external)
            with self.assertRaises(RuntimeError):
                stable_solution(lambda m: (SimpleNamespace(base=m), None), mf,
                                restricted=True, allow_restart=False)
            mf.kernel.assert_not_called()

    def test_require_all_endpoint_and_fragment_audits(self):
        stable = dict(internal=True, rks_to_uks=True, restarts=0)
        point = dict(stability=stable)
        result = dict(spin=0, kind='reaction', stationary=point, endpoints=[point, point], fragments=[point])
        calculations.check_stability(result)
        self.assertEqual(result['scf_stability']['points'], 4)
        for key in ('endpoints','fragments'):
            for bad in ({},dict(stable, internal=False),dict(stable, rks_to_uks=False)):
                with self.assertRaises(ValueError):
                    calculations.check_stability(dict(result, **{key:[dict(stability=bad)]}))