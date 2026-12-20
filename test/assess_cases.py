"""Review the frozen first pass locally. These reference queries are never sent to a model."""
import argparse
from collections import Counter
import csv
from io import StringIO
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT/'scripts'))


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
                requests=len(r['turns']), elapsed_s=r['elapsed_s'],
                **{f'tokens_{k}':sum(t['tokens'][k] for t in r['turns']) for k in ('input','cached','output')},
                primitive_turns=exposure['primitive_turns'],
                evidence_turns=exposure['evidence_turns'],
                compute_turns=exposure['compute_turns'], comparison_turns=exposure['comparison_turns'],
                **path['operations'], **evidence_use(r))


def metrics(results):
    """One row per session, derived before joining any review notes."""
    table = StringIO(newline='')
    flat = [{k:json.dumps(v, sort_keys=True, separators=(',', ':')) if isinstance(v, (dict,list))
             else v for k,v in item.items()} for item in results]
    writer = csv.DictWriter(table, list(flat[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(flat)
    return table.getvalue()


def summary(results, config):
    positives = [r for r in results if not r['control']]
    controls = [r for r in results if r['control']]
    def count(group, **filters):
        return sum(all(r[k] == v for k,v in filters.items()) for r in group)
    def total(key):
        return sum(r[key] for r in results)
    blocks = [f"# PAGenT {config['snapshot']['version']} · first-session results", '',
              '[Protocol](README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Review notes](review.csv)', '',
              'Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.', '',
              '| Outcome | Target prompts | Negative controls |',
              '| --- | ---: | ---: |']
    for title, key in [('Sessions',{}), ('Reported answers',dict(status='reported')),
                       ('Model declined the requested mechanism',dict(status='not_achievable')),
                       ('Incomplete',dict(status='needs_attention')),
                       ('Path confirmed',dict(confirmed=True)),
                       ('Declared endpoint verified',dict(confirmed=True,declared=True))]:
        blocks.append(f'| {title} | {count(positives,**key)} | {count(controls,**key)} |')
    blocks += ['', '## Structural checks on target prompts', '',
               '| Post hoc query | Sessions |', '| --- | ---: |']
    for status in ('matched','missing','unresolved','no steps'):
        blocks.append(f'| {status} | {count(positives,reference=status)} |')
    both=count(positives, confirmed=True, declared=True, reference='matched')
    blocks += ['',f'{both} of {len(positives)} target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.', '',
               '## Use of evidence', '',
               '| Observation | Count |','| --- | ---: |',
               f"| Model requests | {total('requests')} |",
               f"| Requests exposing the compute action | {total('compute_turns')} |",
               f"| Requests containing the comparison cards | {total('comparison_turns')} |",
               f"| Requests containing primitive descriptions | {total('primitive_turns')} |",
               f"| Sessions invoking any evidence action | {sum(bool(r['queries']) for r in results)} |"]
    for action in ('read','preview','compute','gap','paper','rejected'):
        blocks.append(f"| {action} calls | {sum(r['queries'].get(action,0) for r in results)} |")
    for label,k in [('New numerical attempts','attempts'), ('Completed','computed'), ('Failed','failed'),
                    ('Finished after the answer','late'), ('Explicit waits','waits')]:
        blocks.append(f'| {label} | {total(k)} |')
    blocks += [f"| Sessions receiving a new computed record before a subsequent model request | {sum(bool(r['returned_new']) for r in results)} |",'',
               'Exposure counts measure what was provided. A returned record may or may not have influenced the answer. Independent solver checks are excluded.', '',
               '## Work performed', '', f"{total('steps')} retained steps, {total('withdrawals')} withdrawals and {total('rejected_step_checks')} rejected step checks. The provider recorded {total('tokens_input'):,} input tokens ({total('tokens_cached'):,} cached) and {total('tokens_output'):,} output tokens.", '',
               'Recompute these tables from the repository root with `python test/assess_cases.py`.']
    return '\n'.join(blocks)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=ROOT/'cases/first-pass')
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--write', action='store_true', help='Regenerate derived tables next to the raw study.')
    args = parser.parse_args()
    folder = args.folder.resolve()
    from verify_archive import use_recorded_seed, verify
    use_recorded_seed(folder)
    from flash_targets import targets
    from study import read
    config = read(folder/'manifest.json')
    if not config['live'] or not re.fullmatch('[0-9a-f]{40}',config['commit']):
        raise ValueError('A real run and its execution commit are required')
    goals, results = targets(), []

    def inspect(n, r, state, exposure):
        results.append(observations(r, state, goals[int(n)], exposure))

    verify(folder, on_record=inspect)
    for filename, text in [('metrics.csv',metrics(results)), ('results.md',summary(results,config))]:
        path = folder.parent/filename
        if args.write:
            path.write_text(text, encoding='utf8', newline='\n')
        elif path.read_bytes() != text.encode('utf8'):
            raise ValueError(f'Derived data differ from {filename}')
    review = folder.parent/'review.csv'
    if review.exists() or not args.write:
        with review.open(encoding='utf-8-sig', newline='') as stream:
            notes = list(csv.DictReader(stream))
        if list(config['files']) != [n['number'] for n in notes]:
            raise ValueError('Review rows must cover all sessions in order')
        for row, note in zip(results, notes, strict=True):
            if (note['record_sha256'] != config['files'][row['id']]['record.json'] or
                    not all(note[k].strip() for k in ('topic','material','goal','assessment','note'))):
                raise ValueError('Missing or stale review for '+row['id'])
    if args.details:
        for row in results:
            print(json.dumps(row, ensure_ascii=False))
    for control in (False,True):
        group = [r for r in results if r['control']==control]
        print('Controls' if control else 'Target prompts',len(group))
        for key in ('status','declared','reference'):
            print(key,dict(Counter(r[key] for r in group)))


if __name__=='__main__':
    main()
