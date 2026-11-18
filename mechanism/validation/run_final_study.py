"""Reproduce the 49 + 24 + 6 study in any fresh output directory.

Example: python validation/run_final_study.py freeze --out /tmp/pagent-study
         python validation/run_final_study.py check --out /tmp/pagent-study
         python validation/run_final_study.py run --out /tmp/pagent-study
"""
import argparse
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


def freeze(path):
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError('Choose a new or empty output directory')
    configure(path)
    study.freeze()
    manifest_path = path / 'study_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    paired = path / 'paired_inputs'
    paired.mkdir()
    for entry in manifest['extra']:
        shutil.copy2(ROOT / entry['path'], paired / (entry['id'] + '.job.json'))
    shutil.copy2(FINAL_CASES, paired / 'frozen_cases.json')
    for item in (FINAL_CASES, Path(__file__).resolve()):
        manifest['files'][str(item.relative_to(ROOT)).replace('\\', '/')] = study.digest(item)
    manifest['case_manifest'] = str(FINAL_CASES.relative_to(ROOT)).replace('\\', '/')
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
    args = parser.parse_args()
    output = Path(args.out).expanduser().resolve()
    if args.action == 'freeze': freeze(output)
    elif args.action == 'check': check(output)
    else:
        check(output)
        configure(output)
        os.environ['PAGENT_HARD_CASE_SECONDS'] = '120'
        study.run()


if __name__ == '__main__': main()
