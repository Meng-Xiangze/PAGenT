# PMMA 在四种光／氧条件下生成 MMA：候选路径

四种工况使用同一个受保护的饱和 PMMA 有限邻域，目标是独立的中性 MMA 分子；起始 PMMA 不含自由基，也不预置必经中间体。
链段参考：$\cdots{-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}\cdots$。
初始模型边界的续链口表示真实聚合链继续，不是游离端基；链内均裂后产生的新断端是实际产物，可继续反应。
涉及原始续链口的候选小分子须真实延链再判身份；A/F 活动范围扩展只改变显示，不能代替接入真实续链的检验。
这里的续链接入适配器只覆盖线性 PMMA 的两个独立续链口；交联网络中多个口可能连接同一外部网络，整体扩展仍待实现。
有光、有氧是允许的外部条件；逐条路径按实际吸光和 O₂ 参与分组。无光子路径可同样存在于允许光照的工况。
A 表示活动区，Fᵢ 表示保留原连接的冻结片段，pⱼ 是真实跨界键；遇到所需结构时按实际连接扩展，不凭空产生封端。
组分标为 complete_species 仅指没有开放续链口；若令牌仍为 E，电子态或片段分离仍待定，不代表已证明稳定。
吸光、电子态转换、转移与断键单独记录；协同改键属于同一候选事件。激发态精确能量和 PMMA 波段缺数据时标待定。
键能差为工程平均键能模型，既不是势垒，也不是光子能量；温度、速率、构象、固相形貌与自旋面均未求解。
按原物料重放原候选事件的子序列，在该序列内优先减少吸光次数、O₂ 参与和步骤；完整分子令牌与电子态必须匹配。
相同 PMMA 再生后的无关吸光／传能前缀可以整段删除；同一长链上的远端变化可能保留，因此 O₂ 参与不等于已证明局部必需。
这不是对整个反应网络做光子数下界或机理必要性的证明；优化若超过状态上限，改用可重放区段删除并标明未完成。
各路径的“可重放工况”从对应初态的原子映射物料出发核验，并检查有无光；表示规则允许，不能等同于有限搜索均已命中。
本次无 DFT、无组成比例或产率预测；重复预算搜索的记录数可能重复，不可直接当作产率。

## 四工况搜索记录

- 无光、无氧：扩展 31 个状态，记录 12 条候选；停止原因 `depth_limit`；裁剪后的实际吸光/O₂ 分类 `{"未吸光、O₂ 未参与": 12}`。
  - `pmma_dark_o0.json`：扩展 31，记录 12，停止原因 `depth_limit`。
- 无光、有氧：扩展 90 个状态，记录 24 条候选；停止原因 `expansion_budget`；裁剪后的实际吸光/O₂ 分类 `{"未吸光、O₂ 未参与": 15, "未吸光、有 O₂ 参与": 9}`。
  - `pmma_dark_o2.json`：扩展 90，记录 24，停止原因 `expansion_budget`。
- 有光、无氧：扩展 1012 个状态，记录 383 条候选；停止原因 `multiple bounded searches`；裁剪后的实际吸光/O₂ 分类 `{"未吸光、O₂ 未参与": 342, "发生吸光、O₂ 未参与": 41}`。
  - `pmma_light_o0.json`：扩展 140，记录 24，停止原因 `depth_limit`。
  - `pmma_light_o0_wide.json`：扩展 200，记录 93，停止原因 `expansion_budget`。
  - `pmma_light_o0_balanced.json`：扩展 200，记录 61，停止原因 `expansion_budget`。
  - `pmma_light_o0_adaptive.json`：扩展 472，记录 205，停止原因 `depth_limit`。
- 有光、有氧：扩展 840 个状态，记录 312 条候选；停止原因 `multiple bounded searches`；裁剪后的实际吸光/O₂ 分类 `{"未吸光、O₂ 未参与": 191, "未吸光、有 O₂ 参与": 117, "发生吸光、O₂ 未参与": 4}`。
  - `pmma_light_o2.json`：扩展 280，记录 48，停止原因 `expansion_budget`。
  - `pmma_light_o2_wide.json`：扩展 280，记录 144，停止原因 `expansion_budget`。
  - `pmma_light_o2_balanced.json`：扩展 280，记录 120，停止原因 `expansion_budget`。

