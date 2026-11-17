"""Reproduce the recorded three-case readiness revision with unchanged jobs."""
import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from disk_backend.src.mechanism_search import source_manifest
OUT=ROOT/'outputs/pla_sn2_readiness_fix'
manifest=json.loads((ROOT/'reports/pla_sn2_readiness_fix/frozen_run_manifest.json').read_text(encoding='utf-8'))
if manifest['source_sha256']!=source_manifest():raise ValueError('Use the matching frozen source; this driver does not upgrade old results')
OUT.mkdir(parents=True,exist_ok=True)
manifest['reproduction_validation_source_sha256']={name:hashlib.sha256((ROOT/'validation'/name).read_bytes()).hexdigest() for name in ('run_frozen_current_sweep.py','run_typical_acceptance.py','mechanism_photo_assessment.py')}
for entry in manifest['entries']:
 source=ROOT/'examples/current_typical_sweep'/entry['job_file']
 job=json.loads(source.read_text(encoding='utf-8'))
 assert job['search']==entry['search'] and job['search']['time_budget_seconds']==120
 assert not job['constraints']['via'] and not job['constraints']['ordered']
 shutil.copy2(source,OUT/entry['job_file'])
(OUT/'frozen_run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
rows=[]
for entry in manifest['entries']:
 label=entry['label']
 subprocess.run([sys.executable,str(ROOT/'validation/run_frozen_current_sweep.py'),'worker',label],cwd=ROOT,env={**os.environ,'PYTHONUTF8':'1','MECHANISM_SWEEP_OUT':'outputs/pla_sn2_readiness_fix'},check=True,timeout=160)
 rows.append(json.loads((OUT/(label+'.assessment.json')).read_text(encoding='utf-8')))
(OUT/'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
