"""Assemble the revised run's existing per-case receipts for reporting."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent / 'retest'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    cases = {}
    for kind in ('baseline', 'deep', 'intermediate_constraints'):
        folder = HERE / 'regression' / kind
        summary = folder / 'summary.json'
        if not summary.exists(): continue
        for row in read(summary):
            name = row.get('id', row.get('label'))
            cases[kind + '/' + name] = {'status': 'recorded', 'assessment': row}
    for key, value in read(HERE / 'targeted_progress.json').items():
        if key == 'regression': continue
        path = HERE / (key + '.assessment.json')
        cases[key] = {**value, **({'assessment': read(path)} if path.exists() else {})}
    overall = read(HERE / 'summary.json')
    (HERE / 'study_summary.json').write_text(json.dumps({'cases': cases, 'run': overall}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Assembled', len(cases), 'case receipts')


if __name__ == '__main__': main()
