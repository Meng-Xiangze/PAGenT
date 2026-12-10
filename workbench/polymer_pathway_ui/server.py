"""Loopback-only API and prebuilt research workbench."""
import asyncio,logging,threading
from contextlib import asynccontextmanager
from functools import wraps
import argparse,base64,io,json,os,re,shlex,socket,subprocess,sys,tempfile,time,uuid,webbrowser
from pathlib import Path
# Initialize RDKit native modules before concurrent local GET requests.
from rdkit.Chem import rdDepictor, rdMolDescriptors  # noqa: F401
from rdkit.Chem.Draw import rdMolDraw2D  # noqa: F401
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,Response,JSONResponse
from fastapi.staticfiles import StaticFiles
from .common import DATA,ROOT,KERNEL,read,write,rows,load_result,digest,conversation_meta

@asynccontextmanager
async def lifespan(app):
 app.state.stopping=False
 yield
 await stop_workers_on_shutdown()
 app.state.stopping=False


app=FastAPI(title='PAGenT',docs_url=None,redoc_url=None,lifespan=lifespan)
STATIC=Path(__file__).parent/'static'
_operation_lock=threading.RLock()


async def stop_workers_on_shutdown():
 """A normal server exit asks active tasks to save before returning."""
 app.state.stopping=True
 with _operation_lock:
  pending=[p.parent for p in (DATA/'tasks').glob('*/task.json') if alive(p.parent)]
  if pending:print('正在保存运行中的任务，请稍候… / Saving running tasks…',flush=True)
  for p in pending:(p/'stop.request').touch()
 while any(alive(p) for p in pending):await asyncio.sleep(.2)


def serialized(fn):
 @wraps(fn)
 def wrapped(*args,**kwargs):
  with _operation_lock:return fn(*args,**kwargs)
 return wrapped

def editable(p):
 if alive(p):raise HTTPException(409,'Task is running; stop and save before editing')
 if read(p/'archive.json',{}).get('archived'):raise HTTPException(409,'Restore the archived conversation first')

@app.middleware('http')
async def local_only(request:Request,call_next):
 if getattr(app.state,'stopping',False):return JSONResponse({'detail':'Saving running tasks; restart PAGenT when ready.'},status_code=503)
 host=request.headers.get('host','').split(':')[0]
 origin=request.headers.get('origin')
 if host not in ('127.0.0.1','localhost','testserver'):return JSONResponse({'detail':'Local access only'},status_code=403)
 if origin and origin.rstrip('/')!=str(request.base_url).rstrip('/'):return JSONResponse({'detail':'Origin mismatch'},status_code=403)
 return await call_next(request)

def directory(task_id):
 if not re.fullmatch(r'[a-f0-9]{12}',task_id):raise HTTPException(404,'Unknown task')
 p=DATA/'tasks'/task_id
 if not (p/'task.json').exists():raise HTTPException(404,'Unknown task')
 return p

def _same_worker(proc, record):
 """A live worker matches its launch token, or a create_time that JSON may have rounded."""
 import psutil
 try:
  if not proc.is_running() or proc.status()==psutil.STATUS_ZOMBIE:return False
 except psutil.Error:return False
 token=record.get('token')
 if token:
  try:command=proc.cmdline()
  except (psutil.Error,OSError):command=[]
  if token in command:return True
 created=record.get('created')
 if isinstance(created,(int,float)) and not isinstance(created,bool):
  try:started=proc.create_time()
  except psutil.Error:return False
  # worker.json has been observed with a whole-second create_time.
  if abs(started-float(created))<1 or int(started)==int(created):return True
 return False

def alive(p):
 import psutil
 worker=read(p/'worker.json',{})
 try:
  if _same_worker(psutil.Process(worker['pid']), worker):return True
 except (psutil.Error,KeyError,TypeError):pass
 # A launch is claimed before Popen.  This also covers a server crash between
 # creating the child and the child recording its own identity.
 marker=p/'launch.pending'
 try:pending=read(marker,{})
 except (OSError,json.JSONDecodeError):return marker.exists() and time.time()-marker.stat().st_mtime<10
 if not pending:return False
 try:
  owner=psutil.Process(pending['owner_pid'])
  if owner.is_running() and abs(owner.create_time()-pending['owner_created'])<.05:return True
 except (psutil.Error,KeyError,TypeError):pass
 token=pending.get('token')
 if token:
  for process in psutil.process_iter(['cmdline']):
   try:
    command=process.info.get('cmdline') or []
    if token in command and 'polymer_pathway_ui.worker' in command:return True
   except (psutil.Error,TypeError):pass
 return False

def public_messages(s):
 messages=[]
 for sequence,m in enumerate(s.get('messages',[])):
  if m.get('internal') or m.get('ui_action') or m.get('tool_calls') or m.get('engine_redirect'):continue
  content=m.get('public_content',m.get('content')) or '';role=m.get('role');legacy=m.get('public_format')!=2
  if role=='tool':
   entry=s.get('journal',{}).get(m.get('tool_call_id'),{});result=entry.get('result') or {}
   if result.get('error'):continue
   if entry.get('tool')=='review_paths':content=result.get('report','');legacy=result.get('report_format')!=2
   elif entry.get('tool') in ('inspect_structure','inspect_paths') and result.get('reply'):content=result['reply'];legacy=False
   elif entry.get('tool') in ('propose_drawing_edit','resolve_drawn_structure'):content=result.get('explanation') or (result.get('proposal') or {}).get('explanation','');legacy=False
   elif isinstance(result.get('question'),dict):content=result['question'].get('question','');legacy=False
   elif entry.get('tool')=='request_user_decision':content=result.get('question','');legacy=False
   elif entry.get('tool')=='report_infeasible' and result.get('status')=='not_achievable':content=result.get('report') or result.get('reason') or '';legacy=False
   else:continue
   role='assistant'
  if role not in ('user','assistant') or not isinstance(content,str) or not content:continue
  if role=='user' and content.startswith(('Current persisted session snapshot (data): ','Task interpretation is complete.')):continue
  if role=='assistant' and content==(s.get('review') or {}).get('raw_report'):content=s['review']['report']
  row={'role':role,'content':content,'id':f'message-{sequence}','legacy':legacy and role=='assistant',
       'created_at':m.get('created_at') or (entry.get('completed_at') if m.get('role')=='tool' else None)}
  if m.get('activity_turn'):row['activity_turn']=m['activity_turn']
  if m.get('role')=='tool':row['activity_call_id']=m.get('tool_call_id')
  messages.append(row)
 return messages

def public_tool_value(value):
 """Scientific tool input and output. Credentials and filesystem paths stay out of the page."""
 if isinstance(value,dict):
  return {k:public_tool_value(v) for k,v in value.items() if k not in ('api_key','result_path','job_path','search_directory')}
 if isinstance(value,list):return [public_tool_value(v) for v in value]
 if isinstance(value,str) and (value.startswith(('/','\\')) or (len(value)>3 and value[1:3]==':\\')):return '[path]'
 return value

