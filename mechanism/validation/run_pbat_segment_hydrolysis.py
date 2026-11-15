import sys,json,time,os,networkx as nx
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from disk_backend.src.polymer_context import context_from_repeat_smiles,serialize_provider
from disk_backend.src.mechanism_search import run_job
T={'A':'[*:1]C(=O)CCCCC(=O)[*:2]','T':'[*:1]C(=O)c1ccc(C(=O)[*:2])cc1','B':'[*:1]OCCCCO[*:2]'}
OUT=Path(os.environ.get('MECHANISM_PBAT_OUT','outputs'));OUT.mkdir(parents=True,exist_ok=True)
CP=Path(os.environ.get('MECHANISM_PBAT_CP','outputs'));CP.mkdir(parents=True,exist_ok=True)
base=context_from_repeat_smiles(T,sequence=['A','B','A','B','T','B','T','B'],minimum_repeats=1,atom_budget=140)
for name,index in [('AA',1),('AT',3),('TT',5)]:
 c=base.provider.seed(index=index,atom_budget=140)
 active=set(c.active);c=c.materialize(active)['context']
 c.active=set().union(*(set(nx.single_source_shortest_path_length(c.graph,a,cutoff=2)) for a in active))
 job={'mode':'paths','contexts':[{'id':'PBAT_'+name,'snapshot':c.snapshot(),'provider':serialize_provider(c.provider)}],
 'reactants':[{'smiles':'[OH-]','count':1,'role':'base'},{'smiles':'O','count':2,'role':'solvent'}],
 'target':{'smarts':'[CX3](=[OX1])[O-]','scope':'polymer_fragment'},
 'endpoint':{'level':'products','product_states':[{'smarts':'[CX3](=[OX1])[O-]','scope':'polymer_fragment'},{'smarts':'[O;+0;H1]-[CX4]','scope':'polymer_fragment'}],
             'forbidden_product_states':[{'smarts':'[O;+1]','scope':'polymer_fragment'},{'smarts':'[O;-1]-[CX4]','scope':'polymer_fragment'}]},
 'conditions':{'allow_thermal':False,'enable_ionic':True,'max_photons':0},
 'search':{'local':16,'beam':8,'family_cap':32,'depth':12,'budget':100,'stop_after_paths':1,'time_budget_seconds':120}}
 (OUT/('pbat_segment_hydrolysis_'+name+'_job.json')).write_text(json.dumps(job))
 print('START',name,'atoms',len(c.graph),'active',len(c.active),flush=True)
 from run_typical_acceptance import hydrolysis_path,inverse_roundtrip
 def accept(path,network,session):return hydrolysis_path(path,network,session['start'],session['job']) and not inverse_roundtrip(path)
 t=time.monotonic();r=run_job(job,path_acceptor=accept,checkpoint_path=CP/('pbat_segment_hydrolysis_'+name+'.checkpoint.json.gz'),include_checkpoint=False)
 import psutil
 r['benchmark_runtime']={'seconds':time.monotonic()-t,'process_peak_rss_MiB':psutil.Process().memory_info().peak_wset/1024**2,'memory_scope':'cumulative process peak across AA/AT/TT'}
 (OUT/('pbat_segment_hydrolysis_'+name+'_result.json')).write_text(json.dumps(r,ensure_ascii=False))
 print(name,round(time.monotonic()-t,2),r['stop_reason'],r['expanded'],len(r['paths']),flush=True)
 for p in r['paths']:
  maps=set(p['target_dependency']['target_atom_maps'])
  if any(x.get('before')==2 and x.get('after')==1 and set(e['source_atom_maps'][i] for i in x['atoms'])<=maps for e in p['steps'] if e['family']=='nucleophilic carbonyl addition' for x in e.get('physical_edits',[])):
   print('HYDROLYSIS',name,[e['family'] for e in p['steps']],flush=True)