命中范围受束宽、深度、局部候选数和有限模型限制；未发现不代表过程不可能。


## 未吸光、O₂ 未参与

### 路径 1
来源：`pmma_dark_o0.json` 的第 1 条（JSON 索引 0）；工况：无光、无氧；吸光 0 次；O₂ 净变化 0 个。
可重放工况：无光、无氧、无光、有氧、有光、无氧、有光、有氧。
O₂ 化学参与步骤：`[]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 5, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 19, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 20, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 21, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 22, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 23, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[4, 5]]`；新重原子连接：`[]`。
整体形式键能差 +430 kJ/mol；计入已知态修正后的整体差 +430 kJ/mol。
原始 2 步/0 光子；展示 2 步/0 光子；原步号 `[1, 2]`。
最终全部组分：$$F_{1}^{(p_{1})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3} + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{3})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
待核查：起始为热均裂，未估算活化势垒。
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。

1. **化学改键**（`sigma homolysis`；原步 1）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3} + F_{2}^{(p_{2})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +348；计入已知态修正的差 +348 kJ/mol。
   操作：断键。
   真实改键：C3—C4 1→0。
   端点显示包含共振重绘；图中额外键级变化不是新增反应步骤，实际改键以上述清单为准。
   依据：具体计算化学依据待定。

2. **化学改键**（`beta scission`；原步 2）
   $$F_{2}^{(p_{3})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{3})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→2，C5—C6 1→0。
   依据：具体计算化学依据待定。


### 路径 2
来源：`pmma_light_o0_balanced.json` 的第 5 条（JSON 索引 4）；工况：有光、无氧；吸光 0 次；O₂ 净变化 0 个。
可重放工况：无光、无氧、无光、有氧、有光、无氧、有光、有氧。
O₂ 化学参与步骤：`[]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 5, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 19, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 20, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 21, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 22, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 23, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[4, 5]]`；新重原子连接：`[]`。
整体形式键能差 +522 kJ/mol；计入已知态修正后的整体差 +522 kJ/mol。
原始 3 步/0 光子；展示 3 步/0 光子；原步号 `[1, 2, 3]`。
最终全部组分：$$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C{=}O + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + CH_{3}{-}O^{\bullet}$$
与路径 5 的映射净物理改键相同，但吸光／引发事件和末态电子赋值不同；不能据此认定二者势垒或几率相同。
待核查：起始为热均裂，未估算活化势垒。
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。

1. **化学改键**（`sigma homolysis`；原步 1）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})} + CH_{3}{-}O^{\bullet}$$
   吸光 0 次；形式键能差 +358；计入已知态修正的差 +358 kJ/mol。
   操作：断键。
   真实改键：C15—O17 1→0。
   断裂的是酯的酰基 C—O 键（C—OCH₃），不是酰基 C—主链 C 键。
   依据：具体计算化学依据待定。

2. **化学改键**（`beta scission`；原步 2）
   $$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{4})}\longrightarrow F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C{=}O + F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C3—C4 1→0，C3—C15 1→2。
   依据：具体计算化学依据待定。

3. **化学改键**（`beta scission`；原步 3）
   $$F_{2}^{(p_{5})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→2，C5—C6 1→0。
   依据：具体计算化学依据待定。


## 未吸光、有 O₂ 参与

### 路径 3
来源：`pmma_dark_o2.json` 的第 12 条（JSON 索引 11）；工况：无光、有氧；吸光 0 次；净消耗 O₂ 1 个。
可重放工况：无光、有氧、有光、有氧。
O₂ 化学参与步骤：`[{"step": 1, "family": "open-shell pi H abstraction", "reactant_terms": ["X3Sigma_g-"], "product_terms": []}]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 3, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 14, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 15, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 16, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 17, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 18, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[3, 4]]`；新重原子连接：`[]`。
整体形式键能差 +371 kJ/mol；计入已知态修正后的整体差 +371 kJ/mol。
原始 3 步/0 光子；展示 3 步/0 光子；原步号 `[1, 2, 3]`。
最终全部组分：$$F_{1}^{(p_{4})}{-}CH_{2}^{\bullet} + C({=}CH_{2})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{2})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + OH{-}O^{\bullet} + O{=}O$$
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。
末态分子氧电子态：³O₂(X³Σg⁻)。

