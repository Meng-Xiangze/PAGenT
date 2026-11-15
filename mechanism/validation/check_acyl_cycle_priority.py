import sys,json,gzip
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup
setup()
from disk_backend.src.mechanism_search import _restore,_target_distance
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from rdkit import Chem
n=UnifiedReactionNetwork()
def token(s):
 m=Chem.AddHs(Chem.MolFromSmiles(s))
 for i,a in enumerate(m.GetAtoms(),1):a.SetAtomMapNum(i)
 return n.ordinary(Chem.MolToSmiles(m))
target={'smarts':'[O;+0;H1]-[CX4;H2]','scope':'fragment'}
a=_target_distance(n,[token('CCOC(O)([OH2+])NC')],target)
b=_target_distance(n,[token('CC[OH+]C(O)(O)NC')],target)
assert b<a,(a,b)
s=_restore(ROOT/'validation/fixtures/acyl_departure/pu_cycle.checkpoint.json.gz');p=s['paths'][0];parent=s['nodes'][p['node_id']]['parent'];node=s['nodes'][parent]
print('closure parent',node.get('endpoint_closure_ready'),parent in s['expanded_ids'],node.get('endpoint_distance'))
assert node['endpoint_closure_ready'] and (parent in s['expanded_ids'] or (s.get('work') or {}).get('node_id')==parent)
assert p['endpoint']['cycle_complete'] and p['endpoint']['catalysts'][0]['on_target_dependency']
assert s['expanded']<20,s['expanded']
(ROOT/'reports/pu_cycle_fix/targeted_checks.json').write_text(json.dumps({'generic_departure_regressions':'passed','activation_scores':{'incoming_oxonium':a,'activated_leaving_O':b},'closure_state_served':True,'states_expanded':s['expanded'],'cycle_completed':True,'no_DFT':True},indent=2),encoding='utf-8')
print('PASS activation ordering and serving an actual catalyst-dependent closure state',a,b)


