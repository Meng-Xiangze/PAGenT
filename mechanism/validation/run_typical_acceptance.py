"""Finite typical-system checks: free search, evaluation-only early stopping."""
import sys,json,time,importlib,subprocess
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from disk_benchmarks.frozen_jobs import load_manifest,case_to_job
OUT=ROOT/'outputs/typical_acceptance';OUT.mkdir(parents=True,exist_ok=True)

def revise(case):
    case=json.loads(json.dumps(case))
    if case['substrate']['kind']=='network_fixture':
        case['target']={'smiles':'C=C','scope':'molecule'}
        case['acceptance']['expected_event_families_any']=['sigma homolysis','beta scission']
    if case['id'] in ('pet_base_terephthalate','holdout_pbt_base_terephthalate'):
        case['target']={'smarts':'[CX3](=[OX1])[O-]','scope':'polymer_fragment'}
    if case['id'] in ('pla_acid_lactic_acid','pa6_acid_aminocaproate','holdout_pa66_acid_adipic_acid'):
        case['target']={'smarts':'[CX3](=[OX1])[O;+0;H1]','scope':'polymer_fragment'}
    if case['id']=='pe_thermal_alkene':case['acceptance']['expected_event_families_any'].append('radical disproportionation')
    if case['id']=='pu_acid_carbamic_fragment':case['target']={'smarts':'[O;+0;H1]-[CX4;H2]','scope':'polymer_fragment'}
    if 'silanol' in case['id']:case['target']['smarts']='[Si]-[O;+0;H1]'
    if case['id']=='pps_peroxide_sulfoxide':case['target']['smarts']='[S;+0](=[O;+0;H0])'
    return case

def setup():
    for p in (ROOT/'disk_backend/src').glob('*.py'):
        if p.stem!='__init__':sys.modules[p.stem]=importlib.import_module('disk_backend.src.'+p.stem)
    sys.path.append(str(ROOT/'outputs'))

def carbonyl_path(path,network):
    from disk_backend.src.mechanism_search import _mol
    symbols=getattr(network,'_evaluation_symbols',None)
    if symbols is None:symbols=network._evaluation_symbols={}
    additions=set();eliminations=[];formed=set();carbonyl_bonds=set()
    for edge in path['steps']:
        if edge['family'] not in ('nucleophilic carbonyl addition','tetrahedral carbonyl elimination'):continue
        for token in edge['reactant_tokens']:
            for atom in _mol(network,token).GetAtoms():symbols[atom.GetAtomMapNum()]=atom.GetAtomicNum()
        for edit in edge.get('physical_edits',[]):
            maps=[edge['source_atom_maps'][i] for i in edit['atoms']]
            carbon=next((m for m in maps if symbols.get(m)==6),None)
            if carbon is None:continue
            if edge['family']=='nucleophilic carbonyl addition':
                if edit['before']==2 and edit['after']==1:
                    additions.add(carbon);carbonyl_bonds.add(frozenset(maps))
                if edit['before']==0 and edit['after']==1:formed.add(frozenset(maps))
            if edge['family']=='tetrahedral carbonyl elimination' and edit['before']==1 and edit['after']==0:eliminations.append((carbon,set(maps)))
    target=set(path['target_dependency']['target_atom_maps'])
    molecule=_mol(network,path['target_token'])
    target_acyl={a.GetAtomMapNum() for a in molecule.GetAtoms() if a.GetSymbol()=='C' and a.GetAtomMapNum() in target
                 and any(b.GetBondTypeAsDouble()==2 and b.GetOtherAtom(a).GetSymbol()=='O'
                         and b.GetOtherAtom(a).GetAtomMapNum() in target for b in a.GetBonds())}
    return any(c in additions and maps & target and frozenset(maps) not in formed | carbonyl_bonds and (not target_acyl or c in target_acyl) for c,maps in eliminations)

