import sys,json,importlib,unittest,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
for source in (ROOT/'disk_backend/src').glob('*.py'):
    if source.stem!='__init__':sys.modules[source.stem]=importlib.import_module('disk_backend.src.'+source.stem)
from disk_backend.src.mechanism_search import run_job,source_manifest
import mechanism_api as api
import check_context_event_bridge as context_checks
suite=unittest.defaultTestLoader.loadTestsFromTestCase(context_checks.ContextEventBridgeChecks)
result=unittest.TextTestRunner(verbosity=1).run(suite)
assert result.wasSuccessful()
runpy.run_path(str(ROOT/'validation/check_mechanism_conditions.py'),run_name='__main__')
runpy.run_path(str(ROOT/'validation/check_target_ranking.py'),run_name='__main__')
job={'mode':'network','reactants':['CC','O'],'conditions':{'enable_ionic':False},'search':{'budget':3,'depth':2,'beam':4,'family_cap':8,'local':4,'time_budget_seconds':10}}
full=api.run_task(job);sliced=api.run_task(job,stop_after_combinations=1)
for _ in range(30):
    if sliced['stop_reason']!='combination_slice':break
    sliced=api.resume_task(sliced['checkpoint'],stop_after_combinations=1)
assert full['network']==sliced['network'] and full['paths']==sliced['paths']
verification=api.verify_result(full)
assert not run_job({'reactants':['C'],'target':{'smiles':'C'},'search':{'depth':0,'budget':1}})['paths']
first=[]
def accept(path,network,session):
    value=min(path['target_dependency']['target_atom_maps'])
    if not first:first.append(value)
    return value!=first[0]
target_job={'reactants':['CCC'],'target':{'smiles':'[CH3]'},'conditions':{'enable_ionic':False},'search':{'budget':2,'depth':1,'local':16,'stop_after_paths':1,'time_budget_seconds':10}}
found=run_job(target_job,path_acceptor=accept)
assert found['paths'] and found['stop_reason']=='path_limit'
assert min(found['paths'][0]['target_dependency']['target_atom_maps'])!=first[0]
via_job={'reactants':['CC','O'],'target':{'smiles':'C'},'constraints':{'via':[{'smiles':'[CH3]'}],'ordered':[{'smiles':'[CH3]'}, {'smiles':'C'}],'scope':'target_dependency'},'conditions':{'enable_ionic':False},'search':{'budget':20,'depth':3,'local':16,'beam':8,'family_cap':32,'stop_after_paths':1,'time_budget_seconds':10}}
assert run_job(via_job,include_checkpoint=False)['paths']
continuation_job={'reactants':['CCC','O'],'target':{'smiles':'C'},'conditions':{'enable_ionic':False},'search':{'budget':20,'depth':3,'local':16,'beam':8,'family_cap':32,'stop_after_paths':1,'time_budget_seconds':10}}
import tempfile
(ROOT/'work').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=ROOT/'work') as scratch:
    checkpoint=Path(scratch)/'frontier.json.gz'
    one=api.run_task(continuation_job,db_path=checkpoint)
    more=api.resume_task(checkpoint,stop_after_paths=3)
    assert len(one['paths'])==1 and len(more['paths'])>=2
    assert api.inspect_checkpoint(checkpoint)['counts']['paths']==len(more['paths'])
from disk_backend.src.mechanism_search import normalize_job,_make_network,_source_roles
oxygen_channels={}
for term in ('a1Delta_g','X3Sigma_g-'):
    definition=normalize_job({'reactants':['CC=C',{'smiles':'[18O]=[18O]','oxygen_term':term,'role':'oxygen'}],'conditions':{'enable_ionic':False},'search':{'local':96}})
    network=_make_network(definition);tokens,_=_source_roles(definition,network)
    channels=[e for e in network.candidates(tuple(tokens)) if 'singlet' in e['family'].lower()]
    for event in channels:network.validate_event(event)
    oxygen_channels[term]=len(channels)
    for token in tokens:
        if token.startswith('O|'):assert not network.excitation(token)
assert oxygen_channels['a1Delta_g']>0 and oxygen_channels['X3Sigma_g-']==0
assert 'pyscf' not in sys.modules
report={'status':'passed','context_checks':result.testsRun,'condition_checks':'passed','target_ranking':'passed','resume_equivalence':True,'initial_target_not_new':True,'predicate_dedup_regression':True,'via_ordered_dependency_query':True,'verification':verification,'source_sha256':source_manifest(),'no_DFT':True,'resume_after_path_limit_with_increased_quota':True,'durable_resume_checkpoint':True,'isotope_labelled_singlet_oxygen_channels':oxygen_channels,'no_direct_O2_excitation':True}
(ROOT/'reports').mkdir(exist_ok=True)
(ROOT/'reports/kernel_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('PASS kernel, conditions, queries and checkpoint checks')
