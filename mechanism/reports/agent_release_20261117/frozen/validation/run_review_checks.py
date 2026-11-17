"""Run the existing software checks once; no mechanism-rule changes."""
import json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/pla_sn2_readiness_fix/tests';OUT.mkdir(parents=True,exist_ok=True)
CHECKS=['check_kernel.py','check_substitution_readiness.py','check_ordinary_state_pairing.py','check_acid_base_endpoint_policy.py']
rows=[]
for name in CHECKS:
 start=time.monotonic()
 try:
  p=subprocess.run([sys.executable,str(ROOT/'validation'/name)],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',env={**os.environ,'PYTHONUTF8':'1'},timeout=180)
  (OUT/(name+'.log')).write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
  row={'script':name,'status':'passed' if p.returncode==0 else 'failed','exit_code':p.returncode,'seconds':time.monotonic()-start}
 except subprocess.TimeoutExpired as e:
  row={'script':name,'status':'timeout','seconds':time.monotonic()-start}
 rows.append(row);print(json.dumps(row),flush=True)
 (OUT/'summary.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
raise SystemExit(0 if all(r['status']=='passed' for r in rows) else 1)
