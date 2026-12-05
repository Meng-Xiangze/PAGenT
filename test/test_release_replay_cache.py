import json
"""Search replay, current-turn reuse, and cancellation without a model call."""
import tempfile,threading,unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import session
from polymer_mechanism_agent.store import digest,read,write
from polymer_pathway_ui.common import load_result


class SearchReplayCache(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.api=session.load_kernel()
  cls.data=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')
  cls.verification=cls.api.verify_result(cls.data)
  assert cls.verification['status']=='passed'

 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.directory=self.root/'search';self.directory.mkdir()
  write(self.directory/'job.json',self.data['job'])
  self.state={'job_path':str(self.directory/'job.json'),'search_directory':str(self.directory),
   'intent':{'depth':12,'path_count':1,'stop_mode':'min_paths','timeout_enabled':True},
   'api_calls':0,'journal':{},'messages':[],'limits':{'max_api_calls':3},'language':'zh','question':None}

 def result_on_disk(self):
  target=self.directory/'result.json';write(target,self.data);return target

 def test_search_review_and_inspect_share_verified_result(self):
  target=self.result_on_disk()
  with patch.object(self.api,'verify_result',wraps=self.api.verify_result) as verify:
   result=session.execute(self.root,self.state,'search_paths',{},'search')
   self.assertEqual(result['verification']['status'],'passed');self.assertTrue(result['candidates'])
   self.assertEqual(self.state['inspection']['result_sha256'],digest(read(target)))
   self.assertEqual(read(self.root/'verification.json')['status'],'passed')
   reviewed=session.execute(self.root,self.state,'review_paths',{'selected_ranks':[1],'excluded':[],'report':'Path 1'},'review')
   self.assertTrue(reviewed['review_saved'])
   inspected=session.execute(self.root,self.state,'inspect_paths',{},'inspect')
   self.assertEqual(inspected['verification']['status'],'passed');self.assertEqual(verify.call_count,1)
   changed=read(target);changed['stop_reason']='changed_fixture';write(target,changed)
   session.execute(self.root,self.state,'inspect_paths',{},'inspect_changed')
   self.assertEqual(verify.call_count,2)

 def test_failed_replay_is_not_presented_as_verified(self):
  self.result_on_disk()
  with patch.object(self.api,'verify_result',return_value={'status':'failed'}):
   with self.assertRaisesRegex(ValueError,'failed replay'):
    session.execute(self.root,self.state,'search_paths',{},'search')
  self.assertEqual(read(self.root/'verification.json')['status'],'failed')
  self.assertNotIn('review',self.state)

 def test_stopped_search_commits_partial_receipt_without_replay(self):
  stop=threading.Event();partial={**self.data,'stop_reason':'user_stopped'}
  def run(*args,**kwargs):stop.set();return partial
  def export(result,path,**kwargs):write(path,result)
  ask_text='Continue after the checked route.'
  job=read(self.directory/'job.json');job['search']['depth']=2;write(self.directory/'job.json',job)
  self.state.update(task_digest='fixture',route_check={'task_digest':'fixture','call_id':'initial','accepted_call_id':'initial'})
  call={'role':'assistant','content':'','tool_calls':[{'id':'search1','type':'function','function':{'name':'search','arguments':json.dumps({'scope':'task'})}}]}
  write(self.root/'session.json',self.state)
  with patch.object(self.api,'run_task',side_effect=run),patch.object(self.api,'export_result',side_effect=export),patch.object(self.api,'verify_result') as verify,patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=(call,{})):
   result=session.ask(ask_text,self.root,stop_requested=stop.is_set)
  self.assertEqual(result['status'],'paused');verify.assert_not_called()
  saved=read(self.root/'session.json');receipt=saved['journal']['search1']
  self.assertEqual(receipt['status'],'complete');self.assertEqual(receipt['result']['verification']['status'],'pending')
  self.assertNotIn('inspection',saved);self.assertEqual(read(self.root/'verification.json')['status'],'pending')

 def test_cached_search_in_new_turn_projects_formal_report(self):
  target=self.result_on_disk()
  self.state.update(result_path=str(target),search_summary={'path_count':1},
   inspection={'result_sha256':digest(self.data),'verification':self.verification,'verified_at':1})
  write(self.root/'session.json',self.state)
  call={'role':'assistant','content':'','tool_calls':[{'id':'search1','type':'function','function':{'name':'search','arguments':json.dumps({'scope':'task'})}}]}
  answer={'role':'assistant','content':'Fabricated atom claim'}
  with patch.object(self.api,'verify_result') as verify,patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',side_effect=[(call,{}),(answer,{})]) as invoke:
   result=session.ask('Review the saved search',self.root)
   prompt=json.dumps(invoke.call_args_list[-1].args[2],ensure_ascii=False)
  verify.assert_not_called();self.assertEqual(result['status'],'generation_reviewed')
  saved=read(self.root/'session.json')
  from polymer_mechanism_agent.reporting import pathway_report
  facts=pathway_report(self.data,[1],'zh')
  self.assertEqual(saved['review']['report'],answer['content'])
  self.assertEqual(saved['review']['model_summary'],answer['content'])
  self.assertNotIn(answer['content'],facts)
  self.assertIn('已回放的路径事实',prompt)
  self.assertIn('σ键均裂',prompt)
  self.assertEqual(saved['messages'][-1]['public_content'],saved['review']['report'])


if __name__=='__main__':unittest.main(verbosity=2)