1. **氢原子转移**（`open-shell pi H abstraction`；原步 1）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})} + O{=}O\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH^{\bullet}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})} + OH{-}O^{\bullet}$$
   吸光 0 次；形式键能差 +207；计入已知态修正的差 +207 kJ/mol。
   操作：断键、成键、键级变化、氢转移。
   真实改键：C6—H(未映射) 1→0，H(未映射)—O1001 0→1，O1001—O1002 2→1。
   本步分子氧电子态：³O₂(X³Σg⁻) → 无。
   依据：具体计算化学依据待定。

2. **化学改键**（`beta scission`；原步 2）
   $$F_{2}^{(p_{2})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH^{\bullet}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{1}^{(p_{3})}\longrightarrow F_{1}^{(p_{3})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{2})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→0，C5—C6 1→2。
   依据：具体计算化学依据待定。

3. **化学改键**（`beta scission`；原步 3）
   $$F_{1}^{(p_{4})}{-}CH_{2}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow F_{1}^{(p_{4})}{-}CH_{2}^{\bullet} + C({=}CH_{2})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C2—C3 1→0，C3—C4 1→2。
   依据：具体计算化学依据待定。


### 路径 4
来源：`pmma_dark_o2.json` 的第 17 条（JSON 索引 16）；工况：无光、有氧；吸光 0 次；净消耗 O₂ 1 个。
可重放工况：无光、有氧、有光、有氧。
O₂ 化学参与步骤：`[{"step": 1, "family": "open-shell pi H abstraction", "reactant_terms": ["X3Sigma_g-"], "product_terms": []}]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 5, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 19, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 20, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 21, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 22, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 23, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[4, 5]]`；新重原子连接：`[]`。
整体形式键能差 +371 kJ/mol；计入已知态修正后的整体差 +371 kJ/mol。
原始 4 步/0 光子；展示 4 步/0 光子；原步号 `[1, 2, 3, 4]`。
最终全部组分：$$F_{1}^{(p_{4})}{-}CH_{2}{-}C({=}CH_{2}){-}C({=}O){-}O{-}CH_{3} + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + OH{-}O^{\bullet} + F_{2}^{(p_{3})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + O{=}O$$
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。
末态分子氧电子态：³O₂(X³Σg⁻)。

1. **氢原子转移**（`open-shell pi H abstraction`；原步 1）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})} + O{=}O\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH^{\bullet}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})} + OH{-}O^{\bullet}$$
   吸光 0 次；形式键能差 +207；计入已知态修正的差 +207 kJ/mol。
   操作：断键、成键、键级变化、氢转移。
   真实改键：C4—H(未映射) 1→0，H(未映射)—O1001 0→1，O1001—O1002 2→1。
   本步分子氧电子态：³O₂(X³Σg⁻) → 无。
   依据：具体计算化学依据待定。

2. **化学改键**（`beta scission`；原步 2）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH^{\bullet}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{3})}\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{3})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→2，C5—C6 1→0。
   依据：具体计算化学依据待定。

