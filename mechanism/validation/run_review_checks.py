"""Run the existing software checks once; no mechanism-rule changes."""
import json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/academic_review/software_checks';OUT.mkdir(parents=True,exist_ok=True)
CHECKS=['check_kernel.py','check_acid_base_reference.py','check_acid_base_endpoint_policy.py',
 'check_net_hydrolysis_acceptance.py','check_local_rule_revision.py','check_acyl_departure_fix.py',
 'check_radical_photo_scission_fix.py','check_alpha_direct_products.py']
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
