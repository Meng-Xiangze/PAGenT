"""Bounded tool set exposed to DeepSeek; all actions checked in Python."""
from copy import deepcopy
import time
from pathlib import Path
from .store import read,write,digest,record,PROTOCOL
from . import backends

def validate_model(m):
 import math
 if m.get('spin') is None:raise ValueError('Electronic spin assignment pending')
 if type(m['spin']) is not int or m['spin']<0:raise ValueError('spin must be nonnegative integer 2Ms')
 from rdkit import Chem
 ne=sum(Chem.GetPeriodicTable().GetAtomicNumber(a[0]) for a in m['atoms'])-m['charge']
 if m['spin']>ne or (ne-m['spin'])%2:raise ValueError('Electron/spin parity mismatch')
 if len(m['maps'])!=len(m['atoms']) or len(set(m['maps']))!=len(m['maps']):raise ValueError('Invalid atom mapping')
 if not all(len(a)==4 and all(math.isfinite(x) for x in a[1:]) for a in m['atoms']):raise ValueError('Invalid coordinates')

def submit_task(root,p,model_id,operation,reason,resume_task=None):
 if operation not in ('optimize','frequency','singlepoint','ts'):raise ValueError('Operation unsupported; scanning prohibited')
 m=deepcopy(p['models'][model_id]);validate_model(m)
 tasks=p['tasks'];live=[t for t in tasks.values() if t['state'] in backends.LIVE]
 if len(live)>=p['config']['resources']['concurrency']:raise ValueError('Concurrency limit reached')
 if any(t['model_id']==model_id for t in live):raise ValueError('Same model already running or submission unresolved')
 completed=[t for t in tasks.values() if t['model_id']==model_id and t['state']=='COMPLETED']
 existing=next((t for t in completed if t['operation']==operation),None)
 if existing:return {'reused_task':existing['id'],'result':existing['result']}
 target_id=m.get('target_id',m.get('parent_model',model_id))
 attempts=[t for t in tasks.values() if t.get('target_id',t['model_id'])==target_id and t['operation']==operation]
 if len(attempts)>=3:raise ValueError('Three-attempt limit reached; manual analysis required')
 if attempts and any(t['reason']==reason for t in attempts):raise ValueError('Retry needs a distinct documented change or diagnosed continuation')
 opt=next((t for t in reversed(completed) if t['operation'] in ('optimize','ts')),None)
 if operation=='singlepoint':
  freq=next((t for t in completed if t['operation']=='frequency'),None)
  if not freq or not (freq['result'].get('minimum_supported') or opt and opt['operation']=='ts' and freq['result'].get('ts_frequency_candidate')):raise ValueError('Requires usable frequency result before singlepoint')
 if operation in ('frequency','singlepoint') and not opt:raise ValueError('Requires completed geometry optimization')
 if operation in ('frequency','singlepoint') and opt['operation']=='optimize' and not opt['result'].get('geometry_accepted'):raise ValueError('Optimization changed topology; review before further calculations')
 task={'id':'task_'+digest([model_id,operation,time.time_ns()])[:20],'model_id':model_id,'target_id':target_id,'model':m,'model_digest':digest(m),'operation':operation,'protocol':PROTOCOL,'resources':p['config']['resources'],'state':'SUBMITTING','reason':reason,'attempt':len(attempts)+1,'created':time.time()}
 if opt and operation in ('frequency','singlepoint'):task['coordinates']=opt['result']['coordinates'];task['geometry_task']=opt['id']
 if resume_task:
  old=tasks[resume_task]
  if old['state'] in backends.LIVE or old['model_digest']!=task['model_digest'] or old['operation']!=operation:raise ValueError('Incompatible or live restart source')
 tasks[task['id']]=task;write(Path(root)/'project.json',p)
 if resume_task:
  import shutil
  old=tasks[resume_task]
  if old['model_digest']!=task['model_digest'] or old['operation']!=operation:raise ValueError('Incompatible restart')
  dest=Path(root)/'tasks'/task['id'];dest.mkdir(parents=True,exist_ok=True)
  for name in ('progress.json','checked_density.chk'):
   src=Path(root)/'tasks'/resume_task/name
   if src.exists():shutil.copyfile(src,dest/name)
  task['restart_from']=resume_task
 backends.submit(root,p,task['id']);return {'task_id':task['id'],'state':task['state']}