3. **化学改键**（`sigma homolysis`；原步 3）
   $$F_{1}^{(p_{4})}{-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow F_{1}^{(p_{4})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3} + CH^{\bullet}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +348；计入已知态修正的差 +348 kJ/mol。
   操作：断键。
   真实改键：C3—C4 1→0。
   端点显示包含共振重绘；图中额外键级变化不是新增反应步骤，实际改键以上述清单为准。
   依据：具体计算化学依据待定。

4. **氢原子转移**（`disproportionation / radical H acceptor`；原步 4）
   $$F_{1}^{(p_{4})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3} + CH^{\bullet}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow F_{1}^{(p_{4})}{-}CH_{2}{-}C({=}CH_{2}){-}C({=}O){-}O{-}CH_{3} + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 -266；计入已知态修正的差 -266 kJ/mol。
   物理改键采用的等价反应物共振式（不是额外反应）：$$F_{1}^{(p_{4})}{-}CH_{2}{-}C^{\bullet}({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + CH^{\bullet}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   操作：断键、成键、键级变化、氢转移。
   真实改键：C3—C14 1→2，C14—H(未映射) 1→0，H(未映射)—C4 0→1。
   端点显示包含共振重绘；图中额外键级变化不是新增反应步骤，实际改键以上述清单为准。
   依据：具体计算化学依据待定。


## 发生吸光、O₂ 未参与

### 路径 5
来源：`pmma_light_o0_adaptive.json` 的第 83 条（JSON 索引 82）；工况：有光、无氧；吸光 1 次；O₂ 净变化 0 个。
可重放工况：有光、无氧、有光、有氧。
O₂ 化学参与步骤：`[]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 5, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 19, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 20, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 21, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 22, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 23, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[4, 5]]`；新重原子连接：`[]`。
整体形式键能差 +522 kJ/mol；计入已知态修正后的整体差 待定 kJ/mol。
原始 6 步/1 光子；展示 6 步/1 光子；原步号 `[1, 2, 3, 4, 5, 6]`。
最终全部组分：$$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C{=}O + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + CH_{3}{-}O^{\bullet}\ [E]$$
与路径 2 的映射净物理改键相同，但吸光／引发事件和末态电子赋值不同；不能据此认定二者势垒或几率相同。
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。

1. **吸光**（`carbonyl diradical excitation`；原步 1）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}({-}O^{\bullet}){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\ [E]$$
   吸光 1 次；形式键能差 +387；计入已知态修正的差 待定 kJ/mol。
   操作：电子图示变化、吸光。
   电子图示变化：C15—O16 2→1。
   具体吸收波段与激发态能量：待定。
   C/O 双自由基是形式激发图示，羰基 σ 连接仍在。
   依据：具体计算化学依据待定。

2. **化学改键**（`excited carbonyl alpha cleavage`；原步 2）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}({-}O^{\bullet}){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\ [E]\longrightarrow \langle F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})}\ ;\ CH_{3}{-}O^{\bullet} \rangle_{pair}$$
   吸光 0 次；形式键能差 -29；计入已知态修正的差 待定 kJ/mol。
   操作：断键、电子图示变化。
   真实改键：C15—O17 1→0。
   断裂的是酯的酰基 C—O 键（C—OCH₃），不是酰基 C—主链 C 键。
   电子图示变化：C15—O16 1→2。
   这是形式激发双自由基上的 羰基 α 断键候选；PMMA 酯激发态势能面可达性待定，不标作已证实的 Norrish I/II。该形式键能差不是真实反应焓。
   依据：[模型研究 1](https://authors.library.caltech.edu/records/zm8m4-p1d02)；C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.。

3. **相关片段分离**（`fragment correlation release`；原步 3）
   $$\langle F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})}\ ;\ CH_{3}{-}O^{\bullet} \rangle_{pair}\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})}\ [E] + CH_{3}{-}O^{\bullet}\ [E]$$
   吸光 0 次；形式键能差 +0；计入已知态修正的差 待定 kJ/mol。
   操作：相关片段分离。
   依据：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。

4. **电子态转换**（`product electronic relaxation`；原步 4）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})}\ [E]\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}F_{2}^{(p_{2})}$$
   吸光 0 次；形式键能差 +0；计入已知态修正的差 待定 kJ/mol。
   操作：电子态转换。
   依据：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。

5. **化学改键**（`beta scission`；原步 5）
   $$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3})({-}C^{\bullet}{=}O){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{4})}\longrightarrow F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C{=}O + F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C3—C4 1→0，C3—C15 1→2。
   依据：具体计算化学依据待定。

