"""DeepSeek-only event-driven agent; no calls occur during prepare/status/export."""
import json,os,time
from pathlib import Path
from .store import read,write,record,lock
from .tools import TOOLS,tool,summary
from . import backends
SYSTEM='''You refine generated polymer pathways with ground-state PySCF, not invent mechanisms. Read persisted data with inspect. Preserve generator order and full material inventory. Build one genuine common window covering all selected edits; if unavailable, report pending, never invent polymer context. Use explicit caps only. Formal diradicals are not quantum eigenstates; review charge and spin. Three conformers are initial guesses, not an ensemble. Submit optimize, then frequency, then singlepoint per model, reuse completed calculations. Never scan or change fixed protocol. Maximum three attempts per target, including resumes; a failed attempt requires a specific diagnosis. Ordinary stability checks use initial/final/anomaly; paired TS uses every geometry. Construct direct TS guesses from actual edits and reasonable fragment placements; inspect geometries, modes and spin diagnostics. A single imaginary frequency alone does not support an event: inspect relevance and both mapped endpoints. No kinetics, no excited-state validation. Photon and crossing events remain pending. Record evidence-linked assessments. If missing context, spin or infrastructure prevents work, state exactly what is missing. Never claim unvalidated software or chemistry is validated. Waiting for jobs does not require model calls.'''

def run(root,once=False):
 root=Path(root).resolve()
 if not os.environ.get('DEEPSEEK_API_KEY'):raise RuntimeError('Missing DEEPSEEK_API_KEY; prepare/status/export do not need a key')
 from openai import OpenAI
 from jsonschema import validate
 client=OpenAI(api_key=os.environ['DEEPSEEK_API_KEY'],base_url='https://api.deepseek.com')
 with lock(root):
  p=read(root/'project.json');context=root/'api_context.json';messages=read(context) if context.exists() else [{'role':'system','content':SYSTEM}];last=None
  while True:
   for t in p['tasks'].values():
    if t['state'] in backends.LIVE:
     try:backends.refresh(root,p,t)
     except Exception as e:record(root,'monitor_error',{'task_id':t['id'],'error':str(e)})
   write(root/'project.json',p);state=summary(p);fingerprint=json.dumps(state,sort_keys=True)
   if fingerprint!=last:
    messages.append({'role':'user','content':'Actual project snapshot; inspect details before decisions: '+fingerprint})
    # A bounded tool conversation per wake; computation waits happen outside the API.
    for turn in range(24):
     response=client.chat.completions.create(model=p['config']['model'],messages=messages,tools=TOOLS,extra_body={'thinking':{'type':'enabled'}},reasoning_effort='high')
     msg=response.choices[0].message.model_dump(exclude_none=True);messages.append(msg);write(context,messages)
     record(root,'api_response',{'response_id':response.id,'model':response.model,'usage':response.usage.model_dump() if response.usage else None})
     calls=msg.get('tool_calls',[])
     if not calls:
      write(root/'agent_report.json',{'text':msg.get('content',''),'status':'unvalidated_framework','time':time.time()});break
     for call in calls:
      name=call['function']['name']
      try:
       definition=next(x['function'] for x in TOOLS if x['function']['name']==name);args=json.loads(call['function']['arguments']);validate(args,definition['parameters']);result=tool(root,p,name,args)
       record(root,'tool_action',{'tool':name,'arguments':args,'result':result})
      except Exception as e:result={'error':str(e)};record(root,'tool_error',{'tool':name,'error':str(e)})
      write(root/'project.json',p);messages.append({'role':'tool','tool_call_id':call['id'],'content':json.dumps(result,ensure_ascii=False,allow_nan=False)});write(context,messages)
    last=json.dumps(summary(p),sort_keys=True)
   if once or not any(t['state'] in backends.LIVE for t in p['tasks'].values()):return summary(p)
   time.sleep(p['config']['poll_seconds'])
