"""Existing untargeted kernel mode must remain untargeted through the workbench."""
import io,json,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
from polymer_mechanism_agent.session import execute
from polymer_pathway_ui.common import write,read,load_result
from polymer_pathway_ui.worker import run
from polymer_pathway_ui.presentation import view
from polymer_pathway_ui.exporter import bundle,report

class NetworkWorkflow(unittest.TestCase):
 def test_semantic_explore_has_no_missing_target(self):
  s={'last_user_text':'Explore the PE reaction network without a target'}
  a={'action':'explore','material':'PE','target':None,'conditions':'dark oxygen-free thermal','path_count':1,'search_mode':'fixed_depth','requested_depth':1,'timeout_enabled':True,'timeout_seconds':120,'search_change_consent':'none','search_consent_quote':None,'clarification':None}
  result=execute('.',s,'interpret_request',a,'parse');self.assertEqual(result['missing'],[])
 def test_agent_task_builder_keeps_network_mode(self):
  with tempfile.TemporaryDirectory() as td:
   s={}
   execute(td,s,'define_material',{'name':'PE','repeat_smiles':'[*:1]CC[*:2]','topology':'linear','description':'','assumptions':[],'clarification':None},'define')
   a={'mode':'network','material':'PE','target_smiles':None,'target_scope':'molecule','path_count':1,'thermal':True,'photons':0,'oxygen_molecules':0,'depth':1,'stop_mode':'fixed_depth','timeout_enabled':True,'timeout_seconds':120,'via':[],'ordered':[],'assumptions':[]}
   execute(td,s,'build_search_task',a,'build');job=read(s['job_path'])
   self.assertEqual(job['mode'],'network');self.assertNotIn('target',job);self.assertFalse(job['reactants'])
 def test_real_network_worker_and_export_do_not_claim_no_hit(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);job={'mode':'network','polymer':{'id':'test','repeat_smiles':'[*:1]CC[*:2]','minimum_repeats':3},'reactants':[],'conditions':{'allow_thermal':True,'max_photons':0,'enable_ionic':False},'search':{'depth':1,'budget':1,'local':8,'beam':2}}
   directory=root/'search';write(directory/'job.json',job)
   write(root/'task.json',{'id':'abcdef123456','title':'Network test','status':'new','language':'zh'})
   write(root/'session.json',{'job_path':str(directory/'job.json'),'search_directory':str(directory)})
   write(root/'request.json',{})
   with patch('polymer_mechanism_agent.session.ask',side_effect=AssertionError('No target-path review should run')):
    run(root,'search')
   self.assertEqual(read(root/'task.json')['status'],'network_explored')
   result=load_result(directory/'result.json');self.assertFalse(result['paths']);self.assertTrue(result['network']['events'])
   rendered=view(result);self.assertGreater(rendered['network_counts']['events'],0)
   md,document=report(rendered,read(root/'verification.json'),'zh',{})
   self.assertIn('无目标网络展开',document)
   raw=bundle(result,read(root/'verification.json'),[],{'language':'zh','width_mm':85},{})
   with zipfile.ZipFile(io.BytesIO(raw)) as z:
    self.assertIn('tables/network-events.csv',z.namelist())
    handoff=json.loads(z.read('handoff/requests.json'));self.assertTrue(handoff['mixture_states']);self.assertGreater(len(handoff['states']),1)

if __name__=='__main__':unittest.main()
