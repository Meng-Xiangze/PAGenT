import sys,json,gzip,copy,hashlib
from pathlib import Path
ROOT=(Path(__file__).resolve().parents[1] / 'mechanism')
sys.path.insert(0,str(ROOT))
from acceptance import setup
setup()
from disk_backend.src.mechanism_search import run_job,resume_job
from disk_backend.src.mechanism_io import verify_result
job={'reactants':['CCC'],'target':{'smiles':'[CH3]'},'endpoint':{'level':'products','product_states':[{'smiles':'[CH3]','count':1}]},'conditions':{'enable_ionic':False},'search':{'budget':3,'depth':2,'local':8,'stop_after_paths':1,'time_budget_seconds':10}}
a=run_job(job);b=run_job(job,stop_after_combinations=1)
for _ in range(20):
 if b['stop_reason']!='combination_slice':break
 b=resume_job(b['checkpoint'],stop_after_combinations=1)
assert a['paths']==b['paths'] and a['network']==b['network']
assert a['paths'][0]['endpoint']['complete']
verify_result(a)
# Check the saved historical cycle input against its own manifest, then replay it.
fixture=ROOT.parent/'test/fixtures/pla_acid_lactic_acid.result.json.gz'
manifest=json.loads((ROOT.parent/'test/fixtures/current_fixture_manifest.json').read_text(encoding='utf-8'))
compressed=fixture.read_bytes()
assert hashlib.sha256(compressed).hexdigest()==manifest['files'][fixture.name]
r=json.loads(gzip.decompress(compressed))
verify_result(r)
r['paths'][0]['endpoint']['cycle_complete']=False
try:verify_result(r)
except ValueError as e:assert 'endpoint' in str(e)
else:raise AssertionError('Tampered endpoint report accepted')
print('PASS strict endpoint sliced resume and independent endpoint tamper rejection')

