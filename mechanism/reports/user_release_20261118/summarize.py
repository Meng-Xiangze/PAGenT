"""Produce readable tables from the saved study and its post-search observations."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if len(sys.argv) > 1:
    HERE = Path(sys.argv[1]).resolve()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def status(row):
    return row.get('assessment', {}).get('status', row.get('status', 'not_run'))


def short_reason(row):
    value = str(row.get('reason') or '—').strip().splitlines()
    return value[-1].replace('|', '/') if value else '—'


def seconds(value):
    return f'{value:.2f}' if isinstance(value, (int, float)) else '—'


ZH_REASON = {'reference_family_or_condition_not_met': '参考反应族或条件未满足',
             'required_bond_not_cleaved': '所要求的键未断裂',
             'direct_inverse_roundtrip': '存在直接逆向回环',
             'no_target_dependent_net_hydrolysis': '目标依赖链未完成净水解',
             'multi-bond elementary status pending': '多键步骤的基元性待审',
             'excited-state radical template needs PES review': '激发态自由基模板的势能面待审'}


def main():
    manifest = read(HERE / 'study_manifest.json')
    cases = read(HERE / 'study_summary.json')['cases']
    regression = read(HERE / 'regression/frozen_manifest.json')
    design = '../CASE_DESIGN' if HERE.name == 'retest' else 'CASE_DESIGN'
    regression_path = 'regression' if (HERE / 'regression/PATHS.zh.md').exists() else 'retest/regression'
    additional = '' if HERE.name == 'retest' else 'retest/'
    timing = '../TIME_BUDGET' if HERE.name == 'retest' else 'TIME_BUDGET'
    lines = ['# 修订版化学案例结果' if HERE.name == 'retest' else '# 初始冻结版化学案例结果', '',
             f'[案例设计与文献]({design}.zh.md) · [修订版回归逐步路径]({regression_path}/PATHS.zh.md) · '
             f'[修订版文字机理]({additional}ADDITIONAL_READING.zh.md) · [原子映射方程]({additional}ADDITIONAL_PATHS.zh.md) · [机器结果与图形]({additional}additional_publication/) · [时间核对]({timing}.zh.md)', '',
             '回归组使用原有参考条件筛选。默认排序组使用普通公开接口生成候选，完成后再做同样的图结构和条件评价。', '']
    lines += ['## 原有 49 项回归', '', '| 案例 | 结果 | 秒 | 停止原因 |', '|---|---|---:|---|']
    counts = Counter()
    def suite(e):
        return 'baseline' if e['group'] == 'baseline' else 'intermediate_constraints' if e.get('split') == 'constraint_validation' else 'deep'
    for entry in regression['cases']:
        key = suite(entry) + '/' + entry['id']
        row = cases.get(key, {'status': 'not_run'})
        assessment = row.get('assessment', {})
        s = status(row)
        counts[s] += 1
        label = {'passed':'通过','failed':'未通过','not_hit':'未命中','error':'运行错误','not_run':'未执行','process_timeout':'运行超时'}.get(s, s)
        lines.append(f"| {entry['id']} | {label} | {seconds(assessment.get('seconds', assessment.get('elapsed_seconds')))} | {assessment.get('stop', assessment.get('stop_reason')) or short_reason(row)} |")
    lines += ['', '统计：' + '、'.join(f'{k} {v}' for k, v in sorted(counts.items())) + '。', '',
              '非共轭二烯对照如因时间停止，结论限于已保存网络。水和甲醇有无进入真实改键，需要查看路径的条件参与记录。', '',
              '## 默认排序的 24 个输入', '',
              '下表的“符合”表示通过预先固定的回放、参考反应族和相关净变化检查。反应族名称不符须核对实际改键；没有能垒数据的步骤保留待定。具体审阅见[逐步审阅](../REVIEW.zh.md)。' if HERE.name == 'retest' else
              '下表的“符合”表示通过预先固定的回放、参考反应族和相关净变化检查。反应族名称不符须核对实际改键；没有能垒数据的步骤保留待定。具体审阅见[逐步审阅](REVIEW.zh.md)。', '',
              '| 案例 | 路径数 | 首条筛查 | 首条证据待审 | 前三条中符合数 | 停止原因 |', '|---|---:|---|---|---:|---|']
    first, any_top, received, no_paths = 0, 0, 0, 0
    for entry in manifest['baseline']:
        name = entry['id']
        file = HERE / 'ordinary' / (name + '.assessment.json')
        if not file.exists():
            row = cases.get('ordinary/' + name, {'status': 'not_run'})
            lines.append(f"| {name} | — | {row['status']} | — | — | {short_reason(row)} |")
            continue
        received += 1
        a = read(file)
        paths = a['paths']
        no_paths += not bool(paths)
        count = sum(p['criteria_met'] for p in paths)
        first += bool(paths and paths[0]['criteria_met'])
        any_top += bool(count)
        initial = '符合' if paths and paths[0]['criteria_met'] else ('、'.join(ZH_REASON.get(r, r) for r in paths[0]['reasons']) if paths else '无路径')
        warnings = '、'.join(ZH_REASON.get(r, r) for r in paths[0]['review_flags']) if paths and paths[0]['review_flags'] else '—'
        lines.append(f"| {name} | {len(paths)} | {initial} | {warnings} | {count} | {a['stop_reason']} |")
    lines += ['', f'实际完成 {received}/24；首条通过固定筛查 {first}/24（完成项中 {first}/{received}），'
              f'前三条至少一条通过 {any_top}/24（完成项中 {any_top}/{received}），无路径 {no_paths}/{received}。', '',
              '## 六个新增成对输入', '', '| 案例 | 保存的路径 | 补充观察 | 停止原因 |', '|---|---:|---|---|']
    for entry in manifest['extra']:
        name = entry['id']
        file = HERE / 'extra' / (name + '.assessment.json')
        if not file.exists():
            row = cases.get('extra/' + name, {'status': 'not_run'})
            lines.append(f"| {name} | — | {row['status']} | {short_reason(row)} |")
            continue
        a = read(file)
        observation = HERE / 'additional_publication/extra' / (name + '.observations.json')
        detail = '见逐步路径'
        if entry['expected'] == 'no_singlet_rule': detail = '禁用单线态规则事件数 ' + str(len(a['forbidden_events']))
        elif entry['expected'] == 'singlet_ene': detail = '含目标反应族的候选数 ' + str(sum(p['criteria_met'] for p in a['paths']))
        elif observation.exists():
            obj = read(observation)
            if entry['pair'] == 'water_isotope':
                detail = ('原始水氧连接聚合物碳的路径数 ' + str(sum(bool(p['water_oxygen_bonded_to_substrate_carbon']) for p in obj['paths']))) if obj['paths'] else '未命中，无法观察产物中的水氧'
            else:
                count = sum(p['all_attachments_materialized'] and p['attachment_bonds_present'] and not p['duplicate_external_instance'] for p in obj['selected_paths'])
                detail = '选中路径完整物化连接数 ' + str(count)
                if not count and obj['recorded_network']['all_attachments_materialized']:
                    detail += '；两侧均在搜索网络中物化'
        lines.append(f"| {name} | {len(a['paths'])} | {detail} | {a['stop_reason']} |")
    lines += ['', '原始完整网络与检查点保留在运行目录，本仓库交付包含完整共存物料的可回放路径投影。', '']
    (HERE / 'RESULTS.zh.md').write_text('\n'.join(lines), encoding='utf-8')
    english = ['# Revised chemical study results' if HERE.name == 'retest' else '# Initial frozen chemical study results', '',
        f'[Case design and references]({design}.md) · [Revised regression paths]({regression_path}/PATHS.en.md) · '
        f'[Revised equations]({additional}ADDITIONAL_READING.en.md) · [Mapped paths]({additional}ADDITIONAL_PATHS.en.md) · [Data and figures]({additional}additional_publication/) · [Time audit]({timing}.en.md)', '',
        'The regression uses its historical reference-based acceptor. User-ranked candidates were generated using the ordinary public API and assessed after generation.', '',
        '## Regression', '', '| Case | Outcome | Seconds | Stop reason |', '|---|---|---:|---|']
    for entry in regression['cases']:
        row = cases.get(suite(entry) + '/' + entry['id'], {'status': 'not_run'})
        a = row.get('assessment', {})
        english.append(f"| {entry['id']} | {status(row)} | {seconds(a.get('seconds', a.get('elapsed_seconds')))} | {a.get('stop', a.get('stop_reason')) or short_reason(row)} |")
    english += ['', '## User-ranked candidates', '',
        '| Case | Paths | First-path criteria | First-path evidence pending | Paths meeting criteria in top three | Stop reason |', '|---|---:|---|---|---:|---|']
    for entry in manifest['baseline']:
        name = entry['id']; file = HERE / 'ordinary' / (name + '.assessment.json')
        if not file.exists():
            row = cases.get('ordinary/' + name, {'status': 'not_run'})
            english.append(f"| {name} | — | {row['status']} | — | — | {short_reason(row)} |")
            continue
        a = read(file); paths = a['paths']; count = sum(p['criteria_met'] for p in paths)
        initial = 'met' if paths and paths[0]['criteria_met'] else (', '.join(paths[0]['reasons']) if paths else 'no path')
        warnings = ', '.join(paths[0]['review_flags']) if paths and paths[0]['review_flags'] else '—'
        english.append(f"| {name} | {len(paths)} | {initial} | {warnings} | {count} | {a['stop_reason']} |")
    english += ['', f'{received}/24 finished; the first candidate met the frozen criteria in {first}/24 ({first}/{received} finished); '
        f'at least one of the first three met them in {any_top}/24 ({any_top}/{received} finished); {no_paths}/{received} returned no path. '
        'A family-name mismatch requires inspection of actual bond edits; an unknown barrier remains pending.', '',
        '## Paired cases', '', '| Case | Paths | Stop reason |', '|---|---:|---|']
    for entry in manifest['extra']:
        name = entry['id']; file = HERE / 'extra' / (name + '.assessment.json')
        if file.exists():
            a = read(file); english.append(f"| {name} | {len(a['paths'])} | {a['stop_reason']} |")
        else:
            row = cases.get('extra/' + name, {'status': 'not_run'})
            english.append(f"| {name} | — | {short_reason(row)} |")
    english += ['', 'Detailed isotope and exterior-connectivity observations are available as JSON beside the figures. '
        'Saved path projections preserve complete coexisting inventories.', '']
    (HERE / 'RESULTS.en.md').write_text('\n'.join(english), encoding='utf-8')
    raw = []
    for folder in (HERE / 'regression/baseline', HERE / 'regression/deep', HERE / 'regression/intermediate_constraints', HERE / 'ordinary', HERE / 'extra'):
        for path in sorted(folder.glob('*.result.json.gz')):
            raw.append({'path': str(path.relative_to(HERE)).replace('\\', '/'), 'bytes': path.stat().st_size,
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    (HERE / 'raw_result_manifest.json').write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'regression': dict(counts), 'ordinary_finished': received, 'first_criteria': first,
                      'any_top3_criteria': any_top, 'without_path': no_paths}, ensure_ascii=False))


if __name__ == '__main__': main()
