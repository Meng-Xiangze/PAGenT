# PBAT 基元候选路径：电子态与逐步回放

AA、AT、TT 是有限保护边界局部邻域；起始不预设必经中间体。无 DFT，结果不是产率或势垒排序。
只纳入本轮带 elementary 标识的新搜索；0次吸光表示所列路径未吸光，并不代表反应发生在常温。
吸光、电子态转换、H／O 转移与其他化学改键按记录分开；多个协同改键仍可属于同一个候选事件。
羰基吸光后的 C=O → C–O 是激发态的形式双自由基图示变化，保留 σ 连接；不把它当作实证的独立 π 键断裂事件。
单个连通物种的未成对电子数限定少于 3；羰基激发后的 α 键断裂，可在同一事件内恢复 C=O 图示，不额外计作一次吸光或独立反应。
本模型不把原吸光节点的激发资格传给化学产物；产物电子态另行记录并可保持待定。
相关片段用尖括号表示；分离后状态仍可待定，后续若有电子弛豫则单独记录，O₂ 不自动指定基态；笼效应和实际逃逸动力学待定。
O₂的 X³Σg⁻、a¹Δg、b¹Σg⁺ 与未知态保持独立；未知状态不可自动当成基态。
已知 O₂ 态偏置参考 [NIST 氧分子电子谱常数](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1805) 的气相 Tₑ（a 态 7918.1 cm⁻¹，b 态 13195.1 cm⁻¹）：约 +94.72、+157.85 kJ/mol。它近似电子势能面极小值之差，未计零点与介质效应。
本轮只实现条件性的三重态羰基 → a¹Δg 能量转移；b¹Σg⁺ 虽可表示与计能，未作为生成分支搜索，因此没有 b 态结果不能作排除。
逐步键能差是形式估计；态修正是该形式估计加已知电子态偏置，并不是可靠的激发态能；缺数据时标待定。吸光的形式键能差不是光子能量或波长。
光子数为删去完整状态回环与无贡献分子旁支后的所列序列次数，不证明全局最少。
依赖裁剪以完整分子为单位；同一聚合物上的远端变化可能仍被保留，因此路径消耗 O₂ 不等于 O₂ 必然直接促进该 CO₂ 的形成。
原子映射 C 正数来自聚合物；外加 O₂ 的氧未单独映射，0 指氧源而非具体同位素。

## 规则依据与适用范围

