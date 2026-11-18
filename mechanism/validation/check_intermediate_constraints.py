"""Run frozen user-requested intermediate constraints, without chemistry changes."""
import sys, os, json, time, gzip, hashlib
from pathlib import Path
KERNEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KERNEL))
from mechanism_api import run_task, resume_task, verify_result
from case_input import read_case

folder = KERNEL / 'examples/ros_academic'
out = KERNEL / os.environ.get('MECHANISM_CONSTRAINT_OUT','reports/ros_academic/intermediate_constraints')
out.mkdir(parents=True, exist_ok=True)
manifest = json.loads((folder / 'frozen_manifest.json').read_text(encoding='utf-8'))
def worker(entry):
    name = entry['id']
    raw,overridden = read_case(KERNEL / entry['path'],'intermediate_constraints',name)
    if not overridden:assert hashlib.sha256(raw).hexdigest() == entry['sha256']
    job = json.loads(raw)
    started = time.monotonic()
    result = run_task(job)
    with gzip.open(out / (name + '.result.json.gz'), 'wt', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False)
    hit = bool(result['paths'])
    row = dict(id=name, hit=hit, expected=entry['evaluation']['expected'],
               elapsed_seconds=round(time.monotonic()-started, 3),
               stop_reason=result.get('stop_reason'), verification=verify_result(result))
    row['passed'] = hit == (row['expected'] == 'hit') and row['verification']['status'] == 'passed'
    if entry['evaluation'].get('resume_check'):
        checkpoint = out / (name + '.checkpoint.json')
        partial = run_task(job, db_path=checkpoint, stop_after_combinations=1)
        resumed = resume_task(checkpoint)
        row['resume'] = dict(partial_reason=partial.get('stop_reason'),
            same_paths=resumed['paths'] == result['paths'],
            same_constraints=resumed['job']['constraints'] == result['job']['constraints'],
            verification=verify_result(resumed))
        row['passed'] &= row['resume']['same_paths'] and row['resume']['same_constraints'] and row['resume']['verification']['status']=='passed'
    (out / (name + '.assessment.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(row,ensure_ascii=False),flush=True)
    return row

if __name__ == '__main__':
    entries = [entry for entry in manifest['entries'] if entry.get('split') == 'constraint_validation']
    if len(sys.argv) > 2 and sys.argv[1] == 'worker':
        row = worker(next(entry for entry in entries if entry['id'] == sys.argv[2]))
        raise SystemExit(0 if row['passed'] else 1)
    if (out/'summary.json').exists() or any(out.glob('*.assessment.json')):
        raise RuntimeError('Constraint output must be empty; refusing to reuse prior assessments')
    rows = []
    for entry in entries:
        rows.append(worker(entry))
        (out / 'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    raise SystemExit(0 if len(rows)==6 and all(row['passed'] for row in rows) else 1)

