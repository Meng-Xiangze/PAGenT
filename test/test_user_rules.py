import unittest,tempfile
from pathlib import Path
from polymer_pathway_ui.rules import test_rule as run_rule_test,catalog
from disk_backend.src.user_rule_specs import validate_rule
import mechanism_api as api

RULE={'id':'user.carbon_sigma_test','version':1,'name':'test carbon sigma homolysis','condition':'thermal','scope':'Software fixture, not a new literature claim','reactant_smarts':['[C:1]-[C:2]'],'bond_edits':[{'labels':[1,2],'before':1,'after':0}],'atom_edits':[{'label':1,'field':'radicals','before':0,'after':1},{'label':2,'field':'radicals','before':0,'after':1}],'references':[{'citation':'Internal software fixture','url':'','status':'user_provided'}],'tests':[{'reactants':['CC'],'expected':'match'},{'reactants':['C=C'],'expected':'no_match'}]}
class UserRules(unittest.TestCase):
 def test_positive_negative_and_common_event_validation(self):self.assertEqual(run_rule_test(RULE)['status'],'passed')
 def test_rule_reaches_search_and_replay(self):
  r=api.run_task({'reactants':['CC'],'target':{'smiles':'[CH3]','scope':'molecule'},'custom_rules':[RULE],'search':{'depth':1,'budget':1,'stop_after_paths':20}})
  self.assertTrue(any(e['rule_id']==RULE['id'] for e in r['network']['events'].values()));self.assertEqual(api.verify_result(r)['status'],'passed')
 def test_no_reference_and_nonlocal_pattern_rejected(self):
  with self.assertRaises(ValueError):validate_rule({**RULE,'references':[]})
  with self.assertRaises(ValueError):validate_rule({**RULE,'reactant_smarts':['[C:1].[C:2]']})
 def test_builtin_catalog_keeps_reference_gaps_explicit(self):
  records=catalog();self.assertTrue(any(r.get('references') for r in records));self.assertTrue(any(r.get('reference_status')=='pending' for r in records))
 def test_polymer_still_has_infinite_ports(self):
  from polymer_pathway_ui.common import load_result
  from polymer_pathway_ui.presentation import view
  r=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz');v=view(r)
  self.assertTrue(v['paths'][0]['initial'][0]['open_ports'])

if __name__=='__main__':unittest.main()
