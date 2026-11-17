import sys,json,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup,hydrolysis_path
setup()
from disk_backend.src.mechanism_search import run_job,_make_network,normalize_job,_source_roles,_mol
from disk_backend.src.mechanism_io import _network,verify_result
from collections import Counter
from rdkit import Chem
# A free molecular model proves alkyl-side substitution without a polymer name.
job={'reactants':['CC(=O)OCC','[18OH-]'],'target':{'smiles':'CC[18OH]'},'endpoint':{'level':'products','product_states':[{'smiles':'CC[18OH]','scope':'molecule'},{'smiles':'CC(=O)[O-]','scope':'molecule'}]},'conditions':{'allow_thermal':False},'search':{'depth':1,'budget':1,'local':96,'stop_after_paths':1,'time_budget_seconds':10}}
r=run_job(job,include_checkpoint=False);assert r['paths'],r['stop_reason'];n=_network(r);p=r['paths'][0]
assert hydrolysis_path(p,n,r['initial_tokens'],r['job'])
water=next(t for t in r['initial_tokens'] if sum(a.GetAtomicNum() not in (0,1) for a in _mol(n,t).GetAtoms())==1)
assert not hydrolysis_path(p,n,[t for t in r['initial_tokens'] if t!=water],r['job'])
wrong=json.loads(json.dumps(r['job']));wrong['endpoint']['product_states'].append({'smiles':'N','scope':'molecule'})
assert not hydrolysis_path(p,n,r['initial_tokens'],wrong)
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
# Check both acyl-side and alkyl-side CURRENT, independently replayed paths.
from disk_backend.src.mechanism_search import source_manifest
families_seen=set()
fixtures=ROOT/'validation/fixtures/current'
labels=['pet_base_terephthalate','pc_base_phenoxide_fragment','pla_acid_lactic_acid','pa6_acid_aminocaproate','pu_acid_carbamic_fragment','holdout_pbt_base_terephthalate','holdout_pa66_acid_adipic_acid']
for label in labels:
 rr=json.loads(gzip.decompress((fixtures/(label+'.result.json.gz')).read_bytes()));nn=_network(rr)
 assert rr['source_sha256']==source_manifest(),label
 assert verify_result(rr)['status']=='passed',label
 assert hydrolysis_path(rr['paths'][0],nn,rr['initial_tokens'],rr['job']),label
 families_seen.update(e['family'] for e in rr['paths'][0]['steps'])
for segment in ('AA','AT','TT'):
 label='pbat_base_chain_carboxylate_'+segment;rr=json.loads(gzip.decompress((fixtures/(label+'.result.json.gz')).read_bytes()));nn=_network(rr)
 assert rr['source_sha256']==source_manifest(),label
 assert verify_result(rr)['status']=='passed',label
 assert hydrolysis_path(rr['paths'][0],nn,rr['initial_tokens'],rr['job']),label
 families_seen.update(e['family'] for e in rr['paths'][0]['steps'])
assert 'nucleophilic carbonyl addition' in families_seen and 'nucleophilic substitution' in families_seen
(ROOT/'reports/state_pairing_fix/tests/net_hydrolysis_checks.json').write_text(json.dumps({'status':'passed','molecular_SN2_with_18O':True,'missing_reagent_rejected':True,'wrong_endpoint_rejected':True,'reverse_addition_rejected':True,'side_branch_substitution_rejected':True,'current_general_hydrolysis_models':7,'current_PBAT_segments':3,'same_core_source_verified':True,'acyl_and_alkyl_families_seen':True,'no_DFT':True},indent=2),encoding='utf-8')
print('PASS net-edit hydrolysis acceptance: both sides, isotope source, inventory, endpoints, reverse and spectator controls')