def tool(root,p,name,a):
 from .models import build_models,ts_guess,descent_guess
 if name=='inspect':
  if set(a)!={'section','id'}:raise ValueError('Invalid inspect arguments')
  section=a['section'];key=a['id']
  if section=='summary':return summary(p)
  if section not in ('models','events','tasks','paths','context_candidates'):raise ValueError('Unsupported inspect section')
  value=p[section]
  return value if key is None else value[int(key)] if isinstance(value,list) else value[key]
 if name=='build_models':
  if p['tasks']:raise ValueError('Cannot replace the common window after calculations start; prepare a new project')
  trial=deepcopy(p);result=build_models(trial,a['window_index']);p.clear();p.update(trial);return result
 if name=='expand_window':
  import sys
  sys.path.insert(0,p['config']['kernel_path'])
  from disk_backend.src.polymer_context import PolymerContext,deserialize_provider
  source=read(Path(root)/'source.json');snapshot=p['context_candidates'][a['window_index']]
  providers=[x for x in source['job'].get('contexts',[]) if x.get('snapshot',{}).get('provider_id')==snapshot.get('provider_id')]
  if len(providers)!=1:raise ValueError('Cannot uniquely resolve genuine provider')
  ctx=PolymerContext.from_snapshot(snapshot,provider=deserialize_provider(providers[0]['provider']))
  result=ctx.materialize(a['anchor_maps'],radius=a['radius'])
  if result['status']!='ready':return {'pending':result.get('reason','Materialization not ready')}
  p['context_candidates'].append(result['context'].snapshot());return {'window_index':len(p['context_candidates'])-1,'source':'genuine provider expansion, existing edits retained'}
 if name=='assign_spin':
  mid=a['model_id'];m=p['models'][mid]
  if any(t['model_id']==mid for t in p['tasks'].values()):raise ValueError('Cannot mutate a calculated model; create a variant')
  m['spin']=a['spin'];m['uks']=a['uks'];m['spin_pending']=False;validate_model(m);m['state_assignment_reason']=a['reason'];return {'model_id':mid}
 if name=='ts_guess':
  trial=deepcopy(p)
  for mid in a['model_ids']:
   opt=next((t for t in reversed(list(p['tasks'].values())) if t['model_id']==mid and t['operation']=='optimize' and t['state']=='COMPLETED' and t['result'].get('geometry_accepted')),None)
   if opt is None:raise ValueError('TS assembly requires accepted optimized fragments')
   model=trial['models'][mid];model['atoms']=[[atom[0],*r] for atom,r in zip(model['atoms'],opt['result']['coordinates'])]
  result=ts_guess(trial,**a);p['models'][result['model_id']]=trial['models'][result['model_id']];p['events'][a['event_id']]['ts_model']=result['model_id'];return result
 if name=='descent_guess':return descent_guess(root,p,**a)
 if name=='geometry_variant':
  m=deepcopy(p['models'][a['model_id']]);xyz=a['coordinates']
  if len(xyz)!=len(m['atoms']):raise ValueError('Coordinate count mismatch')
  m['atoms']=[[atom[0],*v] for atom,v in zip(m['atoms'],xyz)];m['variant_reason']=a['reason'];m['parent_model']=a['model_id'];m['target_id']=p['models'][a['model_id']].get('target_id',a['model_id']);validate_model(m);mid='m_'+digest(m)[:20];p['models'][mid]=m;return {'model_id':mid}
 if name=='submit_task':return submit_task(root,p,**a)
 if name=='cancel_task':backends.cancel(p,p['tasks'][a['task_id']]);return {'cancelled':a['task_id']}
 if name=='assess_event':
  event=p['events'][a['event_id']]
  if a['status'] not in ('pending','not_supported','structure_transformed','supported_endpoints','ts_supported','skipped_by_policy'):raise ValueError('Invalid assessment')
  if not a['evidence_tasks'] and a['status'] not in ('pending','skipped_by_policy'):raise ValueError('Assessment requires actual calculation evidence')
  for tid in a['evidence_tasks']:
   if p['tasks'][tid]['state']!='COMPLETED':raise ValueError('Evidence calculation is not complete')
  if a['status']=='skipped_by_policy':
   source=event['request']['source_event']
   if source.get('physical_event',True) and source.get('rule_id') not in p['config'].get('skip_ts_rule_ids',[]):raise ValueError('No explicit skip policy for this physical event')
  if a['status']=='ts_supported':
   if len(a['endpoint_tasks'])!=2 or not a['mode_matches_edits']:raise ValueError('TS requires relevant mode and both endpoint connections')
   freq=[p['tasks'][tid] for tid in a['evidence_tasks'] if p['tasks'][tid]['operation']=='frequency' and p['tasks'][tid]['model_id']==event['ts_model']]
   if not freq or not freq[-1]['result'].get('ts_frequency_candidate'):raise ValueError('No single-imaginary-mode TS frequency')
   sides=set()
   for tid in a['endpoint_tasks']:
    endpoint_model=p['models'][p['tasks'][tid]['model_id']]
    if endpoint_model.get('source_frequency_task') not in a['evidence_tasks']:raise ValueError('Endpoint must descend from the reviewed TS mode')
    sides.add(endpoint_model.get('descent_side'))
    t=p['tasks'][tid]
    if t['state']!='COMPLETED' or t['operation']!='optimize' or not t['result'].get('geometry_accepted'):raise ValueError('Endpoint optimization not accepted')
   if sides!={'reactants','products'}:raise ValueError('Both distinct mapped sides required')
   if not a['endpoint_match_explanation']:raise ValueError('Mapped endpoint comparison required')
  event['assessment']=a['status'];event['review']=deepcopy(a);return event
 raise ValueError('Unknown tool')

