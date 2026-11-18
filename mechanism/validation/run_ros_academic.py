"""Run frozen ROS cases once; original per-case limits, no retries."""
import sys, os, json, gzip, hashlib, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup, inverse_roundtrip
from case_input import read_case
OUT = ROOT / os.environ.get('MECHANISM_ROS_OUT','reports/ros_academic/deep')
OUT.mkdir(parents=True,exist_ok=True)
MANIFEST = ROOT / 'examples/ros_academic/frozen_manifest.json'


def worker(name):
    setup()
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.warning')
    from disk_backend.src.mechanism_search import run_job, source_manifest
    from disk_backend.src.mechanism_io import verify_result
    frozen = json.loads(MANIFEST.read_text(encoding='utf-8'))
    entry = next(e for e in frozen['entries'] if e['id']==name)
    path = ROOT / entry['path']
    raw,overridden=read_case(path,'deep',name)
    if not overridden:assert hashlib.sha256(raw).hexdigest()==entry['sha256']
    job = json.loads(raw)
    run_source = json.loads((OUT/'run_source.json').read_text(encoding='utf-8'))
    assert source_manifest()==run_source
    expected = entry['evaluation']['expected']
    def accept(p,n,s):
        if inverse_roundtrip(p):
            return False
        families = [e['family'] for e in p['steps']]
        if expected!='hit':
            return True
        if 'diene_' in name:
            return 'diene peroxide diradical ring closure' in families
        if name.startswith('sulfide_'):
            return 'singlet O2 sulfide persulfoxide addition' in families and 'persulfoxide outer oxygen transfer' in families
        if name in ('superoxide_polyester','superoxide_polycarbonate','carbonate_substituted_holdout'):
            return any(e['family']=='nucleophilic substitution' and e.get('reactive_oxygen_identity')=='superoxide' for e in p['steps'])
        return True
    start = time.monotonic()
    result = run_job(job,path_acceptor=accept,checkpoint_path=OUT/(name+'.checkpoint.json.gz'),include_checkpoint=False)
    verification = verify_result(result)
    events = list(result['network']['events'].values()) if isinstance(result['network']['events'],dict) else result['network']['events']
    forbidden = []
    for e in events:
        family=e['family']
        if ((expected=='no_singlet_rule' and ('singlet O2' in family or 'diene peroxide diradical' in family)) or
            (expected=='no_ene_rule' and 'ene hydroperoxide' in family) or
            (expected=='no_diene_rule' and ('diene diradical' in family or 'diene peroxide diradical' in family)) or
            (expected=='no_superoxide_substitution' and family=='nucleophilic substitution' and e.get('reactive_oxygen_identity')=='superoxide') or
            (expected=='no_superoxide_rule' and e.get('reactive_oxygen_identity')=='superoxide')):
            forbidden.append(e.get('rule_id',family))
    passed = bool(result['paths']) if expected=='hit' else not result['paths'] if expected=='not_hit' else not forbidden
    passed = passed and verification['status']=='passed'
    row = {**entry,'status':'passed' if passed else 'not_hit' if expected=='hit' else 'failed',
        'target_hit':bool(result['paths']),'seconds':round(time.monotonic()-start,3),
        'expanded':result['expanded'],'stop_reason':result['stop_reason'],
        'verification':verification,'forbidden_events':forbidden,
        'source_sha256':result['source_sha256'],
        'paths':[{'steps':[{'family':e['family'],'rule_id':e.get('rule_id'),
            'reactants':e.get('reactants'),'products':e.get('products'),
            'photons':e.get('photons',0),'process_classification':e.get('process_classification','elementary_candidate'),
            'elementary_status':e.get('elementary_status'),'evidence':e.get('evidence'),
            'energy':e.get('energy'),'physical_edits':e.get('physical_edits'),
            'charge_edits':e.get('charge_edits'),'radical_edits':e.get('radical_edits')}
            for e in p['steps']], 'photons':p.get('photons'),
            'condition_participation':p.get('condition_participation'),
            'target_dependency':p.get('target_dependency')} for p in result['paths']]}
    with gzip.open(OUT/(name+'.result.json.gz'),'wt',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False)
    (OUT/(name+'.assessment.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:row[k] for k in ('id','status','seconds','stop_reason','target_hit')},ensure_ascii=False),flush=True)


def run_all():
    if (OUT/'summary.json').exists() or any(OUT.glob('*.assessment.json')):
        raise RuntimeError('ROS output must be empty; refusing to reuse prior assessments')
    setup()
    from disk_backend.src.mechanism_search import source_manifest
    frozen=json.loads(MANIFEST.read_text(encoding='utf-8'))
    (OUT/'run_source.json').write_text(json.dumps(source_manifest(),indent=2),encoding='utf-8')
    rows=[]
    deadline=time.monotonic()+3600
    for entry in frozen['entries']:
        if entry['group']=='baseline' or entry.get('split')=='constraint_validation':
            continue
        name=entry['id']
        print('START '+name,flush=True)
        try:
            left=deadline-time.monotonic()
            if left<=0:
                raise TimeoutError('one-hour suite limit')
            p=subprocess.run([sys.executable,__file__,'worker',name],capture_output=True,
                encoding='utf-8',timeout=left)
            (OUT/(name+'.log')).write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
            resultfile=OUT/(name+'.assessment.json')
            row=json.loads(resultfile.read_text(encoding='utf-8')) if p.returncode==0 and resultfile.exists() else {**entry,'status':'error','reason':p.stderr[-3000:]}
        except subprocess.TimeoutExpired:
            row={**entry,'status':'process_timeout','reason':'one-hour suite deadline; no retry'}
        except TimeoutError as exc:
            row={**entry,'status':'not_run','reason':str(exc)}
        rows.append(row)
        (OUT/'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:row.get(k) for k in ('id','status','seconds','stop_reason','reason')},ensure_ascii=False),flush=True)
    return 0 if len(rows)==19 and all(row['status']=='passed' for row in rows) else 1


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker':
        worker(sys.argv[2])
    else:
        raise SystemExit(run_all())