def attach_tool_io(events,journal):
 # Chemical diagrams are chat content. Recover a committed diagram if the worker
 # stopped after writing its journal receipt but before appending the live event.
 journal=journal or {}
 completed={event.get('call_id') for event in events if event.get('kind') in ('tool_end','tool_error')}
 recovered=[]
 for call_id,entry in journal.items():
  time=entry.get('completed_at')
  if (entry.get('tool')=='draw_chemistry' and entry.get('status')=='complete' and call_id not in completed
      and (entry.get('result') or {}).get('chemical_drawing') and not (entry.get('result') or {}).get('withheld_answer')
      and isinstance(time,(int,float)) and time>0):
   recovered.append({'kind':'tool_end','tool':'draw_chemistry','call_id':call_id,'time':time})
 if recovered:events=sorted([*events,*recovered],key=lambda event:event.get('time') or 0)
 out=[];initial=[];mixture=[]
 for event in events:
  event=dict(event);entry=(journal or {}).get(event.get('call_id')) or {}
  name=entry.get('tool') or event.get('tool')
  args=entry.get('arguments') or {}
  if entry.get('arguments') is not None and event.get('arguments') is None:event['arguments']=public_tool_value(args)
  if event.get('kind') in ('tool_end','tool_error'):
   if not isinstance(event.get('started_at'),(int,float)) and isinstance(entry.get('started_at'),(int,float)):event['started_at']=entry['started_at']
   if not isinstance(event.get('ended_at'),(int,float)) and isinstance(entry.get('completed_at'),(int,float)):event['ended_at']=entry['completed_at']
  record=dict(entry.get('result') or {})
  if record.get('withheld_answer'):record.pop('chemical_drawing',None)
  if event.get('kind') in ('tool_end','tool_error') and entry.get('result') is not None:
   from polymer_mechanism_agent.chemistry_drawing import page_chemical_drawing,page_reaction_view
   drawing=record.get('chemical_drawing')
   if isinstance(drawing,dict):
    record={**record,'chemical_drawing':page_chemical_drawing(drawing)}
   if name in ('verify_step','check_steps'):
    view=page_reaction_view(record)
    if view:record={**record,'reaction_view':view}
  if event.get('kind')=='tool_end' and entry.get('result') is not None:
   if name=='build_search_task' and record.get('validated'):
    initial=(record.get('initial_state') or {}).get('species') or [];mixture=initial
   elif name=='search_gap' and record.get('applied_steps'):
    mixture=record.get('state') or []
   if name=='verify_step' and record.get('pool') is not None:
    pass
   elif name=='verify_step':
    if args.get('state_id')=='start':mixture=initial
    # Older receipts stored the whole successive mixtures, but not the exact reacting subset.
    if not record.get('reaction_view'):
     after=[item['smiles'] for item in (record.get('state') or []) if item.get('smiles')] if record.get('status')=='accepted' else args.get('products')
     record={**record,'reaction_view':{'before':[item['smiles'] for item in mixture if item.get('smiles')],
                                      'before_kind':'mixture','after':list(after or [])}}
    if record.get('status')=='accepted':mixture=record.get('state') or []
   event['result']=public_tool_value(record)
  if event.get('kind')=='tool_error':
   if not event.get('error'):event['error']=record.get('error')
   if name=='verify_step' and (record.get('pool') is not None):
    event['result']=public_tool_value(record)
   elif name=='verify_step':
    if args.get('state_id')=='start':mixture=initial
    event['result']={'reaction_view':{'before':[item['smiles'] for item in mixture if item.get('smiles')],
                                     'before_kind':'mixture','after':list(args.get('products') or [])}}
  out.append(event)
 from polymer_mechanism_agent.chemistry_drawing import page_withdrawn_call_ids
 # A step withdrawn in the main loop is no longer an accepted step; drawings are matched only to accepted steps.
 withdrawn=page_withdrawn_call_ids({cid:entry for cid,entry in (journal or {}).items() if not (isinstance(entry,dict) and entry.get('withdrawn'))})
 for event in out:
  if event.get('kind')=='tool_end' and event.get('call_id') in withdrawn:
   result=event.get('result')
   if isinstance(result,dict):
    event['result']={**result,'withdrawn':True}
 # The page's mechanism panel: which accepted step each drawing shows, and which accepted steps a later withdraw undid.
 from polymer_mechanism_agent.chemistry_drawing import page_drawing_step_call_ids
 step_of=page_drawing_step_call_ids({cid:entry for cid,entry in (journal or {}).items() if not (isinstance(entry,dict) and entry.get('withdrawn'))})
 for event in out:
  if event.get('kind')!='tool_end' or not isinstance(event.get('result'),dict):continue
  call_id=event.get('call_id');entry=(journal or {}).get(call_id) or {}
  if call_id in step_of:event['result']={**event['result'],'page_step_call_id':step_of[call_id]}
  if isinstance(entry,dict) and entry.get('withdrawn') and (entry.get('tool') or event.get('tool'))=='verify_step':
   event['result']={**event['result'],'step_withdrawn':True}
 return out

def annotate_job(job):
 if not isinstance(job,dict) or not isinstance(job.get('target'),dict):return job
 target=job['target']
 if target.get('smiles') and not target.get('formula'):
  from polymer_mechanism_agent.session import molecular_formula
  formula=molecular_formula(target.get('smiles'))
  if formula:target['formula']=formula
 return job

def state(p):
 meta=conversation_meta(p);s=read(p/'session.json',{});meta.update(live=alive(p),progress=read(p/'progress.json'),question=s.get('question'),job=read(s.get('job_path','/no-file')) if s.get('job_path') else None,response=read(p/'response.json'),layout=read(p/'layout.json',{}))
 if meta['status']=='running' and not meta['live']:
  receipt=meta['response'] or {}
  meta['status']=receipt.get('status','interrupted') if meta.get('run_id') and receipt.get('_run_id')==meta['run_id'] else 'interrupted'
 meta['checkpoint_exists']=bool(s.get('search_directory') and (Path(s['search_directory'])/'checkpoint.json.gz').exists())
 meta['has_result']=bool(s.get('result_path') and Path(s['result_path']).exists())
 phase_data=read(p/'phase.json',{})
 if meta['status']=='interrupted':meta['stage']=phase_data.get('stage',meta.get('stage'))
 retry=meta['status'] in ('paused','error','interrupted','needs_attention','api_limit_reached')
 saved_job=bool(s.get('job_path') and Path(s['job_path']).exists())
 meta['recovery_action']='search' if retry and meta.get('stage')=='search' and (meta['checkpoint_exists'] or saved_job) else 'review' if retry and meta.get('stage')=='review' and meta['has_result'] else 'agent' if retry else 'search'
 meta['recovery_source']='checkpoint' if meta['checkpoint_exists'] else 'saved_job' if meta.get('stage')=='search' and saved_job else 'result' if meta['has_result'] else 'conversation'
 meta['messages']=public_messages(s)
 meta['phase']=phase_data.get('phase') if meta['live'] else meta['status']
 meta['phase_since']=phase_data.get('since',meta.get('started'));meta['active_tool']=phase_data.get('tool');meta['turn_started']=s.get('turn_started',meta.get('started'))
 meta['stop_requested']=meta['live'] and (p/'stop.request').exists()
 meta['task_review_pending']=bool(s.get('task_review_pending'))
 meta['structure_pending']=bool(s.get('structure_pending'))
 meta['search_summary']=s.get('search_summary');meta['research_report']=(s.get('review') or {}).get('report')
 meta['task_digest']=digest(meta['job']) if meta['job'] else None
 if not meta['live'] and meta['status'] not in ('paused','error','interrupted','needs_attention','api_limit_reached','waiting_user') and s.get('drawing_proposal'):meta['status']='drawing_working' if s['drawing_proposal'].get('pending') else 'drawing_proposed'
 elif not meta['live'] and meta['status'] not in ('paused','error','interrupted','needs_attention','api_limit_reached','waiting_user') and s.get('structure_pending'):meta['status']='structure_ready'
 meta['reply_language']=s.get('language')
 meta['model_events']=attach_tool_io(rows(p/'model_events.jsonl'),s.get('journal'))
 if meta.get('job'):annotate_job(meta['job'])
 meta['material_history']=[{k:d.get(k) for k in ('version','name','repeat_smiles','confirmed','structure_sha256')} for d in s.get('material_history',[])]
 meta['material_draft']=s.get('material_draft')
 meta['drawing_working_document']=s.get('drawing_working_document');meta['drawing_assistance_document']=s.get('drawing_assistance_document');meta['drawing_assistance_issues']=s.get('drawing_assistance_issues',[]);meta['drawing_document']=s.get('drawing_document');meta['drawing_pending']=bool(s.get('drawing_pending'));meta['drawing_proposal']=s.get('drawing_proposal')
 pending=s.get('pending_added_rule')
 if isinstance(pending,dict):
  meta['pending_added_rule']={key:pending.get(key) for key in ('id','kind','description','citations','validation','template')}
 last_edit=next((item for item in reversed(s.get('drawing_edit_history',[])) if item.get('applied') and not item.get('undone')),None)
 meta['can_undo_drawing']=bool(last_edit and last_edit.get('previous_document') is not None and last_edit.get('document')==s.get('drawing_working_document'))
 if s.get('material_draft') and not s.get('drawing_pending'):
  try:meta['material_preview']=material_preview(p,s['material_draft'])
  except Exception as exc:
   # The preview is optional; polling must still return status and messages.
   logging.getLogger(__name__).debug('Material preview unavailable (%s)',type(exc).__name__)
 return meta

