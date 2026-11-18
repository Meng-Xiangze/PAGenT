"""Retest a fixed renderer and corrected fixtures within the original deadline."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'validation')]
PRIMARY = ROOT / 'reports/user_release_20261118'
OUT = PRIMARY / 'retest'
INPUTS = ROOT / 'examples/user_release_20261118_retest'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def remaining():
    start = datetime.datetime.fromisoformat(read(PRIMARY / 'started.json')['utc'])
    deadline = start + datetime.timedelta(seconds=3600)
    return (deadline - datetime.datetime.now(datetime.timezone.utc)).total_seconds()


def prepare():
    if OUT.exists() or INPUTS.exists(): raise RuntimeError('Retest already exists')
    from run_typical_acceptance import setup
    setup()
    from disk_backend.src.polymer_context import deserialize_provider, serialize_provider
    from disk_backend.src.mechanism_search import normalize_job, _make_network, _initial_session
    OUT.mkdir(parents=True)
    INPUTS.mkdir(parents=True)
    original = read(PRIMARY / 'study_manifest.json')
    revised = []
    for name in ('new_exterior_shared', 'new_exterior_split'):
        entry = next(e for e in original['extra'] if e['id'] == name)
        job = read(ROOT / entry['path'])
        context = job['contexts'][0]
        provider = serialize_provider(deserialize_provider(context['provider']))
        context['provider'] = provider
        context['snapshot']['provider_sha256'] = provider['sha256']
        # This checks actual initialization without starting a search.
        normalized = normalize_job(job)
        _initial_session(normalized, _make_network(normalized))
        target = INPUTS / (name + '.job.json')
        write(target, job)
        revised.append({**entry, 'path': str(target.relative_to(ROOT)).replace('\\', '/'),
                        'sha256': sha(target), 'original_sha256': entry['sha256'],
                        'revision': 'Canonical provider serialization and matching content hash; graph and connections unchanged.'})
    revised += [entry for entry in original['extra'] if entry['id'] not in ('new_exterior_shared', 'new_exterior_split')]
    env = {**os.environ, 'MECHANISM_AGENT_RELEASE_OUT': str(OUT / 'regression'), 'PYTHONUTF8': '1'}
    subprocess.run([sys.executable, str(ROOT / 'validation/run_agent_release.py'), 'freeze'], cwd=ROOT, env=env, check=True)
    reg = read(OUT / 'regression/frozen_manifest.json')
    source = dict(reg['frozen_files'])
    source.update({e['path']: e['sha256'] for e in revised})
    manifest = {'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'original_deadline_utc': (datetime.datetime.fromisoformat(read(PRIMARY / 'started.json')['utc']) + datetime.timedelta(seconds=3600)).isoformat(),
                'core_sha256': reg['core_sha256'], 'files': source, 'baseline': original['baseline'], 'extra': revised,
                'reason': 'Kekulé alignment repaired; two invalid provider serializations normalized.',
                'budgets': {'max_parallel': 2, 'search_seconds': 120, 'new_deadline_seconds': 0}}
    write(OUT / 'study_manifest.json', manifest)
    print(json.dumps({'core_sha256': reg['core_sha256'], 'deadline_utc': manifest['original_deadline_utc']}), flush=True)


def check():
    manifest = read(OUT / 'study_manifest.json')
    changed = [name for name, digest in manifest['files'].items() if sha(ROOT / name) != digest]
    if changed: raise RuntimeError('Retest source changed: ' + ', '.join(changed))
    return manifest


def execute(args, env, log):
    import psutil
    left = remaining()
    if left <= 0: return {'status': 'not_run', 'reason': 'original one-hour deadline'}
    with log.open('w', encoding='utf-8') as stream:
        process = subprocess.Popen(args, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
        try:
            code = process.wait(timeout=left)
            return {'status': 'completed' if code == 0 else 'error', 'exit': code}
        except subprocess.TimeoutExpired:
            try:
                parent = psutil.Process(process.pid)
                children = parent.children(recursive=True)
                for child in reversed(children): child.kill()
                parent.kill()
            except psutil.NoSuchProcess:
                pass
            process.wait()
            return {'status': 'process_timeout', 'reason': 'original one-hour deadline'}


def run():
    manifest = check()
    if (OUT / 'started.json').exists(): raise RuntimeError('Retest already started')
    write(OUT / 'started.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
    for folder in ('ordinary', 'extra'): (OUT / folder).mkdir()
    env = {**os.environ, 'PAGENT_USER_RELEASE_OUT': str(OUT), 'MECHANISM_AGENT_RELEASE_OUT': str(OUT / 'regression'),
           'MECHANISM_ACCEPTANCE_OUT': str(OUT / 'regression/acceptance_aux'), 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    tasks = [('ordinary', 'ps_thermal_styrene'), ('extra', 'new_exterior_shared'), ('extra', 'new_exterior_split')]
    def one(item):
        kind, name = item
        args = [sys.executable, str(ROOT / 'validation/run_user_release.py'), 'worker', kind, name]
        result = execute(args, env, OUT / kind / (name + '.process.log'))
        result['assessment_present'] = (OUT / kind / (name + '.assessment.json')).is_file()
        if result['status'] == 'completed' and not result['assessment_present']: result['status'] = 'error'
        return result
    values = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(one, task): task for task in tasks}
        for future in as_completed(futures):
            task = futures[future]; values['/'.join(task)] = future.result()
            write(OUT / 'targeted_progress.json', values)
            print(json.dumps({'task': '/'.join(task), **values['/'.join(task)]}), flush=True)
    args = [sys.executable, str(ROOT / 'validation/run_agent_release.py'), 'run']
    values['regression'] = execute(args, env, OUT / 'regression.process.log')
    additional = [('ordinary', entry['id']) for entry in manifest['baseline'] if entry['id'] != 'ps_thermal_styrene']
    additional += [('extra', entry['id']) for entry in manifest['extra'] if entry['id'] not in ('new_exterior_shared', 'new_exterior_split')]
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(one, task): task for task in additional}
        for future in as_completed(futures):
            task = futures[future]; values['/'.join(task)] = future.result()
            write(OUT / 'targeted_progress.json', values)
            print(json.dumps({'task': '/'.join(task), **values['/'.join(task)]}), flush=True)
    check()
    write(OUT / 'summary.json', {'tasks': values, 'finished_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                  'remaining_seconds': max(0, remaining()), 'frozen_unchanged': True,
                                  'original_deadline_utc': manifest['original_deadline_utc']})
    print(json.dumps(values), flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'prepare': prepare()
    elif sys.argv[1] == 'run': run()
