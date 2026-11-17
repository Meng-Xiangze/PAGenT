"""Rerun only saved cases that actually enumerated the old H2 template."""
import sys,json,subprocess,time,gzip
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
OUT=ROOT/'reports/h2_scope_barrier';OUT.mkdir(exist_ok=True)

def worker(name):
    from run_typical_acceptance import setup,inverse_roundtrip
    setup()
    from disk_backend.src.mechanism_search import run_job
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.warning')
    old=next(r for r in json.loads((OUT/'affected_frozen.json').read_text(encoding='utf-8')) if r['id']==name)
    result=run_job(old['job'],path_acceptor=lambda p,n,s:not inverse_roundtrip(p),
        checkpoint_path=OUT/(name+'.checkpoint.json.gz'),include_checkpoint=False)
    with gzip.open(OUT/(name+'.result.json.gz'),'wt',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False)

if __name__=='__main__':
    if len(sys.argv)>1:
        worker(sys.argv[1]);raise SystemExit
    from run_typical_acceptance import setup
    setup()
    from disk_backend.src.mechanism_search import source_manifest
    from disk_backend.src.mechanism_io import verify_result
    (OUT/'run_source.json').write_text(json.dumps(source_manifest(),indent=2),encoding='utf-8')
    entries=json.loads((OUT/'affected_frozen.json').read_text(encoding='utf-8'))
    rows=[]
    for old in entries:
        name=old['id'];print('START '+name,flush=True)
        assert old['job']['search']['time_budget_seconds']==120
        start=time.monotonic()
        try:
            resultfile=OUT/(name+'.result.json.gz')
            if not resultfile.exists():
                run=subprocess.run([sys.executable,__file__,name],capture_output=True,encoding='utf-8',timeout=160)
                (OUT/(name+'.log')).write_text(run.stdout+'\n'+run.stderr,encoding='utf-8')
                if run.returncode:raise RuntimeError(run.stderr[-2000:])
            with gzip.open(OUT/(name+'.result.json.gz'),'rt',encoding='utf-8') as f:r=json.load(f)
            row={'id':name,'target_hit':bool(r['paths']),'stop_reason':r['stop_reason'],
                 'expanded':r['expanded'],'verification':verify_result(r),
                 'search_source':r['source_sha256'],'validation_source':source_manifest(),
                 'search_limit_seconds':r['job']['search']['time_budget_seconds']}
            forbidden=[e for e in r['network']['events'].values() if name=='diene_nonconjugated_control' and 'diene' in e['family'] and e['rule_id'].startswith('ros.')]
            row['status']='passed' if (not forbidden if name=='diene_nonconjugated_control' else r['paths']) else 'not_hit'
            es=r['network']['events'].values()
            row['new_h2_events']=sum(e['family']=='thermal 1,4 molecular H2 elimination' for e in es)
            row['new_path_families']=[[e['family'] for e in p['steps'] if e.get('physical_edits')] for p in r['paths']]
            row['activation_pending_events']=sum(e.get('activation',{}).get('status')=='pending' for e in r['network']['events'].values())
            row['comparison']={k:old[k] for k in ('old_h2_events','old_path_families','old_expanded','old_stop')}
        except (subprocess.TimeoutExpired,RuntimeError,ValueError) as exc:
            row={'id':name,'status':'error','reason':str(exc),'seconds':time.monotonic()-start}
        rows.append(row)
        (OUT/'comparison.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({k:row.get(k) for k in ('id','status','seconds','stop_reason','new_h2_events','new_path_families','reason')},ensure_ascii=False),flush=True)
