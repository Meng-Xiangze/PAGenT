"""Recheck the revised real-continuation CO fixture without changing the kernel."""
import json,os,re,shutil,subprocess,sys,time
from pathlib import Path
OUT=Path(__file__).resolve().parent;S=OUT/'maintenance_runtime';L=OUT/'maintenance_checks'
shutil.copy2(L/'final_summary.json',L/'before_context_retest3.json')
rows=json.loads((L/'final_summary.json').read_text(encoding='utf-8'))
env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1',
     'PYTHONPATH':os.pathsep.join([str(S),str(S/'validation'),os.environ.get('PYTHONPATH','')]),
     'MECHANISM_ACCEPTANCE_OUT':str(S/'work/acceptance_aux')}
bootstrap='from run_typical_acceptance import setup; setup(); import runpy,sys; path=sys.argv[1]; sys.argv=[path]; runpy.run_path(path,run_name="__main__")'
for name in ('check_context_event_bridge.py','check_kernel.py'):
    started=time.monotonic();print('RECHECK '+name,flush=True)
    proc=subprocess.run([sys.executable,'-B','-c',bootstrap,str(S/'validation'/name)],cwd=S,env=env,
        capture_output=True,encoding='utf-8',errors='replace',timeout=300)
    output=proc.stdout+'\n'+proc.stderr
    (L/(Path(name).stem+'.context_recheck3.log')).write_text(output,encoding='utf-8')
    row={'script':name,'status':'passed' if proc.returncode==0 else 'failed','exit_code':proc.returncode,
         'seconds':round(time.monotonic()-started,3),
         'reported_unittest_runs':[int(x) for x in re.findall(r'Ran (\d+) tests?',output)]}
    rows=[row if r['script']==name else r for r in rows]
    (L/'final_summary.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');print(json.dumps(row),flush=True)
receipt={'scripts':len(rows),'statuses':{s:sum(r['status']==s for r in rows) for s in set(r['status'] for r in rows)},
         'scope':'Latest context test checks a single local radical, CO addition, real continuation, beta scission, replay and oxygen provenance.',
         'earlier_attempts':'summary.json, retry_summary.json, retry2_summary.json and logs',
         'note':'Script counts overlap and are not additive unit-test counts.'}
(L/'final_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt),flush=True)
raise SystemExit(0 if len(rows)==22 and all(r['status']=='passed' for r in rows) else 1)
