"""Run kernel maintenance checks once against an isolated frozen source copy."""
import datetime, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

OUT=Path(__file__).resolve().parent
KERNEL=OUT.parents[1]
FROZEN=OUT/'frozen'
SANDBOX=OUT/'maintenance_runtime'
LOGS=OUT/'maintenance_checks'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,value):p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

manifest=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
for name,digest in manifest['core_files'].items():
    if sha(KERNEL/'disk_backend/src'/name)!=digest or sha(FROZEN/'disk_backend/src'/name)!=digest:
        raise SystemExit('Kernel source mismatch: '+name)
shutil.copytree(FROZEN,SANDBOX,dirs_exist_ok=False)
for rel in ('validation/fixtures','reports/current_typical_sweep/representatives',
            'reports/pla_sort_fix/representatives','reports/state_pairing_fix/representatives'):
    shutil.copytree(KERNEL/rel,SANDBOX/rel,dirs_exist_ok=True)
for rel in ('reports/pu_cycle_fix','reports/pc_acid_base_fix','reports/pla_sort_fix',
            'reports/state_pairing_fix/tests'):
    (SANDBOX/rel).mkdir(parents=True,exist_ok=True)
rule_source=KERNEL.parent/'workbench/polymer_pathway_ui/rule_library.json'
rule_copy=OUT/'workbench/polymer_pathway_ui/rule_library.json'
rule_copy.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(rule_source,rule_copy)
LOGS.mkdir(exist_ok=False)
checks=sorted(p for p in (SANDBOX/'validation').glob('check_*.py') if p.name!='check_intermediate_constraints.py')
env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1',
     'MECHANISM_ACCEPTANCE_OUT':str(SANDBOX/'work/acceptance_aux')}
rows=[]
for p in checks:
    started=time.monotonic();print('START '+p.name,flush=True)
    try:
        run=subprocess.run([sys.executable,'-B',str(p)],cwd=SANDBOX,env=env,capture_output=True,
                           encoding='utf-8',errors='replace',timeout=300)
        output=run.stdout+'\n'+run.stderr
        status='passed' if run.returncode==0 else 'failed'
        code=run.returncode
    except subprocess.TimeoutExpired as exc:
        output=str(exc);status='timeout';code=None
    (LOGS/(p.stem+'.log')).write_text(output,encoding='utf-8')
    counts=[int(x) for x in re.findall(r'Ran (\d+) tests?',output)]
    row={'script':p.name,'status':status,'exit_code':code,'seconds':round(time.monotonic()-started,3),
         'reported_unittest_runs':counts}
    rows.append(row);save(LOGS/'summary.json',rows);print(json.dumps(row),flush=True)
receipt={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'core_sha256':manifest['core_sha256'],'scripts':len(rows),
         'statuses':{s:sum(r['status']==s for r in rows) for s in set(r['status'] for r in rows)},
         'rule_library_sha256':sha(rule_copy),'isolated_sandbox':'maintenance_runtime',
         'note':'Script counts are not unit-test counts; check_intermediate_constraints.py was run separately as six cases. Some historical fixtures can legitimately expose source-version incompatibilities.'}
save(LOGS/'receipt.json',receipt);print(json.dumps(receipt),flush=True)
raise SystemExit(0 if len(rows)==22 and all(r['status']=='passed' for r in rows) else 1)