def summary(p):
 return {'status':p['status'],'paths':[{'id':x['id'],'generator_rank':x['generator_rank'],'events':x['events'],'model_inventories':x.get('model_inventories'),'blocked_after_step':x.get('blocked_after_step')} for x in p['paths']],'models':{k:{'charge':v['charge'],'spin':v['spin'],'atoms':len(v['atoms'])} for k,v in p['models'].items()},'tasks':{k:{a:v.get(a) for a in ('model_id','operation','state','attempt','job_id','failure')} for k,v in p['tasks'].items()},'events':{k:{'rule':v['request']['rule_id'],'assessment':v['assessment']} for k,v in p['events'].items()},'pending':p['pending']}

def schema(name,description,properties):
 return {'type':'function','function':{'name':name,'description':description,'parameters':{'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}}}
S={'type':'string'};N={'type':['string','null']};IDS={'type':'array','items':S};XYZ={'type':'array','items':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3}}
TOOLS=[schema('inspect','Read actual persisted project data.',{'section':S,'id':N}),schema('build_models','Build common inventories from a genuine saved context; null only for finite molecules.',{'window_index':{'type':['integer','null']}}),schema('assign_spin','Assign 2Ms and UKS with explicit chemical reasoning before any calculation.',{'model_id':S,'spin':{'type':'integer'},'uks':{'type':'boolean'},'reason':S}),schema('geometry_variant','Create mapped geometry variant; preserves chemistry.',{'model_id':S,'coordinates':XYZ,'reason':S}),schema('ts_guess','Assemble mapped contact/TS guess using fragment rigid transforms; no scan.',{'event_id':S,'model_ids':IDS,'placements':{'type':'array','items':{'type':'object','properties':{'rotation_vector':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3},'translation':{'type':'array','items':{'type':'number'},'minItems':3,'maxItems':3}},'required':['rotation_vector','translation'],'additionalProperties':False}},'spin':{'type':'integer'}}),schema('submit_task','Run only an allowed operation; optimize then frequency then singlepoint. Scans forbidden.',{'model_id':S,'operation':{'type':'string','enum':['optimize','frequency','singlepoint','ts']},'reason':S,'resume_task':N}),schema('cancel_task','Cancel a tracked job.',{'task_id':S}),schema('assess_event','Record evidence-linked chemical assessment. Connection checks are agent-reviewed, not IRC.',{'event_id':S,'status':S,'reason':S,'evidence_tasks':IDS,'endpoint_tasks':IDS,'mode_matches_edits':{'type':'boolean'},'endpoint_match_explanation':N})]

TOOLS.append(schema('descent_guess','Create positive/negative TS-mode displacement with intended endpoint topology; optimize and inspect both directions. Not IRC.',{'event_id':S,'frequency_task':S,'side':{'type':'string','enum':['reactants','products']},'direction':{'type':'integer','enum':[-1,1]},'displacement':{'type':'number','exclusiveMinimum':0,'maximum':0.3}}))

TOOLS.append(schema('expand_window','Materialize real provider context; preserve existing edits; never invent repeat units.',{'window_index':{'type':'integer'},'anchor_maps':{'type':'array','items':{'type':'integer'}},'radius':{'type':'integer','minimum':0,'maximum':3}}))