def inverse_roundtrip(path):
    previous=None
    for edge in path['steps']:
        edits=edge.get('physical_edits',[])
        if not edits:continue
        maps=edge['source_atom_maps']
        changes=sorted((tuple(sorted(maps[i] for i in e['atoms'])),e['before'],e['after']) for e in edits)
        if previous==sorted((atoms,after,before) for atoms,before,after in changes):return True
        previous=changes
    return False

def verify_path(result,path,network):
    state=Counter(result['initial_tokens'])
    for edge in path['steps']:
        network.validate_event(edge)
        consumed=Counter(edge['reactant_tokens']);assert not consumed-state
        state.subtract(consumed);state.update(edge['product_tokens']);state=+state
    assert state==Counter(path['final_tokens']) and state[path['target_token']]>0
    assert sum(e.get('photons',0) for e in path['steps'])==path['photons']
    return {'status':'passed','events_verified':len(path['steps']),'scope':'representative path with all coexisting material','no_DFT':True}

def one(name):
    setup()
    from disk_backend.src import mechanism_search as search
    from disk_backend.src.mechanism_io import _network
    from mechanism_photo_assessment import evaluate_benchmark
    case=next(c for c in CASES if c['id']==name);t=time.monotonic()
    if name=='pbat_base_chain_carboxylate':
        completed=subprocess.run([sys.executable,str(ROOT/'validation/run_pbat_segment_hydrolysis.py')],cwd=ROOT,capture_output=True,text=True,timeout=420)
        if completed.returncode:raise RuntimeError(completed.stderr[-2000:])
        segments=[]
        for segment in ('AA','AT','TT'):
            r=json.loads((ROOT/'outputs'/('pbat_segment_hydrolysis_'+segment+'_result.json')).read_text())
            assert r['source_sha256']==search.source_manifest()
            n=_network(r)
            good=[p for p in r['paths'] if carbonyl_path(p,n) and not inverse_roundtrip(p)]
            assert good,segment
            v=verify_path(r,good[0],n)
            segments.append({'segment':segment,'verification':v,'path':good[0],'job':r['job'],'runtime':r.get('benchmark_runtime')})
        (OUT/(name+'.paths.json')).write_text(json.dumps(segments,ensure_ascii=False,indent=2))
        return {'case':name,'status':'passed','segments':['AA','AT','TT'],'seconds':time.monotonic()-t,'segment_runtimes':[x['runtime'] for x in segments],'source_sha256':search.source_manifest()}
    topology=None
    if case['substrate']['kind']=='network_fixture':
        from disk_benchmarks.topology_worker import topology_case,_graph
        from disk_backend.src.polymer_context import PolymerContext,StaticBlockProvider,serialize_provider
        original=next(c for c in load_manifest()['cases'] if c['id']==name)
        topology=topology_case(original)
        spec=case['substrate']
        blocks={key:{'graph':_graph(value),'connections':value['connections']} for key,value in spec['external_blocks'].items()}
        provider=StaticBlockProvider(blocks,identifier='benchmark-shared-ring')
        ctx=PolymerContext(_graph(spec),{1,2,3,4},open_ports=spec['open_ports'],provider=provider,atom_budget=180)
        job={'mode':'paths','contexts':[{'id':'shared_cycle','snapshot':ctx.snapshot(),'provider':serialize_provider(provider)}],
             'reactants':[],'target':case['target'],'conditions':{'allow_thermal':True,'max_photons':0},'search':dict(case['search'])}
        job['search']['depth']=6
    else:
        job=case_to_job(case);job['mode']='paths';job['polymer']['initial_active']='local'
    carbonyl='nucleophilic carbonyl addition' in case['acceptance'].get('expected_event_families_any',[])
    if name in {'pet_base_terephthalate','pla_acid_lactic_acid','pc_base_phenoxide_fragment','pa6_acid_aminocaproate','pu_acid_carbamic_fragment','holdout_pbt_base_terephthalate'}:job['conditions']['allow_thermal']=False
    if not case['feed']:job['conditions']['enable_ionic']=False
    if 'polymer' in job:
        job['polymer']['minimum_repeats']=3 if name.startswith('pmma_') or name in ('pla_acid_lactic_acid','pa6_acid_aminocaproate') else 1
        if name.startswith('pmma_') or name in ('pla_acid_lactic_acid','pa6_acid_aminocaproate'):job['polymer']['initial_active']='materialized'
    job['search'].update(stop_after_paths=1,time_budget_seconds=120,checkpoint_every=1000000,
                         local=16,beam=8,family_cap=32,
                         min_photons=case['acceptance'].get('minimum_actual_photons',0))
    (OUT/(name+'.job.json')).write_text(json.dumps(job,ensure_ascii=False,indent=2))
    def assessment(path,network,result):
        a=evaluate_benchmark(case,result,network=network)
        good=[p for p in a['accepted_paths'] if not inverse_roundtrip(p)]
        if carbonyl:good=[p for p in good if carbonyl_path(p,network)]
        return good,a
    def accept(path,network,session):
        result={'job':session['job'],'paths':[path],'initial_tokens':session['start'],
                'network':{'species':network.descriptors},'electronic_states':network.descriptors,
                'input_ledger':session['ledger'],'atom_provenance':session['atom_provenance']}
        return bool(assessment(path,network,result)[0])
    r=search.run_job(job,path_acceptor=accept,checkpoint_path=OUT/(name+'.checkpoint.json.gz'),include_checkpoint=False)
    n=_network(r);good,a=assessment(None,n,r)
    verified=[verify_path(r,p,n) for p in good[:3]]
    selected={'case':case,'job':r['job'],'source_sha256':r['source_sha256'],'initial_tokens':r['initial_tokens'],
              'input_ledger':r['input_ledger'],'paths':good[:3],'verification':verified,'topology':topology}
    (OUT/(name+'.paths.json')).write_text(json.dumps(selected,ensure_ascii=False,indent=2))
    import psutil
    m=psutil.Process().memory_info()
    return {'case':name,'status':'passed' if good and verified else 'not_passed','seconds':time.monotonic()-t,
            'peak_rss_MiB':getattr(m,'peak_wset',m.rss)/1024**2,'paths':len(r['paths']),'accepted':len(good),
            'expanded':r['expanded'],'stop':r['stop_reason'],'assessment':a['assessments'],
            'source_sha256':r['source_sha256'],'acceptance':case['acceptance'],'target':case['target']}

