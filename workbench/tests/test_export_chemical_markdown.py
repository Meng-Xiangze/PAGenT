import unittest

from polymer_pathway_ui.exporter import report


class ChemicalMarkdownTests(unittest.TestCase):
 def test_chemical_fields_are_literal_in_both_languages(self):
  job={'target':{'smarts':'[CX3](=[OX1])[O;+0;H1]','scope':'polymer_fragment'},
       'reactants':[{'smiles':'[OH3+]','count':1}], 'conditions':{}, 'search':{},
       'constraints':{'via':[],'ordered':[]}}
  view={'job':job,'stop_reason':'path_limit','paths':[]}
  for language in ('zh','en'):
   with self.subTest(language=language):
    markdown,document=report(view,{'status':'passed'},language,{})
    self.assertIn('`[CX3](=[OX1])[O;+0;H1]`',markdown)
    self.assertIn('`[OH3+] × 1`',markdown)
    self.assertIn('[CX3](=[OX1])[O;+0;H1]',document)


if __name__=='__main__':unittest.main()
