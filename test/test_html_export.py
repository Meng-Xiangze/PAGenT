"""Offline report contract, using a saved result rather than running a search."""
from collections import Counter
from copy import deepcopy
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from rdkit import Chem
from polymer_pathway_ui import server
from polymer_pathway_ui.common import digest, load_result, write
from polymer_pathway_ui.exporter import readme_text, standalone_html


def handoff(document):
    hit = re.search(r'<script type="application/json" id="pagent-handoff">(.*?)</script>', document, re.S)
    return json.loads(hit[1])


class StandaloneHTMLExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = load_result(Path(__file__).resolve().parents[1] / 'workbench/examples/PMMA.json.gz')

    def test_export_has_exact_mapped_steps_and_both_human_languages(self):
        result = deepcopy(self.result)
        injection = '</script><img src="https://example.invalid/remote.png">'
        result['job']['assumptions'] = [injection]
        document = standalone_html(result, {'status': 'passed'}, {'language': 'both', 'ranks': [1]})
        self.assertIn('<article lang="zh">', document)
        self.assertIn('<article lang="en">', document)
        self.assertIn('机理书写', document)
        self.assertIn('Written mechanism', document)
        self.assertIn('完整物料账', document)
        self.assertIn('Full material ledger', document)
        self.assertIn('<svg ', document)
        self.assertIn('未生成三维几何', document)
        self.assertIn('3D geometries were not generated', document)
        self.assertNotIn(injection, document)
        self.assertNotIn('onclick=', document)
        self.assertNotIn('<script src=', document)
        self.assertEqual(document.count('<script '), 1)
        data = handoff(document)
        self.assertEqual(data['job']['assumptions'], [injection])
        self.assertIn('Assumed conditions', document)
        self.assertIn('假定条件', document)
        self.assertIn('&lt;/script&gt;', document)
        self.assertEqual(data['result_sha256'], digest(result))
        self.assertEqual(data['source_sha256'], result['source_sha256'])
        self.assertEqual(data['input_ledger'], result['input_ledger'])
        self.assertTrue(data['no_calculation_performed'])
        self.assertEqual(len(data['paths']), 1)
        raw_steps = result['paths'][0]['steps']
        exported = data['paths'][0]['steps']
        self.assertEqual([step['index'] - 1 for step in exported],
                         [index for index, edge in enumerate(raw_steps)
                          if edge.get('rule_id') != 'polymer.materialize_real_continuation'])
        for step in exported:
            edge = raw_steps[step['index'] - 1]
            self.assertEqual(step['reactants'], edge['reactant_tokens'])
            self.assertEqual(step['products'], edge['product_tokens'])
            self.assertEqual(step['source_atom_maps'], edge['source_atom_maps'])
            unchanged = Counter(step['unchanged_inventory'])
            self.assertEqual(Counter(step['inventory_before']), unchanged + Counter(step['reactants']))
            self.assertEqual(Counter(step['inventory_after']), unchanged + Counter(step['products']))
            for token in step['reactants'] + step['products']:
                state = data['states'][token]
                self.assertIsNone(state['geometry'])
                self.assertTrue(state['mapped_smiles'])
                self.assertTrue(state['atoms'])
                parser = Chem.SmilesParserParams()
                parser.removeHs = False
                mol = Chem.MolFromSmiles(state['mapped_smiles'], parser)
                self.assertEqual(Counter(atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomicNum()),
                                 Counter(atom['map'] for atom in state['atoms']))

    def test_readme_lists_assumed_conditions(self):
        self.assertNotIn('Assumed conditions:', readme_text({}))
        note = readme_text({'assumptions': ['  Thermal regime includes four-centre HCl elimination.  ', '']})
        self.assertIn('Assumed conditions:\n- Thermal regime includes four-centre HCl elimination.\n', note)

    def test_download_response_and_stale_verification(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            tid = 'abcdef012345'
            folder = base / 'tasks' / tid
            write(folder / 'task.json', {'id': tid})
            write(folder / 'session.json', {})
            with patch.object(server, 'DATA', base), patch.object(server, 'current_result', return_value=self.result):
                write(folder / 'verification.json', {'status': 'passed', 'result_sha256': 'wrong digest'})
                response = server.export(tid, {'format': 'html', 'language': 'en', 'ranks': [1]})
                self.assertEqual(response.media_type, 'text/html')
                self.assertIn('attachment', response.headers['content-disposition'])
                self.assertIn('.html', response.headers['content-disposition'])
                self.assertEqual(handoff(response.body.decode())['verification']['status'], 'pending')
                write(folder / 'verification.json', {'status': 'passed', 'result_sha256': digest(self.result),
                      'paths_replayed': len(self.result['paths'])})
                overview = '先夺氢，再捕获氧。\n<script>mustNotRun()</script>'
                review = {'model_summary': overview, 'summary_language': 'zh',
                          'result_sha256': digest(self.result), 'selected_ranks': [1],
                          'raw_report': 'do not export this legacy draft'}
                write(folder / 'session.json', {'review': review, 'language': 'en'})
                response = server.export(tid, {'format': 'html', 'language': 'en', 'ranks': [1]})
                document = response.body.decode()
                data = handoff(document)
                self.assertEqual(data['verification']['status'], 'passed')
                self.assertIn('<div class="summary-text" lang="zh">先夺氢，再捕获氧。', document)
                self.assertIn('Model-written mechanism interpretation', document)
                self.assertNotIn('<script>mustNotRun()</script>', document)
                self.assertNotIn('do not export this legacy draft', document)
                self.assertEqual(data['model_summary']['model_summary'], overview)
                for stale in ({'result_sha256': 'other result'}, {'selected_ranks': []}):
                    write(folder / 'session.json', {'review': {**review, **stale}})
                    response = server.export(tid, {'format': 'html', 'language': 'en', 'ranks': [1]})
                    self.assertNotIn('model_summary', handoff(response.body.decode()))
                with self.assertRaises(HTTPException) as bad:
                    server.export(tid, {'format': 'html', 'ranks': [True]})
                self.assertEqual(bad.exception.status_code, 422)


if __name__ == '__main__':
    unittest.main()
