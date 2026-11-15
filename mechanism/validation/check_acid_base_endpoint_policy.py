import sys,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup
setup()
from disk_backend.src.mechanism_search import run_job,_endpoint_status,_mol
from disk_backend.src.mechanism_io import _network,verify_result
from rdkit import Chem
# Phenoxide may be born as a local product; forbid only claiming a settled
# endpoint while a supported stronger acid is still present.
job={'reactants':['COC(=O)Oc1ccccc1',{'smiles':'[OH-]','count':2}],
 'target':{'smiles':'[O-]c1ccccc1'},'endpoint':{'level':'local'},
 'conditions':{'allow_thermal':False,'acid_base_reference':'aqueous_qualitative'},
 'search':{'depth':2,'budget':4,'local':96,'stop_after_paths':1,'time_budget_seconds':10}}
r=run_job(job,include_checkpoint=False);assert r['paths'],r['stop_reason'];n=_network(r);p=r['paths'][0];verify_result(r)
assert p['endpoint']['acid_base_relaxation_pending']
strict=json.loads(json.dumps(r['job']));strict['endpoint']={'level':'products','product_states':[{'smiles':'[O-]c1ccccc1','scope':'molecule'}]}
s=_endpoint_status(n,p['final_tokens'],strict,steps=p['steps'],initial=r['initial_tokens'],dependency_indices=p['target_dependency']['event_indices']);assert not s['complete']
# With the actual spare OH- equivalent, neutralize the carbonate acid and
# retain phenoxide legitimately. No blanket requirement for neutral products.
state=Counter(p['final_tokens']);finished=False
for combo in n.candidate_combinations(list(state.elements())):
 for edge in n.candidates(tuple(combo)):
  if edge['family']!='proton transfer' or (edge.get('proton_transfer_assessment') or {}).get('direction')!='favored':continue
  end=state-Counter(edge['reactant_tokens']);end.update(edge['product_tokens'])
  status=_endpoint_status(n,end.elements(),strict,steps=p['steps']+[edge],initial=r['initial_tokens'],dependency_indices=list(range(len(p['steps'])+1)))
  if status['complete']:
   n.validate_event(edge);assert sum(a.GetFormalCharge() for t in end for a in _mol(n,t).GetAtoms())==-2
   finished=True;break
 if finished:break
assert finished
# A target cannot override a reference-disfavored donor/base pair.
forced={'reactants':['Oc1ccccc1','COC(=O)[O-]'],'target':{'smiles':'[O-]c1ccccc1'},'conditions':{'allow_thermal':False,'acid_base_reference':'aqueous_qualitative'},'search':{'depth':1,'budget':1,'local':96,'time_budget_seconds':5}}
screened=run_job(forced,include_checkpoint=False);assert not screened['paths']
assert any(x.get('reason')=='proton_transfer_reference_screened' for x in screened['truncation_diagnostics'].get('records',[])) or 'proton_transfer_reference_screened' in str(screened['truncation_diagnostics'])
forced['conditions']['acid_base_reference']='none'
unscreened=run_job(forced,include_checkpoint=False);assert unscreened['paths']
(ROOT/'reports/pc_acid_base_fix/policy_checks.json').write_text(json.dumps({'raw_reverse_direction_generated_but_reference_flagged':True,'unknown_EWG_sites_not_screened':True,'local_phenoxide_birth_retained':True,'unsettled_product_endpoint_rejected':True,'spare_base_allows_phenoxide_endpoint':True,'ionic_energies_still_pending':True,'no_DFT':True},indent=2),encoding='utf-8')
print('PASS local versus settled endpoint, stoichiometric base inventory and charged-product retention')

