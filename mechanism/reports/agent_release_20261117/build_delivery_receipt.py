"""Build the case index and QM handoff from this run's verified outputs."""
import csv,datetime,gzip,hashlib,json,re,xml.etree.ElementTree as ET,zipfile
from collections import Counter
from pathlib import Path

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
manifest=json.loads((OUT/'frozen_manifest.json').read_text(encoding='utf-8'))
exports=json.loads((OUT/'exports.json').read_text(encoding='utf-8'))
export_by_id={x['id']:x for x in exports}
assert len(exports)==49 and len(export_by_id)==49
assert set(export_by_id)=={e['id'] for e in manifest['cases']}
assert all(x['status']=='passed' and x.get('verification',{}).get('status')=='passed' for x in exports)
assert all(x.get('full_network_verification',{}).get('status')=='passed' for x in exports if x['suite']=='baseline')
assert all(hashlib.sha256((ROOT/'disk_backend/src'/n).read_bytes()).hexdigest()==sha for n,sha in manifest['core_files'].items())
maint=json.loads((OUT/'maintenance_checks/final_receipt.json').read_text(encoding='utf-8'))
assert maint['scripts']==22 and maint['statuses']=={'passed':22}
runner_log=(OUT/'maintenance_checks/runner_integrity.log').read_text(encoding='utf-8')
assert re.search(r'Ran 4 tests?\b',runner_log) and re.search(r'^OK\s*$',runner_log,re.MULTILINE)
suite_rows={s:json.loads((OUT/s/'summary.json').read_text(encoding='utf-8')) for s in ('baseline','deep','intermediate_constraints')}
rows=[]
for suite,items in suite_rows.items():
    for item in items:
        name=item.get('label',item.get('id')); entry=next(e for e in manifest['cases'] if e['id']==name)
        verification=export_by_id[name].get('full_network_verification') if suite=='baseline' else item.get('verification')
        assert item['status']=='passed' and verification and verification['status']=='passed',name
        if item.get('resume'):
            assert item['resume']['same_paths'] and item['resume']['same_constraints'] and item['resume']['verification']['status']=='passed'
        hit=item.get('target_hit',item.get('hit',bool(item.get('paths'))))
        rows.append({'id':name,'suite':suite,'expected':entry['evaluation'].get('expected','hit'),
                     'status':item['status'],'target_hit':hit,'seconds':item.get('seconds',item.get('elapsed_seconds')),
                     'stop_reason':item.get('stop',item.get('stop_reason')),
                     'full_replay':verification['status'],'projection_replay':export_by_id[name]['verification']['status']})