def material_preview(p,draft):
 from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles
 from .presentation import draw,RENDERER_SHA256
 cache=p/'material_preview.json';structure=draft.get('structure_sha256')
 try:cached=read(cache,{}) or {}
 except (OSError,ValueError):cached={}
 if structure and isinstance(cached,dict) and cached.get('structure_sha256')==structure and cached.get('renderer_sha256')==RENDERER_SHA256 and isinstance(cached.get('drawings'),list):
  return cached['drawings']
 inputs=draft.get('model_inputs')
 if not inputs:
  inputs={'polymer':{'id':draft['name'],'repeat_smiles':draft['repeat_smiles'],'minimum_repeats':3}}
 job=normalize_job({'mode':'network','reactants':[],**inputs});network=_make_network(job);tokens,_=_source_roles(job,network)
 drawings=[draw(network,token,{},compact=False) for token in tokens]
 if structure:
  try:write(cache,{'structure_sha256':structure,'renderer_sha256':RENDERER_SHA256,'drawings':drawings})
  except (OSError,ValueError):pass  # A cache failure must not hide a rendered preview.
 return drawings

def finish_structure_action(p,status,receipt):
 # Button receipts are local state changes, never a new model turn.
 meta=read(p/'task.json');meta.update(status=status,error=None,finished=time.time());write(p/'task.json',meta)
 write(p/'response.json',{'status':status,'receipt':receipt})
 return {'status':status,'receipt':receipt}

@app.post('/api/tasks/{task_id}/structure/confirm')
@serialized
def confirm_structure(task_id:str,body:dict):
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 from polymer_mechanism_agent.session import confirm_material
 try:receipt=confirm_material(s,body.get('structure_sha256'),source='button')
 except ValueError as exc:raise HTTPException(409,str(exc))
 s['question']=None;s['pending_question']=None;s['interpretation_needed']=False
 s['semantic_intent']={**(s.get('semantic_intent') or {}),'action':'confirm_material'}
 write(p/'session.json',s)
 return finish_structure_action(p,'structure_confirmed',receipt)

