import sys,json
from pathlib import Path
R=(Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0,str(R))
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.mechanism_search import _mol
from disk_backend.src.mechanism_io import _network
from rdkit import Chem
checks=[]
for substrate in ['CC(=O)C','CC(=O)OC','CC(=O)N']:
 n=UnifiedReactionNetwork(limit=128,atom_limit=180,enable_ionic=False);t=n.initial(substrate);a=next(e for e in n.excitation(t) if e.get('photons'))
 alphas=[e for e in n.candidates(a['product_tokens']) if e['family']=='excited carbonyl alpha cleavage'];assert alphas
 for e in alphas:
  assert all(n.descriptor(t)['kind']=='ordinary_graph' for t in e['product_tokens']);assert not n.state_channels(e['product_tokens']);assert n.validate_event(e)['valid']
 checks.append({'substrate':substrate,'direct_alpha_channels_verified':len(alphas)})
n=UnifiedReactionNetwork(limit=128,atom_limit=180,enable_ionic=False);t=n.initial('C=O');a=next(e for e in n.excitation(t) if e.get('photons'))
assert not [e for e in n.candidates(a['product_tokens']) if e['family']=='excited carbonyl alpha cleavage']
checks.append({'substrate':'C=O','direct_alpha_channels_verified':0})
print(json.dumps(checks))
