"""Workbench session worker. Numerical jobs run in separate processes."""
import os,sys,time,traceback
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

def run(directory,action):
 from polymer_mechanism_agent import session
 from polymer_mechanism_agent.provider import progress_sink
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
  if event['kind']=='model_start':phase('model_waiting',stage='agent')
  elif event['kind']=='model_connected':phase('model_thinking' if event.get('thinking') else 'model_reply')
  elif event['kind']=='model_reasoning':phase('model_thinking')
  elif event['kind']=='model_tool_preparing':phase('model_tool_preparing',tool=event.get('tool'))
  elif event['kind'] in ('model_text','model_reply_preparing'):phase('model_reply')
  elif event['kind']=='calculation_wait':phase('calculation',job_id=event['job'])
  elif event['kind']=='tool_start':phase('tool',tool=event.get('tool'))
  elif event['kind'] in ('tool_end','tool_error'):phase('tool_returned',tool=event.get('tool'))
 activity_spans={};sink_token=progress_sink.set(model_event)
 started=time.time();previous=read(root/'progress.json',{});offset=previous.get('total_elapsed_seconds',0)
 append(root/'trace.jsonl',{'kind':action,'time':started,'expanded':previous.get('expanded'),'elapsed_seconds':offset})
 meta.update(status='running',started=started,error=None);write(root/'task.json',meta)
 def stopped():return (root/'stop.request').exists()
 metadata_only=False
 try:
  if action in ('ask','prepare'):
   from .rules import activated
   state=read(root/'session.json',{})
   pinned_rules=state.get('custom_rules')
   if pinned_rules is None:
    job=read(state['job_path'],{}) if state.get('job_path') else None
    pinned_rules=job.get('custom_rules',[]) if job is not None else activated()
    from pagent_engine.rule_intake import added_rule_snapshot, engine_rules_for_ids
    pinned_rules=[rule for rule in pinned_rules if rule.get('kind') not in ('literature','user')]
    pinned_rules+=engine_rules_for_ids(added_rule_snapshot(state,job))
   phase('model_waiting',stage='agent')
   raw=request.get('text','')
   title_context=None
   if raw.strip():
    title_context={'current_title':conversation_meta(root)['title'],
                   'allow_auto':bool(meta.get('model_title_eligible') and not state.get('last_user_text')
                                     and not read(root/'archive.json',{}).get('title')
                                     and not (root/'conversation_title.json').exists())}
   response=session.ask(raw,root,language=request.get('language'),stop_requested=stopped,
                        custom_rules=pinned_rules,origin=request.get('origin') if action=='ask' or request.get('origin')=='rule_intake' else 'research',
                        title_context=title_context)
  else:raise ValueError('Unknown worker action')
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
