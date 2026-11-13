# PVC 热解生成苯：6π 路径与 3 HCl 对照

旧路径及反事实来自 `C14H23Cl7` 六重复单元窗口；新自由搜索来自 `C10H17Cl5` 4 重复单元窗口。各自起点均为饱和、有限保护边界的 PVC，无光、无外加氧气，未运行 DFT。
不同窗口的全部初末态不同；不同窗口的形式总 ΔH 不视作同一配平反应的直接能量对比。
A 是活动区，Fᵢ 是原始完整分子图中保留连接的冻结片段，pⱼ 是真实跨界键；成对的 e 标记是同一闭环键。F 的编号跟随每一步分区变化，不代表创造端基。
以下完整回放，不以整分子级依赖裁剪删边；每步真实键编辑保留 C/Cl 映射，H 的本步序号不代表同位素身份。
HCl 累计按每次新生成的唯一 Cl 映射记录，分离说明当前净存在数量；重复形成同一 Cl 对应的 HCl 会再次计入累计。
各步和总 ΔH 是全部组分的平均键能形式差，不是活化势垒；芳香稳定化、共轭修正、构象和真实链的固相效应均未计入。

## 来源与比较口径

- 旧自由搜索：从饱和 PVC 出发，不预设必经中间体；有限束宽中记录到 `pvc6_benzene_search_v3.json` 第 13 条。
- 反事实重放：从同一起点删除旧第 1 步，再按旧步骤的真实物理中心逐项重新枚举；这是有引导的规则诊断，不是新自由搜索。
- 新自由搜索：从饱和 PVC 出发，以游离苯和净 3 HCl、累计生成不超过 3 HCl 为目标/预算；不规定是否经过 6π 或任何指定中间体。
  设置：`{"repeats": 4, "hcl_budget": 3, "beam": 32, "depth": 10, "budget": 320, "local": 64, "atom_limit": 80, "class_cap": 30, "small_bath_policy": "skip-closed-pairs", "out": "pvc4_hcl3_budget.json"}`；扩展 283 个状态，找到 35 条候选，各类计数 `{"radical_ring_closure": 10, "other_ring_formation": 13, "thermal_6pi": 12}`。
- 另在六重复单元窗口执行同一 HCl 条件搜索：`pvc6_hcl3_budget.json` 扩展 289 状态，得到 24 条候选，其中 4 条 6π 环保留到苯；这些候选全部涉及单独 H 原子，因此不作为本次典型展示。未命中不证明不存在。
- 上述候选按反应族和位点去重，且束排序按实际产生的成环族分层；这些计数不是独立机理数，也不是反应概率。
- 旧第 1 步的 C12=C13 和 Cl21 不属于苯 C6–C11 的环内改键，但 C12 是后续断链的离去侧；其键级和残余氯可能影响真实自由基稳定性及势垒，故删步后能够回放并非动力学等价证明。
- 旧第 2、3、4 步建立的 C10=C11、C8=C9、C6=C7 才是该候选 6π 成环的三条参与双键。
- 旧搜索的排序对当时 HCl 库存含 −0.5/个的形式分数，并按 HCl 库存分层；束宽和其他结构指标亦参与选择。旧数据没有记录所有被丢弃状态，不能据此断言某条 3 HCl 支路具体在哪一层被挤掉。
- 搜索时记录的源码哈希核对：旧 `{"recorded": 17, "missing": [], "different": []}`；新四单元 `{"recorded": 18, "missing": [], "different": []}`；新六单元 `{"recorded": 18, "missing": [], "different": []}`。

## 旧自由搜索：4 HCl / 7 步

