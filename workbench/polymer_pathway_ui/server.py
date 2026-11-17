"""Loopback-only API and prebuilt research workbench."""
import argparse,base64,io,os,re,subprocess,sys,time,uuid
from pathlib import Path
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,Response,JSONResponse
from fastapi.staticfiles import StaticFiles
from .common import DATA,ROOT,KERNEL,read,write,rows,load_result,digest

app=FastAPI(title='PAGenT',docs_url=None,redoc_url=None)
STATIC=Path(__file__).parent/'static'

@app.middleware('http')
async def local_only(request:Request,call_next):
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

def alive(p):
 import psutil
 worker=read(p/'worker.json',{})
 try:
  proc=psutil.Process(worker['pid'])
  return proc.is_running() and abs(proc.create_time()-worker['created'])<.05
 except (psutil.Error,KeyError):return False

def state(p):
 meta=read(p/'task.json');meta.update(read(p/'archive.json',{}));s=read(p/'session.json',{});meta.update(live=alive(p),progress=read(p/'progress.json'),question=s.get('question'),job=read(s.get('job_path','/no-file')) if s.get('job_path') else None,response=read(p/'response.json'),layout=read(p/'layout.json',{}))
 if meta['status']=='running' and not meta['live']:meta['status']='interrupted'
 meta['checkpoint_exists']=bool(s.get('search_directory') and (Path(s['search_directory'])/'checkpoint.json.gz').exists())
 meta['has_result']=bool(s.get('result_path') and Path(s['result_path']).exists())
 meta['messages']=[{'role':m['role'],'content':m.get('content','')} for m in s.get('messages',[]) if m['role'] in ('user','assistant') and m.get('content') and not m.get('content','').startswith(('Current persisted','Task interpretation is complete.'))]
 meta['material_draft']=s.get('material_draft')
 if s.get('material_draft'):
  from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles
  from .presentation import draw
  d=s['material_draft'];cached=read(p/'material_preview.json',{})
  if cached.get('structure_sha256')==d['structure_sha256']:meta['material_preview']=cached['drawings']
  else:
   job=normalize_job({'mode':'network','polymer':{'id':d['name'],'repeat_smiles':d['repeat_smiles'],'minimum_repeats':3},'reactants':[]});network=_make_network(job);tokens,_=_source_roles(job,network)
   meta['material_preview']=[draw(network,t,{},compact=False) for t in tokens];write(p/'material_preview.json',{'structure_sha256':d['structure_sha256'],'drawings':meta['material_preview']})
 return meta

@app.post('/api/tasks/{task_id}/structure/confirm')
def confirm_structure(task_id:str,body:dict):
 p=directory(task_id);s=read(p/'session.json',{});d=s.get('material_draft')
 if not d or body.get('confirmed') is not True:raise HTTPException(422,'Confirm the displayed material structure')
 if alive(p):raise HTTPException(409,'Task is already running')
 d['confirmed']=True;s['structure_pending']=False;write(p/'session.json',s)
 intent=s.get('semantic_intent') or {}
 if not intent.get('target') or not intent.get('conditions'):
  language=body.get('language','zh');s['question']={'id':'q_'+uuid.uuid4().hex[:12],'question':'结构已确认。接下来希望研究什么目标产物、在什么反应条件下？' if language=='zh' else 'Structure confirmed. Which target product and reaction conditions should be studied?','options':[],'reason':'Missing research target or conditions','proposed_changes':{}};s['status']='waiting_user';write(p/'session.json',s);meta=read(p/'task.json');meta['status']='waiting_user';write(p/'task.json',meta);return {'status':'waiting_user'}
 return launch(p,'ask',{'text':'','language':body.get('language','zh')})

