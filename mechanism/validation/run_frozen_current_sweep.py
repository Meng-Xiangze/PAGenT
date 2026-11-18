"""One bounded sweep of existing typical inputs; no chemistry/kernel edits."""
import sys,os,json,gzip,time,hashlib,subprocess,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from run_typical_acceptance import CASES,setup,hydrolysis_path,inverse_roundtrip,cleaves_element_pair,verify_path
from case_input import read_case
OUT=ROOT/os.environ.get('MECHANISM_SWEEP_OUT','outputs/academic_review_sweep');OUT.mkdir(parents=True,exist_ok=True)

def selector(smarts,scope='polymer_fragment',**kw):return {'smarts':smarts,'scope':scope,**kw}
def endpoint(group,target):
    ep={'level':'products','product_states':[target], 'forbidden_product_states':[], 'catalysts':[]}
    oxygen_cleanup=[selector('[O;+1]'),selector('[O;-1]-[CX4]')]
    acid=selector('[CX3](=[O;+0])[O;+0;H1]');alcohol=selector('[O;+0;H1]-[CX4]')
    if group=='base_ester':ep.update(product_states=[target,alcohol],forbidden_product_states=oxygen_cleanup)
    elif group=='acid_alcohol':ep.update(level='cycle',product_states=[acid,alcohol],forbidden_product_states=oxygen_cleanup,catalysts=[{'smiles':'[OH3+]','scope':'molecule'}])
    elif group=='acid_amide':ep.update(product_states=[acid,selector('[$([N;+0;X3;H2]),$([N;+1;X4;H3])]-[CX4]')],forbidden_product_states=oxygen_cleanup,catalysts=[{'smiles':'[OH3+]','scope':'molecule'}])
    elif group=='base_carbonate':ep.update(product_states=[target,selector('[CX3](=[O;+0])-[$([O;+0;H1]),$([O;-1])]')],forbidden_product_states=oxygen_cleanup)
    elif group=='acid_siloxane':ep.update(level='cycle',product_states=[selector('[Si]-[O;+0;H1]',count=2)],forbidden_product_states=[selector('[O;+1]')],catalysts=[{'smiles':'[OH3+]','scope':'molecule'}])
    elif group=='peroxide_oxidation':ep['product_states']=[target,{'smiles':'O','scope':'molecule'}]
    elif group=='halide_substitution':ep['product_states']=[target,{'smiles':'[Br-]','scope':'molecule'}]
    elif group=='hydrogen_halide_elimination':ep['product_states']=[target,selector('[#6]=[#6]')]
    else:ep={'level':'local'}
    return ep

