"""Loopback-only API and prebuilt research workbench."""
import asyncio,errno,logging,threading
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
from .common import WorkspaceBusy,DATA,ROOT,KERNEL,read,write,rows,load_result,digest,conversation_meta
from . import research_library,model_login

@asynccontextmanager
async def lifespan(app):
 app.state.stopping=False
 yield
 await stop_workers_on_shutdown()
 app.state.stopping=False


app=FastAPI(title='PAGenT',docs_url=None,redoc_url=None,lifespan=lifespan)
app.include_router(research_library.router)
app.include_router(model_login.router)
STATIC=Path(__file__).parent/'static'
_operation_lock=threading.RLock()


async def stop_workers_on_shutdown():
 """A normal server exit asks active tasks to save before returning."""
 app.state.stopping=True
 model_login.cancel()
 research_library.stop()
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

@app.exception_handler(WorkspaceBusy)
async def workspace_busy(request,exc):
 return JSONResponse({'detail':'workspace_busy'},status_code=503,headers={'Retry-After':'1'})


@app.get('/api/preferences')
def preferences():
 return JSONResponse({'values':read(DATA/'preferences.json',{})},headers={'Cache-Control':'no-store'})


@app.put('/api/preferences')
@serialized
def save_preferences(changes:dict[str,str|None]):
 # Only update edited fields. Another tab may be writing a different draft.
 path=DATA/'preferences.json'
 values=read(path,{})
 for key,value in changes.items():
  if not re.fullmatch(r'polymer-language|pagen-new-draft|pagen-draft-[a-f0-9]{12}|pagent-attached-drawing|pagent-drawing-draft-(?:new|[a-f0-9]{12})',key):
   raise HTTPException(400,'Unknown preference')
  if value is None:values.pop(key,None)
  else:values[key]=value
 write(path,values)
 return {'saved':True}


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
 journal=journal or {}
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
  if event.get('kind') in ('tool_end','tool_error') and entry.get('result') is not None:
   from polymer_mechanism_agent.chemistry_drawing import page_reaction_view
   if name in ('verify_step','check_steps'):
    view=page_reaction_view(record)
    if view:
     from .species_svg import step_sites
     record={**record,'reaction_view':dict(view,unpaired=step_sites(record))}
  if event.get('kind')=='tool_end' and entry.get('result') is not None:
   if name=='build_search_task' and record.get('validated'):
    initial=(record.get('initial_state') or {}).get('species') or [];mixture=initial
   elif name=='search_gap' and record.get('applied_steps'):
    mixture=record.get('state') or []
   if name=='verify_step' and entry.get('withdrawn'):
    record['step_withdrawn']=True
   if name=='verify_step' and record.get('pool') is None:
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
 meta['recovery_action']='agent' if retry and meta.get('stage')!='search' else None
 meta['recovery_source']='conversation'
 meta['messages']=public_messages(s)
 meta['research_sources']=research_library.session_info(s)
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
 meta['mechanism_steps']=research_library.archived_steps(s)
 if meta.get('job'):annotate_job(meta['job'])
 meta['material_history']=[{k:d.get(k) for k in ('version','name','repeat_smiles','confirmed','structure_sha256')} for d in s.get('material_history',[])]
 meta['material_draft']=s.get('material_draft')
 meta['drawing_working_document']=s.get('drawing_working_document');meta['drawing_assistance_document']=s.get('drawing_assistance_document');meta['drawing_assistance_issues']=s.get('drawing_assistance_issues',[]);meta['drawing_document']=s.get('drawing_document');meta['drawing_pending']=bool(s.get('drawing_pending'));meta['drawing_proposal']=s.get('drawing_proposal')
 pending=s.get('pending_added_rule')
 if isinstance(pending,dict):
  meta['pending_added_rule']={key:pending.get(key) for key in ('id','kind','description','citations','validation','template')}
 last_edit=next((item for item in reversed(s.get('drawing_edit_history',[])) if item.get('applied') and not item.get('undone')),None)
 meta['can_undo_drawing']=bool(last_edit and last_edit.get('previous_document') is not None and last_edit.get('document')==s.get('drawing_working_document'))
 return meta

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
  stage='agent'
  meta=read(p/'task.json')
  if action=='ask' and request.get('text'):
   previous={k:meta[k] for k in ('status','stage','action','interaction','error','started','finished','elapsed_seconds') if k in meta}
   if previous.get('status')=='running':
    last_response=read(p/'response.json',{})
    previous['status']=last_response.get('status','interrupted') if last_response.get('_run_id')==meta.get('run_id') else 'interrupted'
   request={**request,'_before_ask':previous,'_before_ask_phase':read(p/'phase.json',{})}
  write(p/'request.json',request)
  meta.update(status='running',started=time.time(),finished=None,error=None,action=action,stage=stage,run_id=token,interaction=request.get('origin','research'),language=request.get('language',meta.get('language','zh')));write(p/'task.json',meta)
  write(p/'phase.json',{'phase':'model_waiting','since':meta['started'],'stage':stage})
  env=os.environ.copy();env['POLYMER_UI_DATA']=str(DATA);env['PYTHONPATH']=str(ROOT)+os.pathsep+str(Path(__file__).parents[1])+os.pathsep+str(ROOT/'mechanism_agent')+os.pathsep+str(KERNEL)+os.pathsep+env.get('PYTHONPATH','')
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
def draw_species(smiles:str,boundaries:str='',term:str='',unpaired:str=''):
 from .species_svg import species_svg
 try:
  if len(boundaries)>2400:raise ValueError('Invalid boundary map')
  flags=json.loads(boundaries) if boundaries else []
  if not isinstance(flags,list) or len(flags)>200 or any(
   not isinstance(item,list) or len(item)!=2 or type(item[0]) is not int or not 1<=item[0]<=200
   or item[1] not in ('finite','infinite') for item in flags):raise ValueError('Invalid boundary map')
  if len({i for i,_ in flags})!=len(flags):raise ValueError('Duplicate boundary map')
  sites=None
  if unpaired:
   if len(unpaired)>4096:raise ValueError('Invalid electron sites')
   positions=json.loads(unpaired)
   if not isinstance(positions,list) or any(type(i) is not int or i<=0 for i in positions):
    raise ValueError('Invalid electron sites')
   sites=tuple(sorted(positions))
  svg=species_svg(smiles,tuple(sorted(tuple(item) for item in flags)),term if term in ('unknown','X3Sigma_g-','a1Delta_g','b1Sigma_g+') else '',sites)
 except (ValueError,RuntimeError) as exc:raise HTTPException(422,'No 2D depiction available for this structure') from exc
 return Response(svg,media_type='image/svg+xml',headers={'Cache-Control':'private, max-age=3600'})


