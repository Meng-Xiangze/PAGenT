import sys,json,gzip,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from run_typical_acceptance import setup
setup()
from disk_backend.src.mechanism_search import run_job,resume_job,source_manifest
from disk_backend.src.mechanism_io import verify_result
job={'reactants':['CCC'],'target':{'smiles':'[CH3]'},'endpoint':{'level':'products','product_states':[{'smiles':'[CH3]','count':1}]},'conditions':{'enable_ionic':False},'search':{'budget':3,'depth':2,'local':8,'stop_after_paths':1,'time_budget_seconds':10}}
a=run_job(job);b=run_job(job,stop_after_combinations=1)
for _ in range(20):
 if b['stop_reason']!='combination_slice':break
 b=resume_job(b['checkpoint'],stop_after_combinations=1)
assert a['paths']==b['paths'] and a['network']==b['network']
assert a['paths'][0]['endpoint']['complete']
verify_result(a)
# Same-source cycle result; the older pla_sort_fix representative remains historical.
r=json.loads(gzip.decompress((ROOT/'validation/fixtures/current/pla_acid_lactic_acid.result.json.gz').read_bytes()))
assert r['source_sha256']==source_manifest()
verify_result(r)
r['paths'][0]['endpoint']['cycle_complete']=False
try:verify_result(r)
except ValueError as e:assert 'endpoint' in str(e)
else:raise AssertionError('Tampered endpoint report accepted')
(ROOT/'reports/pla_sort_fix/targeted_checks.json').write_text(json.dumps({'endpoint_regressions':'passed','sliced_resume_equivalence':True,'counted_ionic_or_radical_products_allowed':True,'tampered_endpoint_rejected':True,'no_DFT':True},indent=2),encoding='utf-8')
print('PASS strict endpoint sliced resume and independent endpoint tamper rejection')