@serialized
def launch(p,action,request):
 import psutil
 if getattr(app.state,'stopping',False):raise HTTPException(503,'PAGenT is saving and stopping')
 if read(p/'archive.json',{}).get('archived'):raise HTTPException(409,'Restore the archived conversation first')
 marker=p/'launch.pending'
 if marker.exists() and not alive(p):
  try:marker.unlink()
  except FileNotFoundError:pass
 token=uuid.uuid4().hex
 try:
  fd=os.open(marker,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 except FileExistsError:raise HTTPException(409,'Task is already running')
 spawned=False;meta=None
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as stream:
   json.dump({'owner_pid':os.getpid(),'owner_created':psutil.Process().create_time(),'token':token},stream)
  worker=read(p/'worker.json',{})
  try:
   old=psutil.Process(worker['pid'])
   if _same_worker(old, worker):raise HTTPException(409,'Task is already running')
  except (psutil.Error,KeyError,TypeError):pass
  if (p/'stop.request').exists():(p/'stop.request').unlink()
  stage='agent' if action in ('ask','prepare') else 'search'
  meta=read(p/'task.json')
  if action=='ask' and request.get('text'):
   previous={k:meta[k] for k in ('status','stage','action','interaction','error','started','finished','elapsed_seconds') if k in meta}
   if previous.get('status')=='running':
    last_response=read(p/'response.json',{})
    previous['status']=last_response.get('status','interrupted') if last_response.get('_run_id')==meta.get('run_id') else 'interrupted'
   request={**request,'_before_ask':previous,'_before_ask_phase':read(p/'phase.json',{})}
  write(p/'request.json',request)
  meta.update(status='running',started=time.time(),finished=None,error=None,action=action,stage=stage,run_id=token,interaction=request.get('origin','research'),language=request.get('language',meta.get('language','zh')));write(p/'task.json',meta)
  write(p/'phase.json',{'phase':'model_waiting' if stage=='agent' else 'search','since':meta['started'],'stage':stage})
  if stage=='search' and (p/'progress.json').exists():
   progress=read(p/'progress.json');progress['stop_reason']='running';write(p/'progress.json',progress)
  env=os.environ.copy();env['POLYMER_UI_DATA']=str(DATA);env['PYTHONPATH']=str(Path(__file__).parents[1])+os.pathsep+str(ROOT/'mechanism_agent')+os.pathsep+str(KERNEL)+os.pathsep+env.get('PYTHONPATH','')
  flags={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {'start_new_session':True}
  with (p/'worker.log').open('ab') as out:
   proc=subprocess.Popen([sys.executable,'-m','polymer_pathway_ui.worker',str(p),action,token],env=env,stdout=out,stderr=out,**flags)
  spawned=True
  deadline=time.monotonic()+10
  while marker.exists() and proc.poll() is None and time.monotonic()<deadline:time.sleep(.05)
  if marker.exists():
   if proc.poll() is None:
    proc.terminate();proc.wait(timeout=5)
   marker.unlink(missing_ok=True)
   meta.update(status='error',error='Worker could not start. Check worker.log.',finished=time.time());write(p/'task.json',meta)
   raise HTTPException(500,'Worker could not start. Check the task log.')
  return {'id':meta['id'],'status':'running'}
 except Exception:
  if not spawned:
   try:marker.unlink()
   except FileNotFoundError:pass
   if meta is not None:
    meta.update(status='error',error='Worker could not start. Check worker.log.',finished=time.time());write(p/'task.json',meta)
  raise

@app.get('/api/tasks')
def tasks(brief:bool=False):
 if brief:
  result=[]
  for p in sorted((DATA/'tasks').glob('*/task.json'),key=lambda p:p.stat().st_mtime,reverse=True):
   meta=conversation_meta(p.parent);meta['live']=alive(p.parent)
   if meta['status']=='running' and not meta['live']:
    receipt=read(p.parent/'response.json',{})
    meta['status']=receipt.get('status','interrupted') if meta.get('run_id') and receipt.get('_run_id')==meta['run_id'] else 'interrupted'
   result.append(meta)
  return result
 return [state(p.parent) for p in sorted((DATA/'tasks').glob('*/task.json'),key=lambda p:p.stat().st_mtime,reverse=True)]

@app.get('/api/rules')
def rules():
 from .rules import catalog
 return catalog()

@app.post('/api/rules/draft')
def draft_rule(body:dict):
 from .rules import ai_draft
 if not body.get('description'):raise HTTPException(422,'Describe the elementary process')
 if not body.get('references'):return {'clarification':'请提供参考文献、DOI或来源链接。 / Please supply a reference, DOI or source URL.'}
 try:return ai_draft(body['description'],body['references'])
 except Exception as exc:raise HTTPException(422,str(exc))

@app.post('/api/rules/save')
def save_rule(body:dict):
 from .rules import save_draft
 try:return save_draft(body)
 except Exception as exc:raise HTTPException(422,str(exc))

@app.post('/api/rules/{rule_id}/activate')
def activate_rule(rule_id:str,body:dict):
 from .rules import test_rule
 if not re.fullmatch(r'user\.[a-zA-Z0-9_]+',rule_id) or body.get('confirmed') is not True:raise HTTPException(422,'Confirm a saved user rule')
 path=DATA/'rules'/(rule_id+'.json');rule=read(path)
 if not rule:raise HTTPException(404)
 if body.get('version')!=rule['version']:raise HTTPException(409,'Rule changed; review the latest version before changing activation')
 if body.get('enabled',True):
  result=test_rule(rule)
  if result['status']!='passed':raise HTTPException(422,result)
  rule['validation']=result;rule['status']='enabled'
 else:rule['status']='draft'
 write(path,rule);return rule

@app.get('/api/expert-notes')
def get_expert_notes():
 from . import expert_notes
 return expert_notes.load()

@app.put('/api/expert-notes')
def put_expert_notes(body:dict):
 from . import expert_notes
 try:return expert_notes.save(body)
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/expert-notes/chat/start')
def expert_notes_chat_start(body:dict):
 from . import expert_notes
 return expert_notes.start_chat(body)

@app.get('/api/expert-notes/chat/{turn_id}')
def expert_notes_chat_poll(turn_id:str,start:int=0):
 from . import expert_notes
 out=expert_notes.poll_chat(turn_id,start)
 if out is None:raise HTTPException(404,'Unknown notes turn')
 return out

@app.post('/api/expert-notes/chat')
def expert_notes_chat(body:dict):
 from . import expert_notes
 try:return expert_notes.chat(body)
 except Exception as exc:raise HTTPException(502,'%s: %s'%(type(exc).__name__,str(exc)[:200]))

@app.post('/api/structures/assist')
@serialized
def assist_structure(body:dict):
 from polymer_mechanism_agent.drawing import stage_assistance
 text=body.get('text','')
 if not isinstance(text,str) or not text.strip() or len(text)>12000:raise HTTPException(422,'Describe how PAGenT should help with the drawing')
 if body.get('task_id'):
  p=directory(body['task_id']);editable(p);s=read(p/'session.json',{})
 else:
  task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id
  s={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready','limits':{}}
  if isinstance(body.get('research_text'),str) and body['research_text'].strip():s['messages'].append({'role':'user','content':body['research_text'][:12000]})
  write(p/'task.json',{'id':task_id,'title':text[:90] or body.get('drawing_document',{}).get('name') or ('结构研究' if body.get('language','zh')=='zh' else 'Structure study'),'language':body.get('language','zh'),'status':'new','created':time.time(),'model_title_eligible':True})
 try:stage_assistance(s,body['document'])
 except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))
 write(p/'session.json',s)
 return launch(p,'ask',{'text':text,'language':body.get('language','zh'),'origin':'drawing'})

@app.post('/api/tasks/{task_id}/drawing/adopt')
@serialized
def adopt_drawing(task_id:str,body:dict):
 from polymer_mechanism_agent.drawing import adopt_proposal
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 try:receipt=adopt_proposal(s,body.get('proposal_sha256'),body.get('document'))
 except ValueError as exc:raise HTTPException(409,str(exc))
 s['question']=None;write(p/'session.json',s)
 finish_structure_action(p,receipt['status'],receipt)
 return {'receipt':receipt,'document':receipt['document']}

@app.post('/api/tasks/{task_id}/drawing/reject')
@serialized
def reject_drawing(task_id:str,body:dict):
 from polymer_mechanism_agent.drawing import reject_proposal
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 try:receipt=reject_proposal(s,body.get('proposal_sha256'))
 except ValueError as exc:raise HTTPException(409,str(exc))
 write(p/'session.json',s)
 finish_structure_action(p,'structure_confirmed' if (s.get('material_draft') or {}).get('confirmed') else 'drawing_working',receipt)
 return receipt


@app.post('/api/tasks/{task_id}/drawing/undo')
@serialized
def undo_drawing(task_id:str,body:dict):
 from polymer_mechanism_agent.drawing import undo_applied_edit
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 try:receipt=undo_applied_edit(s,body.get('document'))
 except ValueError as exc:raise HTTPException(409,str(exc))
 write(p/'session.json',s)
 finish_structure_action(p,receipt['status'],receipt)
 return {'receipt':receipt,'document':receipt['document']}

@app.get('/api/structures/species.svg')
def draw_species(smiles:str,boundaries:str='',term:str=''):
 from .species_svg import species_svg
 try:
  if len(boundaries)>2400:raise ValueError('Invalid boundary map')
  flags=json.loads(boundaries) if boundaries else []
  if not isinstance(flags,list) or len(flags)>200 or any(
   not isinstance(item,list) or len(item)!=2 or type(item[0]) is not int or not 1<=item[0]<=200
   or item[1] not in ('finite','infinite') for item in flags):raise ValueError('Invalid boundary map')
  if len({i for i,_ in flags})!=len(flags):raise ValueError('Duplicate boundary map')
  svg=species_svg(smiles,tuple(sorted(tuple(item) for item in flags)),term if term in ('X3Sigma_g-','a1Delta_g','b1Sigma_g+') else '')
 except (ValueError,RuntimeError) as exc:raise HTTPException(422,'No 2D depiction available for this structure') from exc
 return Response(svg,media_type='image/svg+xml',headers={'Cache-Control':'private, max-age=3600'})


@app.get('/api/structures/species.ket')
def species_viewer(smiles:str):
 from .species_svg import species_ket
 try:ket=species_ket(smiles)
 except (ValueError,RuntimeError) as exc:raise HTTPException(422,'This structure cannot be opened in the viewer') from exc
 return Response(ket,media_type='application/json',headers={'Cache-Control':'private, max-age=3600'})


@app.post('/api/structures/preview')
def preview_structure(body:dict):
 from polymer_mechanism_agent.drawing import prepare_document
 try:return prepare_document(body)
 except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))


