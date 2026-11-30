import unittest
from polymer_pathway_ui.rules import catalog

class RuleDocumentationTests(unittest.TestCase):
 def test_builtin_translations_and_sources(self):
  for r in catalog():
   if not r.get('builtin'):continue
   for language in ('zh','en'):
    for field in ('name','summary','applicability'):self.assertTrue(r['human'][language][field],(r.get('rule_id'),language,field))
   for ref in r.get('references',[]):
    self.assertTrue(ref.get('title'));self.assertTrue(ref.get('authors'));self.assertTrue(ref.get('url'));self.assertTrue(ref.get('support'))
    self.assertNotIn('review_level',ref)
 def test_co_sources_and_separate_steps(self):
  r=next(r for r in catalog() if r.get('rule_id')=='radical.CO_peroxy_addition')
  self.assertEqual(len(r['references']),3)
  self.assertIn('10.1134/S0023158408010011',[ref['doi'] for ref in r['references']])
  self.assertIn('ROO',r['human']['en']['summary'])
  self.assertIn('beta',r['human']['en']['notes'].lower())
 def test_dynamic_templates_are_indexed(self):
  families={r.get('family') for r in catalog()}
  self.assertIn('thermal 6pi electrocyclic',families)
  self.assertIn('Korcek cyclic peroxide concerted fragmentation',families)
 def test_singlet_oxygen_scope(self):
  rows=catalog()
  r=next(r for r in rows if r.get('family')=='singlet O2 diene diradical addition')
  self.assertIn('separately',r['human']['en']['notes'])
  self.assertTrue(any(r.get('family')=='diene peroxide diradical ring closure' for r in rows))
 def test_conditions_are_specific_in_both_languages(self):
  for r in catalog():
   if not r.get('builtin') or r.get('entry_kind')=='module':continue
   for language in ('zh','en'):
    text=r['human'][language]['applicability']
    self.assertGreater(len(text),35,r.get('rule_id'))
    self.assertNotIn('满足局部结构、物料和电子态约束',text)
    self.assertNotIn('Enumerated only when local structure',text)
 def test_neutral_elimination_and_e2_have_distinct_conditions(self):
  rows=catalog()
  e2=next(r for r in rows if r.get('family')=='beta_elimination_e2')
  neutral=next(r for r in rows if r.get('family')=='X-Y pi addition/elimination')
  self.assertNotEqual(e2['documentation_id'],neutral['documentation_id'])
  self.assertIn('base',e2['human']['en']['applicability'])
  self.assertIn('without an additional base',neutral['human']['en']['applicability'])