来源：`old_free_search` / `pvc6_benzene_search_v3.json`，原始索引 13；共 7 步。
游离苯碳映射 `[6, 7, 8, 9, 10, 11]`；HCl 累计生成 4，净存在 4，累计消耗 0；吸光 0 次。
氯的最终去向：`{"HCl": [18, 19, 20, 21], "Cl_radical": [], "organic_or_other": [15, 16, 17]}`。
终态所有组分（含苯、两侧残链和 HCl）：$$F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{2})}{-}CH{=}CH^{\bullet} + HCl$$
有限模型下的全部有机残链（保留碳/氯映射）：`["[CH:12]=[CH:13][CH3:14]", "[CH2:1]([CH2:2][CH:3]([CH2:4][CH:5][Cl:17])[Cl:16])[Cl:15]"]`。
残链中的自由基中心：`[{"element": "C", "map": 12, "unpaired": 1}, {"element": "C", "map": 5, "unpaired": 1}]`。
全部终态相对初始链段的形式 ΔH：+568 kJ/mol。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}CH({-}Cl){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   真实键编辑：C12—H[本步序号29]: 1→0；C12—C13: 1→2；H[本步序号29]—Cl21: 0→1；C13—Cl21: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 1、净存在 1；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

2. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{3})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{3})} + HCl$$
   真实键编辑：C10—H[本步序号24]: 1→0；C10—C11: 1→2；H[本步序号24]—Cl20: 0→1；C11—Cl20: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 2、净存在 2；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

3. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})} + HCl$$
   真实键编辑：C8—H[本步序号19]: 1→0；C8—C9: 1→2；H[本步序号19]—Cl19: 0→1；C9—Cl19: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 3、净存在 3；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

4. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{5})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{5})} + HCl$$
   真实键编辑：C6—H[本步序号14]: 1→0；C6—C7: 1→2；H[本步序号14]—Cl18: 0→1；C7—Cl18: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 4、净存在 4；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

5. **热 6π 电环化闭环**（`thermal 6pi electrocyclic closure`；成键、键级变化）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{5})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{5})}$$
   真实键编辑：C6—C7: 2→1；C6—C11: 0→1；C7—C8: 1→2；C8—C9: 2→1；C9—C10: 1→2；C10—C11: 2→1。
   形式 ΔH -82 kJ/mol；HCl 本步生成 0、累计生成 4、净存在 4；吸光 0。
   此处所有键变化属于同一个 6π 协同闭环候选；位点构型和势垒待定。
   依据：[10.1021/jp984710r](https://doi.org/10.1021/jp984710r)、[10.1021/acs.joc.3c02103](https://doi.org/10.1021/acs.joc.3c02103)；Neutral hexatriene models; reactive geometry, E/Z configuration, polymer constraints, transition state and kinetics pending.。

6. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{5})}\longrightarrow F_{1}^{(p_{5})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle + F_{2}^{(p_{2})}{-}CH{=}CH^{\bullet}$$
   真实键编辑：C11—C12: 1→0。
   形式 ΔH +348 kJ/mol；HCl 本步生成 0、累计生成 4、净存在 4；吸光 0。

7. **自由基 β 断裂**（`beta scission`；断键、键级变化）
   $$F_{1}^{(p_{6})}{-}CH({-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle){-}F_{3}^{(p_{7})}\longrightarrow F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle$$
   真实键编辑：C5—C6: 1→0；C6—C11: 1→2。
   形式 ΔH +82 kJ/mol；HCl 本步生成 0、累计生成 4、净存在 4；吸光 0。
   平均键能未包含芳香/共轭稳定化修正。

## 有引导的反事实：3 HCl / 6 步

来源：`counterfactual_replay` / `pvc_sixpi_counterfactual.json`；共 6 步。
游离苯碳映射 `[6, 7, 8, 9, 10, 11]`；HCl 累计生成 3，净存在 3，累计消耗 0；吸光 0 次。
氯的最终去向：`{"HCl": [18, 19, 20], "Cl_radical": [], "organic_or_other": [15, 16, 17, 21]}`。
终态所有组分（含苯、两侧残链和 HCl）：$$F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{5})}{-}CH_{2}^{\bullet}$$
有限模型下的全部有机残链（保留碳/氯映射）：`["[CH2:12][CH:13]([CH3:14])[Cl:21]", "[CH2:1]([CH2:2][CH:3]([CH2:4][CH:5][Cl:17])[Cl:16])[Cl:15]"]`。
残链中的自由基中心：`[{"element": "C", "map": 12, "unpaired": 1}, {"element": "C", "map": 5, "unpaired": 1}]`。
全部终态相对初始链段的形式 ΔH：+513 kJ/mol。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}CH({-}Cl){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   真实键编辑：C10—H[本步序号24]: 1→0；C10—C11: 1→2；H[本步序号24]—Cl20: 0→1；C11—Cl20: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 1、净存在 1；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

2. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{3})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{3})} + HCl$$
   真实键编辑：C8—H[本步序号19]: 1→0；C8—C9: 1→2；H[本步序号19]—Cl19: 0→1；C9—Cl19: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 2、净存在 2；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

3. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})} + HCl$$
   真实键编辑：C6—H[本步序号14]: 1→0；C6—C7: 1→2；H[本步序号14]—Cl18: 0→1；C7—Cl18: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 3、净存在 3；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

4. **热 6π 电环化闭环**（`thermal 6pi electrocyclic closure`；成键、键级变化）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{4})}$$
   真实键编辑：C6—C7: 2→1；C6—C11: 0→1；C7—C8: 1→2；C8—C9: 2→1；C9—C10: 1→2；C10—C11: 2→1。
   形式 ΔH -82 kJ/mol；HCl 本步生成 0、累计生成 3、净存在 3；吸光 0。
   此处所有键变化属于同一个 6π 协同闭环候选；位点构型和势垒待定。
   依据：[10.1021/jp984710r](https://doi.org/10.1021/jp984710r)、[10.1021/acs.joc.3c02103](https://doi.org/10.1021/acs.joc.3c02103)；Neutral hexatriene models; reactive geometry, E/Z configuration, polymer constraints, transition state and kinetics pending.。

5. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{4})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH_{2}{-}F_{2}^{(p_{5})}\longrightarrow F_{1}^{(p_{4})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle + F_{2}^{(p_{5})}{-}CH_{2}^{\bullet}$$
   真实键编辑：C11—C12: 1→0。
   形式 ΔH +348 kJ/mol；HCl 本步生成 0、累计生成 3、净存在 3；吸光 0。

6. **自由基 β 断裂**（`beta scission`；断键、键级变化）
   $$F_{1}^{(p_{6})}{-}CH({-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle){-}F_{3}^{(p_{7})}\longrightarrow F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle$$
   真实键编辑：C5—C6: 1→0；C6—C11: 1→2。
   形式 ΔH +82 kJ/mol；HCl 本步生成 0、累计生成 3、净存在 3；吸光 0。
   平均键能未包含芳香/共轭稳定化修正。

新结果中的第 6 步形成 C3–C8 环键；该六碳环未再断开，最终正是苯的碳映射 `[3, 4, 5, 6, 7, 8]`。

## 从饱和 PVC 新搜：3 HCl / 6π 典型路径

来源：`fresh_free_search` / `pvc4_hcl3_budget.json`，原始索引 2；共 7 步。
游离苯碳映射 `[3, 4, 5, 6, 7, 8]`；HCl 累计生成 3，净存在 3，累计消耗 0；吸光 0 次。
氯的最终去向：`{"HCl": [12, 13, 14], "Cl_radical": [], "organic_or_other": [11, 15]}`。
终态所有组分（含苯、两侧残链和 HCl）：$$F_{1}^{(p_{4})}{-}CH_{2}^{\bullet} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{2})}{-}CH^{\bullet}{-}F_{3}^{(p_{3})}$$
有限模型下的全部有机残链（保留碳/氯映射）：`["[CH2:1]([CH2:2])[Cl:11]", "[CH:9]([CH3:10])[Cl:15]"]`。
残链中的自由基中心：`[{"element": "C", "map": 2, "unpaired": 1}, {"element": "C", "map": 9, "unpaired": 1}]`。
全部终态相对初始链段的形式 ΔH：+513 kJ/mol。

1. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}CH({-}F_{2}^{(p_{2})}){-}F_{3}^{(p_{3})}\longrightarrow F_{1}^{(p_{1})}{-}CH_{2}^{\bullet} + F_{2}^{(p_{2})}{-}CH^{\bullet}{-}F_{3}^{(p_{3})}$$
   真实键编辑：C8—C9: 1→0。
   形式 ΔH +348 kJ/mol；HCl 本步生成 0、累计生成 0、净存在 0；吸光 0。

2. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{4})}{-}CH_{2}{-}CH({-}F_{4}^{(p_{5})}){-}F_{5}^{(p_{6})}\ \Vert\ F_{4}^{(p_{1})}{-}CH_{2}^{\bullet}\longrightarrow F_{1}^{(p_{4})}{-}CH_{2}^{\bullet} + F_{4}^{(p_{5})}{-}CH^{\bullet}{-}F_{5}^{(p_{6})}\ \Vert\ F_{4}^{(p_{1})}{-}CH_{2}^{\bullet}$$
   真实键编辑：C2—C3: 1→0。
   形式 ΔH +348 kJ/mol；HCl 本步生成 0、累计生成 0、净存在 0；吸光 0。

3. **自由基 β 断裂**（`beta scission`；断键、键级变化）
   $$F_{4}^{(p_{5})}{-}CH^{\bullet}{-}F_{5}^{(p_{6})}\ \Vert\ F_{4}^{(p_{7})}{-}CH({-}Cl){-}CH_{2}^{\bullet}\longrightarrow F_{4}^{(p_{5})}{-}CH^{\bullet}{-}F_{5}^{(p_{6})}\ \Vert\ F_{4}^{(p_{7})}{-}CH{=}CH_{2} + Cl^{\bullet}$$
   真实键编辑：C7—C8: 1→2；C7—Cl14: 1→0。
   形式 ΔH +73 kJ/mol；HCl 本步生成 0、累计生成 0、净存在 0；吸光 0。

4. **自由基受氢歧化**（`disproportionation / radical H acceptor`；断键、成键、键级变化、氢转移）
   $$F_{5}^{(p_{6})}{-}CH^{\bullet}{-}CH_{2}{-}F_{4}^{(p_{8})}\ \Vert\ F_{4}^{(p_{7})}{-}CH{=}CH_{2} + Cl^{\bullet}\longrightarrow F_{5}^{(p_{6})}{-}CH{=}CH{-}F_{4}^{(p_{8})}\ \Vert\ F_{4}^{(p_{7})}{-}CH{=}CH_{2} + HCl$$
   真实键编辑：Cl14—H[本步序号4]: 0→1；C3—C4: 1→2；C4—H[本步序号4]: 1→0。
   形式 ΔH -284 kJ/mol；HCl 本步生成 1、累计生成 1、净存在 1；吸光 0。

5. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{5}^{(p_{6})}{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}CH{=}CH_{2}\longrightarrow F_{5}^{(p_{6})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH_{2} + HCl$$
   真实键编辑：C5—C6: 1→2；C5—Cl13: 1→0；C6—H[本步序号7]: 1→0；H[本步序号7]—Cl13: 0→1。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 2、净存在 2；吸光 0。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。

6. **热 6π 电环化闭环**（`thermal 6pi electrocyclic closure`；成键、键级变化）
   $$F_{5}^{(p_{6})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH_{2}\longrightarrow F_{5}^{(p_{6})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH_{2}\langle e_{1}\rangle$$
   真实键编辑：C3—C4: 2→1；C3—C8: 0→1；C4—C5: 1→2；C5—C6: 2→1；C6—C7: 1→2；C7—C8: 2→1。
   形式 ΔH -82 kJ/mol；HCl 本步生成 0、累计生成 2、净存在 2；吸光 0。
   此处所有键变化属于同一个 6π 协同闭环候选；位点构型和势垒待定。
   依据：[10.1021/jp984710r](https://doi.org/10.1021/jp984710r)、[10.1021/acs.joc.3c02103](https://doi.org/10.1021/acs.joc.3c02103)；Neutral hexatriene models; reactive geometry, E/Z configuration, polymer constraints, transition state and kinetics pending.。

7. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$CH\langle e_{1}\rangle({-}CH{=}CH{-}CH{=}CH{-}CH_{2}\langle e_{1}\rangle){-}Cl\longrightarrow CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl$$
   真实键编辑：C3—Cl12: 1→0；C3—C8: 1→2；Cl12—H[本步序号12]: 0→1；C8—H[本步序号12]: 1→0。
   形式 ΔH +55 kJ/mol；HCl 本步生成 1、累计生成 3、净存在 3；吸光 0。
   平均键能未包含芳香/共轭稳定化修正。
   依据：Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.。
