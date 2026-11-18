"""Report recorded timings without inventing a separate search duration."""
from collections import Counter
from datetime import datetime
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    base = HERE / 'retest'
    manifest = read(base / 'study_manifest.json')
    cases = read(base / 'study_summary.json')['cases']
    regression = read(base / 'regression/frozen_manifest.json')['cases']
    rows = []
    for entry in regression:
        kind = 'baseline' if entry['group'] == 'baseline' else 'intermediate_constraints' if entry.get('split') == 'constraint_validation' else 'deep'
        row = cases[kind + '/' + entry['id']].get('assessment', {})
        elapsed = row.get('seconds', row.get('elapsed_seconds'))
        rows.append({'suite': kind, 'id': entry['id'], 'measured_seconds': elapsed,
                     'stop_reason': row.get('stop', row.get('stop_reason')),
                     'scope': {'baseline': 'run_job + representative replay', 'deep': 'run_job + full network replay',
                               'intermediate_constraints': 'first run_task; separate resume check excluded'}[kind]})
    for kind in ('ordinary', 'extra'):
        entries = manifest['baseline'] if kind == 'ordinary' else manifest['extra']
        for entry in entries:
            row = cases[kind + '/' + entry['id']].get('assessment', {})
            rows.append({'suite': kind, 'id': entry['id'], 'measured_seconds': row.get('elapsed_seconds'),
                         'stop_reason': row.get('stop_reason'), 'scope': 'run_task including initialization and result export'})
    for row in rows:
        value = row['measured_seconds']
        row['search_duration'] = 'bounded by measured duration' if isinstance(value, (int, float)) and value < 120 else 'not separately recorded'
    start = datetime.fromisoformat(read(HERE / 'started.json')['utc'])
    original = read(HERE / 'study_summary.json')['elapsed_seconds']
    revised = read(base / 'summary.json')
    finish = datetime.fromisoformat(revised['finished_utc'])
    revised_start = datetime.fromisoformat(read(base / 'started.json')['utc'])
    data = {'case_count': len(rows), 'initial_batch_seconds': original,
            'revised_batch_seconds': (finish - revised_start).total_seconds(),
            'total_wall_seconds': (finish - start).total_seconds(),
            'original_deadline_utc': revised['original_deadline_utc'],
            'measured_over_120': [r['id'] for r in rows if isinstance(r['measured_seconds'], (int, float)) and r['measured_seconds'] > 120],
            'cases': rows}
    (HERE / 'time_budget_audit.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    with (HERE / 'time_budget_audit.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['suite', 'id', 'measured_seconds', 'stop_reason', 'scope', 'search_duration'])
        writer.writeheader(); writer.writerows(rows)
    prefix = [
        '# 时间预算核对', '',
        f"初版批次记录 {original:.3f} 秒，修订版批次记录 {data['revised_batch_seconds']:.3f} 秒。从首次启动到修订版结束共 {data['total_wall_seconds']:.3f} 秒，包含修复与重新冻结的间隔。", '',
        '所有输入设置的搜索预算为 120 秒。内核在候选组合和候选边界检查时间，单次候选生成可跨过检查点。结果没有单独记录搜索开始到停止的精确耗时，故停止原因为 `wall_time_budget` 只能说明触发了该边界检查。', '',
        '下表是各驱动实际记录的计时范围。基准中的完整回放、结果导出，以及部分案例的初始化均可能包含在此数值中。中间体续搜测试另有第二次运行，未计入表内首轮计时。超过 120 秒的记录不能拆算出准确搜索时间。', '',
        '| 组 | 案例 | 记录秒数 | 停止原因 | 计时范围 |', '|---|---|---:|---|---|']
    scope_zh = {'run_job + representative replay': '搜索、导出与代表路径回放',
                'run_job + full network replay': '搜索、导出与完整网络回放',
                'first run_task; separate resume check excluded': '首次运行，续搜另计',
                'run_task including initialization and result export': '任务运行，包含初始化与结果导出'}
    for row in rows:
        t = row['measured_seconds']
        scope = scope_zh[row['scope']]
        prefix.append(f"| {row['suite']} | {row['id']} | {t:.3f} | {row['stop_reason']} | {scope} |" if isinstance(t, (int, float)) else f"| {row['suite']} | {row['id']} | 未记录 | {row['stop_reason']} | {scope} |")
    prefix += ['', f"共 {len(data['measured_over_120'])}/{len(rows)} 项的已记录区间超过 120 秒。每个具体区间的原始值仍在逐案回执中。", '']
    (HERE / 'TIME_BUDGET.zh.md').write_text('\n'.join(prefix), encoding='utf-8')
    english = ['# Time-budget audit', '',
        f"The initial batch recorded {original:.3f} s, the revised batch {data['revised_batch_seconds']:.3f} s, and the complete interval from first launch to revised completion was {data['total_wall_seconds']:.3f} s, including the repair and refreeze interval.", '',
        'Every input sets a 120 s search budget. The engine checks this threshold at candidate and combination boundaries; a candidate-generation call can cross that boundary. The saved results do not contain a separately measured search duration. A wall_time_budget stop identifies the boundary condition rather than an exact elapsed time.', '',
        'The table records the interval measured by each driver. Initialization, export and replay may be included. The intermediate-constraint resume is a separate run outside its listed first-run duration.', '',
        '| Suite | Case | Recorded seconds | Stop reason | Measurement scope |', '|---|---|---:|---|---|']
    for row in rows:
        t = row['measured_seconds']
        english.append(f"| {row['suite']} | {row['id']} | {t:.3f} | {row['stop_reason']} | {row['scope']} |" if isinstance(t, (int, float)) else f"| {row['suite']} | {row['id']} | not recorded | {row['stop_reason']} | {row['scope']} |")
    english += ['', f"The recorded interval exceeds 120 s in {len(data['measured_over_120'])}/{len(rows)} cases. The exact search portions cannot be recovered from these saved results.", '']
    (HERE / 'TIME_BUDGET.en.md').write_text('\n'.join(english), encoding='utf-8')
    print(json.dumps({'cases': len(rows), 'recorded_over_120': len(data['measured_over_120']),
                      'total_wall_seconds': data['total_wall_seconds']}))


if __name__ == '__main__': main()