@app.get('/api/structures/conformer')
def structure_geometry(smiles:str):
 from .species_svg import preview_conformer
 try:return preview_conformer(smiles)
 except (ValueError,RuntimeError) as exc:raise HTTPException(422,'No display conformer for this structure') from exc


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
 from polymer_mechanism_agent.connection import api_settings,public_settings,validate
 try:
  c=public_settings()
  if c['api_format']=='chatgpt':
   validate(c)
   return None if model_login.signed_in() else 'pagent_plan_signin'
  api_settings()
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
 from pagent_engine.rule_intake import load_records
 return load_records()

@app.post('/api/added-rules')
@serialized
def create_added_rule(body:dict):
 from pagent_engine.rule_intake import assess, store_record
 mode=body.get('kind') if body.get('kind') in ('literature','user') else 'auto'
 result=assess(body, mode)
 if not result['ok']:raise HTTPException(422,{'errors':result['errors'],'warnings':result.get('warnings') or []})
 try:return store_record(result['record'])
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/added-rules/{rule_id}/enabled')
@serialized
def enable_added_rule(rule_id:str, body:dict):
 from pagent_engine.rule_intake import set_enabled
 try:return set_enabled(rule_id, body.get('enabled'))
 except ValueError as exc:raise HTTPException(422,str(exc))

@app.post('/api/added-rules/{rule_id}/delete')
@serialized
def delete_added_rule(rule_id:str, body:dict):
 if body.get('confirmed') is not True:raise HTTPException(422,'Confirm deletion before removing an added rule')
 from pagent_engine.rule_intake import delete_record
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
 from pagent_engine.rule_intake import store_record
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
 if meta['status'] not in ('paused','error','interrupted','needs_attention','api_limit_reached'):
  raise HTTPException(409,'No paused research turn')
 if meta.get('stage')=='search':
  raise HTTPException(409,'Historical search checkpoints are read-only')
 return launch(p,'ask',{'text':resume_text,'language':body.get('language','zh')})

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

