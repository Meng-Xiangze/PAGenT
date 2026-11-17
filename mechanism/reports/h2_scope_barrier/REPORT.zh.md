# 脱H₂适用范围与活化参考：本轮修正

默认模板限定为真实六元1,4-环己二烯型碳环的芳构化脱H₂。普通开链、环己烯及1,3-环己二烯不进入该模板。

## 活化参数与反应焓分开

反应焓仍存于原平均键能能量字段；活化参考独立记录，互不替代。
母体1,4-环己二烯的气相Arrhenius活化能参考为183.2592 ± 1.6736 kJ/mol，拟合温度区间603.15—663.15 K。取代六元环用同族零阶参考183.2592 kJ/mol，取代／聚合物修正及其不确定度待定，未借用母体测量精度。
[Benson与Shaw，1967](https://doi.org/10.1039/TF9676300985)。原文另提出2-丁烯脱H₂约65 kcal/mol的推测性估计；本轮未将其推广为开链通用模板。

未知活化参数保存为空值并进入待定层；零值仍可作为明确的已知零值。已知参考按量的类型、参考态分组，同组内数值辅助排序；反应族与已知／待定分层保留候选名额。反应焓只继续充当热化学辅助量。未拟合通用Evans–Polanyi系数，未计算速率或寿命。

## 受影响任务：原预算复跑

扫描上一版43个基础／深入任务的完整保存网络，只有下列3项实际生成过该脱H₂规则。每项搜索设置保持原样，时间限制仍为120秒。

| 任务 | 旧保存脱H₂事件 | 新保存事件 | 新目标命中 | 停止原因 | 回放 |
|---|---:|---:|---|---|---|
| diene_nonconjugated_control | 38 | 0 | 未命中 | 原时间上限 | 通过 |
| pb_singlet_ene | 4 | 0 | 命中 | 代表路径命中 | 通过 |
| pb_triplet_control | 4 | 0 | 命中 | 代表路径命中 | 通过 |

## 路径与实际排序变化

非共轭二烯：旧代表路线为“开链脱H₂→¹O₂二烯加成→双自由基闭环”；开链步骤现在在结构枚举阶段排除。原120秒内没有找到目标内过氧环，也没有保存被禁止的二烯ROS通道。停止原因是时间限制，不能从这个结果推断全部化学通道都已穷举。
¹O₂烯反应：代表路线仍是烯反应净过程；竞争的4个开链脱H₂候选消失。
³O₂对照：代表路线仍为“单键均裂→三重态氧捕获→夺氢”；竞争的4个开链脱H₂候选消失。
这两条ROS路径的活化参数仍为待定；程序没有把它们标成零势垒或宣称它们是速率最快路径。

## 逐步方程与分开的能量字段

### diene_nonconjugated_control

原预算内未命中目标。

### pb_singlet_ene

**1. 单线态氧烯反应（净过程）**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right){ - }\cdots\end{gathered}
$$
省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

平均键能反应焓粗估：-56.0 kJ/mol；活化参考：待定；吸光0次。

### pb_triplet_control

**1. 单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}^{\bullet}\end{gathered}
$$
省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

平均键能反应焓粗估：348.0 kJ/mol；活化参考：待定；吸光0次。

**2. 三重态氧捕获**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ {}^{3}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$
省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

平均键能反应焓粗估：-103.0 kJ/mol；活化参考：待定；吸光0次。

**3. 氢原子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right)\end{gathered}
$$
省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

平均键能反应焓粗估：47.0 kJ/mol；活化参考：待定；吸光0次。

## 检查与来源版本

活化参考／范围／零与未知／续搜检查8项通过；既有ROS规则检查13项通过。3份新搜索结果的全部2120条事件和2853条混合物转换通过回放。
首次导出遇到新增活化字段与扩窗回放元数据比较不兼容。仅修正比较函数的默认字段规范化，随后从已完成检查点导出并重新验证，没有恢复搜索或扩大预算。比较JSON分别保存搜索源码摘要与校验源码摘要；两者仅此校验文件不同，搜索时该文件的副本另存。
结果与旧版ROS案例分目录保存；本轮未重新运行其他基础模型，未运行DFT。