def stage_conversation_sketch(s,document):
 from polymer_mechanism_agent.drawing import prepare_document,stage_assistance,validate_draft_shape
 validate_draft_shape(document)
 try:
  prepared=prepare_document(document)
  issues=[{'kind':'incomplete','detail':item} for item in prepared['pending']]
 except (ValueError,TypeError,KeyError) as exc:
  issues=[{'kind':'validation','detail':str(exc)}]
 if not issues:return None
 s.pop('drawing_proposal',None)
 stage_assistance(s,document)
 s['drawing_assistance_issues']=issues
 return {'saved_draft':True,'issues':issues}


@app.put('/api/tasks/{task_id}/drawing')
@serialized
def save_structure_drawing(task_id:str,body:dict):
 from polymer_mechanism_agent.drawing import save_drawing
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 try:
  staged=stage_conversation_sketch(s,body['document'])
  if staged:
   write(p/'session.json',s)
   return finish_structure_action(p,'drawing_saved',staged)
  receipt=save_drawing(s,body['document'])
 except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))
 s['question']=None;s['pending_question']=None
 write(p/'session.json',s)
 return finish_structure_action(p,'needs_connectivity' if s.get('drawing_pending') else 'drawing_saved',receipt)


def model_connection_issue():
 # Only resolve validated local configuration. Do not call the provider.
 from polymer_mechanism_agent.connection import api_settings
 try:api_settings()
 except RuntimeError as exc:
  if str(exc).startswith('Missing DeepSeek API key.'):return 'pagent_model_key_missing'
  return 'pagent_model_config_unreadable'
 except (OSError,ValueError,TypeError,KeyError):
  return 'pagent_model_config_unreadable'
 return None

@app.post('/api/tasks')
def create(body:dict):
 raw_text=body.get('text','')
 if not isinstance(raw_text,str):raise HTTPException(422,'Provide a research request')
 text=raw_text.strip()
 if (not text and not body.get('drawing_document')) or len(text)>12000:raise HTTPException(422,'Provide a research request or a drawn structure')
 if text:
  issue=model_connection_issue()
  if issue:raise HTTPException(428,issue)
 drawing_state=None
 staged=None
 if body.get('drawing_document'):
  from polymer_mechanism_agent.drawing import save_drawing
  drawing_state={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],'question':None,'status':'ready','limits':{}}
  try:
   staged=stage_conversation_sketch(drawing_state,body['drawing_document'])
   if not staged:
    # The attached drawing is context the model reads; the research structure is recorded only by define_structure.
    save_drawing(drawing_state,body['drawing_document'])
  except (ValueError,TypeError,KeyError) as exc:raise HTTPException(422,str(exc))
 task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id
 if drawing_state:write(p/'session.json',drawing_state)
 write(p/'task.json',{'id':task_id,'title':text[:90] or body.get('drawing_document',{}).get('name') or ('结构研究' if body.get('language','zh')=='zh' else 'Structure study'),'language':body.get('language','zh'),'status':'new','created':time.time(),'model_title_eligible':body.get('origin')!='rule_intake','purpose':'rule_intake' if body.get('origin')=='rule_intake' else 'research'})
 if not text:return {'id':task_id,**finish_structure_action(p,'drawing_saved',staged or {'saved':True})}
 return launch(p,'prepare',body)

@app.get('/api/added-rules')
def list_added_rules():
 from disk_backend.src.rule_intake import load_records
 return load_records()

@app.post('/api/added-rules')
@serialized
def create_added_rule(body:dict):
 from disk_backend.src.rule_intake import assess, store_record
 mode=body.get('kind') if body.get('kind') in ('literature','user') else 'auto'
 result=assess(body, mode)
 if not result['ok']:raise HTTPException(422,{'errors':result['errors'],'warnings':result.get('warnings') or []})
 try:return store_record(result['record'])
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/added-rules/{rule_id}/enabled')
@serialized
def enable_added_rule(rule_id:str, body:dict):
 from disk_backend.src.rule_intake import set_enabled
 try:return set_enabled(rule_id, body.get('enabled'))
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/added-rules/{rule_id}/delete')
@serialized
def delete_added_rule(rule_id:str, body:dict):
 if body.get('confirmed') is not True:raise HTTPException(422,'Confirm deletion before removing an added rule')
 from disk_backend.src.rule_intake import delete_record
 try:return delete_record(rule_id)
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/tasks/{task_id}/added-rule/confirm')
@serialized
def confirm_added_rule(task_id:str, body:dict):
 p=directory(task_id);s=read(p/'session.json',{})
 record=s.get('pending_added_rule')
 if not isinstance(record, dict):raise HTTPException(409,'No checked rule is waiting for confirmation')
 if body.get('discard') is True:
  s.pop('pending_added_rule', None);write(p/'session.json',s)
  return {'discarded':True,'id':record.get('id')}
 if body.get('confirmed') is not True:raise HTTPException(422,'Confirm the checked rule before saving it')
 from disk_backend.src.rule_intake import store_record
 try:saved=store_record(record)
 except ValueError as exc:raise HTTPException(422,str(exc))
 s.pop('pending_added_rule', None);write(p/'session.json',s)
 return saved

@app.get('/api/tasks/{task_id}')
def get_task(task_id:str):return state(directory(task_id))

@app.patch('/api/tasks/{task_id}/archive')
@serialized
def archive_task(task_id:str,body:dict):
 p=directory(task_id);meta=read(p/'archive.json',{})
 if 'title' in body:
  title=body['title']
  if not isinstance(title,str) or not 1<=len(title.strip())<=200:raise HTTPException(422,'Title must contain 1–200 characters')
  meta.update(title=title.strip(),title_updated_at=time.time())
 if 'archived' in body:
  if type(body['archived']) is not bool:raise HTTPException(422,'archived must be a boolean')
  if body['archived'] and alive(p):raise HTTPException(409,'Stop and save the running task before archiving')
  meta.update(archived=body['archived'],archived_at=time.time() if body['archived'] else None)
 write(p/'archive.json',meta)
 return state(p)

@app.delete('/api/tasks/{task_id}')
@serialized
def delete_task(task_id:str):
 import shutil
 p=directory(task_id)
 if alive(p):raise HTTPException(409,'Stop the running task before deleting it' if read(p/'task.json',{}).get('language')=='en' else '请先停止正在运行的任务，再删除')
 shutil.rmtree(p)
 return {'deleted':task_id}

@app.post('/api/tasks/{task_id}/message')
def message(task_id:str,body:dict):
 text=body.get('text')
 if not isinstance(text,str) or not text.strip() or len(text)>12000:raise HTTPException(422,'Provide a message of 1–12000 characters')
 return launch(directory(task_id),'ask',body)

@app.put('/api/tasks/{task_id}/job')
@serialized
def edit_job(task_id:str,body:dict):
 from disk_backend.src.mechanism_search import normalize_job
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 if alive(p) or s.get('result_path'):raise HTTPException(409,'Edit only before search; continue with explicit limits later')
 try:job=normalize_job(body)
 except Exception as exc:raise HTTPException(422,str(exc))
 path=p/'searches'/digest(job)[:16];path.mkdir(parents=True,exist_ok=True);write(path/'job.json',job)
 s.update(job_path=str(path/'job.json'),search_directory=str(path),task_review_pending=True,task_digest=digest(job));write(p/'session.json',s)
 return job

@app.post('/api/tasks/{task_id}/search')
@serialized
def search(task_id:str,body:dict):
 p=directory(task_id)
 editable(p);s=read(p/'session.json',{})
 from polymer_mechanism_agent.session import confirm_task
 try:confirm_task(s,body.get('task_digest'),source='button')
 except ValueError as exc:raise HTTPException(409,str(exc))
 write(p/'session.json',s)
 return launch(p,'search',{'language':body.get('language')})

