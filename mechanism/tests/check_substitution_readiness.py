"""Generic neutral-donor/leaving-group gate; no polymer-specific mechanism."""
import json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'validation'))
from run_typical_acceptance import setup
setup()
from disk_backend.src import ionic_event_rules as ir
from disk_backend.src.chemical_state import assign_global_maps,validate_molecule
from disk_backend.src.event_policy import validate_event
from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles
models=[('methyl_ester_water','CC(=O)OC','O',False),('ethyl_ester_water','CC(=O)OCC','O',False),
 ('secondary_ester_water','CC(=O)OC(C)C','O',False),('carbonate_water','COC(=O)OCC','O',False),
 ('neutral_alcohol_ester','CC(=O)OCC','CO',False),('neutral_amine_unactivated_ester','CC(=O)OC','N',False),
 ('ethyl_ester_hydroxide','CC(=O)OCC','[OH-]',True),('ester_alkoxide','CC(=O)OC','C[O-]',True),
 ('carbonyl_protonated_ester_water','CC(=[OH+])OCC','O',True),
 ('alkoxy_protonated_ester_water','CC(=O)[OH+]CC','O',True),
 ('amine_methyl_bromide','CBr','N',True),('water_sulfonate','CS(=O)(=O)OCC','O',True)]
rows=[]
for name,a,b,expected in models:
 events=ir.generate(assign_global_maps([a,b]));sn2=[e for e in events if e['family']=='nucleophilic substitution']
 assert bool(sn2)==expected,(name,len(sn2))
 for event in sn2:
  assert event['substitution_readiness'];validate_event(event)
  for product in event['products']:validate_molecule(product)
 rows.append({'id':name,'SN2_events':len(sn2),'expected_admissible':expected,'readiness':[e['substitution_readiness'] for e in sn2]})
# Separate legitimate ions remain valid states; that does not authorize their
# generation from any neutral reactants by an arbitrary substitution.
validate_molecule('CC(=O)[O-].CC[OH2+]')
# The typed-polymer rule adapter uses the very same gate, without a target.
job=normalize_job({'polymer':{'repeat_smiles':'[*:1]OC(C)C(=O)[*:2]','minimum_repeats':3,'initial_active':'materialized','atom_budget':180},'reactants':['O'],'conditions':{'allow_thermal':False},'search':{'local':128,'atom_limit':180}})
n=_make_network(job);start,_=_source_roles(job,n)
assert not any(e['family']=='nucleophilic substitution' for e in n.candidates(tuple(start)))
print(json.dumps({'status':'passed','models':rows,'independent_ion_pair_not_banned':True,'typed_adapter_same_gate_without_target':True,'no_DFT':True},ensure_ascii=False))
