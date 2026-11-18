"""Reproduce the 49 + 24 + 6 study in any fresh output directory.

Example: python validation/run_final_study.py freeze --out /tmp/pagent-study
         python validation/run_final_study.py check --out /tmp/pagent-study
         python validation/run_final_study.py run --out /tmp/pagent-study
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'validation')]
import run_user_release as study

FINAL_CASES = ROOT / 'examples/user_release_final/frozen_cases.json'


def configure(path):
    study.OUT = path
    study.FROZEN = FINAL_CASES
    os.environ['PAGENT_USER_RELEASE_OUT'] = str(path)


def freeze(path, timing='unlimited'):
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError('Choose a new or empty output directory')
    configure(path)
    study.freeze()
    manifest_path = path / 'study_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest['timing'] = timing
    if timing == 'unlimited':
        record = json.loads((path / 'regression/frozen_manifest.json').read_text(encoding='utf-8'))
        inputs = path / 'case_inputs'
        cases = {}
        def store(group, entry, ordinary=False):
            original = (ROOT / entry['path']).read_bytes()
            job = json.loads(original)
            job['search']['time_budget_seconds'] = None
            if ordinary:
                job['search']['max_paths'] = 3
                job['search']['stop_after_paths'] = 3
            dest = inputs / group / (entry['id'] + '.job.json')
            dest.parent.mkdir(parents=True, exist_ok=True)
            raw = (json.dumps(job, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
            dest.write_bytes(raw)
            cases[group + '/' + entry['id']] = {'sha256': hashlib.sha256(raw).hexdigest(),
                'original_path': entry['path'], 'original_sha256': hashlib.sha256(original).hexdigest(),
                'search': job['search']}
        for entry in record['cases']:
            group = 'baseline' if entry['group'] == 'baseline' else 'intermediate_constraints' if entry.get('split') == 'constraint_validation' else 'deep'
            store(group, entry)
        for entry in manifest['baseline']: store('ordinary', entry, ordinary=True)
        for entry in manifest['extra']: store('extra', entry)
        study.write(inputs / 'manifest.json', {'timing': 'unlimited', 'cases': cases})
        manifest['case_inputs_sha256'] = study.digest(inputs / 'manifest.json')
        manifest['budgets'].update({'suite_seconds': None, 'search_seconds': None,
                                    'worker_wall_seconds': None, 'worker_wall_scope': None})
    paired = path / 'paired_inputs'
    paired.mkdir()
    for entry in manifest['extra']:
        source = path / 'case_inputs/extra' / (entry['id'] + '.job.json') if timing == 'unlimited' else ROOT / entry['path']
        shutil.copy2(source, paired / (entry['id'] + '.job.json'))
    if timing == 'unlimited':
        study.write(paired / 'frozen_cases.json', {'cases': [{'id': entry['id'],
            'sha256': study.digest(paired / (entry['id'] + '.job.json'))} for entry in manifest['extra']]})
    else:shutil.copy2(FINAL_CASES, paired / 'frozen_cases.json')
    for item in (FINAL_CASES, Path(__file__).resolve()):
        manifest['files'][str(item.relative_to(ROOT)).replace('\\', '/')] = study.digest(item)
    manifest['case_manifest'] = str(FINAL_CASES.relative_to(ROOT)).replace('\\', '/')
    if timing == 'historical':
        manifest['budgets']['worker_wall_seconds'] = 120
        manifest['budgets']['worker_wall_scope'] = 'entire worker, including initialization, search, export and assessment'
    study.write(manifest_path, manifest)
    print('Final paired inputs and reproduction entry frozen', flush=True)


def check(path):
    configure(path)
    manifest = study.verify_frozen()
    from run_typical_acceptance import setup
    setup()
    from disk_backend.src.mechanism_search import normalize_job, _initial_session, _make_network, source_manifest
    recorded = json.loads((path / 'regression/frozen_manifest.json').read_text(encoding='utf-8'))
    if source_manifest() != recorded['core_files']: raise RuntimeError('Core changed after freeze')
    if manifest.get('timing') == 'unlimited':
        inputs = path / 'case_inputs'
        if study.digest(inputs / 'manifest.json') != manifest['case_inputs_sha256']:
            raise RuntimeError('Frozen input manifest changed')
        frozen = json.loads((inputs / 'manifest.json').read_text(encoding='utf-8'))['cases']
        if len(frozen) != 79:raise RuntimeError('Expected 79 frozen inputs')
        for key, info in frozen.items():
            group, name = key.split('/', 1)
            raw = (inputs / group / (name + '.job.json')).read_bytes()
            if hashlib.sha256(raw).hexdigest() != info['sha256']:raise RuntimeError('Frozen input changed: ' + key)
            original = (ROOT / info['original_path']).read_bytes()
            if hashlib.sha256(original).hexdigest() != info['original_sha256']:raise RuntimeError('Original input changed: ' + key)
            expected = json.loads(original)
            expected['search']['time_budget_seconds'] = None
            if group == 'ordinary':
                expected['search']['max_paths'] = 3
                expected['search']['stop_after_paths'] = 3
            job = json.loads(raw)
            if job != expected:raise RuntimeError('Unexpected input change: ' + key)
            normalized = normalize_job(job)
            if normalized['search']['time_budget_seconds'] is not None:raise RuntimeError('Time limit was reintroduced: ' + key)
            _initial_session(normalized, _make_network(normalized))
        for entry in manifest['extra']:
            if study.digest(path/'paired_inputs'/(entry['id']+'.job.json')) != frozen['extra/'+entry['id']]['sha256']:
                raise RuntimeError('Frozen paired input changed: '+entry['id'])
        print('Frozen files, current core and all 79 unlimited inputs initialized', flush=True)
    else:
        for entry in manifest['extra']:
            if study.digest(path / 'paired_inputs' / (entry['id'] + '.job.json')) != entry['sha256']:
                raise RuntimeError('Frozen paired input changed: ' + entry['id'])
            job = normalize_job(json.loads((ROOT / entry['path']).read_text(encoding='utf-8')))
            _initial_session(job, _make_network(job))
            print(entry['id'], 'input initialized', flush=True)
        print('Frozen files, current core and all six paired inputs verified', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'check', 'run'))
    parser.add_argument('--out', required=True, help='A fresh study output directory')
    parser.add_argument('--timing', choices=('unlimited','historical'), default=None,
                        help='Unlimited by default; historical retains the prior wall-clock limits')
    args = parser.parse_args()
    output = Path(args.out).expanduser().resolve()
    if args.action == 'freeze': freeze(output,args.timing or 'unlimited')
    elif args.action == 'check': check(output)
    else:
        check(output)
        configure(output)
        timing=json.loads((output/'study_manifest.json').read_text(encoding='utf-8')).get('timing','historical')
        if args.timing and args.timing!=timing:raise ValueError('Timing must match the frozen study')
        if timing=='historical':os.environ['PAGENT_HARD_CASE_SECONDS']='120'
        else:os.environ.pop('PAGENT_HARD_CASE_SECONDS',None)
        study.run()


if __name__ == '__main__': main()
