"""State and API contracts for conversational structure/task approval."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException
from polymer_pathway_ui import server
from polymer_pathway_ui.common import read,write,digest
from polymer_mechanism_agent.session import execute,confirm_material,confirm_task

def material(smiles='[*:1]OCCCC(=O)[*:2]'):
 return {'name':'custom polyester','repeat_smiles':smiles,'topology':'linear','description':'Three methylenes between ester oxygen and carbonyl carbon','assumptions':['Linear infinite chain'],'clarification':None}

def intent(action):
 return {'action':action,'material':None,'target':None,'conditions':None,'path_count':1,'search_mode':'min_paths','requested_depth':None,'timeout_enabled':True,'timeout_seconds':120,'search_change_consent':'none','search_consent_quote':None,'clarification':None}

class Workflow(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.s={};execute(self.root,self.s,'define_material',material(),'m1')
 def test_button_confirmation_does_not_require_classifier(self):
  self.s['interpretation_needed']=True
  execute(self.root,self.s,'confirm_material',{'structure_sha256':self.s['material_draft']['structure_sha256']},'confirm')
  self.assertTrue(self.s['material_draft']['confirmed']);self.assertNotIn('job_path',self.s)
 def test_confirmation_has_no_missing_search_fields(self):
  self.s['last_user_text']='This is the structure I meant'
  self.s['research_intent']={'target':'CO2','conditions':'dark oxygen-free pyrolysis'}
  parsed=execute(self.root,self.s,'interpret_request',intent('confirm_material'),'interpret')
  self.assertEqual(parsed['missing'],[]);self.assertIsNone(self.s['question'])
  execute(self.root,self.s,'confirm_material',{'structure_sha256':self.s['material_draft']['structure_sha256']},'confirm')
  self.assertTrue(self.s['material_draft']['confirmed']);self.assertFalse(self.s['structure_pending'])
  self.assertEqual(self.s['research_intent']['target'],'CO2');self.assertNotIn('job_path',self.s)
 def test_old_version_cannot_be_confirmed(self):
  old=self.s['material_draft']['structure_sha256'];execute(self.root,self.s,'define_material',material('[*:1]OCCCCC(=O)[*:2]'),'m2')
  with self.assertRaisesRegex(ValueError,'version'):confirm_material(self.s,old,source='button')
  self.assertFalse(self.s['material_draft']['confirmed']);self.assertEqual(self.s['material_draft']['version'],2)
 def test_revision_preserves_old_result_until_new_search_is_built(self):
  confirm_material(self.s,self.s['material_draft']['structure_sha256'],source='button')
  self.s.update(job_path='old/job.json',result_path='old/result.json',confirmed_task_digest='old')
  execute(self.root,self.s,'define_material',material('[*:1]OCCCCC(=O)[*:2]'),'m2')
  self.assertEqual(self.s['job_path'],'old/job.json');self.assertEqual(self.s['result_path'],'old/result.json')
  self.assertTrue(self.s['material_history'][0]['confirmed'])
 def test_discussion_does_not_require_target_or_build_task(self):
  self.s['last_user_text']='Explain how the repeat units connect'
  parsed=execute(self.root,self.s,'interpret_request',intent('discuss'),'interpret')
  self.assertEqual(parsed['missing'],[])
  self.assertNotIn('job_path',self.s)
 def test_task_confirmation_is_bound_to_current_job(self):
  confirm_material(self.s,self.s['material_draft']['structure_sha256'],source='button')
  job={'target':'one'};path=self.root/'job.json';write(path,job);self.s['job_path']=str(path)
  with self.assertRaisesRegex(ValueError,'changed'):confirm_task(self.s,'wrong',source='button')
  confirm_task(self.s,digest(job),source='button');self.assertFalse(self.s['task_review_pending'])
  write(path,{'target':'different'})
  with self.assertRaisesRegex(ValueError,'changed'):confirm_task(self.s,digest(job),source='button')
 def test_declared_backbone_count_rejects_missing_methylene(self):
  bad=material('[*:1]OCCC(=O)[*:2]');bad['expected_backbone_elements']=['O','C','C','C','C']
  with self.assertRaisesRegex(ValueError,'backbone'):execute(self.root,{},'define_material',bad,'bad')
 def test_report_rejects_protocol_syntax_not_scientific_values(self):
  from polymer_mechanism_agent.session import public_report
  for text in ('no_DFT=true','min_paths=1','radical.sigma_homolysis'):
   self.assertEqual(public_report(text),text)  # Presentation never forces an extra model request.
  self.assertEqual(public_report('C—C均裂，能量粗估 +348 kJ/mol。'), 'C—C均裂。')
  public_report('pH=7，alpha=0.5；来源 https://polymer.example.org/paper。')
 def test_discussion_cannot_change_saved_scientific_intent(self):
  self.s['research_intent']={'material':'custom polyester','target':'CO2','conditions':'dark'}
  a=intent('discuss');a['material']='PMMA';self.s['last_user_text']='How does this differ from PMMA?'
  execute(self.root,self.s,'interpret_request',a,'discussion')
  self.assertEqual(self.s['research_intent']['material'],'custom polyester')
 def test_repeated_confirmation_keeps_original_receipt(self):
  key=self.s['material_draft']['structure_sha256'];confirm_material(self.s,key,source='button')
  count=len(self.s['action_records']);confirm_material(self.s,key,source='model',user_text='another message')
  self.assertEqual(len(self.s['action_records']),count);self.assertEqual(self.s['material_draft']['confirmation']['source'],'button')

class AgentLoop(unittest.TestCase):
 def test_failed_review_is_not_returned_as_success(self):
  from polymer_mechanism_agent.session import ask
  from polymer_pathway_ui.common import load_result
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);write(root/'result.json',result)
   write(root/'session.json',{'api_calls':0,'journal':{},'messages':[{'role':'user','content':'Review existing results'}],'limits':{'max_api_calls':1},'semantic_intent':{'action':'generate'},'result_path':str(root/'result.json'),'search_summary':{'path_count':1},'review':None})
   message={'role':'assistant','content':'','tool_calls':[{'id':'bad_review','type':'function','function':{'name':'review_paths','arguments':json.dumps({'selected_ranks':[2],'excluded':[],'report':'Selected a nonexistent second path'})}}]}
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','model':'test','base_url':'https://api.deepseek.com'},'test-key')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=(message,{})):
    response=ask('',root)
   self.assertEqual(response['status'],'needs_attention')
   self.assertIn('工具连续调用失败',response['error'])
   self.assertIn('error',read(root/'session.json')['journal']['bad_review']['result'])
 def test_request_limit_does_not_permanently_exhaust_conversation(self):
  from polymer_mechanism_agent.session import ask
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);write(root/'session.json',{'api_calls':30,'journal':{},'messages':[{'role':'user','content':'Explain the saved result'}],'limits':{'max_api_calls':1},'semantic_intent':{'action':'discuss'}})
   with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','model':'test','base_url':'https://api.deepseek.com'},'test-key')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=({'role':'assistant','content':'这是一条已保存的候选路径。'},{})):
    response=ask('',root)
   self.assertEqual(response['status'],'reported');self.assertEqual(response['api_calls'],31)

class WorkflowAPI(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.p=self.root/'tasks'/'abcdef123456'
  write(self.p/'task.json',{'id':'abcdef123456','title':'Study','status':'new','created':1})
  s={};execute(self.p,s,'define_material',material(),'m1');write(self.p/'session.json',s)
  patcher=patch.object(server,'DATA',self.root);patcher.start();self.addCleanup(patcher.stop)
 def test_button_and_model_share_state_operation(self):
  current=read(self.p/'session.json')['material_draft']['structure_sha256']
  with patch.object(server,'launch',return_value={'status':'running'}) as launch:
   server.confirm_structure('abcdef123456',{'confirmed':True,'structure_sha256':current})
   launch.assert_not_called()
  s=read(self.p/'session.json');self.assertTrue(s['material_draft']['confirmed'])
  self.assertEqual(s['action_records'][-1]['source'],'button');self.assertFalse(s['structure_pending'])
 def test_stale_button_fails_without_launch(self):
  with patch.object(server,'launch') as launch:
   with self.assertRaises(HTTPException) as exc:server.confirm_structure('abcdef123456',{'confirmed':True,'structure_sha256':'old'})
   self.assertEqual(exc.exception.status_code,409);launch.assert_not_called()
 def test_archive_blocks_confirmation_and_message_validation(self):
  write(self.p/'archive.json',{'archived':True})
  with self.assertRaises(HTTPException):server.confirm_structure('abcdef123456',{})
  for text in ('',None,'x'*12001):
   with self.assertRaises(HTTPException):server.message('abcdef123456',{'text':text})
 def test_ui_state_does_not_hide_pending_structure(self):
  meta=read(self.p/'task.json');meta['status']='reported';write(self.p/'task.json',meta)
  saved=read(self.p/'session.json');saved['structure_pending']=True;write(self.p/'session.json',saved)
  state=server.state(self.p);self.assertEqual(state['status'],'structure_ready');self.assertTrue(state['structure_pending'])
 def test_retry_review_does_not_repeat_saved_search(self):
  checkpoint=self.p/'searches'/'fixture';checkpoint.mkdir(parents=True);(checkpoint/'checkpoint.json.gz').write_bytes(b'fixture existence only')
  s=read(self.p/'session.json');s['search_directory']=str(checkpoint);write(self.p/'session.json',s)
  meta=read(self.p/'task.json');meta.update(status='error',action='search',stage='review');write(self.p/'task.json',meta)
  with patch.object(server,'launch',return_value={}) as launch:
   server.resume('abcdef123456',{'changes':{},'language':'zh'})
   self.assertEqual(launch.call_args.args[1],'ask')
 def test_resume_search_uses_checkpoint_dispatch(self):
  checkpoint=self.p/'searches'/'fixture';checkpoint.mkdir(parents=True);(checkpoint/'checkpoint.json.gz').write_bytes(b'fixture existence only')
  s=read(self.p/'session.json');s['search_directory']=str(checkpoint);write(self.p/'session.json',s)
  meta=read(self.p/'task.json');meta.update(status='paused',action='search',stage='search');write(self.p/'task.json',meta)
  with patch.object(server,'launch',return_value={}) as launch:
   server.resume('abcdef123456',{'changes':{},'language':'zh'})
   self.assertEqual(launch.call_args.args[1],'resume')
 def test_editing_limits_preserves_selector_scope_and_pattern(self):
  from polymer_pathway_ui.common import load_result
  result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz');job=result['job']
  job['constraints']={'via':[{'smarts':'[CX3](=O)O','scope':'polymer_fragment'}],'ordered':[{'smiles':'CO','scope':'molecule'}],'scope':'appearance'}
  saved=server.edit_job('abcdef123456',job)
  self.assertEqual(saved['constraints'],job['constraints'])
  saved['search']['depth']+=1;saved=server.edit_job('abcdef123456',saved)
  self.assertEqual(saved['constraints'],job['constraints'])
 def test_public_transcript_preserves_tool_supplied_reports_and_questions(self):
  s={'messages':[{'role':'user','content':'A'},{'role':'tool','tool_call_id':'q'},{'role':'user','content':'B'},{'role':'tool','tool_call_id':'r'}],'journal':{'q':{'tool':'request_user_decision','result':{'question':'Which target?'}},'r':{'tool':'review_paths','result':{'report':'Saved review','report_format':2}}}}
  messages=server.public_messages(s)
  self.assertEqual([m['content'] for m in messages],['A','Which target?','B','Saved review'])
  self.assertFalse(messages[-1]['legacy'])

if __name__=='__main__':unittest.main()
