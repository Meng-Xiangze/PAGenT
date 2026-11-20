"""Exercise the real worker resume boundary with a fake model, never the network."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import session
from polymer_mechanism_agent.reporting import pathway_report
from polymer_mechanism_agent.store import digest,read,write
from polymer_pathway_ui import server,worker
from polymer_pathway_ui.common import load_result, stored_result_path


class WorkerVerifiedResume(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.api=session.load_kernel()
  cls.result=load_result((Path(__file__).resolve().parents[1] / 'workbench')/'examples/PMMA.json.gz')

 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.directory=self.root/'search';self.directory.mkdir()
  self.state={'job_path':str(self.directory/'job.json'),'search_directory':str(self.directory),
   'intent':{'depth':12,'path_count':1,'stop_mode':'min_paths','timeout_enabled':True},
   'api_calls':0,'journal':{},'messages':[{'role':'user','content':'Find a PMMA to MMA path'}],
   'limits':{'max_api_calls':3},'language':'zh','question':None,'turn_started':1}
  write(self.directory/'job.json',self.result['job']);write(self.root/'session.json',self.state)
  write(self.root/'task.json',{'status':'paused','language':'zh'});write(self.root/'request.json',{})

 def test_cached_result_replayed_into_context_and_original_model_summary(self):
  target=self.directory/'result.json';write(target,self.result)
  answer={'role':'assistant','content':'Fabricated atom claim'}
  with patch.object(self.api,'verify_result',wraps=self.api.verify_result) as verify,patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=(answer,{})) as invoke:
   worker.run(self.root,'search')
  self.assertEqual(verify.call_count,1);self.assertEqual(invoke.call_count,1)
  self.assertEqual(read(self.root/'task.json')['status'],'generation_reviewed')
  saved=read(self.root/'session.json');self.assertEqual(saved['inspection']['verification']['status'],'passed')
  stored=stored_result_path(self.directory)
  self.assertEqual(saved['inspection']['result_sha256'],digest(load_result(stored)))
  facts=pathway_report(load_result(stored),[1],'zh')
  self.assertEqual(saved['review']['report'],answer['content'])
  self.assertEqual(saved['review']['model_summary'],answer['content'])
  self.assertEqual(saved['review']['summary_language'],'zh')
  self.assertEqual(saved['review']['result_sha256'],digest(load_result(stored)))
  saved['language']='en'
  visible=[m['content'] for m in server.public_messages(saved) if m['role']=='assistant']
  self.assertEqual(visible[-1],answer['content'])
  self.assertEqual(saved['review']['summary_language'],'zh')
  snapshot=invoke.call_args.args[2][-1]['content'];context=json.loads(snapshot[snapshot.index('{'):])
  self.assertEqual(context['已回放的路径事实'],facts)
  self.assertNotIn(answer['content'],facts)

 def test_workbench_search_review_uses_new_ui_language_not_saved_turn(self):
  write(self.root/'request.json',{'language':'en'})
  write(self.directory/'result.json',self.result)
  answer={'role':'assistant','content':'Reviewed.'}
  with patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=(answer,{})) as invoke:
   worker.run(self.root,'search')
  self.assertEqual(read(self.root/'session.json')['language'],'en')
  self.assertIn('Use English',invoke.call_args.args[2][0]['content'])
  self.assertEqual(read(self.root/'task.json')['status'],'generation_reviewed')

 def test_stopped_partial_stays_pending_without_replay_or_model(self):
  partial={**self.result,'stop_reason':'user_stopped'}
  with patch.object(self.api,'run_task',return_value=partial),patch.object(self.api,'verify_result') as verify,patch('polymer_mechanism_agent.provider.invoke') as invoke:
   worker.run(self.root,'search')
  verify.assert_not_called();invoke.assert_not_called()
  self.assertEqual(read(self.root/'task.json')['status'],'paused')
  self.assertEqual(read(self.root/'verification.json')['status'],'pending')
  self.assertNotIn('inspection',read(self.root/'session.json'))

 def test_goal_search_uses_the_saved_request_and_workbench_language(self):
  job=read(self.directory/'job.json')
  job['search']['strategy']='goal_directed'
  write(self.directory/'job.json',job)
  self.state['search_goal_text']='Find free MMA in the dark'
  write(self.root/'session.json',self.state)
  partial={**self.result,'stop_reason':'user_stopped'}
  with patch('polymer_mechanism_agent.goal_selector.make_branch_selector') as selector,patch.object(self.api,'run_task',return_value=partial) as search:
   worker.run(self.root,'search')
  selector.assert_called_once_with(goal_text='Find free MMA in the dark',language='zh')
  self.assertIs(search.call_args.kwargs['branch_selector'],selector.return_value)

 def test_unmatched_or_failed_inspection_is_not_given_to_model(self):
  target=self.directory/'result.json';write(target,self.result)
  self.state.update(result_path=str(target),inspection={'result_sha256':'wrong','verification':{'status':'passed'},'verified_at':1})
  self.assertIsNone(session.model_state(self.state)['已回放的路径事实'])
  self.state['inspection']={'result_sha256':digest(self.result),'verification':{'status':'failed'},'verified_at':1}
  self.assertIsNone(session.model_state(self.state)['已回放的路径事实'])


if __name__=='__main__':unittest.main(verbosity=2)
