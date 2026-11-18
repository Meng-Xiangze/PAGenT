"""Freeze and run the release chemistry study with one shared one-hour budget.

The baseline regression keeps its historical acceptance filter. The separately
recorded user-order and paired cases use the public API without an acceptor.
"""
import concurrent.futures
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from case_input import read_case

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / os.environ.get('PAGENT_USER_RELEASE_OUT', 'reports/user_release_20261118')
FROZEN = ROOT / 'examples/user_release_20261118/frozen_cases.json'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def freeze():
    if OUT.exists() and (not OUT.is_dir() or any(OUT.iterdir())):
        raise RuntimeError('Choose a new output directory')
    env = {**os.environ, 'MECHANISM_AGENT_RELEASE_OUT': str(OUT / 'regression'), 'PYTHONUTF8': '1'}
    subprocess.run([sys.executable, str(ROOT / 'validation/run_agent_release.py'), 'freeze'], cwd=ROOT, env=env, check=True)
    extras = json.loads(FROZEN.read_text(encoding='utf-8'))['cases']
    for entry in extras:
        if digest(ROOT / entry['path']) != entry['sha256']:
            raise RuntimeError('Extra case changed: ' + entry['id'])
    original = json.loads((OUT / 'regression/frozen_manifest.json').read_text(encoding='utf-8'))
    baseline = [e for e in original['cases'] if e['group'] == 'baseline']
    scripts = ['validation/run_user_release.py', 'validation/build_user_release_cases.py',
               'examples/user_release_20261118/frozen_cases.json'] + [e['path'] for e in extras]
    source = {p: digest(ROOT / p) for p in scripts}
    source.update(original['frozen_files'])
    write(OUT / 'study_manifest.json', {
        'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'base': original['core_sha256'], 'files': source, 'baseline': baseline,
        'extra': extras, 'budgets': {'suite_seconds': 3600, 'search_seconds': 120, 'max_parallel': 2},
        'selection': 'Regression uses historical acceptor. User-order uses run_task and evaluates only after search.',
        'top_n': 3, 'no_reference_intermediate_seeds': True,
    })
    print('Frozen 49 regression, 24 top-three, six paired jobs', flush=True)


def verify_frozen():
    manifest = json.loads((OUT / 'study_manifest.json').read_text(encoding='utf-8'))
    changed = [p for p, sha in manifest['files'].items() if not (ROOT / p).is_file() or digest(ROOT / p) != sha]
    if changed:
        raise RuntimeError('Frozen inputs or evaluator changed: ' + ', '.join(changed))
    return manifest


def one(kind, case_id):
    from run_typical_acceptance import setup, CASES, hydrolysis_path, inverse_roundtrip, cleaves_element_pair, verify_path
    setup()
    from mechanism_api import run_task
    from disk_backend.src.mechanism_io import _network
    from mechanism_photo_assessment import evaluate_benchmark

    manifest = json.loads((OUT / 'study_manifest.json').read_text(encoding='utf-8'))
    entry = next(e for e in (manifest['baseline'] if kind == 'ordinary' else manifest['extra']) if e['id'] == case_id)
    raw,_ = read_case(ROOT / entry['path'],kind,case_id)
    job = json.loads(raw)
    if kind == 'ordinary':
        job['search']['stop_after_paths'] = 3
        job['search']['max_paths'] = 3
    started = time.monotonic()
    result = run_task(job)
    elapsed = round(time.monotonic() - started, 3)
    folder = OUT / kind
    with gzip.open(folder / (case_id + '.result.json.gz'), 'wt', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False)
    network = _network(result)
    rows = []
    metadata = json.loads((ROOT / 'reports/current_typical_sweep/frozen_run_manifest.json').read_text(encoding='utf-8'))
    item = next((x for x in metadata['entries'] if x['label'] == case_id), None)
    if kind == 'ordinary':
        case = json.loads(json.dumps(next(x for x in CASES if x['id'] == item['case'])))
        case['target'] = job['target']
        carbonyl = any(f in case['acceptance'].get('expected_event_families_any', [])
                       for f in ('nucleophilic carbonyl addition', 'tetrahedral carbonyl elimination'))
        if carbonyl:
            case['acceptance']['expected_event_families_any'] = []
    for index, path in enumerate(result['paths']):
        reasons = []
        try:
            verification = verify_path(result, path, network)
        except Exception as exc:
            verification = {'status': 'failed', 'reason': str(exc)}
            reasons.append('replay_failed')
        if inverse_roundtrip(path):
            reasons.append('direct_inverse_roundtrip')
        if kind == 'ordinary':
            if carbonyl and not hydrolysis_path(path, network, result['initial_tokens'], result['job']):
                reasons.append('no_target_dependent_net_hydrolysis')
            required = case['acceptance'].get('required_bond_cleavage')
            if required and not cleaves_element_pair(path, network, required):
                reasons.append('required_bond_not_cleaved')
            if not item['segment'] and not evaluate_benchmark(case, {**result, 'paths': [path]}, network=network)['accepted_paths']:
                reasons.append('reference_family_or_condition_not_met')
        families = [e.get('family') for e in path['steps']]
        if kind == 'extra' and entry['expected'] == 'singlet_ene' and 'singlet O2 ene hydroperoxide candidate' not in families:
            reasons.append('singlet_ene_family_absent')
        if kind == 'extra' and entry['expected'] == 'net_hydrolysis_and_water_source':
            if not hydrolysis_path(path, network, result['initial_tokens'], result['job']):
                reasons.append('no_target_dependent_net_hydrolysis_from_water')
        warnings = []
        for step in path['steps']:
            if step.get('family') in ('acid-assisted siloxane substitution', 'siloxane substitution', 'sulfide peroxide oxygen transfer'):
                warnings.append('multi-bond elementary status pending')
            if 'Generic radical graph applied at an excited center' in step.get('evidence', {}).get('scope', ''):
                warnings.append('excited-state radical template needs PES review')
        rows.append({'rank': index + 1, 'verification': verification, 'criteria_met': not reasons,
                     'reasons': reasons, 'review_flags': warnings, 'families': families,
                     'photons': path.get('photons'), 'condition_participation': path.get('condition_participation'),
                     'target_dependency': path.get('target_dependency')})
    events = result['network']['events']
    events = list(events.values()) if isinstance(events, dict) else events
    forbidden = []
    if kind == 'extra' and entry['expected'] == 'no_singlet_rule':
        forbidden = [e.get('rule_id', e.get('family')) for e in events
                     if 'singlet O2' in e.get('family', '') or 'diene peroxide diradical' in e.get('family', '')]
    assessment = {'id': case_id, 'kind': kind, 'elapsed_seconds': elapsed,
                  'stop_reason': result.get('stop_reason'), 'expanded': result.get('expanded'),
                  'paths': rows, 'forbidden_events': forbidden,
                  'input_ledger': result.get('input_ledger'),
                  'atom_provenance': result.get('atom_provenance'),
                  'note': 'Criteria are automatic graph/replay checks. Chemical interpretation and literature scope require review.'}
    write(folder / (case_id + '.assessment.json'), assessment)
    print(json.dumps({'id': case_id, 'paths': len(rows), 'elapsed': elapsed, 'stop': result.get('stop_reason')}), flush=True)


