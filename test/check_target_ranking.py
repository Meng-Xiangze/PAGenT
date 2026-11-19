import sys
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles,_target_distance

def score(smiles,target):
    job=normalize_job({'reactants':[smiles]})
    network=_make_network(job)
    tokens,_=_source_roles(job,network)
    return _target_distance(network,tokens,target)
acid={'smarts':'[CX3](=[OX1])[O;+0;H1]','scope':'fragment'}
assert score('CC(=O)O',acid)==0
assert score('OC(C)=O',acid)==0
assert score('CC(=O)OC',acid)>0
assert score('CC(=O)[O-]',acid)>0
assert score('CC(=O)O',{'smiles':'CC(=O)O','scope':'molecule'})==0
assert score('CC(=O)OC',{'smiles':'CC(=O)O','scope':'molecule'})>0
print('Target ranking: atom permutations, OH count, charge and free-product attachment passed')
