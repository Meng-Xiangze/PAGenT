import sys
from pathlib import Path
ROOT=(Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0,str(ROOT))
from acceptance import setup, hydrolysis_path
setup()
from disk_backend.src.mechanism_search import _make_network,normalize_job,_source_roles,_mol
from collections import Counter
# A real addition followed by its reverse is not a net hydrolysis.
j=normalize_job({'reactants':['CC(=O)OCC','[OH-]'],'target':{'smiles':'CC(=O)OCC'},'conditions':{'allow_thermal':False}});n=_make_network(j);start,_=_source_roles(j,n)
a=next(e for e in n.candidates(tuple(start)) if e['family']=='nucleophilic carbonyl addition')
mid=Counter(start)-Counter(a['reactant_tokens']);mid.update(a['product_tokens']);back=None
for e in n.candidates(tuple(a['product_tokens'])):
 end=mid-Counter(e['reactant_tokens']);end.update(e['product_tokens'])
 if end==Counter(start):back=e;break
assert back
p={'steps':[a,back],'final_tokens':start,'target_token':start[0],'photons':0,'target_dependency':{'event_indices':[0,1],'target_atom_maps':[x.GetAtomMapNum() for x in _mol(n,start[0]).GetAtoms() if x.GetAtomicNum()!=1]}}
assert not hydrolysis_path(p,n,start,j)
# A valid substitution in another component must not count as ester cleavage.
j=normalize_job({'reactants':['CC(=O)OCC','CCCl','[OH-]'],'target':{'smiles':'CCO'},'conditions':{'allow_thermal':False}});n=_make_network(j);start,_=_source_roles(j,n)
chloride=next(t for t in start if any(a.GetSymbol()=='Cl' for a in _mol(n,t).GetAtoms()));base=next(t for t in start if sum(a.GetAtomicNum() not in (0,1) for a in _mol(n,t).GetAtoms())==1)
e=next(e for e in n.candidates((chloride,base)) if e['family']=='nucleophilic substitution');end=Counter(start)-Counter(e['reactant_tokens']);end.update(e['product_tokens']);target=next(t for t in e['product_tokens'] if any(a.GetSymbol()=='C' for a in _mol(n,t).GetAtoms()))
p={'steps':[e],'final_tokens':list(end.elements()),'target_token':target,'photons':0,'target_dependency':{'event_indices':[0],'target_atom_maps':[a.GetAtomMapNum() for a in _mol(n,target).GetAtoms() if a.GetAtomicNum()!=1]}}
assert not hydrolysis_path(p,n,start,j)
print('PASS net-edit hydrolysis acceptance: reverse and spectator controls')
