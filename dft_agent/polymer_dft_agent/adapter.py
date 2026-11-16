"""Adapt ranked generator paths; never infer a ranked path from a bare event list."""
from collections import Counter
from copy import deepcopy
import gzip,json,sys
from pathlib import Path
from .store import write,digest,PROTOCOL

def prepare(config,root):
 root=Path(root).resolve();root.mkdir(parents=True,exist_ok=True)
 if (root/'project.json').exists():raise ValueError('Project already exists; use resume')
 source=Path(config['source']).resolve()
 with (gzip.open(source,'rt',encoding='utf-8') if source.suffix=='.gz' else source.open(encoding='utf-8-sig')) as f:data=json.load(f)
 if not data.get('paths'):raise ValueError('Ranked paths required; bare QM requests need a ranked generator result')
 base=Path(__file__).resolve().parents[2];default_kernel=base/('mechanism' if (base/'mechanism').is_dir() else 'mechanism_kernel')
 kernel=Path(config.get('kernel_path',default_kernel)).resolve();config['kernel_path']=str(kernel);sys.path.insert(0,str(kernel))
 from mechanism_exports import export_memory_qm
 exported=export_memory_qm(data)
 requests={digest(x['source_event']):x for x in exported['requests']}
 selected=[];species={};events={}
 for rank,path in enumerate(data['paths'][:config['path_count']],1):
  inventory=Counter(data['initial_tokens']);states=[dict(inventory)];ids=[]
  for step in path['steps']:
   key=digest(step);eid='e_'+key[:16];ids.append(eid)
   if Counter(step['reactant_tokens'])-inventory:raise ValueError('Path cannot replay actual material')
   inventory.subtract(step['reactant_tokens']);inventory.update(step['product_tokens']);inventory+=Counter();states.append(dict(inventory))
   req=deepcopy(requests[key]) if key in requests else {'source_event':deepcopy(step),'source_event_sha256':key,'rule_id':step.get('rule_id'),'reactants':[],'products':[],'pending':['Representation-only context event; no QM task']};events[eid]={'request':req,'assessment':'pending','ts_policy':'pending','ts_model':None}
   for sp in req['reactants']+req['products']:species[sp['token']]=sp
  selected.append({'id':'path_'+str(rank),'generator_rank':rank,'events':ids,'inventories':states,'source_metadata':{k:v for k,v in path.items() if k!='steps'}})
 # Include nonparticipating co-material at every plateau, not only event reactants.
 from disk_backend.src.mechanism_io import _network,_state_record
 network=_network(data)
 for token in {t for p in selected for inv in p['inventories'] for t in inv}:
  species.setdefault(token,_state_record(network,token))
 snapshots=[sp['boundary_context'] for sp in species.values() if sp.get('boundary_context')]
 write(root/'source.json',data);write(root/'qm_requests.json',exported)
 project={'schema':'polymer-dft-agent-v1','status':'unvalidated_framework','config':config,'protocol':PROTOCOL,'source_file':str(source),'source_sha256':__import__('hashlib').sha256(source.read_bytes()).hexdigest(),'paths':selected,'species':species,'events':events,'context_candidates':snapshots,'models':{},'tasks':{},'pending':['Computational tools and chemical decisions have not been validated.'],'comparison_window':None}
 # Preparation is structural only: conformer generation does not launch DFT or the API.
 from .models import build_models
 try:
  candidate=max(range(len(snapshots)),key=lambda i:len(snapshots[i]['nodes'])) if snapshots else None
  trial=deepcopy(project);build_models(trial,candidate);project=trial
  project['pending'].append('Common window and electronic-state assignments require agent review before calculations.')
 except Exception as exc:project['pending'].append('Model preparation pending: '+str(exc))
 write(root/'project.json',project)
 return {'root':str(root),'selected_paths':len(selected),'species':len(species),'events':len(events),'status':'unvalidated_framework'}
