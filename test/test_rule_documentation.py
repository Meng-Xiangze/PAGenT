import unittest
from polymer_pathway_ui.rules import catalog

class RuleDocumentationTests(unittest.TestCase):
 def test_builtin_translations_and_sources(self):
  for r in catalog():
   if not r.get('builtin'):continue
   for language in ('zh','en'):
    self.assertTrue(r['human'][language]['name'],(r.get('rule_id'),language))
   if r.get('documentation_id'):
    self.assertTrue(r['scheme'].get('reactants') and r['scheme'].get('products'),r.get('rule_id'))
    self.assertNotIn('structural_edits',r)
   for ref in r.get('references',[]):
    self.assertTrue(ref.get('url'))
    self.assertNotIn('review_level',ref)
 def test_co_sources_and_separate_steps(self):
  r=next(r for r in catalog() if r.get('rule_id')=='radical.CO_peroxy_addition')
  self.assertEqual(r['documentation_id'],'radical.CO_peroxy_addition')
  self.assertIn('ROO',r['scheme']['reactants'])
  self.assertIn('beta',r['human']['en']['notes'].lower())
 def test_dynamic_templates_are_indexed(self):
  families={r.get('family') for r in catalog()}
  self.assertIn('thermal 6pi electrocyclic',families)
  self.assertIn('Korcek cyclic peroxide concerted fragmentation',families)
 def test_singlet_oxygen_scope(self):
  rows=catalog()
  r=next(r for r in rows if r.get('rule_id')=='ros.singlet_O2_diene_diradical_addition')
  self.assertIn('separately',r['human']['en']['notes'])
  self.assertTrue(any(r.get('rule_id')=='ros.diene_peroxide_diradical_ring_closure' for r in rows))
 def test_e2_and_pi_xy_are_distinct_rules(self):
  rows=catalog()
  e2=next(r for r in rows if r.get('rule_id')=='beta_elimination_e2')
  pi_xy=next(r for r in rows if r.get('rule_id')=='concerted.pi_xy_addition_elimination')
  self.assertEqual(e2['documentation_id'],'beta_elimination_e2')
  self.assertEqual(pi_xy['documentation_id'],'concerted.pi_xy_addition_elimination')
