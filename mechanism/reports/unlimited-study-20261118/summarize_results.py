"""Build bilingual outcome tables from the completed unlimited study."""
from collections import Counter
import argparse
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8') as stream:
            return json.load(stream)
    return json.loads(path.read_text(encoding='utf-8'))


def cell(value):
    return str(value if value is not None else '—').replace('|', '\\|').replace('\n', ' ')


def table(headers, rows):
    return ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] + [
        '| ' + ' | '.join(cell(item) for item in row) + ' |' for row in rows] + ['']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True, type=Path)
    parser.add_argument('--out', type=Path, default=HERE)
    args = parser.parse_args()
    run, out = args.run.resolve(), args.out.resolve()
    manifest = read(run/'study_manifest.json')
    summary = read(run/'study_summary.json')
    if manifest.get('timing') != 'unlimited' or not summary.get('frozen_unchanged'):
        raise ValueError('Expected a completed unlimited study with unchanged frozen inputs')
    regression = read(out/'regression/exports.json')
    extra = read(out/'additional_exports.json')
    if len(regression) != 49 or len(extra) != 30 or len(summary['cases']) != 79:
        raise ValueError('Expected all 79 case records')
    ordinary = [r for r in extra if r['suite'] == 'ordinary']
    pairs = [r for r in extra if r['suite'] == 'extra']
    if len(ordinary) != 24 or len(pairs) != 6:
        raise ValueError('Unexpected study groups')
    paths = {(r['suite'],r['id']): out/('regression/publication' if r['suite'] in ('baseline','deep','intermediate_constraints')
                           else 'additional_publication/'+r['suite']) for r in regression+extra}
    def assessment(row):
        path=paths[(row['suite'],row['id'])]/(row['id']+'.assessment.json')
        return read(path) if path.exists() else {}
    def worker(row):
        return summary['cases'][row['suite']+'/'+row['id']]
    def seconds(row):
        a=assessment(row)
        return a.get('seconds',a.get('elapsed_seconds'))
    def status(row):
        w=worker(row)
        if w['status']=='error':return 'runtime_error'
        if w['status']!='recorded':return w['status']
        return row['status']
    def fmt_time(value):
        return '—' if value is None else f'{float(value):.2f}'
    def eval_count(row):
        a=assessment(row); p=a.get('paths',[])
        return sum(bool(x.get('criteria_met')) for x in p if isinstance(x,dict))
    def first(row):
        p=assessment(row).get('paths',[])
        return p[0] if p else None
    def pair_note(row, lang):
        a=assessment(row); name=row['id']; p=a.get('paths',[])
        if status(row) in ('runtime_error','not_run','missing_output','not_recorded'):
            return ('未获得结果' if lang=='zh' else 'No result obtained')
        if name=='new_ene_triplet':
            n=len(a.get('forbidden_events',[]))
            return ('禁用单线态规则事件：' if lang=='zh' else 'Forbidden singlet-rule events: ')+str(n)
        if name=='new_ene_singlet':
            ok=sum(bool(x.get('criteria_met')) for x in p)
            return ('符合冻结检查的路径：' if lang=='zh' else 'Paths meeting frozen checks: ')+str(ok)
        op=paths[(row['suite'],name)]/(name+'.observations.json')
        if not op.exists():return '未记录' if lang=='zh' else 'Not recorded'
        o=read(op)
        if name.startswith('new_ester_water_'):
            if not o['paths']:return '无路径；未能追踪终态' if lang=='zh' else 'No returned path; endpoint not tracked'
            water=sum(len(x['water_oxygen_bonded_to_substrate_carbon']) for x in o['paths'])
            isotopes=all(x['isotope_preserved'] for x in o['paths'])
            return (('水氧连接底物碳：%d；同位素保留：%s' % (water,'是' if isotopes else '否')) if lang=='zh'
                    else ('Water O bound to substrate C: %d; isotope retained: %s' % (water,'yes' if isotopes else 'no')))
        def coverage(ob):
            if not ob:return '—'
            if ob['duplicate_external_instance'] or not ob['attachment_bonds_present']:return 'invalid'
            return 'complete' if ob['all_attachments_materialized'] else 'partial'
        selected=','.join(coverage(x) for x in o['selected_paths']) or '—'
        network=coverage(o['recorded_network'])
        return (('路径连接：%s；已记录网络：%s' % (selected,network)) if lang=='zh'
                else ('Selected path: %s; recorded network: %s' % (selected,network)))
    regression_counts=Counter(status(r) for r in regression)
    first_ok=sum(bool(first(r) and first(r).get('criteria_met')) for r in ordinary)
    any_ok=sum(eval_count(r)>0 for r in ordinary)
    completed=Counter(worker(r)['status'] for r in regression+extra)
    for lang in ('zh','en'):
        zh=lang=='zh'
        lines=[('# 无墙钟限制研究：逐案结果' if zh else '# Unlimited-wall-time study: case results'),'',
         ('[案例设计与依据](../user_release_20261118/CASE_DESIGN.zh.md) · [文字机理](READING.zh.md) · [可编辑机理图](FIGURES.zh.md) · [步骤表](steps.csv) · [规则证据](../../examples/ros_academic/EVIDENCE.json)' if zh else
          '[Case design and references](../user_release_20261118/CASE_DESIGN.md) · [Pathway equations](READING.en.md) · [Editable figures](FIGURES.en.md) · [Step table](steps.csv) · [Rule evidence](../../examples/ros_academic/EVIDENCE.json)'),'',
         ('本轮直接运行冻结的 79 份输入；搜索、单案 worker 和整批均未设置墙钟截止。原有搜索深度、状态和候选数限制保持。每案耗时为原记录；worker 耗时包含进程启动、搜索及其评价。' if zh else
          'This run used 79 frozen inputs, with no wall-clock deadline for search, worker, or study. The original depth, state and candidate limits remain. Case times are the recorded search times; worker times include startup, search and evaluation.'),'',
         (f"完成记录：{completed.get('recorded',0)}/79；整批耗时 {fmt_time(summary['elapsed_seconds'])} 秒；源码与冻结输入核对通过。" if zh else
          f"Recorded: {completed.get('recorded',0)}/79; total elapsed {fmt_time(summary['elapsed_seconds'])} s; frozen inputs and source matched."),'',
         ('## 既有 49 项回归' if zh else '## 49 established regression cases'),'',
         (f"冻结标准下的通过数：{regression_counts.get('passed',0)}/49；其他状态：{dict(regression_counts)}。负对照的通过表示已记录网络符合该案例的禁止条件。" if zh else
          f"Passed frozen checks: {regression_counts.get('passed',0)}/49; statuses: {dict(regression_counts)}. A negative control passes when its recorded network satisfies the specified prohibition."),'']
        rows=[]
        for r in regression:
            rows.append([r['id'],status(r),r.get('path_count',0),r.get('stop_reason'),fmt_time(seconds(r)),fmt_time(worker(r).get('worker_seconds'))])
        lines+=table((['案例','冻结检查','路径数','停止原因','搜索秒数','worker 秒数'] if zh else
                      ['Case','Frozen check','Paths','Stop reason','Search seconds','Worker seconds']),rows)
        lines += [('## 用户默认排序：24 个输入' if zh else '## Default user ranking: 24 inputs'),'',
          (f'首条符合冻结筛查 {first_ok}/24；前三条至少一条符合 {any_ok}/24。搜索先按实际排序返回，结束后才评价；反应族名称不符及证据待审单独列出。' if zh else
           f'First path meets frozen checks: {first_ok}/24; at least one among the first three: {any_ok}/24. Candidates were returned in user order before evaluation; family-label mismatches and evidence flags are listed separately.'),'']
        rows=[]
        for r in ordinary:
            f=first(r); n=r.get('path_count'); reasons=','.join(f.get('reasons',[])) if f else r.get('reason') or '—'; flags=','.join(f.get('review_flags',[])) if f else '—'
            rows.append([r['id'],status(r),n,'yes' if f and f.get('criteria_met') else ('no' if f else '—'),eval_count(r) if n is not None else '—',reasons or '—',flags or '—',r.get('stop_reason'),fmt_time(seconds(r))])
        lines+=table((['案例','运行状态','路径数','首条符合','前三符合数','首条筛查原因／错误','首条证据标记','停止原因','秒'] if zh else
                      ['Case','Run status','Paths','First meets checks','Passing among first three','First-path reasons or error','First-path evidence flags','Stop reason','Seconds']),rows)
        lines += [('## 六个新结构成对案例' if zh else '## Six new paired inputs'),'',
          ('逐原子来源和逐连接记录保存在对应 `.observations.json`；路径覆盖和整个已记录网络的覆盖分别列出。' if zh else
           'Atom-source and connection details are in each `.observations.json`; selected-path coverage and full recorded-network coverage are distinct.'),'']
        rows=[]
        for r in pairs:
            a=assessment(r)
            rows.append([r['id'],status(r),r.get('path_count'),r.get('stop_reason'),pair_note(r,lang),fmt_time(seconds(r))])
        lines+=table((['案例','运行状态','路径数','停止原因','实际观察','秒'] if zh else ['Case','Run status','Paths','Stop reason','Observation','Seconds']),rows)
        lines += [('## 试剂实际参与' if zh else '## Actual reagent participation'),'',
          ('硫醚案例按实际物料台账和选中路径的化学改键记录列示；在库存中与参与反应是两件不同的事。' if zh else
           'The sulfide cases below are based on the actual inventory and chemical edits on the selected path.'),'']
        rows=[]
        for name in ('sulfide_singlet_water','sulfide_singlet_methanol'):
            f=paths[('deep',name)]/(name+'.result.json.gz')
            if not f.exists():rows.append([name,'—','—']);continue
            result=read(f); selected=result['paths'][0] if result['paths'] else {}
            conditions=selected.get('condition_participation',{}).get('full',[])
            solvent=[x for x in conditions if x.get('role')=='solvent']
            rows.append([name,', '.join(x.get('initial_smiles','') for x in solvent) or '—',
                         ', '.join('yes' if x.get('participated_in_chemical_edits') else 'no' for x in solvent) or '—'])
        lines+=table((['案例','库存中的溶剂','选中路径参与化学改键'] if zh else ['Case','Solvent in inventory','Chemical edits on selected path']),rows)
        lines += [('## 数据与复现' if zh else '## Data and reproduction'),'',
          ('案例输入、路径事件与共存物料分别保存在 `case_inputs/`、`regression/publication/` 和 `additional_publication/`；完整网络与检查点保存在运行目录。图仅在映射路径完全一致时复用旧版 SVG。运行说明见仓库中的复现文档。' if zh else
           'Frozen jobs, path events and coexisting material are in `case_inputs/`, `regression/publication/` and `additional_publication/`. Full networks and checkpoints remain in the run directory. Earlier SVGs are reused only when mapped paths match completely. See the repository reproduction instructions.'),'']
        (out/('RESULTS.'+lang+'.md')).write_text('\n'.join(lines),encoding='utf8')
    (out/'summary.json').write_text(json.dumps({'recorded':completed.get('recorded',0),'regression_statuses':dict(regression_counts),
       'ordinary_first_meets_checks':first_ok,'ordinary_first_three_meet_checks':any_ok,'ordinary_denominator':24,
       'elapsed_seconds':summary['elapsed_seconds'],'frozen_unchanged':True},indent=2),encoding='utf8')
    readme = f'''# PAGenT · Unlimited-wall-time case study

[中文结果](RESULTS.zh.md) · [English results](RESULTS.en.md) · [Eight themes](THEMES.md) · [Earlier vs current results](COMPARISON.csv) · [Comparison method](COMPARISON_METHOD.md)

The study records {completed.get('recorded',0)}/79 cases: 49 established regression cases, 24 ordinary user-order searches, and six paired inputs. The first returned path meets the frozen checks for {first_ok}/24 ordinary searches; at least one of the first three meets them for {any_ok}/24. The regression outcomes, individual cases and observed reagent participation are in the linked tables.

Searches, workers and the whole run had no wall-clock deadline. The original search-depth, state and candidate limits were retained; no DFT was run. `case_inputs/` holds the actual frozen inputs, while `regression/publication/` and `additional_publication/` contain replayable path projections and QM handoff files. Full networks and checkpoints are kept in the run directory.

After installing the repository dependencies, reproduce in a fresh directory:

```bash
python mechanism/validation/run_final_study.py freeze --out path/to/new-study
python mechanism/validation/run_final_study.py check --out path/to/new-study
python mechanism/validation/run_final_study.py run --out path/to/new-study
python mechanism/reports/unlimited-study-20261118/export_results.py --run path/to/new-study --out path/to/new-study/publication
python mechanism/reports/unlimited-study-20261118/summarize_results.py --run path/to/new-study --out path/to/new-study/publication
```

The results pages link to the equations, editable SVGs, CSV and source references. [Original case design](../user_release_20261118/CASE_DESIGN.md) records substrate scope and supporting literature.
'''
    (out/'README.md').write_text(readme,encoding='utf8')
    print('Wrote bilingual tables and summary from 79 actual case records')

if __name__ == '__main__':
    main()
