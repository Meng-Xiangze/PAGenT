import sys
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[1] / 'mechanism')))
from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles,_protonation_compatible

def compatible(smi,spec):
 job=normalize_job({'reactants':[smi]});n=_make_network(job);ts,_=_source_roles(job,n)
 return _protonation_compatible(n,ts[0],spec)
alcohol={'smarts':'[O;+0;H1]-[CX4;H2]','scope':'fragment'}
assert compatible('CC[OH2+]',alcohol)
assert compatible('CC[O-]',alcohol)
assert not compatible('CC[OH+]C',alcohol)
assert not compatible('CCOC',alcohol)
assert not compatible('C=C',alcohol)
acid={'smarts':'[CX3](=[OX1])[O;+0;H1]','scope':'fragment'}
assert compatible('CC(O)=[OH+]',acid)
assert compatible('CC(=O)[O-]',acid)
assert not compatible('CC(=O)OC',acid)
assert not compatible('CC(O)(O)OC',acid)
print('PASS generic proton-only closure eligibility: alcohol, ether, acid, ester and tetrahedral controls')