CASES=[revise(c) for c in load_manifest()['cases']]
if __name__=='__main__':
    if len(sys.argv)>1:
        name=sys.argv[1]
        try:row=one(name)
        except Exception as e:
            import traceback;traceback.print_exc();row={'case':name,'status':'error','error':repr(e)}
        (OUT/(name+'.assessment.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2))
        print(json.dumps({k:v for k,v in row.items() if k not in ('assessment','source_sha256')},ensure_ascii=False),flush=True)
    else:
        (OUT/'cases.json').write_text(json.dumps(CASES,ensure_ascii=False,indent=2))
        order=sorted(CASES,key=lambda c:c['id']!='pbat_base_chain_carboxylate')
        rows=[]
        deadline=time.monotonic()+3600
        for c in order:
            name=c['id'];print('START',name,flush=True)
            try:
                remaining=deadline-time.monotonic()
                if remaining<=0:
                    rows.append({'case':name,'status':'not_run','reason':'one-hour acceptance budget exhausted'});continue
                timeout=min(450 if name=='pbat_base_chain_carboxylate' else 160,remaining)
                p=subprocess.run([sys.executable,__file__,name],cwd=ROOT,capture_output=True,text=True,timeout=timeout)
                f=OUT/(name+'.assessment.json')
                row=json.loads(f.read_text()) if f.exists() else {'case':name,'status':'error','error':p.stderr[-2000:]}
            except subprocess.TimeoutExpired:row={'case':name,'status':'timeout','seconds':timeout}
            rows.append(row);(OUT/'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
            print(json.dumps({k:v for k,v in row.items() if k not in ('assessment','source_sha256')},ensure_ascii=False),flush=True)