6. **化学改键**（`beta scission`；原步 6）
   $$F_{2}^{(p_{5})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→2，C5—C6 1→0。
   依据：具体计算化学依据待定。


### 路径 6
来源：`pmma_light_o0_adaptive.json` 的第 46 条（JSON 索引 45）；工况：有光、无氧；吸光 1 次；O₂ 净变化 0 个。
可重放工况：有光、无氧、有光、有氧。
O₂ 化学参与步骤：`[]`；O₂ 能量转移：`[]`。
MMA 重原子来源：`[{"element": "C", "map": 4, "source": "初始 PMMA", "model_role": "backbone_methylene"}, {"element": "C", "map": 5, "source": "初始 PMMA", "model_role": "backbone_quaternary"}, {"element": "C", "map": 19, "source": "初始 PMMA", "model_role": "pendant_methyl"}, {"element": "C", "map": 20, "source": "初始 PMMA", "model_role": "ester_carbonyl"}, {"element": "O", "map": 21, "source": "初始 PMMA", "model_role": "carbonyl_oxygen"}, {"element": "O", "map": 22, "source": "初始 PMMA", "model_role": "ester_oxygen"}, {"element": "C", "map": 23, "source": "初始 PMMA", "model_role": "methoxy_carbon"}]`。原有相邻主链及甲基／酯侧基连接完整；重复单元标签可平移。
MMA 原有主链双键来源映射：`[[4, 5]]`；新重原子连接：`[]`。
整体形式键能差 +430 kJ/mol；计入已知态修正后的整体差 待定 kJ/mol。
原始 5 步/1 光子；展示 5 步/1 光子；原步号 `[1, 2, 3, 4, 5]`。
最终全部组分：$$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3}\ [E] + CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
待核查：通用拓扑改键作用于形式激发双自由基；对应激发态势能面可达性待验证。
原始续链口：left 侧锚点映射 1；right 侧锚点映射 8。
MMA 身份检查：无未展开续链口，判为完整小分子；该目标本体无需因续链口而延链。
整条路径两侧接入真实链段后的逐步复核：通过：两侧各接入一个真实重复单元，逐事件重新枚举并核对映射、光子数和形式键能；这不是无限链穷尽搜索。

1. **吸光**（`carbonyl diradical excitation`；原步 1）
   $$F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}C({-}CH_{3})({-}C^{\bullet}({-}O^{\bullet}){-}O{-}CH_{3}){-}F_{2}^{(p_{2})}\ [E]$$
   吸光 1 次；形式键能差 +387；计入已知态修正的差 待定 kJ/mol。
   操作：电子图示变化、吸光。
   电子图示变化：C15—O16 2→1。
   具体吸收波段与激发态能量：待定。
   C/O 双自由基是形式激发图示，羰基 σ 连接仍在。
   依据：具体计算化学依据待定。

2. **化学改键**（`beta scission`；原步 2）
   $$F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3})({-}C^{\bullet}({-}O^{\bullet}){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}F_{2}^{(p_{4})}\ [E]\longrightarrow \langle F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3}\ ;\ F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} \rangle_{pair}$$
   吸光 0 次；形式键能差 -39；计入已知态修正的差 待定 kJ/mol。
   操作：断键、键级变化。
   真实改键：C3—C4 1→0，C3—C15 1→2。
   这是形式激发双自由基上的 β 裂解候选；PMMA 酯激发态势能面可达性待定，不标作已证实的 Norrish I/II。该形式键能差不是真实反应焓。
   依据：具体计算化学依据待定。

3. **相关片段分离**（`fragment correlation release`；原步 3）
   $$\langle F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3}\ ;\ F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} \rangle_{pair}\longrightarrow F_{1}^{(p_{3})}{-}CH_{2}{-}C({-}CH_{3}){=}C({-}O^{\bullet}){-}O{-}CH_{3}\ [E] + F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\ [E]$$
   吸光 0 次；形式键能差 +0；计入已知态修正的差 待定 kJ/mol。
   操作：相关片段分离。
   依据：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。

4. **电子态转换**（`product electronic relaxation`；原步 4）
   $$F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\ [E]\longrightarrow F_{2}^{(p_{4})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +0；计入已知态修正的差 待定 kJ/mol。
   操作：电子态转换。
   依据：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。

5. **化学改键**（`beta scission`；原步 5）
   $$F_{2}^{(p_{5})}{-}C({-}CH_{3})({-}C({=}O){-}O{-}CH_{3}){-}CH_{2}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}\longrightarrow CH_{2}{=}C({-}CH_{3}){-}C({=}O){-}O{-}CH_{3} + F_{2}^{(p_{5})}{-}C({-}CH_{2}^{\bullet})({-}CH_{3}){-}C({=}O){-}O{-}CH_{3}$$
   吸光 0 次；形式键能差 +82；计入已知态修正的差 +82 kJ/mol。
   操作：断键、键级变化。
   真实改键：C4—C5 1→2，C5—C6 1→0。
   依据：具体计算化学依据待定。


本轮没有选出的实际参与类别：发生吸光、有 O₂ 参与。这表示有限搜索未命中，并不排除这些机制。

逐步扩链复核记录：`pmma_boundary_extension_audit.json`；SHA256：`0552335f2d7a5e4de8b29df090926c07c69eb2b03d202ca780f3609258d455d7`。