def prepare():
    if (OUT/'summary.json').exists() or any(OUT.glob('*.assessment.json')):
        raise RuntimeError('Sweep output must be empty; refusing to reuse prior assessments')
    setup()
    from disk_backend.src.mechanism_search import source_manifest
    manifest=json.loads((ROOT/'reports/current_typical_sweep/frozen_run_manifest.json').read_text(encoding='utf-8'))
    manifest['historical_source_sha256']=manifest['source_sha256']
    manifest['source_sha256']=source_manifest()
    manifest['acceptance_policy']='net_hydrolysis_v1'
    manifest['hydrolysis_family_filter']=False
    manifest['validation_source_sha256']={name:hashlib.sha256((ROOT/'validation'/name).read_bytes()).hexdigest() for name in ('run_frozen_current_sweep.py','run_typical_acceptance.py','mechanism_photo_assessment.py','run_mechanism_benchmarks.py')}
    manifest['job_sha256']={}
    for entry in manifest['entries']:
        raw,overridden=read_case(ROOT/'examples/current_typical_sweep'/entry['job_file'],'baseline',entry['label'])
        (OUT/entry['job_file']).write_bytes(raw)
        actual=json.loads(raw)
        assert actual['search']['time_budget_seconds']==(None if overridden else 120)
        assert not actual.get('constraints',{}).get('via') and not actual.get('constraints',{}).get('ordered')
        manifest['job_sha256'][entry['label']]=hashlib.sha256(raw).hexdigest()
        entry['endpoint']=actual.get('endpoint',{'level':'local'})
        entry['search']=actual['search']
        entry['acid_base_reference']=actual['conditions'].get('acid_base_reference','none')
    (OUT/'frozen_run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return manifest


def worker(label):
    setup()
    from disk_backend.src.mechanism_search import run_job,source_manifest
    from disk_backend.src.mechanism_io import _network
    from mechanism_photo_assessment import evaluate_benchmark
    manifest=json.loads((OUT/'frozen_run_manifest.json').read_text(encoding='utf-8'));assert source_manifest()==manifest['source_sha256']
    item=next(x for x in manifest['entries'] if x['label']==label);case=next(x for x in CASES if x['id']==item['case']);raw=(OUT/item['job_file']).read_bytes()
    frozen,overridden=read_case(ROOT/'examples/current_typical_sweep'/item['job_file'],'baseline',label)
    if overridden and raw!=frozen:raise ValueError('Prepared baseline differs from frozen input: '+label)
    job=json.loads(raw)
    case=json.loads(json.dumps(case));case['target']=job['target']
    carbonyl=any(f in case['acceptance'].get('expected_event_families_any',[]) for f in ('nucleophilic carbonyl addition','tetrahedral carbonyl elimination'))
    if carbonyl:
        case=json.loads(json.dumps(case));case['acceptance']['expected_event_families_any']=[]
    def good(path,network,session):
        if inverse_roundtrip(path):return False
        if carbonyl and not hydrolysis_path(path,network,session['start'],session['job']):return False
        required=case['acceptance'].get('required_bond_cleavage')
        if required and not cleaves_element_pair(path,network,required):return False
        if item['segment']:return True
        result={'job':session['job'],'paths':[path],'initial_tokens':session['start'],'network':{'species':network.descriptors},'electronic_states':network.descriptors,'input_ledger':session['ledger'],'atom_provenance':session['atom_provenance']}
        return bool(evaluate_benchmark(case,result,network=network)['accepted_paths'])
    t=time.monotonic();r=run_job(job,path_acceptor=good,checkpoint_path=OUT/(label+'.checkpoint.json.gz'),include_checkpoint=False);n=_network(r)
    paths=r['paths'];checked=[verify_path(r,p,n) for p in paths]
    warnings=[]
    for p in paths:
        for i,e in enumerate(p['steps'],1):
            evidence=e.get('evidence',{});scope=evidence.get('scope','');family=e['family'];status=e.get('elementary_status','')
            reason=None
            if 'Generic radical graph applied at an excited center' in scope:reason='激发态上套用普通自由基改键，缺少该势能面依据'
            elif family in ('acid-assisted siloxane substitution','siloxane substitution'):reason='Si—O 多处改键合并为候选步骤；协同/异步性与极小值待定'
            elif family=='sulfide peroxide oxygen transfer':reason='过氧化物氧转移的多改键候选；基元性及具体体系势能面待定'
            if reason:warnings.append({'step':i,'family':family,'reason':reason,'evidence':evidence,'elementary_status':status})
    trace=collections.Counter(x.get('reason') for x in r.get('path_storage_trace',[]))
    row={**item,'status':'passed' if paths and checked else 'not_hit','seconds':time.monotonic()-t,'expanded':r['expanded'],'stop':r['stop_reason'],'paths':len(paths),'verification':checked,'suspicious_steps':warnings,'endpoints':[p.get('endpoint') for p in paths],'path_trace_counts':dict(trace),'source_sha256':r['source_sha256'],'chemical_evidence':'candidate, not DFT/PES validated'}
    (OUT/(label+'.result.json.gz')).write_bytes(gzip.compress(json.dumps(r,ensure_ascii=False).encode('utf-8')))
    (OUT/(label+'.assessment.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:row[k] for k in ('label','status','seconds','expanded','stop','paths','suspicious_steps')},ensure_ascii=False),flush=True)

def all_cases():
    manifest=prepare();rows=[];deadline=time.monotonic()+3600
    for item in manifest['entries']:
        label=item['label'];print('START '+label,flush=True)
        try:
            remaining=deadline-time.monotonic()
            if remaining<=0:raise TimeoutError('one-hour sweep budget exhausted')
            p=subprocess.run([sys.executable,__file__,'worker',label],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=remaining)
            (OUT/(label+'.process.log')).write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
            path=OUT/(label+'.assessment.json')
            row=json.loads(path.read_text(encoding='utf-8')) if p.returncode==0 and path.exists() else {**item,'status':'error','reason':p.stderr[-2500:]}
        except subprocess.TimeoutExpired:row={**item,'status':'process_timeout','reason':'one-hour suite deadline; no retry'}
        except TimeoutError as e:row={**item,'status':'not_run','reason':str(e)}
        except Exception as e:row={**item,'status':'error','reason':repr(e)}
        rows.append(row);(OUT/'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:row.get(k) for k in ('label','status','seconds','expanded','stop','suspicious_steps','reason')},ensure_ascii=False),flush=True)
    print('DONE '+json.dumps(dict(collections.Counter(x['status'] for x in rows))),flush=True)
    return 0 if len(rows)==len(manifest['entries']) and all(x['status']=='passed' for x in rows) else 1

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker':worker(sys.argv[2])
    else:raise SystemExit(all_cases())