- 羰基 α 裂解：[小分子酮激发态势能面与酰基产物研究](https://authors.library.caltech.edu/records/zm8m4-p1d02)可参考 C–C 裂解；PBAT 酯的 C–O／C–H 裂解与具体自旋面待定。模型中的 C=O 恢复是同事件内的电子图示变化。
- 过氧化物：小分子 ROOH 的 [激发态势能模型](https://doi.org/10.1021/acs.jpca.5c00762)（282 nm 条件）和[甲基过氧化氢非绝热轨迹](https://doi.org/10.1021/acs.jpca.1c07785)（193 nm 条件）支持将吸光与 O–O 断键分开描述；这些波长不代表 PBAT 的吸收波段，也不证明稳定激发态极小值。
- 三重态羰基向 O₂ 转移：[指定芳香酮的时间分辨实验](https://doi.org/10.1016/0009-2614(93)85427-P)支持作为条件性候选；该分支的计算化学依据、PBAT 酯供体三重态能级与具体转移面均待定。
- 过氧自由基成环：[QOOH 模型体系的过渡态与反应路径](https://doi.org/10.1021/acs.jpca.3c03918)支持规则族；具体 PBAT 位点几何和势垒待计算。
- 酮基氢过氧化物成环及裂解：参考 [Korcek 相关反应计算研究](https://doi.org/10.1021/ja4034439)及[计算路径研究](https://doi.org/10.1021/acs.jctc.5b00407)；适用性须逐个位点检验。
- 其余图规则在各步骤标“依据待定”；图编辑可重放不等于已找到量子化学过渡态。PBAT 具体位点的几何、自旋面及势垒均待验证。

## 搜索记录

- `pbat_AA_elementary_paths.json`：carbonyl: 107状态/49条；设置 `{"beam": 6, "budget": 115, "case": "AA", "depth": 10, "goals": "carbonyl", "local": 32, "max_photons": 1, "out": "pbat_AA_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
- `pbat_AT_adipate_elementary_paths.json`：adipate: 33状态/0条；设置 `{"beam": 4, "budget": 35, "case": "AT", "depth": 9, "goals": "adipate", "local": 32, "max_photons": 0, "out": "pbat_AT_adipate_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
- `pbat_AT_aryl_elementary_paths.json`：aryl: 13状态/0条；设置 `{"beam": 2, "budget": 13, "case": "AT", "depth": 7, "goals": "aryl", "local": 32, "max_photons": 0, "out": "pbat_AT_aryl_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
- `pbat_AT_BDO_elementary_paths.json`：BDO: 99状态/15条；设置 `{"beam": 14, "budget": 100, "case": "AT", "depth": 8, "goals": "BDO", "local": 32, "max_photons": 0, "out": "pbat_AT_BDO_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
- `pbat_AT_elementary_paths.json`：carbonyl: 65状态/20条；设置 `{"beam": 4, "budget": 65, "case": "AT", "depth": 9, "goals": "carbonyl", "local": 32, "max_photons": 1, "out": "pbat_AT_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
- `pbat_TT_elementary_paths.json`：carbonyl: 13状态/7条；设置 `{"beam": 1, "budget": 13, "case": "TT", "depth": 7, "goals": "carbonyl", "local": 32, "max_photons": 1, "out": "pbat_TT_elementary_paths.json", "oxygen_molecules": 2, "root_balanced": false}`。
未搜到的类别仅表示在上述有限预算内未命中，不代表该路径不存在。

## 暗反应路径

### 1. AA / 己二酸内侧羰基碳 / 暗路径

来源 `pbat_AA_elementary_paths.json` 第 0 条；吸光 0 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 13, "O_maps": [14, 22], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 +211 kJ/mol。
原始 2 步/0次吸光；展示 2步/0次吸光；对应原步号 [1, 2]。
待核查：起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → [CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **化学改键**（`beta scission`；原步 2）：`COC(=O)CCCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCCCC(=O)OC`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 2. AA / 己二酸内侧羰基碳 / 暗路径

来源 `pbat_AA_elementary_paths.json` 第 22 条；吸光 0 次；净消耗 O₂ 1 个。
CO₂原子来源：[{"C_map": 13, "O_maps": [14, 22], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +152 kJ/mol；端态可得的态修正值 +152 kJ/mol。
原始 6 步/0次吸光；展示 6步/0次吸光；对应原步号 [1, 2, 3, 4, 5, 6]。
待核查：起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → [CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **氢原子转移**（`H atom abstraction`；原步 2）：`[CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O → CCCCC(=O)OC + COC([O])=CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
3. **氢原子转移**（`H atom abstraction`；原步 3）：`CCCCC(=O)OC + COC([O])=CCCCC(=O)OCCCCO[C:13]=O → CCCC=C([O])OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
4. **氢原子转移**（`H atom abstraction`；原步 4）：`CCCC=C([O])OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O → CCCCC(=O)OC + COC(=O)CCCCC(=O)OCCC[CH]O[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
5. **氢原子转移**（`disproportionation / open-shell pi H acceptor`；原步 5）：`COC(=O)CCCCC(=O)OCCC[CH]O[C:13]=O + ³O₂(X³Σg⁻) → [O]O + COC(=O)CCCCC(=O)OCCC=CO[C:13]=O`  
   吸光 0 次；形式键能差 -59；态修正 -59 kJ/mol；事件操作：断键、成键、键级变化、氢转移；计算依据待定。
6. **化学改键**（`beta scission`；原步 6）：`COC(=O)CCCCC(=O)OCCC=CO[C:13]=O → O=[C:13]=O + [CH]=CCCOC(=O)CCCCC(=O)OC`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 3. AT / 丁二醇桥邻氧碳 / 暗路径

来源 `pbat_AT_BDO_elementary_paths.json` 第 0 条；吸光 0 次；净消耗 O₂ 2 个。
CO₂原子来源：[{"C_map": 25, "O_maps": [0, 23], "C_role": "BDO_alpha_O"}]。
整体形式键能差 -237 kJ/mol；端态可得的态修正值 -237 kJ/mol。
原始 6 步/0次吸光；展示 6步/0次吸光；对应原步号 [1, 2, 3, 4, 5, 6]。
待核查：氧转移的具体计算化学依据待定；涉及四元或更小迁氢构型，几何和势垒待定；起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCCC(=O)O[CH2:25]CCCOC(=O)c1ccc(C(=O)OC)cc1 → [CH2]CCOC(=O)c1ccc(C(=O)OC)cc1 + COC(=O)CCCCC(=O)O[CH2:25]`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **化学改键**（`radical addition to pi bond`；原步 2）：`COC(=O)CCCCC(=O)O[CH2:25] + ³O₂(X³Σg⁻) → COC(=O)CCCCC(=O)O[CH2:25]O[O]`  
   吸光 0 次；形式键能差 -103；态修正 -103 kJ/mol；事件操作：成键、键级变化；计算依据待定。
3. **氢原子转移**（`intramolecular H migration`；原步 3）：`COC(=O)CCCCC(=O)O[CH2:25]O[O] → COC(=O)CCCCC(=O)O[CH:25]OO`  
   吸光 0 次；形式键能差 +47；态修正 +47 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
4. **化学改键**（`peroxide oxygen transfer`；原步 4）：`COC(=O)CCCCC(=O)O[CH:25]OO + [CH2]CCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)c1ccc(C(=O)OCCCO)cc1 + COC(=O)CCCCC(=O)O[CH:25][O]`  
   吸光 0 次；形式键能差 -212；态修正 -212 kJ/mol；事件操作：断键、成键、氧转移；计算依据待定。
5. **氢原子转移**（`disproportionation / open-shell pi H acceptor`；原步 5）：`COC(=O)CCCCC(=O)O[CH:25][O] + ³O₂(X³Σg⁻) → [O]O + COC(=O)CCCCC(=O)O[C:25]=O`  
   吸光 0 次；形式键能差 -180；态修正 -180 kJ/mol；事件操作：断键、成键、键级变化、氢转移；计算依据待定。
6. **化学改键**（`beta scission`；原步 6）：`COC(=O)CCCCC(=O)O[C:25]=O → O=[C:25]=O + COC(=O)CCCC[C]=O`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 4. AT / 己二酸内侧羰基碳 / 暗路径

来源 `pbat_AT_elementary_paths.json` 第 0 条；吸光 0 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 3, "O_maps": [4, 23], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 +211 kJ/mol。
原始 2 步/0次吸光；展示 2步/0次吸光；对应原步号 [1, 2]。
待核查：起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCC[C:3](=O)OCCCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + [CH2]CCCC(=O)OC`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **化学改键**（`beta scission`；原步 2）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 → O=[C:3]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 5. AT / 己二酸内侧羰基碳 / 暗路径

来源 `pbat_AT_elementary_paths.json` 第 13 条；吸光 0 次；净消耗 O₂ 1 个。
CO₂原子来源：[{"C_map": 3, "O_maps": [4, 23], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +152 kJ/mol；端态可得的态修正值 +152 kJ/mol。
原始 6 步/0次吸光；展示 6步/0次吸光；对应原步号 [1, 2, 3, 4, 5, 6]。
待核查：起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCC[C:3](=O)OCCCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + [CH2]CCCC(=O)OC`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **氢原子转移**（`H atom abstraction`；原步 2）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + [CH2]CCCC(=O)OC → COC(=O)c1ccc(C(=O)OCCC[CH]O[C:3]=O)cc1 + CCCCC(=O)OC`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
3. **氢原子转移**（`H atom abstraction`；原步 3）：`COC(=O)c1ccc(C(=O)OCCC[CH]O[C:3]=O)cc1 + CCCCC(=O)OC → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + CCCC=C([O])OC`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
4. **氢原子转移**（`H atom abstraction`；原步 4）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + CCCC=C([O])OC → COC(=O)c1ccc(C(=O)OCC[CH]CO[C:3]=O)cc1 + CCCCC(=O)OC`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
5. **氢原子转移**（`disproportionation / open-shell pi H acceptor`；原步 5）：`COC(=O)c1ccc(C(=O)OCC[CH]CO[C:3]=O)cc1 + ³O₂(X³Σg⁻) → [O]O + COC(=O)c1ccc(C(=O)OCCC=CO[C:3]=O)cc1`  
   吸光 0 次；形式键能差 -59；态修正 -59 kJ/mol；事件操作：断键、成键、键级变化、氢转移；计算依据待定。
6. **化学改键**（`beta scission`；原步 6）：`COC(=O)c1ccc(C(=O)OCCC=CO[C:3]=O)cc1 → O=[C:3]=O + [CH]=CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 6. AT / 对苯二甲酸内侧羰基碳 / 暗路径

来源 `pbat_AT_elementary_paths.json` 第 1 条；吸光 0 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 13, "O_maps": [14, 24], "C_role": "inner_T_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 +211 kJ/mol。
原始 2 步/0次吸光；展示 2步/0次吸光；对应原步号 [1, 2]。
待核查：芳香／共轭稳定化修正缺失；起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)c1ccc(C(=O)OC)cc1 → COC(=O)c1cc[c]cc1 + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **化学改键**（`beta scission`；原步 2）：`COC(=O)CCCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCCCC(=O)OC`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 7. TT / 对苯二甲酸内侧羰基碳 / 暗路径

来源 `pbat_TT_elementary_paths.json` 第 0 条；吸光 0 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 15, "O_maps": [16, 26], "C_role": "inner_T_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 +211 kJ/mol。
原始 2 步/0次吸光；展示 2步/0次吸光；对应原步号 [1, 2]。
待核查：芳香／共轭稳定化修正缺失；起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)c1ccc(C(=O)OCCCCO[C:15](=O)c2ccc(C(=O)OC)cc2)cc1 → COC(=O)c1cc[c]cc1 + COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **化学改键**（`beta scission`；原步 2）：`COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1 → O=[C:15]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 8. TT / 对苯二甲酸内侧羰基碳 / 暗路径

来源 `pbat_TT_elementary_paths.json` 第 4 条；吸光 0 次；净消耗 O₂ 1 个。
CO₂原子来源：[{"C_map": 15, "O_maps": [16, 26], "C_role": "inner_T_carbonyl"}]。
整体形式键能差 +152 kJ/mol；端态可得的态修正值 +152 kJ/mol。
原始 6 步/0次吸光；展示 6步/0次吸光；对应原步号 [1, 2, 3, 4, 5, 6]。
待核查：芳香／共轭稳定化修正缺失；起始为热均裂，未估算活化势垒。

1. **化学改键**（`sigma homolysis`；原步 1）：`COC(=O)c1ccc(C(=O)OCCCCO[C:15](=O)c2ccc(C(=O)OC)cc2)cc1 → COC(=O)c1cc[c]cc1 + COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1`  
   吸光 0 次；形式键能差 +348；态修正 +348 kJ/mol；事件操作：断键；计算依据待定。
2. **氢原子转移**（`H atom abstraction`；原步 2）：`COC(=O)c1cc[c]cc1 + COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1 → COC(=O)c1ccccc1 + COC(=O)c1c[c]c(C(=O)OCCCCO[C:15]=O)cc1`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
3. **氢原子转移**（`H atom abstraction`；原步 3）：`COC(=O)c1ccccc1 + COC(=O)c1c[c]c(C(=O)OCCCCO[C:15]=O)cc1 → COC(=O)c1c[c]ccc1 + COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
4. **氢原子转移**（`H atom abstraction`；原步 4）：`COC(=O)c1c[c]ccc1 + COC(=O)c1ccc(C(=O)OCCCCO[C:15]=O)cc1 → COC(=O)c1ccccc1 + COC(=O)c1ccc(C(=O)OCCC[CH]O[C:15]=O)cc1`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
5. **氢原子转移**（`disproportionation / open-shell pi H acceptor`；原步 5）：`COC(=O)c1ccc(C(=O)OCCC[CH]O[C:15]=O)cc1 + ³O₂(X³Σg⁻) → [O]O + COC(=O)c1ccc(C(=O)OCCC=CO[C:15]=O)cc1`  
   吸光 0 次；形式键能差 -59；态修正 -59 kJ/mol；事件操作：断键、成键、键级变化、氢转移；计算依据待定。
6. **化学改键**（`beta scission`；原步 6）：`COC(=O)c1ccc(C(=O)OCCC=CO[C:15]=O)cc1 → O=[C:15]=O + [CH]=CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

## 吸光路径

### 9. AA / 己二酸内侧羰基碳 / 吸光1次

来源 `pbat_AA_elementary_paths.json` 第 18 条；吸光 1 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 13, "O_maps": [14, 22], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 待定 kJ/mol。
原始 5 步/1次吸光；展示 5步/1次吸光；对应原步号 [1, 2, 3, 4, 5]。

1. **吸光**（`carbonyl diradical excitation`；原步 1）：`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC [电子态:singlet]`  
   吸光 1 次；形式键能差 +387；态修正 待定 kJ/mol；事件操作：电子图示变化、吸光；参考波段待定；计算依据待定。
2. **化学改键**（`excited carbonyl alpha cleavage`；原步 2）：`COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC [电子态:singlet] → ⟨COC(=O)CCCCC(=O)OCCCCO[C:13]=O；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet]`  
   吸光 0 次；形式键能差 -39；态修正 待定 kJ/mol；事件操作：断键、电子图示变化；原吸光节点的激发资格不继承。
   物理键改动：C13—C18 1→0；同事件内电子图示变化：C13—O14 1→2。
   参考：[模型研究 1](https://authors.library.caltech.edu/records/zm8m4-p1d02)；Published acetone/ketone S0/S1/T1 potential surfaces and acyl/alkyl product analysis.；适用范围：C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.。
3. **相关片段分离**（`fragment correlation release`；原步 3）：`⟨COC(=O)CCCCC(=O)OCCCCO[C:13]=O；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet] → [CH2]CCCC(=O)OC [分离片段的电子赋态待定] [电子态:unknown] + COC(=O)CCCCC(=O)OCCCCO[C:13]=O [分离片段的电子赋态待定] [电子态:unknown]`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：相关片段分离。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
4. **电子态转换**（`product electronic relaxation`；原步 4）：`COC(=O)CCCCC(=O)OCCCCO[C:13]=O [分离片段的电子赋态待定] [电子态:unknown] → COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：电子态转换。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
5. **化学改键**（`beta scission`；原步 5）：`COC(=O)CCCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCCCC(=O)OC`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 10. AA / 己二酸内侧羰基碳 / 吸光1次

来源 `pbat_AA_elementary_paths.json` 第 36 条；吸光 1 次；净消耗 O₂ 1 个。
CO₂原子来源：[{"C_map": 13, "O_maps": [14, 22], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +152 kJ/mol；端态可得的态修正值 +152 kJ/mol。
原始 8 步/1次吸光；展示 8步/1次吸光；对应原步号 [1, 2, 3, 4, 5, 6, 7, 8]。

1. **吸光**（`carbonyl diradical excitation`；原步 1）：`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC [电子态:singlet]`  
   吸光 1 次；形式键能差 +387；态修正 待定 kJ/mol；事件操作：电子图示变化、吸光；参考波段待定；计算依据待定。
2. **化学改键**（`excited carbonyl alpha cleavage`；原步 2）：`COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC [电子态:singlet] → ⟨COC(=O)CCCCC(=O)OCCCCO[C:13]=O；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet]`  
   吸光 0 次；形式键能差 -39；态修正 待定 kJ/mol；事件操作：断键、电子图示变化；原吸光节点的激发资格不继承。
   物理键改动：C13—C18 1→0；同事件内电子图示变化：C13—O14 1→2。
   参考：[模型研究 1](https://authors.library.caltech.edu/records/zm8m4-p1d02)；Published acetone/ketone S0/S1/T1 potential surfaces and acyl/alkyl product analysis.；适用范围：C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.。
3. **相关片段分离**（`fragment correlation release`；原步 3）：`⟨COC(=O)CCCCC(=O)OCCCCO[C:13]=O；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet] → [CH2]CCCC(=O)OC [分离片段的电子赋态待定] [电子态:unknown] + COC(=O)CCCCC(=O)OCCCCO[C:13]=O [分离片段的电子赋态待定] [电子态:unknown]`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：相关片段分离。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
4. **电子态转换**（`product electronic relaxation`；原步 4）：`COC(=O)CCCCC(=O)OCCCCO[C:13]=O [分离片段的电子赋态待定] [电子态:unknown] → COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：电子态转换。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
5. **电子态转换**（`product electronic relaxation`；原步 5）：`[CH2]CCCC(=O)OC [分离片段的电子赋态待定] [电子态:unknown] → [CH2]CCCC(=O)OC`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：电子态转换。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
6. **氢原子转移**（`H atom abstraction`；原步 6）：`[CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O → CCCCC(=O)OC + COC([O])=CCCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 +0；态修正 +0 kJ/mol；事件操作：断键、成键、氢转移；计算依据待定。
7. **氢原子转移**（`disproportionation / open-shell pi H acceptor`；原步 7）：`COC([O])=CCCCC(=O)OCCCCO[C:13]=O + ³O₂(X³Σg⁻) → [O]O + COC(=O)C=CCCC(=O)OCCCCO[C:13]=O`  
   吸光 0 次；形式键能差 -59；态修正 -59 kJ/mol；事件操作：断键、成键、键级变化、氢转移；计算依据待定。
8. **化学改键**（`beta scission`；原步 8）：`COC(=O)C=CCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCC=CC(=O)OC`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 11. AT / 己二酸内侧羰基碳 / 吸光1次

来源 `pbat_AT_elementary_paths.json` 第 11 条；吸光 1 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 3, "O_maps": [4, 23], "C_role": "inner_A_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 待定 kJ/mol。
原始 5 步/1次吸光；展示 5步/1次吸光；对应原步号 [1, 2, 3, 4, 5]。

1. **吸光**（`carbonyl diradical excitation`；原步 1）：`COC(=O)CCCC[C:3](=O)OCCCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)CCCC[C:3]([O])OCCCCOC(=O)c1ccc(C(=O)OC)cc1 [电子态:singlet]`  
   吸光 1 次；形式键能差 +387；态修正 待定 kJ/mol；事件操作：电子图示变化、吸光；参考波段待定；计算依据待定。
2. **化学改键**（`excited carbonyl alpha cleavage`；原步 2）：`COC(=O)CCCC[C:3]([O])OCCCCOC(=O)c1ccc(C(=O)OC)cc1 [电子态:singlet] → ⟨COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet]`  
   吸光 0 次；形式键能差 -39；态修正 待定 kJ/mol；事件操作：断键、电子图示变化；原吸光节点的激发资格不继承。
   物理键改动：C3—C8 1→0；同事件内电子图示变化：C3—O4 1→2。
   参考：[模型研究 1](https://authors.library.caltech.edu/records/zm8m4-p1d02)；Published acetone/ketone S0/S1/T1 potential surfaces and acyl/alkyl product analysis.；适用范围：C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.。
3. **相关片段分离**（`fragment correlation release`；原步 3）：`⟨COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1；[CH2]CCCC(=O)OC⟩ [相关片段，未断言已逃逸] [电子态:singlet] → [CH2]CCCC(=O)OC [分离片段的电子赋态待定] [电子态:unknown] + COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 [分离片段的电子赋态待定] [电子态:unknown]`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：相关片段分离。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
4. **电子态转换**（`product electronic relaxation`；原步 4）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 [分离片段的电子赋态待定] [电子态:unknown] → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：电子态转换。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
5. **化学改键**（`beta scission`；原步 5）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 → O=[C:3]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

### 12. TT / 对苯二甲酸内侧羰基碳 / 吸光1次

来源 `pbat_TT_elementary_paths.json` 第 5 条；吸光 1 次；O₂ 净变化 0 个。
CO₂原子来源：[{"C_map": 3, "O_maps": [4, 25], "C_role": "inner_T_carbonyl"}]。
整体形式键能差 +211 kJ/mol；端态可得的态修正值 待定 kJ/mol。
原始 6 步/1次吸光；展示 5步/1次吸光；对应原步号 [1, 2, 3, 5, 6]。
待核查：芳香／共轭稳定化修正缺失。

1. **吸光**（`carbonyl diradical excitation`；原步 1）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3](=O)c2ccc(C(=O)OC)cc2)cc1 → COC(=O)C1=C[CH]C(=[C:3]([O])OCCCCOC(=O)c2ccc(C(=O)OC)cc2)C=C1 [电子态:singlet]`  
   吸光 1 次；形式键能差 +266；态修正 待定 kJ/mol；事件操作：电子图示变化、吸光；参考波段待定；计算依据待定。
2. **化学改键**（`excited carbonyl alpha cleavage`；原步 2）：`COC(=O)C1=C[CH]C(=[C:3]([O])OCCCCOC(=O)c2ccc(C(=O)OC)cc2)C=C1 [电子态:singlet] → ⟨COC(=O)c1cc[c]cc1；COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1⟩ [相关片段，未断言已逃逸] [电子态:singlet]`  
   吸光 0 次；形式键能差 +82；态修正 待定 kJ/mol；事件操作：断键、电子图示变化；原吸光节点的激发资格不继承。
   物理键改动：C3—C8 1→0；同事件内电子图示变化：C3—O4 1→2。
   参考：[模型研究 1](https://authors.library.caltech.edu/records/zm8m4-p1d02)；Published acetone/ketone S0/S1/T1 potential surfaces and acyl/alkyl product analysis.；适用范围：C-C alpha scission supported in ketone models; C-O/C-H and PBAT ester surfaces pending.。
3. **相关片段分离**（`fragment correlation release`；原步 3）：`⟨COC(=O)c1cc[c]cc1；COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1⟩ [相关片段，未断言已逃逸] [电子态:singlet] → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 [分离片段的电子赋态待定] [电子态:unknown] + COC(=O)c1cc[c]cc1 [分离片段的电子赋态待定] [电子态:unknown]`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：相关片段分离。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
4. **电子态转换**（`product electronic relaxation`；原步 5）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 [分离片段的电子赋态待定] [电子态:unknown] → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1`  
   吸光 0 次；形式键能差 +0；态修正 待定 kJ/mol；事件操作：电子态转换。
   参考：[10.1021/acs.jpca.3c08043](https://doi.org/10.1021/acs.jpca.3c08043)；适用范围：Fragment correlation is bookkeeping; no stable cage minimum or escape barrier inferred.。
5. **化学改键**（`beta scission`；原步 6）：`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 → O=[C:3]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   吸光 0 次；形式键能差 -137；态修正 -137 kJ/mol；事件操作：断键、键级变化；计算依据待定。

**核查范围**：所列序列完成状态令牌及元素守恒、图编辑和形式键能重放。自旋面、稳定极小值、几何和势垒仍待具体体系验证。
