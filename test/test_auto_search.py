"""A built research task searches and reviews in the same run, without a confirmation click."""
import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from polymer_pathway_ui import worker
from polymer_pathway_ui.common import read, write


class AutoSearch(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name)
  write(self.root/'task.json',{'id':'task','title':'PE 光氧化','status':'new','created':1,'language':'zh'})
  write(self.root/'session.json',{'messages':[{'role':'user','content':'研究 PE 光氧化'}],'journal':{},'api_calls':0,'language':'zh'})
  write(self.root/'request.json',{'text':'研究 PE 光氧化','language':'zh'})

 def test_built_task_continues_into_search_then_review(self):
  job={'mode':'paths','search':{'depth':2}}
  def ask(text, root, **kwargs):
   state=read(root/'session.json')
   if not state.get('result_path'):
    state.update(task_review_pending=True, job_path=str(root/'job.json'), search_directory=str(root/'search'),
                 task_digest='built', status='reported', turn_started=1)
    write(root/'job.json', job)
    write(root/'session.json', state)
    return {'status':'reported','report':'任务已准备'}
   self.assertEqual(text,'')
   self.assertEqual(kwargs.get('origin'),'research')
   return {'status':'generation_reviewed','report':'审阅完成'}
  def run_task(job_arg, **kwargs):
   self.assertEqual(job_arg['mode'],'paths')
   return {'job':job_arg,'paths':[{'rank':1}],'expanded':3,'stop_reason':'target_reached'}
  with patch('polymer_mechanism_agent.session.ask', side_effect=ask), \
       patch('mechanism_api.run_task', side_effect=run_task), \
       patch('mechanism_api.resume_task'), \
       patch('polymer_pathway_ui.common.save_search_result', side_effect=lambda result, directory: Path(directory)/'result.json'), \
       patch('polymer_pathway_ui.common.load_result', return_value={'paths':[{'rank':1}],'stop_reason':'target_reached','job':job}), \
       patch('polymer_pathway_ui.common.stored_result_path', side_effect=lambda directory: Path(directory)/'missing.json'), \
       patch('polymer_mechanism_agent.session.verified_paths', return_value={'status':'passed'}):
   worker.run(self.root,'prepare')
  saved=read(self.root/'task.json')
  self.assertEqual(saved['status'],'generation_reviewed')
  self.assertNotEqual(saved['status'],'task_ready')
  self.assertFalse(read(self.root/'session.json').get('task_review_pending'))

 def test_clarification_and_prepare_only_do_not_search(self):
  def waiting(*args, **kwargs):
   return {'status':'waiting_user','question':{'question':'追踪哪种产物？'}}
  with patch('polymer_mechanism_agent.session.ask', side_effect=waiting), \
       patch('mechanism_api.run_task') as run_task:
   worker.run(self.root,'prepare')
  run_task.assert_not_called()
  self.assertEqual(read(self.root/'task.json')['status'],'waiting_user')
  state={'task_review_pending':True,'job_path':'job.json','turn_started':5,
         'journal':{'draw':{'tool':'use_drawn_structure','arguments':{'after_save':'prepare'},'completed_at':6}}}
  self.assertFalse(worker.should_search_now(state,{'status':'reported'}))
  self.assertTrue(worker.should_search_now(
   {'task_review_pending':True,'job_path':'job.json','turn_started':5,'journal':{}},
   {'status':'reported'}))


if __name__=='__main__':
 unittest.main()
