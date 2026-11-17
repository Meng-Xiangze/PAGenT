"""Re-run initial failures with registered module aliases and current fixtures."""
import json,os,re,subprocess,sys,time
from pathlib import Path

OUT=Path(__file__).resolve().parent
S=OUT/'maintenance_runtime';L=OUT/'maintenance_checks'
old=json.loads((L/'final_summary.json').read_text(encoding='utf-8'))
failed=[r['script'] for r in old if r['status']!='passed']
env={**os.environ,'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1',
     'PYTHONPATH':os.pathsep.join([str(S),str(S/'validation'),os.environ.get('PYTHONPATH','')]),
     'MECHANISM_ACCEPTANCE_OUT':str(S/'work/acceptance_aux')}
bootstrap='from run_typical_acceptance import setup; setup(); import runpy,sys; path=sys.argv[1]; sys.argv=[path]; runpy.run_path(path,run_name="__main__")'
rows=[]
for name in failed:
    start=time.monotonic();print('RETRY '+name,flush=True)
    try:
        proc=subprocess.run([sys.executable,'-B','-c',bootstrap,str(S/'validation'/name)],cwd=S,env=env,
            capture_output=True,encoding='utf-8',errors='replace',timeout=300)
        output=proc.stdout+'\n'+proc.stderr;status='passed' if proc.returncode==0 else 'failed';code=proc.returncode
    except subprocess.TimeoutExpired as exc:
        output=str(exc);status='timeout';code=None
    (L/(Path(name).stem+'.retry2.log')).write_text(output,encoding='utf-8')
    row={'script':name,'status':status,'exit_code':code,'seconds':round(time.monotonic()-start,3),
         'reported_unittest_runs':[int(x) for x in re.findall(r'Ran (\d+) tests?',output)]}
    rows.append(row);(L/'retry2_summary.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    print(json.dumps(row),flush=True)
merged=[next((x for x in rows if x['script']==r['script']),r) for r in old]
receipt={'scripts':len(merged),'statuses':{s:sum(r['status']==s for r in merged) for s in set(r['status'] for r in merged)},
         'retry2_count':len(failed),'initial_results_retained':'summary.json and *.log',
         'revised_results':'retry_summary.json, retry2_summary.json and corresponding logs','note':'Script counts include overlapping unit tests and are not an additive unit-test count.'}
(L/'final_summary.json').write_text(json.dumps(merged,indent=2),encoding='utf-8')
(L/'final_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt),flush=True)
raise SystemExit(0 if len(merged)==22 and all(r['status']=='passed' for r in merged) else 1)
