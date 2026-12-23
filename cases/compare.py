"""Replay both first sessions per question and check the paired grades and follow-ups."""

from collections import Counter
import csv
from pathlib import Path

from assess import metrics, observations, summary
from archive import sha
from study import questions, read
from verify_archive import require, use_recorded_seed, verify, verify_commit

HERE = Path(__file__).resolve().parent
GRADES = {'Pass', 'Partial', 'Fail'}
# The feedback study closed before the radiation extension.
FOLLOW_UP_SIZE = 92


def rows(path):
    with path.open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def corrections(folder, first, prompts, limit):
    """Bind each review to its original answer and the actual feedback and calls."""
    directory = folder / 'corrections'
    counts = Counter()
    passed = {}
    calls = 0
    for row in rows(directory / 'rounds.csv'):
        n, k = row['case'], int(row['correction'])
        original = first[n]
        path = directory / n / f'r{k}.json'
        require(original['grade'] == row['first_grade'] != 'Pass' and n not in passed,
                f'Unexpected follow-up at {path}')
        require(k == counts[n] + 1 and k <= 3, f'Correction order at {path}')
        require(original['record_sha256'] == row['first_record_sha256'] and
                sha(path) == row['record_sha256'], f'Record digest at {path}')
        record = read(path)
        require((record['case'], record['correction'], record['question'], record['feedback']) ==
                (n, k, prompts[n], row['feedback']), f'Feedback mismatch at {path}')
        require(0 < len(record['turns']) == int(row['requests']) <= limit and
                row['grade'] in GRADES and row['assessment'].strip(), f'Invalid review at {path}')
        counts[n] += 1
        calls += len(record['turns'])
        if row['grade'] == 'Pass':
            passed[n] = k
    for n, row in first.items():
        expected = 0 if row['grade'] == 'Pass' else passed.get(n, 3)
        require(counts[n] == expected, f'Incomplete follow-up for {folder.name}/{n}')
    print(f'{len(counts)} follow-ups, {counts.total()} corrections, {calls} responses')
    return Counter(passed.values())


def review(folder, config):
    prompts = questions()
    goals = read(HERE / 'criteria.json')
    answers = rows(folder / 'grades.csv')
    require([r['number'] for r in answers] == list(prompts), 'Grade order')
    first = {r['number']: r for r in answers}
    measurements, inputs = [], {}

    def inspect(n, record, state, exposure):
        inputs[n] = record['turns'][0]['input_hash']
        digest = config['files'][n]['record.json']
        values = observations(record, state, goals[n]['query'], exposure)
        measurements.append(dict(id=n, title=goals[n]['title'], **values, record_sha256=digest))
        grade = first[n]
        require(grade['record_sha256'] == digest and grade['control'] == str(values['control'])
                and grade['grade'] in GRADES and (grade['grade'] == 'Pass' or grade['reason'].strip()),
                f'Grade mismatch for {folder.name}/{n}')

    print(config['snapshot']['model'], flush=True)
    verify(folder / 'first-pass', on_record=inspect)
    require(metrics(measurements) == (folder / 'metrics.csv').read_text(encoding='utf8'), 'Metrics')
    require(summary(measurements, config) == (folder / 'results.md').read_text(encoding='utf8'), 'Summary')
    cohort = {n: first[n] for n in list(prompts)[:FOLLOW_UP_SIZE]}
    gained = corrections(folder, cohort, prompts, config['max_calls'])
    grades = {n: r['grade'] for n, r in first.items()}
    total = Counter(grades.values())
    print('First grades', dict(total))
    initial = sum(r['grade'] == 'Pass' for r in cohort.values())
    print(f'Cumulative passes among {len(cohort)} follow-up study cases', [initial + sum(gained[i] for i in range(1, k+1))
                                for k in range(4)])
    return inputs, grades


def main():
    folders = [HERE / 'deepseek-flash-low', HERE / 'GPT6.3-Astra-Low']
    use_recorded_seed(folders[0] / 'first-pass')
    flash, astra = [read(f / 'first-pass/manifest.json') for f in folders]
    for key in ('runtime', 'language', 'max_calls', 'live'):
        require(flash[key] == astra[key], f'Study mismatch in {key}')
    require(flash['live'] and flash['snapshot']['model'] == 'deepseek-flash' and
            astra['snapshot'] == dict(flash['snapshot'], model='gpt-6.3-astra', api_format='chatgpt'),
            'Execution inputs differ beyond the model and transport')
    for left, right in zip(flash['runs'], astra['runs'], strict=True):
        for key in ('commit', 'cases', 'questions', 'files'):
            require(left[key] == right[key], f'Paired runs differ in {key}')
    verify_commit(flash)
    left, a = review(folders[0], flash)
    right, b = review(folders[1], astra)
    require(left == right, 'Initial prompt or tool definitions differ')
    print(f'{len(left)} matched initial inputs')
    print('First grades (Flash, Astra)', dict(Counter((a[n], b[n]) for n in a)))


if __name__ == '__main__':
    main()
