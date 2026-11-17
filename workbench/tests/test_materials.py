import tempfile,unittest
from pathlib import Path
from polymer_mechanism_agent.session import execute,tool_definitions

class MaterialDefinition(unittest.TestCase):
 def test_repeat_ports_and_no_search_before_confirmation(self):
  s={};a={'name':'unnamed polyester','repeat_smiles':'[*:1]OCCCC(=O)[*:2]','topology':'linear','description':'three methylene polyester','assumptions':['No stereochemistry assigned'],'clarification':None}
  result=execute('.',s,'define_material',a,'test')
  self.assertEqual(result['status'],'structure_ready');self.assertFalse(s['material_draft']['confirmed']);self.assertTrue(s['material_draft']['preview_context']['open_ports'])
  with self.assertRaisesRegex(ValueError,'Confirm'):execute('.',s,'build_search_task',{},'blocked')
 def test_network_not_guessed(self):
  s={}
  with self.assertRaisesRegex(ValueError,'request_user_decision'):execute('.',s,'define_material',{'name':'network','repeat_smiles':None,'topology':'network','description':'unspecified crosslinks','assumptions':[],'clarification':'Where are the crosslinks?'},'test')
  execute('.',s,'request_user_decision',{'question':'Where are the crosslinks?','options':[],'reason':'Missing topology','proposed_changes':{}},'ask')
  self.assertEqual(s['status'],'waiting_user');self.assertNotIn('material_draft',s)
 def test_confirmed_material_enters_real_task_without_abbreviation(self):
  s={};execute('.',s,'define_material',{'name':'my new ester','repeat_smiles':'[*:1]OCCCC(=O)[*:2]','topology':'linear','description':'new material','assumptions':[],'clarification':None},'define')
  s['material_draft']['confirmed']=True;s['structure_pending']=False
  args={'material':'CUSTOM','target_smiles':'O=C=O','target_scope':'molecule','path_count':1,'thermal':True,'photons':0,'oxygen_molecules':0,'depth':2,'stop_mode':'min_paths','timeout_enabled':True,'timeout_seconds':120,'via':[],'ordered':[],'assumptions':[]}
  with tempfile.TemporaryDirectory() as directory:
   result=execute(directory,s,'build_search_task',args,'build');self.assertEqual(result['structure_source'],'user_confirmed_repeat');self.assertTrue(result['no_reference_intermediate_seeds'])
 def test_two_distinct_ports_required(self):
  with self.assertRaises(ValueError):execute('.',{},'define_material',{'name':'bad','repeat_smiles':'[*:1]CC','topology':'linear','description':'incomplete','assumptions':[],'clarification':None},'test')
 def test_structure_only_has_no_required_reaction_target(self):
  s={'last_user_text':'Just model the material'}
  a={'action':'model_material','material':'new repeat','target':None,'conditions':None,'path_count':2,'search_mode':'min_paths','requested_depth':None,'timeout_enabled':True,'timeout_seconds':120,'search_change_consent':'none','search_consent_quote':None,'clarification':None}
  result=execute('.',s,'interpret_request',a,'test');self.assertEqual(result['missing'],[]);self.assertIsNone(s['question'])

if __name__=='__main__':unittest.main()
