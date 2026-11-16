"""Bounded UI API acceptance using real agent and generation workers."""
import json,time,urllib.request,sys
from pathlib import Path
BASE='http://127.0.0.1:8765/api'
OUT=Path('work/workbench_live_validation');OUT.mkdir(exist_ok=True)
def call(path,body=None,method=None):
 req=urllib.request.Request(BASE+path,data=json.dumps(body,ensure_ascii=False).encode() if body is not None else None,headers={'Content-Type':'application/json'},method=method or ('POST' if body is not None else 'GET'))
 with urllib.request.urlopen(req,timeout=120) as r:return json.load(r)
def wait(task_id):
 for _ in range(180):
  t=call('/tasks/'+task_id)
  if not t['live'] and t['status']!='running':return t
  time.sleep(1)
 raise TimeoutError(task_id)
records={}
for language,text in [('zh','研究PMMA无光无氧热解生成MMA的机理，找一条路径。'),('en','Find one pathway for PMMA pyrolysis to free MMA, without light or oxygen.')]:
 d=call('/tasks',{'text':text,'language':language});tid=d['id'];records[language]={'id':tid};(OUT/'live_tasks.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 t=wait(tid);assert t['status']=='task_ready',t
 j=t['job'];assert j['conditions']['max_photons']==0 and j['conditions']['allow_thermal'];assert not j['reactants'] and not j['constraints']['via'] and not j['constraints']['ordered']
 call('/tasks/'+tid+'/search',{})
 if language=='en':
  call('/tasks/'+tid+'/stop',{});t=wait(tid);assert t['status']=='paused' and t['checkpoint_exists'],t
  records[language]['pause_status']=t['status'];call('/tasks/'+tid+'/resume',{'changes':{},'confirmed':True,'language':'en'})
 t=wait(tid);assert t['status']=='generation_reviewed',t
 v=call('/tasks/'+tid+'/result');assert len(v['paths'])==1 and v['verification']['status']=='passed';assert v['paths'][0]['photons']==0
 records[language].update(status=t['status'],path_id=v['paths'][0]['id'],verification=v['verification'],trace_samples=len(v['trace']))
 print(language,tid,t['status'],flush=True)
d=call('/tasks',{'text':'我想研究PMMA的机理。','language':'zh'});tid=d['id'];t=wait(tid);assert t['status']=='waiting_user' and not t['job'] and not t['has_result'],t
records['clarification']={'id':tid,'question':t['question'],'search_started':False}
call('/tasks/'+tid+'/message',{'text':'目标是游离MMA，无光无氧热解，找一条。','language':'zh'});t=wait(tid);assert t['status']=='task_ready',t
records['clarification']['supplemented_status']=t['status']
records['same_path']=records['zh']['path_id']==records['en']['path_id'];assert records['same_path']
(OUT/'live_acceptance.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(records,ensure_ascii=False,indent=2),flush=True)
