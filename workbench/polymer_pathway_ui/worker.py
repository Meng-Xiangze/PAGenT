"""Independent local worker. No remote compute or quantum execution."""
import os,sys,threading,time,traceback
from pathlib import Path
from .common import read,write,append,conversation_meta

def stamp_activity(event, now, spans):
 """Attach recorded start and end times for one model or tool event."""
 event=dict(event)
 kind=event.get('kind')
 turn=event.get('turn')
 if kind=='model_start' and turn:
  spans[turn]={'start':now,'thinking':bool(event.get('thinking'))}
  if event.get('thinking'):spans[turn]['thinking_started']=now
 elif kind=='model_reasoning' and turn in spans:
  spans[turn].setdefault('thinking_started', now)
 elif kind in ('model_reply_preparing','model_text') and turn in spans:
  span=spans[turn]
  span.setdefault('reply_started', now)
  if 'thinking_started' in span:span.setdefault('thinking_ended', now)
 elif kind=='model_tool_preparing' and turn in spans:
  span=spans[turn]
  if 'thinking_started' in span:span.setdefault('thinking_ended', now)
 elif kind in ('model_end','model_complete','model_error','model_interrupted') and turn in spans:
  span=spans.pop(turn)
  if span.get('thinking') or 'thinking_started' in span:
   event['thinking_started']=span.get('thinking_started', span['start'])
   event['thinking_ended']=span.get('thinking_ended', now)
  reply_started=span.get('reply_started')
  if reply_started is None and event.get('text') and not event.get('tools'):reply_started=span['start']
  if reply_started is not None and not event.get('tools'):
   event['reply_started']=reply_started
   event['reply_ended']=now
 elif kind=='tool_start':
  spans['tool:'+str(event.get('call_id'))]=now
 elif kind in ('tool_end','tool_error'):
  started=spans.pop('tool:'+str(event.get('call_id')), None)
  if isinstance(started,(int,float)):
   event['started_at']=started
   event['ended_at']=now
 return event

def task_added_rules(state):
 """Added rules pinned when the task was created, not the live library."""
 from disk_backend.src.rule_intake import added_rule_snapshot, engine_rules_for_ids
 return engine_rules_for_ids(added_rule_snapshot(state or {}))

def prepare_only(state):
 """A drawing save asked to prepare a task and stop before search."""
 started=state.get('turn_started') or 0
 for entry in (state.get('journal') or {}).values():
  if (entry.get('completed_at') or 0)<started:continue
  if entry.get('tool')=='use_drawn_structure' and (entry.get('arguments') or {}).get('after_save')=='prepare':
   return True
 return False

def should_search_now(state,response):
 """A research turn that built a task continues into search without a confirmation click."""
 if not isinstance(response,dict) or not isinstance(state,dict):return False
 from disk_backend.src.material_pool import pool_on
 if pool_on(state).established:return False
 if response.get('metadata_only') or response.get('question') or state.get('question'):return False
 if response.get('status') in ('waiting_user','paused','needs_attention','drawing_working','drawing_proposed','structure_confirmed','error','no_hit','generation_reviewed','network_explored','not_achievable'):
  return False
 if not state.get('task_review_pending') or not state.get('job_path') or state.get('result_path'):return False
 if prepare_only(state):return False
 return True

