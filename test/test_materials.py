import tempfile,unittest
from pathlib import Path
from polymer_mechanism_agent.session import execute,tool_definitions

class MaterialDefinition(unittest.TestCase):
 def test_repeat_ports_define_structure_without_starting_search(self):
  s={};a={'name':'unnamed polyester','repeat_smiles':'[*:1]OCCCC(=O)[*:2]','topology':'linear','description':'three methylene polyester','assumptions':['No stereochemistry assigned'],'clarification':None}
  result=execute('.',s,'define_material',a,'test')
  self.assertEqual(result['status'],'structure_ready');self.assertFalse(s['material_draft']['confirmed']);self.assertTrue(s['material_draft']['preview_context']['open_ports'])
  self.assertFalse(result['requires_confirmation']);self.assertNotIn('job_path',s)
 def test_network_not_guessed(self):
  s={}
  with self.assertRaisesRegex(ValueError,'request_user_decision'):execute('.',s,'define_material',{'name':'network','repeat_smiles':None,'topology':'network','description':'unspecified crosslinks','assumptions':[],'clarification':'Where are the crosslinks?'},'test')
  execute('.',s,'request_user_decision',{'question':'Where are the crosslinks?','options':[],'reason':'Missing topology','proposed_changes':{}},'ask')
  self.assertEqual(s['status'],'waiting_user');self.assertNotIn('material_draft',s)
 def test_defined_material_enters_real_task_without_abbreviation(self):
  s={};execute('.',s,'define_material',{'name':'my new ester','repeat_smiles':'[*:1]OCCCC(=O)[*:2]','topology':'linear','description':'new material','assumptions':[],'clarification':None},'define')
  args={'material':'CUSTOM','target_smiles':'O=C=O','target_scope':'molecule','path_count':1,'thermal':True,'photons':0,'oxygen_molecules':0,'depth':2,'stop_mode':'min_paths','timeout_enabled':True,'timeout_seconds':120,'via':[],'ordered':[],'assumptions':[]}
  with tempfile.TemporaryDirectory() as directory:
   result=execute(directory,s,'build_search_task',args,'build');self.assertEqual(result['structure_source'],'described_repeat');self.assertTrue(result['no_reference_intermediate_seeds'])
 def test_one_port_keeps_written_atoms_and_two_ports_stay_two(self):
  one=execute('.',{},'define_material',{'name':'ended','repeat_smiles':'O[C@@H](C)C(=O)[*:2]','topology':'linear','description':'one continuation','assumptions':[],'clarification':None},'one')
  self.assertEqual(one['status'],'structure_ready')
  self.assertEqual(one['open_port_count'],1)
  self.assertIn('O', one['actual_formula'])
  with self.assertRaises(ValueError):execute('.',{},'define_material',{'name':'bad','repeat_smiles':'CC','topology':'linear','description':'no port','assumptions':[],'clarification':None},'none')
  with self.assertRaises(ValueError):execute('.',{},'define_material',{'name':'bad','repeat_smiles':'[*:1]C([*:2])C[*:3]','topology':'linear','description':'three ports','assumptions':[],'clarification':None},'three')
 def test_structure_only_has_no_required_reaction_target(self):
  s={'last_user_text':'Just model the material'}
  a={'action':'model_material','material':'new repeat','target':None,'conditions':None,'path_count':2,'search_mode':'min_paths','requested_depth':None,'timeout_enabled':True,'timeout_seconds':120,'search_change_consent':'none','search_consent_quote':None,'clarification':None}
  result=execute('.',s,'interpret_request',a,'test');self.assertEqual(result['missing'],[]);self.assertIsNone(s['question'])

if __name__=='__main__':unittest.main()
