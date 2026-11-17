"""Regressions from incorrect atom narratives and prepared-task summaries."""
import unittest
from pathlib import Path
from polymer_mechanism_agent import session
from polymer_mechanism_agent.reporting import pathway_report,task_report
from polymer_pathway_ui.common import load_result
from polymer_pathway_ui.server import public_messages

class VerifiedReports(unittest.TestCase):
 def test_distinct_cleavage_and_double_bond_are_reported_from_events(self):
  session.load_kernel()
  result=load_result(Path(__file__).resolve().parents[1]/'examples/PMMA.json.gz')
  report=pathway_report(result,[1],'en')
  self.assertIn('Break $C_{38}—C_{31}$',report)
  self.assertIn('$C_{16}—C_{38}$ bond order 1 → 2',report)
  self.assertNotIn('same repeat',report)
  self.assertNotIn('favourable',report)
 def test_prepared_summary_reports_actual_limits_and_inventory(self):
  job={'conditions':{'allow_thermal':True,'max_photons':0},'search':{'depth':12,'time_budget_seconds':120},'target':{'smiles':'O=C=O'},'constraints':{'ordered':['C=O','[C-]#[O+]']},'reactants':[{'smiles':'O=O','count':2,'oxygen_term':'a1Delta_g'},{'smiles':'[18OH2]','count':2}]}
  for language in ('zh','en'):
   text=task_report(job,language)
   self.assertIn('12',text);self.assertIn('120 s',text);self.assertIn('¹O₂ (a¹Δg)',text);self.assertIn('[18OH2]',text)
   self.assertNotIn('a1Delta_g',text);self.assertNotIn('task_digest',text)
  self.assertIn('allowed',task_report(job,'en'))
  job['reactants']=[{'smiles':'[O-][O]','count':1,'oxygen_term':'X3Sigma_g-'}]
  self.assertNotIn('³O₂',task_report(job,'zh'))
  self.assertIn('[O][O-]',task_report(job,'en'))
 def test_only_persisted_public_text_is_displayed(self):
  msg={'role':'assistant','content':'Wrong raw atom story','public_content':'Actual replayed event report','public_format':2}
  self.assertEqual(public_messages({'messages':[msg]})[0]['content'],'Actual replayed event report')

if __name__=='__main__':unittest.main()