@app.post('/api/tasks/{task_id}/stop')
@serialized
def stop(task_id:str):
 p=directory(task_id)
 if not alive(p):return {'status':'already_stopped'}
 (p/'stop.request').touch();return {'status':'stop_requested'}

@app.post('/api/tasks/{task_id}/resume')
@serialized
def resume(task_id:str,body:dict):
 p=directory(task_id);editable(p);s=read(p/'session.json',{})
 meta=read(p/'task.json')
 if meta['status']=='running':
  receipt=read(p/'response.json',{})
  meta['status']=receipt.get('status','interrupted') if meta.get('run_id') and receipt.get('_run_id')==meta['run_id'] else 'interrupted'
  meta['stage']=read(p/'phase.json',{}).get('stage',meta.get('stage'))
 previous_text=read(p/'request.json',{}).get('text','')
 resume_text=previous_text if isinstance(previous_text,str) and previous_text!=s.get('last_user_text') else ''
 if not body.get('changes') and meta['status'] in ('paused','error','interrupted','needs_attention','api_limit_reached') and meta.get('stage')!='search':
  return launch(p,'ask',{'text':resume_text,'language':body.get('language','zh')})
 if not s.get('search_directory') or not (Path(s['search_directory'])/'checkpoint.json.gz').exists():
  if meta['status'] in ('paused','error','interrupted','needs_attention','api_limit_reached') and meta.get('stage')=='search' and s.get('job_path') and Path(s['job_path']).exists():return launch(p,'search',{'language':body.get('language')})
  if meta['status'] in ('paused','error','interrupted','needs_attention','api_limit_reached'):return launch(p,'ask',{'text':resume_text,'language':body.get('language','zh')})
  raise HTTPException(409,'No search checkpoint')
 changes=body.get('changes',{})
 if changes and body.get('confirmed') is not True:raise HTTPException(409,'Confirm proposed search limit changes')
 return launch(p,'resume',body)

def current_result(p):
 s=read(p/'session.json',{})
 if not s.get('result_path'):raise HTTPException(409,'No result available')
 return load_result(s['result_path'])

@app.get('/api/tasks/{task_id}/result')
def result_view(task_id:str,maps:bool=False,mono:bool=False,compact:bool=True):
 from .presentation import view,RENDERER_SHA256
 p=directory(task_id);r=current_result(p);cache=p/f'view-{int(maps)}-{int(mono)}-{int(compact)}.json'
 fingerprint=digest({'presentation_version':RENDERER_SHA256,'source':r['source_sha256'],'expanded':r['expanded'],'paths':r['paths']})
 cached=read(cache)
 if cached and cached.get('fingerprint')==fingerprint:v=cached['view']
 else:
  v=view(r,settings={'maps':maps,'mono':mono,'compact':compact});write(cache,{'fingerprint':fingerprint,'view':v})
 v['trace']=rows(p/'trace.jsonl');v['verification']=read(p/'verification.json',{'status':'pending'})
 if v['verification'].get('result_sha256') and v['verification']['result_sha256']!=digest(r):v['verification']={'status':'pending'}
 return v

@app.get('/api/tasks/{task_id}/written-mechanism')
def written_mechanism(task_id:str,rank:int=1,language:str='zh',result_sha256:str=''):
 if language not in ('zh','en') or rank<1:raise HTTPException(422,'Invalid mechanism report selection')
 p=directory(task_id);s=read(p/'session.json',{})
 if not s.get('result_path') or not Path(s['result_path']).is_file():return {'status':'no_path'}
 result=load_result(s['result_path']);paths=result.get('paths') or []
 if not paths or result['job'].get('mode')=='network':return {'status':'no_path'}
 verification=read(p/'verification.json',{})
 fingerprint=digest(result)
 if (verification.get('status')!='passed' or verification.get('result_sha256')!=fingerprint or
     verification.get('paths_replayed')!=len(paths) or (result_sha256 and result_sha256!=fingerprint)):
  return {'status':'not_verified'}
 if rank>len(paths):raise HTTPException(404,'Path not found in the saved result')
 from polymer_mechanism_agent.reporting import matching_model_summary,pathway_report
 stored=matching_model_summary(s.get('review'),fingerprint,rank)
 if stored is not None:
  summary,summary_language=stored
  return {'status':'verified','source':'model_summary','rank':rank,'language':summary_language,
          'result_sha256':fingerprint,'markdown':summary}
 # Legacy results may contain event data but no bound, model-authored summary.
 # Render replay facts in their saved language, not the current viewer locale.
 meta=read(p/'task.json',{})
 saved_language=next((value for value in (s.get('language'),meta.get('language'))
                      if value in ('zh','en')),'zh')
 return {'status':'verified','source':'event_fallback','rank':rank,'language':saved_language,
         'result_sha256':fingerprint,'markdown':pathway_report(result,[rank],saved_language)}

@app.put('/api/tasks/{task_id}/layout')
def layout(task_id:str,body:dict):
 p=directory(task_id);write(p/'layout.json',body);return body

@app.get('/api/examples')
def examples():
 return [{'id':p.stem.split('.')[0],'name':p.stem.split('.')[0]} for p in (Path(__file__).parents[1]/'examples').glob('*.json.gz')]

@app.post('/api/import')
async def import_result(request:Request):
 import gzip,mechanism_api as api
 raw=await request.body()
 if len(raw)>64*1024**2:raise HTTPException(413,'Result exceeds 64 MB')
 try:
  if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
  if len(raw)>256*1024**2:raise ValueError('Expanded result exceeds 256 MB')
  import json;r=json.loads(raw)
  if r.get('schema_version')=='mechanism-job-v1':
   from disk_backend.src.mechanism_search import normalize_job
   j=normalize_job(r);tid=uuid.uuid4().hex[:12];p=DATA/'tasks'/tid;search=p/'searches'/digest(j)[:16];write(search/'job.json',j);write(p/'session.json',{'job_path':str(search/'job.json'),'search_directory':str(search),'messages':[],'journal':{},'api_calls':0,'limits':{},'intent':{},'task_review_pending':True});write(p/'task.json',{'id':tid,'title':'Imported task','created':time.time(),'status':'task_ready','language':'zh'});return {'id':tid}
  verification=historical_verification(r)
 except Exception as exc:raise HTTPException(422,str(exc))
 return save_import(r,verification)

def save_import(r,verification):
 from .common import save_search_result
 task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id;p.mkdir(parents=True)
 target=save_search_result(r,p)
 write(p/'verification.json',{**verification,'result_sha256':digest(load_result(target))});write(p/'session.json',{'result_path':str(target)});write(p/'task.json',{'id':task_id,'title':'Imported · '+str(r['job'].get('id',r['job'].get('target',{}).get('smiles','network'))),'status':'imported','language':'zh','created':time.time(),'historical':True})
 return {'id':task_id}

def historical_verification(r):
 import mechanism_api as api
 try:return api.verify_result(r)
 except ValueError as exc:
  # Retain frozen historical inputs; never silently normalize or certify them.
  from disk_backend.src.mechanism_search import source_manifest
  if r.get('source_sha256')==source_manifest() or str(exc) not in ('Saved result job is not normalized','Saved ordinary-molecule metadata differs from its mapped token'):raise
  return {'status':'historical_version','reason':str(exc),'source_sha256':r.get('source_sha256'),'paths_replayed':None}

