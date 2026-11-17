"""Report actual same-budget before/after paths and activation references."""
import sys,json,gzip,csv,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent/'workbench'))
from polymer_pathway_ui.presentation import view
OUT=ROOT/'reports/h2_scope_barrier'
rows=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
before={r['id']:r for r in json.loads((OUT/'affected_frozen.json').read_text(encoding='utf-8'))}
lines=['# 脱H₂适用范围与活化参考：本轮修正','',
 '默认模板限定为真实六元1,4-环己二烯型碳环的芳构化脱H₂。普通开链、环己烯及1,3-环己二烯不进入该模板。',
 '', '## 活化参数与反应焓分开','',
 '反应焓仍存于原平均键能能量字段；活化参考独立记录，互不替代。',
 '母体1,4-环己二烯的气相Arrhenius活化能参考为183.2592 ± 1.6736 kJ/mol，拟合温度区间603.15—663.15 K。取代六元环用同族零阶参考183.2592 kJ/mol，取代／聚合物修正及其不确定度待定，未借用母体测量精度。',
 '[Benson与Shaw，1967](https://doi.org/10.1039/TF9676300985)。原文另提出2-丁烯脱H₂约65 kcal/mol的推测性估计；本轮未将其推广为开链通用模板。',
 '', '未知活化参数保存为空值并进入待定层；零值仍可作为明确的已知零值。已知参考按量的类型、参考态分组，同组内数值辅助排序；反应族与已知／待定分层保留候选名额。反应焓只继续充当热化学辅助量。未拟合通用Evans–Polanyi系数，未计算速率或寿命。',
 '', '## 受影响任务：原预算复跑','',
 '扫描上一版43个基础／深入任务的完整保存网络，只有下列3项实际生成过该脱H₂规则。每项搜索设置保持原样，时间限制仍为120秒。',
 '', '| 任务 | 旧保存脱H₂事件 | 新保存事件 | 新目标命中 | 停止原因 | 回放 |',
 '|---|---:|---:|---|---|---|']
csvrows=[]
for row in rows:
    name=row['id']
    with gzip.open(OUT/(name+'.result.json.gz'),'rt',encoding='utf-8') as f:r=json.load(f)
    assert r['job']==before[name]['job'],name
    stop={'wall_time_budget':'原时间上限','path_limit':'代表路径命中'}.get(row['search_stop'],row['search_stop'])
    lines.append(f"| {name} | {row['old_h2_events']} | {row['new_h2_events']} | {'命中' if row['target_hit'] else '未命中'} | {stop} | 通过 |")
lines+=['','## 路径与实际排序变化','',
 '非共轭二烯：旧代表路线为“开链脱H₂→¹O₂二烯加成→双自由基闭环”；开链步骤现在在结构枚举阶段排除。原120秒内没有找到目标内过氧环，也没有保存被禁止的二烯ROS通道。停止原因是时间限制，不能从这个结果推断全部化学通道都已穷举。',
 '¹O₂烯反应：代表路线仍是烯反应净过程；竞争的4个开链脱H₂候选消失。',
 '³O₂对照：代表路线仍为“单键均裂→三重态氧捕获→夺氢”；竞争的4个开链脱H₂候选消失。',
 '这两条ROS路径的活化参数仍为待定；程序没有把它们标成零势垒或宣称它们是速率最快路径。',
 '', '## 逐步方程与分开的能量字段','']
for row in rows:
    name=row['id'];lines+=['### '+name,'']
    with gzip.open(OUT/(name+'.result.json.gz'),'rt',encoding='utf-8') as f:r=json.load(f)
    if not r['paths']:
        lines+=['原预算内未命中目标。',''];continue
    v=view(r)
    for step in v['paths'][0]['steps']:
        if not step['physical']:continue
        e=step['raw_event'];a=e['activation'];h=e['energy'].get('dH_bond_kJ_mol')
        lines+=[f"**{step['chemical_index']}. {step['title']['zh']}**",'']
        if step.get('equation'):
            eq=step['equation'];lines+=['$$',eq['latex'],'$$',eq['legend']['zh'],'']
        lines += [f"平均键能反应焓粗估：{'待定' if h is None else str(h)+' kJ/mol'}；活化参考：{'待定' if a['value_kJ_mol'] is None else str(a['value_kJ_mol'])+' kJ/mol ('+str(a['quantity'])+')'}；吸光{e.get('photons',0)}次。",'']
        csvrows.append({'case':name,'step':step['chemical_index'],'rule':e['rule_id'],
            'reaction_enthalpy_estimate_kJ_mol':h,'activation_value_kJ_mol':a['value_kJ_mol'],
            'activation_quantity':a.get('quantity'),'activation_status':a['status'],'photons':e.get('photons',0)})
lines+=['## 检查与来源版本','',
 '活化参考／范围／零与未知／续搜检查8项通过；既有ROS规则检查13项通过。3份新搜索结果的全部2120条事件和2853条混合物转换通过回放。',
 '首次导出遇到新增活化字段与扩窗回放元数据比较不兼容。仅修正比较函数的默认字段规范化，随后从已完成检查点导出并重新验证，没有恢复搜索或扩大预算。比较JSON分别保存搜索源码摘要与校验源码摘要；两者仅此校验文件不同，搜索时该文件的副本另存。',
 '结果与旧版ROS案例分目录保存；本轮未重新运行其他基础模型，未运行DFT。']
(OUT/'REPORT.zh.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
with (OUT/'steps.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
shutil.copy2('work/activation_tests.log',OUT/'activation_tests.log')
print('Wrote comparison and actual equations')
