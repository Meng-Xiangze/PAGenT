import sys,json,gzip,copy
from pathlib import Path
ROOT=(Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0,str(ROOT))
FIXTURES=ROOT.parent/'test/fixtures'
from acceptance import setup
setup()
from disk_backend.src.mechanism_search import _endpoint_status,normalize_job,_endpoint_distance,_endpoint_local_hit,run_job
from disk_backend.src.mechanism_io import _network

def load(path):
 r=json.loads(gzip.decompress((FIXTURES/('endpoint_'+Path(path).name)).read_bytes()));return r,_network(r)
strict={'level':'products','product_states':[{'smarts':'[CX3](=[O;+0])[O;+0;H1]','scope':'polymer_fragment'},{'smarts':'[O;+0;H1]-[CX4]','scope':'polymer_fragment'}],'forbidden_product_states':[{'smarts':'[O;+1]','scope':'polymer_fragment'},{'smarts':'[O;-1]','scope':'polymer_fragment'}],'catalysts':[{'smiles':'[OH3+]','scope':'molecule'}]}
for name in ('pla_acid_lactic_acid','pu_acid_carbamic_fragment'):
 r,n=load('outputs/rule_revision/'+name+'.result.json.gz');p=r['paths'][0];job=normalize_job({**r['job'],'endpoint':strict})
 report=_endpoint_status(n,p['final_tokens'],job,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices'])
 assert not report['complete']
 local=copy.deepcopy(job);local['endpoint']['level']='local'
 assert _endpoint_status(n,p['final_tokens'],local,steps=p['steps'])['complete']
 assert _endpoint_local_hit(n,p['final_tokens'],job) and _endpoint_distance(n,p['final_tokens'],job)>0
# A deliberate charged-product query is valid; neutrality is not imposed.
# The current acid path holds the charge on the carbonyl oxygen.
r,n=load('outputs/rule_revision/pu_acid_carbamic_fragment.result.json.gz');p=r['paths'][0]
charged=normalize_job({**r['job'],'endpoint':{'level':'products','product_states':[{'smarts':'[C](=[O;+1;H1])[OH]','scope':'polymer_fragment'}]}})
assert _endpoint_status(n,p['final_tokens'],charged,steps=p['steps'])['complete']
# Merely swapping protons between the supplied acid and spectator water is not catalysis.
r,n=load('outputs/endpoint_revision/diagnostic_pu_acid_carbamic_fragment_cycle.result.json.gz');p=r['paths'][0]
job=normalize_job(r['job']);report=_endpoint_status(n,p['final_tokens'],job,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices'])
assert not report['complete'] and report['catalysts'][0]['status']=='off_target_dependency'
# Spectator acid is permitted at a products endpoint, but cannot satisfy a cycle endpoint.
r,n=load('outputs/endpoint_revision/pu_acid_carbamic_fragment_products.result.json.gz');p=r['paths'][0];job=normalize_job(r['job'])
report=_endpoint_status(n,p['final_tokens'],job,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices'])
assert report['complete'] and report['catalysts'][0]['status']=='spectator'
job['endpoint']['level']='cycle'
assert not _endpoint_status(n,p['final_tokens'],job,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices'])['complete']

# Reproduce completion on another fragment while the local alcohol target is carried unchanged.
from disk_backend.src.mechanism_search import _restore,_register_path,Selector
from collections import Counter
r,n=load('outputs/rule_revision/pu_acid_carbamic_fragment.result.json.gz');p=r['paths'][0]
session=_restore(FIXTURES/'endpoint_pu_acid_carbamic_fragment.checkpoint.json.gz')
session['job']=normalize_job({**r['job'],'endpoint':strict})
session['paths']=[];session['path_keys']=[]
base=session['nodes'][p['node_id']];state=Counter(base['tokens']);chosen=None
for combo in n.candidate_combinations(state):
 for edge in n.candidates(tuple(combo)):
  if edge['family']!='proton transfer':continue
  after=state-Counter(edge['reactant_tokens']);after.update(edge['product_tokens'])
  status=_endpoint_status(n,after.elements(),session['job'],steps=p['steps']+[edge],initial=r['initial_tokens'])
  if status['complete'] and p['target_token'] not in edge['product_tokens']:
   chosen=edge;break
 if chosen:break
assert chosen
n.validate_event(chosen)
after=state-Counter(chosen['reactant_tokens']);after.update(chosen['product_tokens'])
session['events']['endpoint-test']=chosen
session['nodes']['endpoint-test']={**base,'tokens':sorted(after.elements()),'parent':p['node_id'],'event':'endpoint-test'}
assert _register_path(session,'endpoint-test',Selector(n),n)
assert session['paths'] and session['paths'][0]['target_token']==p['target_token']
print('PASS endpoint regressions: old partials, allowed ions, spectators, fake cycle and retained-target completion')