def launch(p,action,request):
 import psutil
 if read(p/'archive.json',{}).get('archived'):raise HTTPException(409,'Restore the archived conversation first')
 if alive(p):raise HTTPException(409,'Task is already running')
 if (p/'stop.request').exists():(p/'stop.request').unlink()
 write(p/'request.json',request);meta=read(p/'task.json');meta.update(status='running',language=request.get('language',meta.get('language','zh')));write(p/'task.json',meta)
 env=os.environ.copy();env['PYTHONPATH']=str(Path(__file__).parents[1])+os.pathsep+str(ROOT/'mechanism_agent')+os.pathsep+str(KERNEL)+os.pathsep+env.get('PYTHONPATH','')
 flags={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {'start_new_session':True}
 with (p/'worker.log').open('ab') as out:
  proc=subprocess.Popen([sys.executable,'-m','polymer_pathway_ui.worker',str(p),action],env=env,stdout=out,stderr=out,**flags)
 write(p/'worker.json',{'pid':proc.pid,'created':psutil.Process(proc.pid).create_time(),'action':action})
 return {'id':meta['id'],'status':'running'}

@app.get('/api/tasks')
def tasks():
 return [state(p.parent) for p in sorted((DATA/'tasks').glob('*/task.json'),key=lambda p:p.stat().st_mtime,reverse=True)]

@app.get('/api/materials')
def materials():
 from polymer_mechanism_agent.session import CATALOG
 return [{'id':name,**{k:v for k,v in read(KERNEL/'examples'/file).items() if k in ('polymer','contexts')}} for name,file in CATALOG.items()]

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
 if body.get('enabled',True):
  result=test_rule(rule)
  if result['status']!='passed':raise HTTPException(422,result)
  rule['validation']=result;rule['status']='enabled'
 else:rule['status']='draft'
 write(path,rule);return rule

@app.post('/api/tasks')
def create(body:dict):
 text=body.get('text','').strip()
 if not text or len(text)>12000:raise HTTPException(422,'Provide a research request')
 task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id
 write(p/'task.json',{'id':task_id,'title':text[:90],'language':body.get('language','zh'),'status':'new','created':time.time()})
 return launch(p,'prepare',body)

@app.get('/api/tasks/{task_id}')
def get_task(task_id:str):return state(directory(task_id))

@app.patch('/api/tasks/{task_id}/archive')
def archive_task(task_id:str,body:dict):
 p=directory(task_id);meta=read(p/'archive.json',{})
 if 'title' in body:
  title=body['title']
  if not isinstance(title,str) or not 1<=len(title.strip())<=200:raise HTTPException(422,'Title must contain 1–200 characters')
  meta['title']=title.strip()
 if 'archived' in body:
  if type(body['archived']) is not bool:raise HTTPException(422,'archived must be a boolean')
  if body['archived'] and alive(p):raise HTTPException(409,'Stop and save the running task before archiving')
  meta.update(archived=body['archived'],archived_at=time.time() if body['archived'] else None)
 write(p/'archive.json',meta)
 return state(p)

@app.post('/api/tasks/{task_id}/message')
def message(task_id:str,body:dict):return launch(directory(task_id),'ask',body)

@app.put('/api/tasks/{task_id}/job')
def edit_job(task_id:str,body:dict):
 from disk_backend.src.mechanism_search import normalize_job
 p=directory(task_id);s=read(p/'session.json',{})
 if alive(p) or s.get('result_path'):raise HTTPException(409,'Edit only before search; continue with explicit limits later')
 try:job=normalize_job(body)
 except Exception as exc:raise HTTPException(422,str(exc))
 path=p/'searches'/digest(job)[:16];path.mkdir(parents=True,exist_ok=True);write(path/'job.json',job)
 s.update(job_path=str(path/'job.json'),search_directory=str(path),task_review_pending=True);write(p/'session.json',s)
 return job

@app.post('/api/tasks/{task_id}/search')
def search(task_id:str):
 p=directory(task_id)
 if not read(p/'session.json',{}).get('job_path'):raise HTTPException(409,'No validated task')
 return launch(p,'search',{})

@app.post('/api/tasks/{task_id}/stop')
def stop(task_id:str):
 p=directory(task_id);(p/'stop.request').touch();return {'status':'stop_requested'}

@app.post('/api/tasks/{task_id}/resume')
def resume(task_id:str,body:dict):
 p=directory(task_id);s=read(p/'session.json',{})
 if not s.get('search_directory') or not (Path(s['search_directory'])/'checkpoint.json.gz').exists():
  if read(p/'task.json')['status'] in ('paused','error','interrupted'):return launch(p,'ask',{'text':'','language':body.get('language','zh')})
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
 from .presentation import view
 p=directory(task_id);r=current_result(p);cache=p/f'view-{int(maps)}-{int(mono)}-{int(compact)}.json'
 fingerprint=digest({'presentation_version':4,'source':r['source_sha256'],'expanded':r['expanded'],'paths':r['paths']})
 cached=read(cache)
 if cached and cached.get('fingerprint')==fingerprint:v=cached['view']
 else:
  v=view(r,settings={'maps':maps,'mono':mono,'compact':compact});write(cache,{'fingerprint':fingerprint,'view':v})
 v['trace']=rows(p/'trace.jsonl');v['verification']=read(p/'verification.json',{'status':'pending'})
 return v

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
   j=normalize_job(r);tid=uuid.uuid4().hex[:12];p=DATA/'tasks'/tid;search=p/'searches'/digest(j)[:16];write(search/'job.json',j);write(p/'session.json',{'job_path':str(search/'job.json'),'search_directory':str(search),'messages':[],'journal':{},'api_calls':0,'limits':{'max_api_calls':30},'intent':{},'task_review_pending':True});write(p/'task.json',{'id':tid,'title':'Imported task','created':time.time(),'status':'task_ready','language':'zh'});return {'id':tid}
  verification=historical_verification(r)
 except Exception as exc:raise HTTPException(422,str(exc))
 return save_import(r,verification)

def save_import(r,verification):
 task_id=uuid.uuid4().hex[:12];p=DATA/'tasks'/task_id;p.mkdir(parents=True)
 write(p/'result.json',r);write(p/'verification.json',verification);write(p/'session.json',{'result_path':str(p/'result.json')});write(p/'task.json',{'id':task_id,'title':'Imported · '+str(r['job'].get('id',r['job'].get('target',{}).get('smiles','network'))),'status':'imported','language':'zh','created':time.time(),'historical':True})
 return {'id':task_id}

def historical_verification(r):
 import mechanism_api as api
 try:return api.verify_result(r)
 except ValueError as exc:
  # Retain frozen historical inputs; never silently normalize or certify them.
  if str(exc)!='Saved result job is not normalized':raise
  return {'status':'historical_version','reason':str(exc),'source_sha256':r.get('source_sha256'),'paths_replayed':None}

@app.post('/api/examples/{example_id}')
def sample(example_id:str):
 import mechanism_api as api
 if not re.fullmatch(r'[a-zA-Z0-9_-]+',example_id):raise HTTPException(404)
 file=Path(__file__).parents[1]/'examples'/(example_id+'.json.gz')
 if not file.exists():raise HTTPException(404)
 r=load_result(file);receipt=save_import(r,historical_verification(r));p=directory(receipt['id']);meta=read(p/'task.json');meta['title']=example_id.replace('_',' · ');write(p/'task.json',meta);return receipt

@app.get('/api/settings')
def settings():
 from polymer_mechanism_agent.connection import public_settings,settings_path
 c=public_settings();return {**c,'key_saved':settings_path().with_name('api_key.dpapi').exists() or bool(os.environ.get('DEEPSEEK_API_KEY'))}

@app.put('/api/settings')
def set_settings(body:dict):
 from polymer_mechanism_agent.connection import save,public_settings
 try:save({**public_settings(),**{k:v for k,v in body.items() if k!='api_key'}},body.get('api_key',''))
 except Exception as exc:raise HTTPException(422,str(exc))
 return settings()

@app.post('/api/tasks/{task_id}/export')
def export(task_id:str,body:dict):
 from .exporter import bundle
 p=directory(task_id);s=read(p/'session.json',{});checkpoint=Path(s['search_directory'])/'checkpoint.json.gz' if body.get('checkpoint') and s.get('search_directory') else None
 if body.get('language','zh') not in ('zh','en','both') or body.get('width_mm',180) not in (85,180):raise HTTPException(422,'Unsupported export settings')
 out=bundle(current_result(p),read(p/'verification.json',{}),rows(p/'trace.jsonl'),body,read(p/'layout.json',{}),checkpoint)
 return Response(out,media_type='application/zip',headers={'Content-Disposition':f'attachment; filename="polymer-{task_id}.zip"'})

@app.get('/api/tasks/{task_id}/figure')
def figure(task_id:str,kind:str='path',rank:int=1,language:str='zh',width_mm:int=180,font_size:int=9,orientation:str='vertical',mono:bool=False,maps:bool=False,label_offset:int=0,family:str='',phase:str='',network_limit:int=24,max_depth:int=100):
 from .exporter import path_svg,history_svg,network_svg,energy_svg
 if language not in ('zh','en') or width_mm not in (85,180) or not 6<=font_size<=18 or not -30<=label_offset<=30 or not 10<=network_limit<=1000:raise HTTPException(422)
 v=result_view(task_id,maps,mono);options={'width_mm':width_mm,'font_size':font_size,'orientation':orientation,'label_offset':label_offset,'family':family,'phase':phase,'network_limit':network_limit,'max_depth':max_depth}
 if kind in ('path','energy'):
  if not 1<=rank<=len(v['paths']):raise HTTPException(404)
  svg=(path_svg if kind=='path' else energy_svg)(v['paths'][rank-1],language,options)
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
def print_report(task_id:str,language:str='zh',rank:int=1,width_mm:int=180,font_size:int=9,mono:bool=False,maps:bool=False,label_offset:int=0):
 from .exporter import report,LABELS
 if language not in LABELS:raise HTTPException(422)
 v=result_view(task_id,maps,mono)
 if not 1<=rank<=len(v['paths']):raise HTTPException(404)
 v['paths']=[v['paths'][rank-1]]
 return Response(report(v,v['verification'],language,{'width_mm':width_mm,'font_size':font_size,'label_offset':label_offset})[1],media_type='text/html')

@app.get('/')
def home():return FileResponse(STATIC/'index.html')

if STATIC.exists():app.mount('/assets',StaticFiles(directory=STATIC/'assets',check_dir=False),name='assets');app.mount('/fonts',StaticFiles(directory=STATIC/'fonts',check_dir=False),name='fonts')

def main():
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765);p.add_argument('--data');a=p.parse_args()
 if a.data:os.environ['POLYMER_UI_DATA']=str(Path(a.data).resolve());global DATA;DATA=Path(a.data).resolve()
 import uvicorn;uvicorn.run(app,host='127.0.0.1',port=a.port)

if __name__=='__main__':main()