def run():
    manifest = verify_frozen()
    if (OUT / 'started.json').exists():
        raise RuntimeError('This study already started. Choose a new output directory.')
    started = time.monotonic()
    suite_limit = manifest['budgets']['suite_seconds']
    deadline = started + suite_limit if suite_limit is not None else None
    hard_case_limit = float(os.environ['PAGENT_HARD_CASE_SECONDS']) if os.environ.get('PAGENT_HARD_CASE_SECONDS') else None
    if hard_case_limit is not None:
        import psutil  # installed with the workbench; needed to stop the whole worker tree
    write(OUT / 'started.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
    regression = OUT / 'regression'
    record = json.loads((regression / 'frozen_manifest.json').read_text(encoding='utf-8'))
    env = {**os.environ, 'MECHANISM_AGENT_RELEASE_OUT': str(regression),
           'MECHANISM_ACCEPTANCE_OUT': str(regression / 'acceptance_aux'),
           'MECHANISM_SWEEP_OUT': str(regression / 'baseline'),
           'MECHANISM_ROS_OUT': str(regression / 'deep'),
           'MECHANISM_CONSTRAINT_OUT': str(regression / 'intermediate_constraints'),
           'PAGENT_USER_RELEASE_OUT': str(OUT), 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    if manifest.get('timing') == 'unlimited':
        env['PAGENT_CASE_INPUTS'] = str(OUT / 'case_inputs')
        env.pop('PAGENT_HARD_CASE_SECONDS',None)
        hard_case_limit = None
    else:
        env.pop('PAGENT_CASE_INPUTS',None)
    for kind in ('baseline', 'deep', 'intermediate_constraints'):
        (regression / kind).mkdir(exist_ok=True)
    for kind in ('ordinary', 'extra'): (OUT / kind).mkdir(exist_ok=True)
    os.environ.update({k: env[k] for k in ('MECHANISM_ACCEPTANCE_OUT', 'MECHANISM_SWEEP_OUT', 'MECHANISM_ROS_OUT', 'MECHANISM_CONSTRAINT_OUT')})
    if 'PAGENT_CASE_INPUTS' in env:os.environ['PAGENT_CASE_INPUTS']=env['PAGENT_CASE_INPUTS']
    else:os.environ.pop('PAGENT_CASE_INPUTS',None)
    sys.path.insert(0, str(ROOT / 'validation'))
    import run_frozen_current_sweep as baseline
    baseline.prepare()
    write(regression / 'deep/run_source.json', record['core_files'])
    def suite(e):
        return 'baseline' if e['group'] == 'baseline' else 'intermediate_constraints' if e.get('split') == 'constraint_validation' else 'deep'
    jobs = [(suite(e), e['id']) for e in record['cases']]
    jobs += [('ordinary', e['id']) for e in manifest['baseline']]
    jobs += [('extra', e['id']) for e in manifest['extra']]
    rows = {}

    def run_one(job):
        kind, case_id = job
        print(json.dumps({'case':kind+'/'+case_id,'status':'started'}),flush=True)
        remaining = deadline - time.monotonic() if deadline is not None else None
        if remaining is not None and remaining <= 0:
            return {'status': 'not_run', 'reason': 'one-hour shared deadline'}
        try:
            scripts = {'baseline': 'run_frozen_current_sweep.py', 'deep': 'run_ros_academic.py',
                       'intermediate_constraints': 'check_intermediate_constraints.py'}
            folder = regression / kind if kind in scripts else OUT / kind
            args = [sys.executable, str(ROOT / 'validation' / scripts[kind]), 'worker', case_id] if kind in scripts else [sys.executable, __file__, 'worker', kind, case_id]
            log = folder / (case_id + '.process.log')
            if hard_case_limit is None and remaining is None:
                worker_started = time.monotonic()
                with log.open('w', encoding='utf-8') as stream:
                    proc = subprocess.Popen(args, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                    return_code = proc.wait()
                worker_seconds = round(time.monotonic() - worker_started, 3)
                error_output = log.read_text(encoding='utf-8', errors='replace')
            elif hard_case_limit is None:
                proc = subprocess.run(args, cwd=ROOT, env=env,
                                      capture_output=True, encoding='utf-8', errors='replace', timeout=remaining)
                log.write_text(proc.stdout + '\n' + proc.stderr, encoding='utf-8')
                return_code = proc.returncode
                error_output = proc.stderr
                worker_seconds = None
            else:
                worker_started = time.monotonic()
                with log.open('w', encoding='utf-8') as stream:
                    proc = subprocess.Popen(args, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
                    try:
                        return_code = proc.wait(timeout=min(remaining, hard_case_limit))
                    except subprocess.TimeoutExpired:
                        try:
                            parent = psutil.Process(proc.pid)
                            for child in reversed(parent.children(recursive=True)):
                                try: child.kill()
                                except psutil.NoSuchProcess: pass
                            parent.kill()
                        except psutil.NoSuchProcess: pass
                        proc.wait()
                        return {'status': 'case_timeout' if remaining > hard_case_limit else 'process_timeout',
                                'reason': 'worker wall-clock limit; partial files retained',
                                'worker_seconds': round(time.monotonic() - worker_started, 3)}
                worker_seconds = round(time.monotonic() - worker_started, 3)
                error_output = log.read_text(encoding='utf-8', errors='replace')
            path = folder / (case_id + '.assessment.json')
            if path.exists():
                assessment = json.loads(path.read_text(encoding='utf-8'))
                if kind == 'intermediate_constraints':
                    assessment['status'] = 'passed' if assessment['passed'] else 'failed'
                valid_exit = return_code == 0 or (kind == 'intermediate_constraints' and return_code == 1 and not assessment['passed'])
                return {'status': 'recorded' if valid_exit else 'error', 'exit': return_code,
                        'worker_seconds': worker_seconds, 'assessment': assessment}
            return {'status': 'error', 'exit': return_code, 'worker_seconds': worker_seconds,
                    'reason': error_output[-2000:] or 'missing assessment'}
        except subprocess.TimeoutExpired:
            return {'status': 'process_timeout', 'reason': 'one-hour shared deadline'}
        except Exception as exc:
            return {'status': 'error', 'reason': repr(exc)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        pending = iter(jobs)
        active = {}
        for _ in range(2):
            item = next(pending, None)
            if item: active[pool.submit(run_one, item)] = item
        while active:
            done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                item = active.pop(future)
                rows['/'.join(item)] = future.result()
                write(OUT / 'additional_progress.json', rows)
                print(json.dumps({'case': '/'.join(item), 'status': rows['/'.join(item)]['status'],
                                  'assessment': rows['/'.join(item)].get('assessment', {}).get('status')}), flush=True)
            while len(active) < 2:
                item = next(pending, None)
                if item is None: break
                if deadline is not None and time.monotonic() >= deadline:
                    rows['/'.join(item)] = {'status': 'not_run', 'reason': 'one-hour shared deadline'}
                    continue
                active[pool.submit(run_one, item)] = item
    for kind in ('baseline', 'deep', 'intermediate_constraints'):
        group = []
        for e in record['cases']:
            if suite(e) != kind: continue
            row = rows.get(kind + '/' + e['id'], {'status': 'not_run', 'reason': 'one-hour shared deadline'})
            group.append(row.get('assessment', {'id': e['id'], 'status': row['status'], 'reason': row.get('reason')}))
        write(regression / kind / 'summary.json', group)
    verify_frozen()
    write(OUT / 'study_summary.json', {'elapsed_seconds': round(time.monotonic()-started, 3),
          'cases': rows, 'frozen_unchanged': True})


if __name__ == '__main__':
    if sys.argv[1] == 'freeze': freeze()
    elif sys.argv[1] == 'run': run()
    elif sys.argv[1] == 'worker': one(sys.argv[2], sys.argv[3])
