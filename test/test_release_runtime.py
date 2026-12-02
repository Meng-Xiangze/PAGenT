"""Real kernel and interruption checks. No live model calls in this suite."""
import json,tempfile,threading,time,unittest
from pathlib import Path
from unittest.mock import patch
from polymer_mechanism_agent import session
from polymer_mechanism_agent.store import read,write,digest
from polymer_mechanism_agent.provider import progress_sink,stop_check,interruptible_call,ModelStopped
from polymer_pathway_ui import server

class Runtime(unittest.TestCase):
 def test_connection_failure_keeps_the_actual_user_request(self):
  with tempfile.TemporaryDirectory() as td:
   with patch('polymer_mechanism_agent.connection.api_settings',side_effect=RuntimeError('Missing saved connection')):
    with self.assertRaisesRegex(RuntimeError,'Missing saved connection'):session.ask('研究PMMA生成MMA，无光无氧。',td)
   saved=read(Path(td)/'session.json')
   self.assertEqual(saved['last_user_text'],'研究PMMA生成MMA，无光无氧。');self.assertEqual(saved['api_calls'],0)
 def test_old_initialization_failure_recovers_persisted_request(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);write(p/'task.json',{'status':'error','stage':'agent'});write(p/'request.json',{'text':'研究PMMA生成MMA，无光无氧。'})
   with patch.object(server,'directory',return_value=p),patch.object(server,'editable'),patch.object(server,'launch',return_value={}) as launch:
    server.resume('saved',{'language':'zh'})
   self.assertEqual(launch.call_args.args[2]['text'],'研究PMMA生成MMA，无光无氧。')
 def args(self,**kw):return {'material':'chain','target_smiles':'C=C(C)C(=O)OC','thermal':True,'photons':0,'reactants':[],'path_count':1,**kw}
 def define(self,td,s,smiles='[*:1]CC(C)(C(=O)OC)[*:2]'):
  session.execute(td,s,'define_material',{'name':'chain','repeat_smiles':smiles,'topology':'linear','description':'','assumptions':[],'clarification':None},'define')
 def test_real_build_confirm_search_replay_same_digest(self):
  with tempfile.TemporaryDirectory() as td:
   s={'require_task_review':True,'last_user_text':'研究一条热路径，直接搜索一条。'}
   self.define(td,s)
   result=session.execute(td,s,'build_search_task',self.args(),'build')
   self.assertEqual(result['task_digest'],s['task_digest']);self.assertEqual(result['task_digest'],digest(read(s['job_path'])))
   from polymer_pathway_ui.common import digest as ui_digest
   self.assertEqual(result['task_digest'],ui_digest(read(s['job_path'])))
   with self.assertRaisesRegex(ValueError,'changed'):
    session.execute(td,s,'search_paths',{'task_digest':'stale-task-digest'},'bad_search')
   result=session.execute(td,s,'search_paths',{'task_digest':result['task_digest'],'authorization_quote':s['last_user_text']},'search')
   if result.get('path_count'):
    check=session.execute(td,s,'inspect_paths',{},'inspect');self.assertEqual(check['verification']['status'],'passed')
    again=session.execute(td,s,'search_paths',{},'reuse');self.assertTrue(again['reused'])
 def test_real_network_preserves_explicit_sources_and_oxygen_state(self):
  from disk_backend.src.mechanism_search import run_job
  from disk_backend.src.mechanism_io import verify_result
  reactants=[{'smiles':'O=O','count':2,'oxygen_term':'a1Delta_g','role':'oxidant'},{'smiles':'[O-][O]','count':1,'role':'reactant'},{'smiles':'[18OH2]','count':3,'role':'solvent'},{'smiles':'CO','count':1,'role':'solvent'},{'smiles':'CN','count':1,'role':'reactant'},{'smiles':'[NH4+].[Cl-]','count':1,'role':'reactant'}]
  with tempfile.TemporaryDirectory() as td:
   s={};self.define(td,s,'[*:1]CC[*:2]');args=self.args(mode='network',depth=1);args.update(material='chain',target_smiles=None,reactants=reactants)
   session.execute(td,s,'build_search_task',args,'build');job=read(s['job_path']);self.assertEqual(job['reactants'],reactants);self.assertTrue(job['conditions']['enable_ionic'])
   job['search']['budget']=8
   result=run_job(job,checkpoint_path=Path(td)/'checkpoint.json.gz')
   self.assertEqual(verify_result(result)['status'],'passed')
   self.assertTrue(any(d.get('term')=='a1Delta_g' for d in result['electronic_states'].values()))
   self.assertTrue(result['input_ledger']);self.assertEqual(result['job']['reactants'],reactants)
 def test_ozone_lewis_form_does_not_enable_ionic(self):
  from rdkit import Chem
  self.assertFalse(session._charge_opens_ionic(Chem.MolFromSmiles('[O-][O+]=O')))
  self.assertFalse(session._charge_opens_ionic(Chem.MolFromSmiles('[C-]#[O+]')))
  self.assertTrue(session._charge_opens_ionic(Chem.MolFromSmiles('[Cl-]')))
  self.assertTrue(session._charge_opens_ionic(Chem.MolFromSmiles('[NH3+]CC(=O)[O-]')))
  with tempfile.TemporaryDirectory() as td:
   ozone=self.args(material=None,target_smiles='C1OOOC1',reactants=[{'smiles':'C=C','count':1,'role':'reactant'},{'smiles':'[O-][O+]=O','count':1,'role':'reactant'}])
   state={};built=session.execute(td,state,'build_search_task',ozone,'ozone')
   self.assertTrue(built['validated'],built);self.assertFalse(built['conditions']['enable_ionic'])
   ion=self.args(reactants=[{'smiles':'[Cl-]','count':1,'role':'explicit_reagent'}])
   state={};self.define(td,state);built=session.execute(td,state,'build_search_task',ion,'ion')
   self.assertTrue(built['validated'],built);self.assertTrue(built['conditions']['enable_ionic'])
 def test_charged_ros_cannot_carry_a_neutral_oxygen_term(self):
  with tempfile.TemporaryDirectory() as td:
   state={}
   self.define(td,state)
   with self.assertRaisesRegex(ValueError,'neutral O2'):
    session.execute(td,state,'build_search_task',self.args(reactants=[{'smiles':'[O-][O]','count':1,'oxygen_term':'X3Sigma_g-','role':'reactant'}]),'build')
 def test_unsupported_reactant_rejected_before_validated_receipt(self):
  with tempfile.TemporaryDirectory() as td:
   state={}
   self.define(td,state)
   with self.assertRaisesRegex(ValueError,'Unsupported'):
    session.execute(td,state,'build_search_task',self.args(reactants=[{'smiles':'[Na+]','count':1,'role':'reactant'}]),'bad')
 def test_cancellation_after_committed_tool_does_not_repeat_effect(self):
  from polymer_mechanism_agent.drawing import save_drawing
  from test_harness_workflow import drawing,initial,response
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);s=initial();s['messages']=[{'role':'user','content':'Confirm'}];save_drawing(s,drawing());write(p/'session.json',s)
   msg=response('define_structure',{'name':'ethanol','mapped_smiles':'CCO','attach':None,'active_atom_maps':None,'assumptions':[]})
   stop=threading.Event();events=[]
   def event(e):
    events.append(e)
    if e['kind']=='tool_end':stop.set();raise ModelStopped('test stop after receipt')
   token=progress_sink.set(event)
   try:
    with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=msg):r=session.ask('',p,stop_requested=stop.is_set)
   finally:progress_sink.reset(token)
   self.assertEqual(r['status'],'paused');saved=read(p/'session.json');self.assertEqual(saved['material_draft']['written_smiles'],'CCO');self.assertEqual(saved['journal']['call1']['status'],'complete');count=len(saved['journal'])
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=response()):session.ask('',p)
   self.assertEqual(len(read(p/'session.json')['journal']),count)
 def test_snapshot_has_one_authoritative_confirmation(self):
  from polymer_mechanism_agent.drawing import save_drawing
  from test_harness_workflow import drawing
  state={};save_drawing(state,drawing());session.confirm_material(state,state['material_draft']['structure_sha256'],source='button')
  packet=session.state_summary(state)
  self.assertTrue(packet['material_draft']['confirmed']);self.assertNotIn('drawing_summary',packet)
  self.assertTrue(state['drawing_summary']['confirmed'])
 def test_partial_periodic_drawing_is_shown_without_forced_second_model_call(self):
  from test_harness_workflow import initial,response
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);write(p/'session.json',initial())
   partial=response('draw',{'action':'canvas','kind':'replace','mapped_smiles':'[*:1]CC[*:2]','mode':'periodic','connections':[],'explanation':'A repeat unit'})
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=partial) as invoke:
    result=session.ask('Draw a linear infinite chain',p)
   self.assertEqual(result['status'],'drawing_working');self.assertNotIn('continuation_connections',result.get('completion_required') or []);self.assertEqual(invoke.call_count,1)
 def test_stop_before_first_model_byte_returns_promptly(self):
  stop=threading.Event();token=stop_check.set(stop.is_set)
  try:
   threading.Timer(.1,stop.set).start();t=time.monotonic()
   with self.assertRaises(ModelStopped):interruptible_call(lambda:time.sleep(2))
   self.assertLess(time.monotonic()-t,1)
  finally:stop_check.reset(token)
 def test_search_stage_resume_is_not_diverted_to_agent(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);(p/'search').mkdir();(p/'search/checkpoint.json.gz').touch();write(p/'session.json',{'search_directory':str(p/'search')});write(p/'task.json',{'status':'paused','action':'ask','stage':'search'})
   with patch.object(server,'directory',return_value=p),patch.object(server,'alive',return_value=False),patch.object(server,'launch',return_value={}) as launch:server.resume('abcdef123456',{})
   self.assertEqual(launch.call_args.args[1],'resume')
if __name__=='__main__':unittest.main(verbosity=2)