@app.post('/api/examples/{example_id}')
def sample(example_id:str):
 import mechanism_api as api
 if not re.fullmatch(r'[a-zA-Z0-9_-]+',example_id):raise HTTPException(404)
 file=Path(__file__).parents[1]/'examples'/(example_id+'.json.gz')
 if not file.exists():raise HTTPException(404)
 r=load_result(file);receipt=save_import(r,historical_verification(r));p=directory(receipt['id']);meta=read(p/'task.json');meta['title']=example_id.replace('_',' · ');write(p/'task.json',meta);return receipt

def editable_model_settings():
 from polymer_mechanism_agent.connection import DEFAULTS,public_settings
 try:c=public_settings()
 except (OSError,ValueError,TypeError):c=DEFAULTS
 return {name:c.get(name,default) for name,default in DEFAULTS.items()}

@app.get('/api/settings')
def settings():
 from polymer_mechanism_agent.connection import settings_path
 c=editable_model_settings();issue=model_connection_issue()
 return {**c,'key_saved':settings_path().with_name('api_key.dpapi').exists() or bool(os.environ.get('DEEPSEEK_API_KEY')),
         'model_ready':issue is None,'model_issue':issue}

@app.put('/api/settings')
def set_settings(body:dict):
 from polymer_mechanism_agent.connection import save
 try:save({**editable_model_settings(),**{k:v for k,v in body.items() if k!='api_key'}},body.get('api_key',''))
 except Exception as exc:raise HTTPException(422,str(exc))
 return settings()

@app.post('/api/settings/test')
def test_model_connection():
 # Explicit, read-only model-list request. This does not test inference, quota,
 # or balance. Never return provider errors that might echo credential data.
 from polymer_mechanism_agent.connection import api_settings
 from openai import OpenAI,APIConnectionError,APITimeoutError,APIStatusError
 try:c,key=api_settings()
 except RuntimeError as exc:
  issue='pagent_model_key_missing' if str(exc).startswith('Missing DeepSeek API key.') else 'pagent_model_config_unreadable'
  raise HTTPException(428,issue) from None
 except (OSError,ValueError,TypeError,KeyError):
  raise HTTPException(428,'pagent_model_config_unreadable') from None
 try:
  with OpenAI(api_key=key,base_url=c['base_url'],timeout=8.0,max_retries=0) as client:
   result=client.models.list()
  return {'model_list_reachable':True,'configured_model_listed':any(m.id==c['model'] for m in result.data)}
 except APITimeoutError:raise HTTPException(504,'pagent_provider_timeout') from None
 except APIConnectionError:raise HTTPException(502,'pagent_provider_network') from None
 except APIStatusError as exc:
  code={401:'pagent_provider_authentication',402:'pagent_provider_balance',429:'pagent_provider_rate_limit'}.get(exc.status_code)
  raise HTTPException(exc.status_code if code else 502,code or 'pagent_provider_unavailable') from None

@app.post('/api/tasks/{task_id}/export')
def export(task_id:str,body:dict):
 from .exporter import bundle,export_identity,standalone_html
 p=directory(task_id)
 if body.get('language','zh') not in ('zh','en','both') or body.get('width_mm',180) not in (85,180):raise HTTPException(422,'Unsupported export settings')
 result=current_result(p)
 verification=read(p/'verification.json',{})
 if body.get('format')=='html':
  paths=result.get('paths') or []
  if not paths:raise HTTPException(409,'No saved pathway to export')
  ranks=body.get('ranks')
  if ranks is not None and (not isinstance(ranks,list) or not ranks or any(type(x) is not int or not 1<=x<=len(paths) for x in ranks)):
   raise HTTPException(422,'Requested pathway is not in the saved result')
  font_size,label_offset=body.get('font_size',9),body.get('label_offset',0)
  if (type(font_size) not in (int,float) or not 6<=font_size<=18 or
      type(label_offset) not in (int,float) or not -30<=label_offset<=30):
   raise HTTPException(422,'Unsupported export settings')
  fingerprint=digest(result)
  if (verification.get('result_sha256')!=fingerprint or
      (verification.get('status')=='passed' and verification.get('paths_replayed')!=len(paths))):
   verification={'status':'pending'}
  title,date=export_identity(read(p/'task.json',{}),read(p/'archive.json',{}),result.get('job'))
  out=standalone_html(result,verification,{**body,'document_title':title,'document_date':date},review=read(p/'session.json',{}).get('review'))
  return Response(out,media_type='text/html',headers={'Content-Disposition':f'attachment; filename="PAGenT-{task_id}.html"','X-Content-Type-Options':'nosniff'})
 s=read(p/'session.json',{});checkpoint=Path(s['search_directory'])/'checkpoint.json.gz' if body.get('checkpoint') and s.get('search_directory') else None
 title,date=export_identity(read(p/'task.json',{}),read(p/'archive.json',{}),result.get('job'))
 out=bundle(result,verification,rows(p/'trace.jsonl'),{**body,'document_title':title,'document_date':date},read(p/'layout.json',{}),checkpoint)
 return Response(out,media_type='application/zip',headers={'Content-Disposition':f'attachment; filename="polymer-{task_id}.zip"'})

@app.get('/api/tasks/{task_id}/figure')
def figure(task_id:str,kind:str='path',rank:int=1,language:str='zh',width_mm:int=180,font_size:int=9,orientation:str='vertical',mono:bool=False,maps:bool=False,label_offset:int=0,family:str='',phase:str='',network_limit:int=24,max_depth:int=100):
 from .exporter import export_identity,path_svg,history_svg,network_svg
 if language not in ('zh','en') or width_mm not in (85,180) or not 6<=font_size<=18 or not -30<=label_offset<=30 or not 10<=network_limit<=1000:raise HTTPException(422)
 v=result_view(task_id,maps,mono);p=directory(task_id)
 title,date=export_identity(read(p/'task.json',{}),read(p/'archive.json',{}),v.get('job'))
 options={'width_mm':width_mm,'font_size':font_size,'orientation':orientation,'label_offset':label_offset,'family':family,'phase':phase,'network_limit':network_limit,'max_depth':max_depth,'document_title':title,'document_date':date}
 if kind=='path':
  if not 1<=rank<=len(v['paths']):raise HTTPException(404)
  svg=path_svg(v['paths'][rank-1],language,options)
 elif kind=='history':svg=history_svg(v['trace'],language,options,v['history'])
 elif kind=='network':svg=network_svg(v['network'],language,options)
 else:raise HTTPException(404)
 return Response(svg,media_type='image/svg+xml')

@app.post('/api/png')
def png(body:dict):
 from PIL import Image
 if body.get('dpi') not in (300,600):raise HTTPException(422)
 try:
  raw=base64.b64decode(body['data'].split(',')[-1],validate=True)
  if len(raw)>30*1024**2:raise ValueError('PNG too large')
  image=Image.open(io.BytesIO(raw));image.load();out=io.BytesIO();image.save(out,format='PNG',dpi=(body['dpi'],body['dpi']))
 except Exception as exc:raise HTTPException(422,str(exc))
 return Response(out.getvalue(),media_type='image/png')

