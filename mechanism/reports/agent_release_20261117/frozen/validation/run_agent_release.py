"""Freeze and run the existing 49 academic checks in a new release directory."""
import concurrent.futures, datetime, gzip, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'reports/agent_release_20261117'
MANIFEST = ROOT / 'examples/ros_academic/frozen_manifest.json'
os.environ.setdefault('MECHANISM_ACCEPTANCE_OUT', str(OUT/'acceptance_aux'))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def core():
    from run_typical_acceptance import setup
    setup()
    from disk_backend.src.mechanism_search import source_manifest
    return source_manifest()

def freeze():
    OUT.mkdir(parents=True, exist_ok=False)
    frozen = json.loads(MANIFEST.read_text(encoding='utf-8'))
    entries = frozen['entries']
    counts = {'baseline':0, 'deep':0, 'intermediate_constraints':0}
    for e in entries:
        suite = 'baseline' if e['group']=='baseline' else 'intermediate_constraints' if e.get('split')=='constraint_validation' else 'deep'
        counts[suite] += 1
        path = ROOT/e['path']
        assert digest(path)==e['sha256'], e['id']
        assert json.loads(path.read_text(encoding='utf-8'))['search']['time_budget_seconds']==120, e['id']
        if suite=='baseline':
            assert path.read_bytes()==(ROOT/'examples/current_typical_sweep'/(e['id']+'.job.json')).read_bytes(), e['id']
    assert counts=={'baseline':24,'deep':19,'intermediate_constraints':6}
    src = core()
    code = list(ROOT.glob('*.py'))
    for folder in ('disk_backend','disk_benchmarks','validation'):
        code += [p for p in (ROOT/folder).rglob('*.py') if '__pycache__' not in p.parts]
    code += [ROOT/'requirements.txt',ROOT/'disk_benchmarks/frozen_manifest.json',
             ROOT/'validation/mechanism_benchmarks.json',ROOT/'reports/current_typical_sweep/frozen_run_manifest.json',MANIFEST]
    code += [ROOT/e['path'] for e in entries]
    code += [ROOT/'examples/current_typical_sweep'/(e['id']+'.job.json') for e in entries if e['group']=='baseline']
    hashes = {}
    for p in sorted(set(code)):
        rel = p.relative_to(ROOT)
        dest = OUT/'frozen'/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dest)
        hashes[str(rel).replace('\\','/')] = digest(dest)
    assert src == core(), 'Kernel changed while freezing'
    source_json = json.dumps(src, sort_keys=True, separators=(',',':')).encode('utf-8')
    record = {'schema':'pagent-agent-release-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'core_sha256':hashlib.sha256(source_json).hexdigest(),'core_files':src,'frozen_files':hashes,
        'counts':counts,'cases':entries,'max_parallel_cases':2,'case_search_limit_seconds':120,
        'process_envelope_seconds':160,'suite_limit_seconds':3600,
        'baseline_expected':'accepted candidate and representative replay',
        'constraints_expected':'evaluation.expected in cases; ordered case additionally resumes and replays',
        'note':'Searches run against the source and inputs whose hashes are recorded here; old results are not reused.'}
    write(OUT/'frozen_manifest.json',record)
    print(json.dumps({'manifest':str(OUT/'frozen_manifest.json'),'core_sha256':record['core_sha256'],'counts':counts}),flush=True)