@app.post('/api/import')
async def import_result(request:Request):
 import gzip
 from pagent_engine.mechanism_io import historical_verification
 raw=await request.body()
 if len(raw)>64*1024**2:raise HTTPException(413,'Result exceeds 64 MB')
 try:
  if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
  if len(raw)>256*1024**2:raise ValueError('Expanded result exceeds 256 MB')
  import json;r=json.loads(raw)
  verification=historical_verification(r)
 except Exception as exc:raise HTTPException(422,str(exc))
 return save_import(r,verification)

def save_import(r,verification):
 from .common import save_search_result
 task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id;p.mkdir(parents=True)
 target=save_search_result(r,p)
 write(p/'verification.json',{**verification,'result_sha256':digest(load_result(target))});write(p/'session.json',{'result_path':str(target)});write(p/'task.json',{'id':task_id,'title':'Imported · '+str(r['job'].get('id',r['job'].get('target',{}).get('smiles','network'))),'status':'imported','language':'zh','created':time.time(),'historical':True})
 return {'id':task_id}

def editable_model_settings():
 from polymer_mechanism_agent.connection import DEFAULTS,public_settings
 try:c=public_settings()
 except (OSError,ValueError,TypeError):c=DEFAULTS
 return {name:c.get(name,default) for name,default in DEFAULTS.items()}

@app.get('/api/settings')
def settings():
 from polymer_mechanism_agent.connection import profiles,key_source
 c=editable_model_settings();issue=model_connection_issue()
 try:
  choices=profiles()
  source=key_source(choices['api']['base_url'])
 except (ValueError,OSError,KeyError,TypeError):choices={};source=None
 return {**c,'key_saved':bool(source),'key_source':source,'profiles':choices,'plan':model_login.status(),
         'model_ready':issue is None,'model_issue':issue}

@app.put('/api/settings')
@serialized
def set_settings(body:dict):
 from polymer_mechanism_agent.connection import save,DEFAULTS
 config={**editable_model_settings(),**{k:v for k,v in body.items() if k in DEFAULTS}}
 if config['api_format']=='chatgpt' and not model_login.signed_in():raise HTTPException(428,'pagent_plan_signin')
 try:save(config,body.get('api_key','').strip())
 except (ValueError,TypeError,AttributeError,RuntimeError,OSError) as exc:
  raise HTTPException(422,str(exc) if isinstance(exc,ValueError) else 'pagent_model_config_unreadable') from None
 return settings()

@app.post('/api/settings/test')
def test_model_connection():
 config=editable_model_settings()
 models=model_login.models(config)
 return {'model_list_reachable':True,'configured_model_listed':any(m['id']==config['model'] for m in models)}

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

if STATIC.exists():app.mount('/assets',StaticFiles(directory=STATIC/'assets',check_dir=False),name='assets')

def main():
 from .common import configure_data
 p=argparse.ArgumentParser();p.add_argument('--port',type=int);p.add_argument('--data');p.add_argument('--no-browser',action='store_true');a=p.parse_args()
 automatic=a.port is None
 if automatic:a.port=8765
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
   serve(a,custom_start,lease,automatic)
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


def serve(a,custom_start,lease,automatic):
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
  try:listener.bind(('127.0.0.1',a.port))
  except OSError as exc:
   if not automatic or exc.errno not in (errno.EADDRINUSE,errno.EACCES):raise
   listener.bind(('127.0.0.1',0))
  listener.listen(2048)
 except OSError as exc:
  listener.close()
  print(f'无法使用端口 {a.port}：{exc}\n可运行 python PAGenT.py --port 0 后重试。\nPort {a.port} is unavailable. Try python PAGenT.py --port 0.',file=sys.stderr,flush=True)
  raise SystemExit(1)
 bound_port=listener.getsockname()[1]
 announce_port(lease,bound_port)
 url=f'http://127.0.0.1:{bound_port}'
 class WorkbenchServer(uvicorn.Server):
  async def shutdown(self,sockets=None):
   await stop_workers_on_shutdown()
   await super().shutdown(sockets=sockets)
 server=WorkbenchServer(uvicorn.Config(app,host='127.0.0.1',port=bound_port,log_level='warning'))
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