assert len(rows)==49
with (OUT/'coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for lang in ('zh','en'):
    lines=['# '+('本轮49项案例逐项结果' if lang=='zh' else 'Results for the 49 current cases'),'']
    for suite,title in [('baseline','基础模型 / Baseline'),('deep','深入、对照与留出 / Deep, controls and holdouts'),('intermediate_constraints','中间体约束与恢复 / Intermediate constraints and resume')]:
        lines+=['## '+title,'','| Case | Expected | Status | Target hit | Seconds | Stop |','|---|---|---|---|---:|---|']
        for r in rows:
            if r['suite']!=suite:continue
            sec='not recorded' if r['seconds'] is None else f"{r['seconds']:.3f}"
            lines.append(f"| {r['id']} | {r['expected']} | {r['status']} | {r['target_hit']} | {sec} | {r['stop_reason']} |")
        lines.append('')
    (OUT/('COVERAGE.'+lang+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')

def qm_bytes(name):
    path=OUT/'publication'/(name+'.qm.json')
    if path.is_file():return path.read_bytes()
    return gzip.decompress(path.with_name(path.name+'.gz').read_bytes())

qm_files=[];svg_count=0
for rec in exports:
    name=rec['id'];data=qm_bytes(name)
    qm_files.append({'case':name,'file':name+'.qm.json','sha256':hashlib.sha256(data).hexdigest(),
                     'path_count':rec.get('path_count',0)})
    if rec.get('path_count'):
        for lang in ('zh','en'):
            svg=OUT/'publication'/(name+'.'+lang+'.svg');root=ET.fromstring(svg.read_text(encoding='utf-8'));svg_count+=1
            visible=' '.join(''.join(e.itertext()) for e in root.iter() if e.tag.split('}')[-1]=='text')
            assert not re.search(r'(?i)kJ\s*(?:/|mol)|ΔH|焓变|平均键能|energy|enthalpy',visible),svg.name
qm_manifest={'schema':'pagent-qm-handoff-index-v1','core_sha256':manifest['core_sha256'],
             'note':'Unexecuted requests only; no DFT or 3D calculations were run. Zero-path cases have no path requests.',
             'cases':qm_files}
(OUT/'QM_MANIFEST.json').write_text(json.dumps(qm_manifest,ensure_ascii=False,indent=2),encoding='utf-8')
with zipfile.ZipFile(OUT/'QM_HANDOFF.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    z.write(OUT/'QM_MANIFEST.json','QM_MANIFEST.json')
    for row in qm_files:z.writestr('cases/'+row['file'],qm_bytes(row['case']))
with zipfile.ZipFile(OUT/'QM_HANDOFF.zip') as z:assert z.testzip() is None and len(z.namelist())==50

counts={s:dict(Counter(r['status'] for r in rows if r['suite']==s)) for s in suite_rows}
baseline=[x for x in exports if x['suite']=='baseline']
full_events=sum(x['full_network_verification']['events_verified'] for x in baseline)
full_transitions=sum(x['full_network_verification']['transitions_verified'] for x in baseline)
start=json.loads((OUT/'run_started.json').read_text(encoding='utf-8'))['started_utc']
elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(start)).total_seconds()
result={'core_sha256':manifest['core_sha256'],'counts':counts,'total_cases':len(rows),
        'all_projection_replays_passed':True,'baseline_full_network_events':full_events,
        'baseline_full_network_transitions':full_transitions,'path_cases':sum(bool(x.get('path_count')) for x in exports),
        'zero_path_cases':[x['id'] for x in exports if not x.get('path_count')],
        'path_svg_checked':svg_count,'visible_energy_labels':0,'qm_zip_cases':len(qm_files),
        'maintenance_scripts':maint['statuses'],'runner_integrity_tests':4,'elapsed_since_suite_start_seconds':round(elapsed,3),
        'original_timeout_preserved':'diene_original_timeout.json','checkpoint_recovery':'diene_checkpoint_recovery.json',
        'source_fixtures':'../../validation/fixtures/current/MANIFEST.json'}
(OUT/'run_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

readme=f'''# PAGenT 本轮冻结案例与交付

核心源码摘要：`{manifest['core_sha256']}`。49 个输入、预期及执行时源码副本见 [frozen_manifest.json](frozen_manifest.json)。

- 基础模型 24/24、深入案例/对照/留出 19/19、中间体约束与续搜 6/6 通过，逐项结果见 [中文表](COVERAGE.zh.md)、[英文表](COVERAGE.en.md) 和 [CSV](coverage.csv)。
- 24 个基础模型的完整网络回放核验了 {full_events} 个事件与 {full_transitions} 个混合物转换；所有 49 个紧凑投影回放通过。44 项有实际路径，5 项无路径；无路径的负对照或约束通过不等于穷尽所有化学可能性。
- [中文逐步路径](PATHS.zh.md)、[English paths](PATHS.en.md)、[双语阅读报告](READING_REPORTS.md)、[逐步 CSV](steps.csv) 和 `publication/` 内的 88 张双语路径 SVG 来自本轮数据。SVG 的可见文字均经检查无能量标注。
- [量化交接包](QM_HANDOFF.zip) 和 [清单](QM_MANIFEST.json) 保存未执行请求、物料库存与事件顺序；未执行 DFT 或三维计算。
- `publication/` 另有逐案压缩 QM 与布局 JSON；[压缩清单](compressed_json_manifest.json) 记录无损对应关系，原始文件也保留在本地。
- [交付核验](artifact_validation.json) 检查冻结文件摘要、49 份量化包内文件、44 组双语报告及测试修订摘要。
- [维护检查](maintenance_checks/final_receipt.json) 为 22 个脚本入口通过；脚本的测试内容相互重叠，不可相加成独立测试数。初次失败、测试修订、源版本和复测日志均保留。
- [验收驱动专项](maintenance_checks/runner_integrity.log) 4 项通过，覆盖旧 assessment 防复用、工作进程失败和负对照失败向外传播、续搜回放失败不得计通过。

## 非共轭二烯对照

本次搜索按原 `120 s` 上限停止于 `wall_time_budget`，保存 0 条路径及 0 个所禁止的二烯规则事件。最初驱动的 160 秒外层限时终止了搜索后的导出或回放；[原始超时记录](diene_original_timeout.json) 保留。随后仅从同源码检查点导出并完整回放 1640 个事件和 2203 个转换，没有继续搜索；原搜索的精确耗时未记录。详见 [恢复回执](diene_checkpoint_recovery.json) 与 [驱动版本说明](driver_revision.json)。原 160 秒包装限制已移除，复现仍使用单案搜索 120 秒、全批 3600 秒。

## 解释边界

显式供给 ¹O₂ 或 O₂·⁻ 不等于模拟其产生。两条硫醚代表路径中的水和甲醇未参与化学改键；溶剂参与的完整下游循环仍未完成。PDMS、混合硅氧烷和 PPS 的部分多改键候选仍需基元性审查。留出结构已在开发期间见过，不能作为盲测准确率。路径、物料和状态回放不证明势能面、速率或主导机理。

## 独立复现

在新检出且依赖已安装的仓库 `mechanism/` 目录中，设置一个未使用的新目录：

```powershell
$env:MECHANISM_AGENT_RELEASE_OUT='reports/my_new_run'
python -B validation/run_agent_release.py freeze
python -B validation/run_agent_release.py run
$env:MECHANISM_ROS_RELEASE_OUT=$env:MECHANISM_AGENT_RELEASE_OUT
python -B validation/export_ros_academic.py
python -B validation/export_ros_reading_reports.py
```

确认逐案输出和退出状态；这些命令产生新实验，不覆盖本目录中的历史结果。
'''
(OUT/'README.zh.md').write_text(readme,encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