def run(directory,action):
 from polymer_mechanism_agent import session
 from polymer_mechanism_agent.provider import progress_sink,stop_check
 import mechanism_api as api
 root=Path(directory);meta=read(root/'task.json');request=read(root/'request.json',{})
 def phase(value,stage=None,**extra):
  current=read(root/'phase.json',{})
  if current.get('phase')!=value:current['since']=time.time()
  current.update(phase=value,**extra)
  if stage:current['stage']=stage
  write(root/'phase.json',current)
 def model_event(event):
  if event.get('tool')=='set_conversation_title':return
  if 'tools' in event:event={**event,'tools':[name for name in event['tools'] if name!='set_conversation_title']}
  now=time.time();event=stamp_activity(event,now,activity_spans)
  append(root/'model_events.jsonl',{'time':now,**event})
  if event['kind']=='model_start':phase('model_waiting',stage='review' if read(root/'session.json',{}).get('result_path') else 'agent')
  elif event['kind']=='model_connected':phase('model_thinking' if event.get('thinking') else 'model_reply')
  elif event['kind']=='model_reasoning':phase('model_thinking')
  elif event['kind']=='model_tool_preparing':phase('model_tool_preparing',tool=event.get('tool'))
  elif event['kind'] in ('model_text','model_reply_preparing'):phase('model_reply')
  elif event['kind']=='tool_start':phase('tool',tool=event.get('tool'))
  elif event['kind'] in ('tool_end','tool_error'):phase('tool_returned',tool=event.get('tool'))
 activity_spans={};sink_token=progress_sink.set(model_event)
 started=time.time();previous=read(root/'progress.json',{});offset=previous.get('total_elapsed_seconds',0)
 append(root/'trace.jsonl',{'kind':action,'time':started,'expanded':previous.get('expanded'),'elapsed_seconds':offset})
 meta.update(status='running',started=started,error=None);write(root/'task.json',meta)
 progress_lock=threading.Lock();latest={};stop_beat=threading.Event()
 def progress(p,final=False):
  with progress_lock:
   phase('search',stage='search')
   now=time.time();signature=(p.get('expanded'),p.get('candidate_paths'),p.get('depth'))
   if signature!=latest.get('signature') or 'changed_at' not in latest:latest['changed_at']=now
   latest.update(signature=signature,elapsed_base=p.get('elapsed_seconds') or 0,elapsed_marked=now)
   payload={**p,'time':now,'total_elapsed_seconds':offset+(p.get('elapsed_seconds') or 0),'changed_at':latest['changed_at'],'silent_seconds':max(0,now-latest['changed_at'])}
   if not final:payload['stop_reason']='running'
   latest['payload']=payload
   write(root/'progress.json',payload);append(root/'trace.jsonl',{'kind':'progress',**payload})
 def beat():
  while not stop_beat.wait(2):
   with progress_lock:
    payload,marked,base=latest.get('payload'),latest.get('elapsed_marked'),latest.get('elapsed_base')
    if payload is None or marked is None or base is None:continue
    if read(root/'phase.json',{}).get('phase')!='search':continue
    now=time.time();extra=max(0,now-marked)
    refreshed={**payload,'time':now,'elapsed_seconds':base+extra,'total_elapsed_seconds':offset+base+extra,'changed_at':latest.get('changed_at',now),'silent_seconds':max(0,now-latest.get('changed_at',now)),'heartbeat':True}
    latest['payload']=refreshed
    write(root/'progress.json',refreshed)
 threading.Thread(target=beat,daemon=True).start()
 def stopped():return (root/'stop.request').exists()
 original_run,original_resume=api.run_task,api.resume_task
 def chain(original):
  def wrapped(*a,**kw):
   inner_progress,inner_stop=kw.pop('progress_callback',None),kw.pop('stop_requested',None)
   def report(p):
    if inner_progress:inner_progress(p)
    progress(p)
   def halt():return stopped() or bool(inner_stop and inner_stop())
   token=stop_check.set(stopped) if kw.get('branch_selector') is not None and stop_check.get() is None else None
   try:return original(*a,progress_callback=report,stop_requested=halt,**kw)
   finally:
    if token is not None:stop_check.reset(token)
  return wrapped
 api.run_task,api.resume_task=chain(original_run),chain(original_resume)
 metadata_only=False
 try:
  if action in ('ask','prepare'):
   from .rules import activated
   state=read(root/'session.json',{})
   pinned_rules=state.get('custom_rules')
   if pinned_rules is None:
    job=read(state['job_path'],{}) if state.get('job_path') else None
    pinned_rules=job.get('custom_rules',[]) if job is not None else activated()
   pinned_rules=[rule for rule in pinned_rules if rule.get('kind') not in ('literature','user')]+task_added_rules(state)
   phase('model_waiting',stage='agent')
   raw=request.get('text','')
   title_context=None
   if raw.strip():
    title_context={'current_title':conversation_meta(root)['title'],
                   'allow_auto':bool(meta.get('model_title_eligible') and not state.get('last_user_text')
                                     and not read(root/'archive.json',{}).get('title')
                                     and not (root/'conversation_title.json').exists())}
   response=session.ask(raw,root,language=request.get('language'),require_task_review=True,stop_requested=stopped,
                        custom_rules=pinned_rules,origin=request.get('origin') if action=='ask' or request.get('origin')=='rule_intake' else 'research',
                        title_context=title_context)
   if should_search_now(read(root/'session.json',{}),response) and not stopped():action='search'
  if action in ('search','resume'):
   s=read(root/'session.json');s['task_review_pending']=False
   if request.get('language') in ('zh','en'):s['language']=request['language']
   write(root/'session.json',s)
   phase('search',stage='search')
   search_started=time.time()
   from .common import load_result, save_search_result, stored_result_path
   checkpoint=Path(s['search_directory'])/'checkpoint.json.gz';target=stored_result_path(s['search_directory'])
   changes=request.get('changes',{})
   job=read(s['job_path'])
   selection={}
   if job.get('search',{}).get('strategy')=='goal_directed':
    from polymer_mechanism_agent.goal_selector import make_branch_selector
    selection['branch_selector']=make_branch_selector(goal_text=s.get('search_goal_text'),language=s.get('language') or meta.get('language','zh'))
   if action=='search' and target.exists() and load_result(target).get('stop_reason')!='user_stopped':
    result=load_result(target)
   elif action=='resume' and checkpoint.exists():
    allowed={'depth','budget','beam','family_cap','stop_after_paths'}
    if set(changes)-allowed:raise ValueError('Unsupported continuation change')
    result=api.resume_task(str(checkpoint),storage='memory',**changes,**selection)
   else:result=api.run_task(job,storage='memory',db_path=str(checkpoint),**selection)
   target=save_search_result(result,s['search_directory'])
   final_progress=read(root/'progress.json',{})
   progress({**{k:v for k,v in final_progress.items() if k not in ('time','total_elapsed_seconds')},'elapsed_seconds':time.time()-search_started,'expanded':result['expanded'],'candidate_paths':len(result['paths']),'stop_reason':result['stop_reason']},final=True)
   s['job_path']=str(Path(s['search_directory'])/'job.json');write(s['job_path'],result['job'])
   if s.get('intent'):
    s['intent']['depth']=result['job']['search']['depth']
    if result['job']['search']['stop_after_paths']!=2147483647:s['intent']['path_count']=result['job']['search']['stop_after_paths']
   s['task_digest']=__import__('polymer_mechanism_agent.store',fromlist=['digest']).digest(result['job'])
   s['result_path']=str(target);s['search_summary']={'path_count':len(result['paths']),'stop_reason':result['stop_reason'],'checkpoint_exists':checkpoint.exists(),'result_path':str(target)}
   if result['stop_reason']=='user_stopped':
    s.pop('inspection',None);write(root/'verification.json',{'status':'pending'})
   else:session.verified_paths(root,s,api,load_result(target))
   write(root/'session.json',s)
   if result['stop_reason']=='user_stopped':response={'status':'paused'}
   elif result['job']['mode']=='network':
    reply_language=s.get('language') or meta.get('language','zh')
    response={'status':'network_explored','report':('网络展开已保存。' if reply_language!='en' else 'Reaction network saved.')}
   elif not result['paths']:
    response={'status':'no_hit','stop_reason':result['stop_reason']}
   else:
    # The model reviews the genuine result through the existing read/replay tools.
    phase('review',stage='review')
    response=session.ask('',root,stop_requested=stopped,origin='research')
  elif action not in ('ask','prepare'):raise ValueError('Unknown worker action')
  state=read(root/'session.json',{})
  if response.get('error'):meta['error']=response['error']
  meta.update(status=response['status'],finished=time.time(),result_path=state.get('result_path'),question=state.get('question'))
  if response.get('metadata_only') and request.get('_before_ask'):
   previous=request['_before_ask']
   if previous.get('status')!='new':
    meta.update(previous)
    response['status']=meta['status']
    write(root/'phase.json',request['_before_ask_phase'])
    metadata_only=True
  write(root/'response.json',{**response,'_run_id':meta.get('run_id')})
 except Exception as exc:
  meta.update(status='error',error=str(exc),finished=time.time())
  (root/'worker_error.txt').write_text(traceback.format_exc(),encoding='utf-8')
 finally:
  stop_beat.set()
  api.run_task,api.resume_task=original_run,original_resume
  progress_sink.reset(sink_token)
  if not metadata_only:
   meta['stage']=read(root/'phase.json',{}).get('stage')
   meta['elapsed_seconds']=time.time()-started
  write(root/'task.json',meta)
  append(root/'trace.jsonl',{'kind':meta['status'],'time':time.time(),'elapsed_seconds':offset+time.time()-started})

if __name__=='__main__':
 import psutil
 root=Path(sys.argv[1]);action=sys.argv[2];token=sys.argv[3] if len(sys.argv)>3 else None
 write(root/'worker.json',{'pid':os.getpid(),'created':psutil.Process().create_time(),'action':action,'token':token})
 marker=root/'launch.pending'
 if token and read(marker,{}).get('token')==token:
  try:marker.unlink()
  except FileNotFoundError:pass
 run(root,action)