@app.get('/api/tasks/{task_id}/print')
def print_report(task_id:str,language:str='zh',rank:int=1,width_mm:int=180,font_size:int=9,mono:bool=False,maps:bool=False,label_offset:int=0,orientation:str='vertical'):
 from .exporter import export_identity,report,LABELS
 if (language not in LABELS or width_mm not in (85,180) or orientation not in ('vertical','horizontal')
     or not 6<=font_size<=18 or not -30<=label_offset<=30):raise HTTPException(422)
 v=result_view(task_id,maps,mono)
 if not 1<=rank<=len(v['paths']):raise HTTPException(404)
 v['paths']=[v['paths'][rank-1]]
 p=directory(task_id);title,date=export_identity(read(p/'task.json',{}),read(p/'archive.json',{}),v.get('job'))
 options={'width_mm':width_mm,'font_size':font_size,'label_offset':label_offset,'mono':mono,'orientation':orientation,'document_title':title,'document_date':date}
 return Response(report(v,v['verification'],language,options)[1],media_type='text/html')

@app.get('/')
def home():return FileResponse(STATIC/'index.html',headers={'Cache-Control':'no-cache'})

@app.get('/favicon.ico',include_in_schema=False)
@app.get('/favicon.svg',include_in_schema=False)
def favicon(request:Request):
 name=request.url.path.rsplit('/',1)[-1]
 if name not in {'favicon.ico','favicon.svg'}:raise HTTPException(404)
 file=STATIC/name
 if not file.is_file():raise HTTPException(404)
 return FileResponse(file,media_type='image/svg+xml' if name.endswith('.svg') else 'image/x-icon')

@app.get('/fonts/{name}',include_in_schema=False)
def font_file(name:str):
 if not re.fullmatch(r'[A-Za-z0-9._-]+',name):raise HTTPException(404)
 file=STATIC/'fonts'/name
 if not file.is_file():raise HTTPException(404)
 media='font/woff2' if name.endswith('.woff2') else 'font/woff' if name.endswith('.woff') else 'font/ttf' if name.endswith('.ttf') else 'application/octet-stream'
 return FileResponse(file,media_type=media)

class AssembledStaticFiles(StaticFiles):
 """Serve a hashed asset, or the bytes of its `.partNN` pieces when the whole file is not stored."""
 async def get_response(self, path, scope):
  from starlette.exceptions import HTTPException as StarletteHTTPException
  try:
   return await super().get_response(path, scope)
  except StarletteHTTPException as exc:
   if exc.status_code!=404:raise
  root=Path(self.directory).resolve()
  full=(root/path).resolve()
  if full!=root and root not in full.parents:raise HTTPException(404)
  parts=sorted(p for p in full.parent.glob(full.name+'.part*') if p.is_file() and re.fullmatch(re.escape(full.name)+r'\.part\d+',p.name)) if full.parent.is_dir() else []
  if not parts:raise HTTPException(404)
  media='application/javascript' if full.suffix=='.js' else 'application/wasm' if full.suffix=='.wasm' else 'text/css' if full.suffix=='.css' else 'application/octet-stream'
  return Response(b''.join(p.read_bytes() for p in parts),media_type=media,headers={'Cache-Control':'public, max-age=31536000, immutable'})

@app.middleware('http')
async def frontend_entry_cache(request,call_next):
 response=await call_next(request)
 html=STATIC/'index.html'
 if html.is_file() and request.url.path.startswith('/assets/'):
  if request.url.path in set(re.findall(r'(?:src|href)="(/assets/[^"]+)"',html.read_text(encoding='utf-8'))):
   response.headers['Cache-Control']='no-cache'
 return response

if STATIC.exists():app.mount('/assets',AssembledStaticFiles(directory=STATIC/'assets',check_dir=False),name='assets')

def main():
 from .common import configure_data
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--data');p.add_argument('--no-browser',action='store_true');a=p.parse_args()
 if not 0<=a.port<=65535:p.error('port must be between 0 and 65535')
 custom_start=bool(a.data or os.environ.get('POLYMER_UI_DATA') or a.port!=8765)
 global DATA
 DATA=configure_data(a.data if a.data else DATA)
 try:
  from .common import note_legacy_data_once
  note_legacy_data_once()
  DATA.mkdir(parents=True,exist_ok=True)
  with tempfile.TemporaryFile(dir=DATA):pass
 except OSError as exc:
  print(f'无法写入数据目录 {DATA}：{exc}\n请用 --data 指定可写目录。\nData directory is not writable. Choose another with --data.',file=sys.stderr,flush=True)
  raise SystemExit(1)
 from .instance import WorkspaceAlreadyRunning, workspace_instance
 try:
  with workspace_instance(DATA) as lease:
   serve(a,custom_start,lease)
 except WorkspaceAlreadyRunning as exc:
  message='此工作区的 PAGenT 已在运行。/ PAGenT is already running for this workspace.'
  if exc.port:
   url=f'http://127.0.0.1:{exc.port}'
   message+=' '+url
   if not a.no_browser:
    try:webbrowser.open(url)
    except webbrowser.Error:pass
  print(message,flush=True)
  if a.no_browser:raise SystemExit(1)


def serve(a,custom_start,lease):
 from .common import connection_path
 from .instance import announce_port
 # Reuse a workspace's settings or the repository default regardless of cwd.
 # An explicit environment setting always takes priority.
 os.environ.setdefault('POLYMER_MECHANISM_CONNECTION',str(connection_path(DATA)))
 import uvicorn
 listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
 try:
  if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):listener.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  else:listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
  listener.bind(('127.0.0.1',a.port));listener.listen(2048)
 except OSError as exc:
  listener.close()
  alternate=8767 if a.port==8766 else 8766
  print(f'无法使用端口 {a.port}：{exc}\n可运行 python PAGenT.py --port {alternate} 后重试。\nPort {a.port} is unavailable. Try python PAGenT.py --port {alternate}.',file=sys.stderr,flush=True)
  raise SystemExit(1)
 bound_port=listener.getsockname()[1]
 announce_port(lease,bound_port)
 url=f'http://127.0.0.1:{bound_port}'
 class WorkbenchServer(uvicorn.Server):
  async def shutdown(self,sockets=None):
   await stop_workers_on_shutdown()
   await super().shutdown(sockets=sockets)
 server=WorkbenchServer(uvicorn.Config(app,host='127.0.0.1',port=a.port,log_level='warning'))
 def announce():
  while not server.started and not server.should_exit:time.sleep(.05)
  if server.started:
   print(f'PAGenT 已启动 / Ready: {url}\n按 Ctrl+C 保存并退出。 / Press Ctrl+C to save and exit.',flush=True)
   if custom_start:
    args=[sys.executable,str(ROOT/'PAGenT.py'),'--port',str(listener.getsockname()[1]),'--data',str(DATA)]
    if a.no_browser:args.append('--no-browser')
    if os.name=='nt':
     quoted=lambda value:"'"+str(value).replace("'","''")+"'"
     print('重新打开 / Reopen (PowerShell): & '+' '.join(quoted(value) for value in args),flush=True)
     print('重新打开 / Reopen (CMD): '+subprocess.list2cmdline(args),flush=True)
    else:print('重新打开 / Reopen: '+shlex.join(args),flush=True)
   if not a.no_browser:
    try:webbrowser.open(url)
    except webbrowser.Error:print(f'请在浏览器中打开 {url} / Open {url} in a browser.',flush=True)
 threading.Thread(target=announce,daemon=True).start()
 try:server.run(sockets=[listener])
 except KeyboardInterrupt:pass
 finally:listener.close()
 print('PAGenT 已退出。 / PAGenT stopped.',flush=True)

if __name__=='__main__':main()
