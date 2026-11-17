"""Human-readable tables from actual frozen-run assessment files."""
import json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/ros_academic'
rows=json.loads((OUT/'baseline/summary.json').read_text(encoding='utf-8'))
deep=json.loads((OUT/'deep/summary.json').read_text(encoding='utf-8'))
exports=json.loads((OUT/'exports.json').read_text(encoding='utf-8'))
event_count=sum(r.get('full_network_verification',{}).get('events_verified',0) for r in exports)
transition_count=sum(r.get('full_network_verification',{}).get('transitions_verified',0) for r in exports)
lines=['# 本轮典型体系与ROS实际结果','','## 24个基础模型','',
       '| 模型 | 结果 | 秒 | 停止原因 | 基元性审阅标记 |',
       '|---|---|---:|---|---|']
for r in rows:
    flags='；'.join('第'+str(x['step'])+'步：'+x['reason'] for x in r.get('suspicious_steps',[])) or '—'
    lines.append(f"| {r['label']} | {r['status']} | {r['seconds']:.3f} | {r['stop']} | {flags} |")
lines+=['','## 19个深入任务与留出结构','','| 任务 | 结果 | 目标命中 | 秒 | 停止原因 |','|---|---|---|---:|---|']
for r in deep:
    lines.append(f"| {r['id']} | {r['status']} | {r['target_hit']} | {r['seconds']:.3f} | {r['stop_reason']} |")
lines+=['','## 结果解释','',f"基础模型状态：{dict(Counter(r['status'] for r in rows))}；完整网络核验{event_count}条事件、{transition_count}条混合物转换。",
        f"深入任务状态：{dict(Counter(r['status'] for r in deep))}；留出状态：{dict(Counter(r['status'] for r in deep if r.get('split')=='holdout'))}。",
        '部分负对照虽然命中其他产物路径，但未触发所禁止的反应族，故对应规则选择性检查通过。',
        '', '非共轭二烯负对照：先热脱H₂生成共轭结构，再¹O₂加成、双自由基闭环。初始结构直接规则检查通过；整条搜索的原负对照失败，未改判。',
        '', '硫醚：两条亚砜代表路线均经具名过硫氧化物向第二个硫转氧；水／醇在这两条选中路径中未参与。显式溶剂加成可执行，完整溶剂参与的下游循环仍缺。',
        '', '完整质子／原子来源、吸光、能量粗估、映射结构和库存见[逐步路径](PATHS.zh.md)。',
        '每案预算未增加，无DFT。']
(OUT/'COVERAGE.zh.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Wrote 24 + 19 actual-outcome rows')