def run():
    record=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
    if core()!=record['core_files']:
        raise RuntimeError('Kernel changed since freeze')
    for rel,sha in record['frozen_files'].items():
        if digest(ROOT/rel)!=sha or digest(OUT/'frozen'/rel)!=sha:
            raise RuntimeError('Frozen file changed: '+rel)
    for suite in ('baseline','deep','intermediate_constraints'):
        folder=OUT/suite
        folder.mkdir(exist_ok=True)
        if any(folder.iterdir()):
            raise RuntimeError('Run requires fresh output: '+str(folder))
    env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1',
         'MECHANISM_SWEEP_OUT':str(OUT/'baseline'),
         'MECHANISM_ROS_OUT':str(OUT/'deep'),
         'MECHANISM_CONSTRAINT_OUT':str(OUT/'intermediate_constraints')}
    os.environ.update({k:env[k] for k in ('MECHANISM_SWEEP_OUT','MECHANISM_ROS_OUT','MECHANISM_CONSTRAINT_OUT')})
    import run_frozen_current_sweep as baseline
    baseline.prepare()
    write(OUT/'deep/run_source.json',record['core_files'])
    entries=record['cases']
    rows={'baseline':{},'deep':{},'intermediate_constraints':{}}
    started=time.monotonic(); deadline=started+record['suite_limit_seconds']
    write(OUT/'run_started.json',{'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'core_sha256':record['core_sha256']})

    def suite_for(e):
        return 'baseline' if e['group']=='baseline' else 'intermediate_constraints' if e.get('split')=='constraint_validation' else 'deep'
    def save():
        for suite in rows:
            ordered=[rows[suite][e['id']] for e in entries if e['id'] in rows[suite]]
            write(OUT/suite/'summary.json',ordered)
    def one(entry):
        suite=suite_for(entry); name=entry['id']; folder=OUT/suite
        script={'baseline':'run_frozen_current_sweep.py','deep':'run_ros_academic.py','intermediate_constraints':'check_intermediate_constraints.py'}[suite]
        print('START '+suite+' '+name,flush=True)
        remaining=deadline-time.monotonic()
        if remaining<=0:
            return {'id':name,'status':'not_run','reason':'one-hour suite deadline'}
        try:
            p=subprocess.run([sys.executable,str(ROOT/'validation'/script),'worker',name],cwd=ROOT,
                capture_output=True,encoding='utf-8',errors='replace',env=env,timeout=min(160,remaining))
            (folder/(name+'.process.log')).write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
            path=folder/(name+'.assessment.json')
            if not path.exists() or (p.returncode!=0 and suite!='intermediate_constraints'):
                return {'id':name,'status':'error','reason':p.stderr[-2500:] or 'worker did not produce a fresh assessment'}
            row=json.loads(path.read_text(encoding='utf-8'))
            if suite=='intermediate_constraints':
                if p.returncode != (0 if row['passed'] else 1):
                    return {'id':name,'status':'error','reason':'constraint worker exit disagrees with assessment'}
                row['status']='passed' if row['passed'] else 'failed'
            return row
        except subprocess.TimeoutExpired:
            return {'id':name,'status':'process_timeout','reason':'160-second process envelope or one-hour deadline'}
        except Exception as exc:
            return {'id':name,'status':'error','reason':repr(exc)}

    pending=iter(entries); active={}; stopped=False
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(2):
            entry=next(pending,None)
            if entry: active[pool.submit(one,entry)]=entry
        while active:
            done,_=concurrent.futures.wait(active,return_when=concurrent.futures.FIRST_COMPLETED)
            for f in done:
                entry=active.pop(f); row=f.result(); suite=suite_for(entry); rows[suite][entry['id']]=row
                save()
                print(json.dumps({'suite':suite,'id':entry['id'],'status':row['status'],'reason':row.get('reason')},ensure_ascii=False),flush=True)
                if row['status'] in ('error','process_timeout','not_run'):
                    stopped=True
            while len(active)<2 and not stopped:
                entry=next(pending,None)
                if entry is None: break
                active[pool.submit(one,entry)]=entry
    for entry in pending:
        rows[suite_for(entry)][entry['id']]={'id':entry['id'],'status':'not_run','reason':'stopped after execution error or deadline'}
    save()
    core_unchanged=core()==record['core_files']
    counts={suite:{status:sum(row['status']==status for row in group.values()) for status in sorted({r['status'] for r in group.values()})} for suite,group in rows.items()}
    receipt={'elapsed_seconds':round(time.monotonic()-started,3),'core_unchanged':core_unchanged,'counts':counts,'stopped_after_error':stopped}
    write(OUT/'run_summary.json',receipt);print(json.dumps(receipt),flush=True)
    return 0 if core_unchanged and all(len(rows[s])==record['counts'][s] and all(r['status']=='passed' for r in rows[s].values()) for s in rows) else 1

if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('freeze','run'):
        raise SystemExit('Usage: python validation/run_agent_release.py freeze|run')
    if sys.argv[1]=='freeze': freeze()
    else: raise SystemExit(run())
