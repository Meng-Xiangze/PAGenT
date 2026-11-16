"""Independent local worker. No remote compute or quantum execution."""
import sys,time,traceback
from pathlib import Path
from .common import read,write,append

def run(directory,action):
 from polymer_mechanism_agent import session
 import mechanism_api as api
 root=Path(directory);meta=read(root/'task.json');request=read(root/'request.json',{})
 started=time.time();previous=read(root/'progress.json',{});offset=previous.get('total_elapsed_seconds',0)
 append(root/'trace.jsonl',{'kind':action,'time':started,'expanded':previous.get('expanded'),'elapsed_seconds':offset})
 meta.update(status='running',started=started,error=None);write(root/'task.json',meta)
 def progress(p):
  p={**p,'time':time.time(),'total_elapsed_seconds':offset+p['elapsed_seconds']}
  write(root/'progress.json',p);append(root/'trace.jsonl',{'kind':'progress',**p})
 def stopped():return (root/'stop.request').exists()
 original_run,original_resume=api.run_task,api.resume_task
 def observed_run(*a,**kw):return original_run(*a,**kw,progress_callback=progress,stop_requested=stopped)
 def observed_resume(*a,**kw):return original_resume(*a,**kw,progress_callback=progress,stop_requested=stopped)
 api.run_task,api.resume_task=observed_run,observed_resume
 try:
  if action in ('ask','prepare'):
   response=session.ask(request.get('text',''),root,language=request.get('language','zh'),require_task_review=True,stop_requested=stopped)
  elif action in ('search','resume'):
   s=read(root/'session.json');s['task_review_pending']=False
   checkpoint=Path(s['search_directory'])/'checkpoint.json.gz';target=Path(s['search_directory'])/'result.json'
   changes=request.get('changes',{})
   if action=='resume' and checkpoint.exists():
    allowed={'depth','budget','beam','family_cap','stop_after_paths'}
    if set(changes)-allowed:raise ValueError('Unsupported continuation change')
    result=api.resume_task(str(checkpoint),storage='memory',**changes)
   else:result=api.run_task(read(s['job_path']),storage='memory',db_path=str(checkpoint))
   api.export_result(result,str(target),storage='memory')
   final_progress=read(root/'progress.json',{})
   progress({**{k:v for k,v in final_progress.items() if k not in ('time','total_elapsed_seconds')},'elapsed_seconds':time.time()-started,'expanded':result['expanded'],'candidate_paths':len(result['paths']),'stop_reason':result['stop_reason']})
   s['result_path']=str(target);s['search_summary']={'path_count':len(result['paths']),'stop_reason':result['stop_reason'],'checkpoint_exists':checkpoint.exists(),'result_path':str(target)}
   write(root/'verification.json',api.verify_result(result));write(root/'session.json',s)
   if result['stop_reason']=='user_stopped':response={'status':'paused'}
   elif not result['paths']:
    response={'status':'no_hit','stop_reason':result['stop_reason']}
   else:
    # The model reviews the genuine result through the existing read/replay tools.
    response=session.ask('',root,language=meta.get('language','zh'),stop_requested=stopped)
  else:raise ValueError('Unknown worker action')
  state=read(root/'session.json',{})
  if response['status']=='task_ready' and state.get('job_path'):
   from .rules import activated
   job=read(state['job_path']);custom=activated()
   if custom:job['custom_rules']=custom
   write(state['job_path'],job)
  meta.update(status=response['status'],finished=time.time(),result_path=state.get('result_path'),question=state.get('question'))
  write(root/'response.json',response)
 except Exception as exc:
  meta.update(status='error',error=str(exc),finished=time.time())
  (root/'worker_error.txt').write_text(traceback.format_exc(),encoding='utf-8')
 finally:
  meta['elapsed_seconds']=time.time()-started
  write(root/'task.json',meta)
  append(root/'trace.jsonl',{'kind':meta['status'],'time':time.time(),'elapsed_seconds':offset+time.time()-started})

if __name__=='__main__':run(sys.argv[1],sys.argv[2])
