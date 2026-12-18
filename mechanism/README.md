# 图核验与物料池

[架构图](../docs/architecture.md) · [十条内置基元](pagent_engine/rule_library.json) · [物料池实现](pagent_engine/material_pool.py)

模型写局部提议。[rule_object.py](pagent_engine/rule_object.py) 与 [graph_edits.py](pagent_engine/graph_edits.py) 按原子角色处理拓扑和电子变化。核验覆盖原子、价态、形式电荷、未配对电子、连通性等约束。反应物属于什么官能团、能垒高低、是否占优，由研究者依据实际条件判断。旧网络文件的读取与新会话的逐步执行分开。

| 材料描述 | 起点和续链 |
| --- | --- |
| 有限分子 | 显式原子和键，未声明端口处没有可推断的邻居 |
| 规则长链 | 一个完整周期、两个端口和单元间的键。局部改性或真实链端可给出单独的母链周期 |
| 多端周期网络 | 每个端口有配对和单元位移。展开单元时一并维护其他邻接关系，已存在的单元复用原子 |
| 无规共聚物或交联网络 | 先固定有限样本。组成比例和样本量分开，主链端口与交联端口分开。给定相同配方和种子，展开顺序不影响网络 |

`*` 表示真实原子上的续链位置。原子编号和端口编号属于不同空间。显式补料、扩链和反应分别记账。撤回保留原始样本。对于仅有组成和交联度的数据，一个样本不能代表整个材料的连通分布。

抽样见 [sample_graph.py](../mechanism_agent/polymer_mechanism_agent/sample_graph.py)，跨周期匹配见 [continuations.py](../mechanism_agent/polymer_mechanism_agent/continuations.py)。结果渲染与结构匹配使用同一分子图。无法确定边界、原子来源或立体关系时不据此宣称目标已满足。
