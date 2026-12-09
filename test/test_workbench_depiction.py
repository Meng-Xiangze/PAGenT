"""Skeletal display controls do not modify the mapped chemical record."""
import json, re
from math import hypot
from pathlib import Path
import unittest
from xml.etree import ElementTree

from rdkit import Chem
from polymer_pathway_ui.common import load_result
from polymer_pathway_ui.presentation import draw, view
from polymer_pathway_ui.species_svg import depict_coordinates, skeletal_mol


def parse(smiles):
    params = Chem.SmilesParserParams()
    params.removeHs = False
    return Chem.MolFromSmiles(smiles, params)


class Molecule:
    def graph(self, token):
        return '[H:20][C:1]([H:21])([H:22])[C:2]([H:23])([2H:24])[O:3][H:25]'

    def descriptor(self, token):
        return {}


class SharedDepiction(unittest.TestCase):
    def test_only_ordinary_carbon_hydrogens_hide(self):
        molecule = Molecule()
        a = draw(molecule, 'a', {}, clean=True)
        b = draw(molecule, 'a', {}, clean=True, show_h_maps=[23])
        self.assertEqual(set(a['visible_map_ids']), {1, 2, 3, 24, 25})
        self.assertEqual(set(b['visible_map_ids']), {1, 2, 3, 23, 24, 25})
        self.assertEqual(a['mapped_smiles'], b['mapped_smiles'])
        self.assertEqual(set(a['map_ids']), {1, 2, 3, 20, 21, 22, 23, 24, 25})
        self.assertGreater(a['bond_px'], 0)
        ElementTree.fromstring(a['svg'])
        ElementTree.fromstring(b['svg'])

    def test_skeleton_keeps_stereo(self):
        mol = parse('[F:3][C@:1]([H:2])([Cl:4])[Br:5]')
        expected = Chem.MolToSmiles(Chem.RemoveHs(mol))
        self.assertEqual(Chem.MolToSmiles(skeletal_mol(mol)), expected)
        self.assertIn('@', expected)
        self.assertIn(':2]', Chem.MolToSmiles(skeletal_mol(mol, [2])))

    def test_layout_deterministic_with_retained_backbone_sign(self):
        mol = parse('[CH3:1][CH2:2][CH2:3][CH2:4][CH3:5]')
        anchors = {1: (-3., 0.), 5: (3., 0.)}
        results = []
        for _ in range(2):
            depict_coordinates(mol, anchors)
            results.append(tuple((p[0],p[1]) for p in mol.GetConformer().GetPositions()))
        self.assertEqual(*results)
        self.assertLess(results[0][0][0], results[0][-1][0])

    def test_real_pmma_and_verified_pbat_transfer(self):
        fixtures = Path(__file__).resolve().parents[1] / 'workbench' / 'examples'
        pmma = view(load_result(fixtures/'PMMA.json.gz'))['paths'][0]
        r = pmma['steps'][0]['reactants'][0]
        self.assertLessEqual(len(r['visible_map_ids']), len(r['map_ids']) * .55)
        self.assertIn('dashed-continuation', r['svg'])
        pbat = view(load_result(fixtures/'PBAT_AT.json.gz'))['paths'][0]
        transfer = next(s for s in pbat['steps'] if s['rule'] == 'proton_transfer_hetero')
        changed = {m for edit in transfer['edits'] for m in edit['maps']}
        for side in ('reactants', 'products'):
            h = {a.GetAtomMapNum() for d in transfer[side] for a in parse(d['mapped_smiles']).GetAtoms()
                 if a.GetAtomicNum()==1} & changed
            self.assertTrue(h)
            self.assertTrue(h <= {m for d in transfer[side] for m in d['visible_map_ids']})
            for d in transfer[side]:
                ElementTree.fromstring(d['svg'])

    def test_short_hydrocarbon_labels_and_visible_hydrogen(self):
        from polymer_pathway_ui.species_svg import species_svg
        class Fixed:
            def graph(self, token): return token
            def descriptor(self, token): return {}
        species_svg.cache_clear()
        for smiles in ('CC', 'C=C', 'C#C'):
            for svg in (species_svg(smiles), draw(Fixed(),smiles,{},clean=True)['svg']):
                ElementTree.fromstring(svg)
                # RDKit emits labels as linked SVG path groups as well as text.
                self.assertRegex(svg, r"<(?:path|text)\b[^>]*\bclass=['\"]atom-0['\"]")
                self.assertRegex(svg, r"<(?:path|text)\b[^>]*\bclass=['\"]atom-1['\"]")
        d=draw(Fixed(),'[CH2:1]([H:2])[CH3:3]',{},clean=True,show_h_maps=[2])
        self.assertIn('map-hit map-2', d['svg'])
        self.assertEqual(d['visible_map_ids'], [1,2,3])
        self.assertIn('[H:2]', d['mapped_smiles'])
        methyl=draw(Fixed(),'[CH3:1]',{},clean=True)
        cation=draw(Fixed(),'[CH3+:1]',{},clean=True)
        self.assertEqual((methyl['radical_count'],cation['charge']),(1,1))
        self.assertIn('class="radical-dot"', methyl['svg'])
        species_svg.cache_clear()

    def test_formal_charge_signs_are_visible(self):
        class Fixed:
            def graph(self, token): return token
            def descriptor(self, token): return {}
        hydronium = draw(Fixed(), '[OH3+]', {}, clean=True)['svg']
        anion = draw(Fixed(), 'CC(=O)[O-]', {}, clean=True)['svg']
        ElementTree.fromstring(hydronium)
        ElementTree.fromstring(anion)
        sign = re.search(r"<text\b([^>]*)>\s*\+\s*</text>", hydronium)
        self.assertIsNotNone(sign)
        self.assertRegex(sign.group(1), r"font-weight:\s*700")
        self.assertIn('fill:#C62828', sign.group(1))
        size = float(re.search(r"font-size:([0-9.]+)px", sign.group(1)).group(1))
        letters = [float(value) for value in re.findall(r"font-size:([0-9.]+)px", hydronium)]
        self.assertGreaterEqual(size, max(letters))
        methyl = draw(Fixed(), '[CH3+]', {}, clean=True)['svg']
        count = re.search(r"<text\b([^>]*)>\s*3\s*</text>", methyl)
        self.assertIsNotNone(count)
        self.assertIn('font-weight:normal', count.group(1))
        self.assertLess(float(re.search(r"font-size:([0-9.]+)px", count.group(1)).group(1)), size)
        self.assertRegex(anion, r'<path class="formal-charge"[^>]*stroke="#1565C0"')
        self.assertRegex(anion, r"<text\b[^>]*>\s*-\s*</text>")

    def test_chain_end_asterisk_matches_the_radical_dot(self):
        from polymer_pathway_ui.species_svg import enlarge_dummy_asterisks, mol_svg_drawer, prepare_draw_options, species_ket, species_svg
        species_svg.cache_clear()
        svg = species_svg('[*]CC([CH2])C[*]')
        ElementTree.fromstring(svg)
        radius = float(re.search(r'class="radical-dot"[^>]*\br="([0-9.]+)"', svg).group(1))
        glyphs = re.findall(r"<path class='(atom-\d+)' d='([^']*)'\s*fill='([^']+)'", svg, re.S)
        self.assertEqual(len(glyphs), 2)
        centres = []
        for _name, path, fill in glyphs:
            nums = [float(value) for value in re.findall(r'[-+]?\d*\.?\d+', path)]
            xs, ys = nums[0::2], nums[1::2]
            self.assertAlmostEqual(max(max(xs)-min(xs), max(ys)-min(ys)), 2*radius, delta=0.2)
            self.assertEqual(fill, '#191919')
            centres.append(((min(xs)+max(xs))/2, (min(ys)+max(ys))/2))
        ends = []
        for path in re.findall(r"<path class='bond-[^']+' d='([^']+)'", svg):
            nums = [float(value) for value in re.findall(r'[-+]?\d*\.?\d+', path)]
            ends.extend(((nums[0], nums[1]), (nums[-2], nums[-1])))
        for cx, cy in centres:
            self.assertGreaterEqual(min(hypot(x-cx, y-cy) for x, y in ends), radius-0.05)
        bounded = species_svg('[*:1]CC[*:2]', ((1, 'infinite'), (2, 'infinite')))
        ElementTree.fromstring(bounded)
        self.assertIn('dashed-continuation', bounded)
        self.assertNotRegex(bounded, r"class='atom-\d+' d='M")
        ket = json.loads(species_ket('[*]CC([CH2])C[*]'))
        atoms = ket['mol0']['atoms']
        self.assertEqual([atom['label'] for atom in atoms].count('*'), 2)
        self.assertEqual(sum(atom.get('radical') == 2 for atom in atoms), 1)
        self.assertTrue(all(len(atom['location']) == 3 for atom in atoms))
        with self.assertRaises(ValueError):
            species_ket('[N]')
        with self.assertRaises(ValueError):
            species_ket('O=O')
        # The mapped figure drawer uses text asterisks. They scale the same way.
        params_mol = parse('[*]C')
        from polymer_pathway_ui.species_svg import depict_coordinates, skeletal_mol
        drawn = skeletal_mol(params_mol)
        for atom in drawn.GetAtoms():
            atom.SetAtomMapNum(0)
        depict_coordinates(drawn)
        drawer = mol_svg_drawer(240, 140, noFreetype=True)
        options = prepare_draw_options(drawer)
        options.fixedBondLength = 25
        drawer.DrawMolecule(drawn)
        drawer.FinishDrawing()
        text = enlarge_dummy_asterisks(drawer.GetDrawingText(), drawn, drawer)[0]
        ElementTree.fromstring(text)
        self.assertRegex(text, r'<g transform="translate\([^"]*\) scale\(([0-9.]+)\)')
        scale = float(re.search(r'scale\(([0-9.]+)\)', text).group(1))
        self.assertGreater(scale, 1.4)
