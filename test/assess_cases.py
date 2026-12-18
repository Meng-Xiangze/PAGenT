"""Review the frozen first pass locally. These reference queries are never sent to a model."""
import argparse
from collections import Counter
import csv
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]

def frozen_runtime(folder, dest):
    """Run the original engine with the current independent report reader."""
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf8'))
    rev = manifest['commit']
    if not manifest['live'] or not re.fullmatch('[0-9a-f]{40}', rev):
        raise ValueError('Expected a formal batch with its full execution commit')
    git = ['git', '-C', str(ROOT)]
    if subprocess.run([*git, 'merge-base', '--is-ancestor', rev, 'HEAD']).returncode:
        raise ValueError('The execution commit must be in the local branch history. Use a full clone.')
    paths = ['mechanism', 'mechanism_agent/polymer_mechanism_agent', 'dft', 'evidence',
             'docs/rule-standard.md', 'cases/questions.jsonl', 'requirements.txt',
             'scripts/study.py', 'scripts/benchmark.py', 'scripts/local_evidence.py']
    src = subprocess.check_output([*git, 'archive', '--format=zip', rev, '--', *paths])
    with ZipFile(BytesIO(src)) as files:
        files.extractall(dest)
    questions = Path('cases/questions.jsonl')
    if (dest/questions).read_text(encoding='utf8') != (ROOT/questions).read_text(encoding='utf8'):
        raise ValueError('Question set has changed since the first pass')
    sys.path[:0] = [str(dest/'scripts'), str(ROOT/'scripts')]


def evidence_use(r):
    """A result can inform an answer only after it appears in an earlier tool receipt."""
    attempts = r['dft']
    jobs = {a['job'] for a in attempts}
    returned, submitted = set(), set()
    queries, waits = Counter(), []
    for index, turn in enumerate(r['turns']):
        for call in turn['calls']:
            if call['name'] != 'evidence':
                continue
            receipt = call['receipt']
            result = receipt['result']
            if 'wait_s' in call:
                waits.append(call['wait_s'])
            if result.get('status') != 'returned':
                queries['rejected'] += 1
                continue
            action = json.loads(call['arguments'])['action']
            queries[action] += 1
            if action == 'compute':
                submitted.add(result['id'])
            if index + 1 < len(r['turns']):
                returned.update(row['id'] for row in result.get('records',[]) if row['state']=='computed')
    return dict(queries=dict(queries), requested_ids=sorted(submitted), attempts=len(attempts),
                computed=sum(a['state']=='computed' for a in attempts),
                failed=sum(a['state']=='failed' for a in attempts),
                late=sum(a['late'] for a in attempts), waits=len(waits), wait_s=round(sum(waits),4),
                compute_s=round(sum(a['finished_s']-a['started_s'] for a in attempts),4),
                returned_new=sorted(returned & jobs), returned_baseline=sorted(returned - jobs))


def observations(r, state, goal, exposure):
    from polymer_mechanism_agent.endpoints import assess
    path = r['path']
    structural = {k:v for k,v in goal.items() if k not in ('cases','control')}
    if goal.get('control'):
        reference = 'control'
    elif not path['steps']:
        reference = 'no steps'
    else:
        verdict = assess(state, structural)
        reference = 'missing' if verdict['missing'] else 'unresolved' if verdict['unresolved'] else 'matched'
    setups = [e['result'].get('status', 'error') for e in state['journal'].values()
              if e['tool']=='define_structure']
    return dict(id=r['id'], control=bool(goal.get('control')), status=r['status'],
                answer=bool(r['answer']), starting_pool=bool(r['start']['pool']),
                setup_rejected=setups.count('rejected'), setup_errors=setups.count('error'),
                accepted_setups=setups.count('accepted'),
                confirmed=path['confirmed'], declared=r['verification'].get('endpoint_verified'),
                reference=reference, across_units=bool(r['verification'].get('across_units')),
                requests=len(r['turns']), primitive_turns=exposure['primitive_turns'],
                evidence_turns=exposure['evidence_turns'],
                compute_turns=exposure['compute_turns'], comparison_turns=exposure['comparison_turns'],
                **path['operations'], **evidence_use(r))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=ROOT/'cases/first-pass')
    parser.add_argument('--details', action='store_true')
    batch = parser.parse_args()
    folder = batch.folder.resolve()
    with TemporaryDirectory() as temp:
        frozen_runtime(folder, Path(temp))
        from verify_archive import use_recorded_seed, verify
        use_recorded_seed(folder)
        from flash_targets import targets
        goals, results = targets(), []

        def inspect(n, r, state, exposure):
            results.append(observations(r, state, goals[int(n)], exposure))

        verify(folder, on_record=inspect)
    # Keep post-study judgements out of the raw records and machine counts.
    review = folder.parent/'review.csv'
    if review.exists():
        with review.open(encoding='utf-8-sig', newline='') as stream:
            notes = list(csv.DictReader(stream))
        if [r['id'] for r in results] != [n['number'] for n in notes]:
            raise ValueError('Review rows do not cover these cases in order')
        for row, note in zip(results, notes, strict=True):
            row['review'] = {k:note[k] for k in ('material','goal','assessment')}
    if batch.details:
        for row in results:
            print(json.dumps(row, ensure_ascii=False))
    for flag in (False, True):
        group = [r for r in results if r['control']==flag]
        print('Controls' if flag else 'Positive questions',len(group))
        for k in ('status','answer','starting_pool','confirmed','declared','reference','across_units'):
            print(k,dict(Counter(r[k] for r in group)))
        if review.exists():
            for k in ('material','goal','assessment'):
                print('Post-study',k,dict(Counter(r['review'][k] for r in group)))
        for k in ('primitive_turns','evidence_turns','compute_turns','comparison_turns'):
            print(k,sum(r[k] for r in group),'in',sum(r[k]>0 for r in group),'cases')
        for k in ('requests','steps','setup_rejected','setup_errors','withdrawals','rejected_step_checks','attempts','computed','failed',
                  'late','waits','wait_s','compute_s'):
            print(k, round(sum(r[k] for r in group),4))
        for k in ('queries','requested_ids','returned_new','returned_baseline'):
            print(k, [r['id'] for r in group if r[k]])


if __name__=='__main__':
    main()
