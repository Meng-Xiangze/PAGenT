# PVC 热解生成苯：规则搜索候选路径

初始物仅是有保护边界的饱和 PVC 局部链段；无光、无外加氧气、无预设必经中间体，也未运行 DFT。
目标为独立中性 C₆H₆ 苯，不把仍连接聚合物的苯环当作生成游离苯。
A 是活动区；Fᵢ 是真实输入图中未展开的冻结连通部分；pⱼ 是真实跨界键。F 和端口不是新增分子或断链。
同一物种内的 ∥ 表示片段仍通过冻结部分相连；成对的 ⟨eₙ⟩ 标记表示同一条真实环闭合键的两个端点。
模型中保留的人工封端氢不可反应；触及冻结边界或共振重绘需要边界时应扩展真实链段后重搜。
Cl 与 C 均带唯一映射；H 未区分同位素身份，映射 0 的氢按等价图记录。
每步 ΔH 为工程平均键能的形式差（kJ/mol），不是活化势垒；芳香稳定化和共轭修正未计算。
展示优先选择没有游离氢原子的路径，并按反应族去重；其余搜索记录仍保留在原始 JSON 中。
展示路径经可回放的整分子依赖裁剪，去掉与目标苯无关的游离旁支；同一长链分子内部的远端反应未必能排除，因此不是严格的原子级因果证明。
自由基、脱氯化氢与协同改键均是规则生成的候选；具体势垒、构型及固相效应待进一步验证。

搜索参数：`{"repeats": 6, "beam": 24, "depth": 12, "budget": 270, "local": 48, "atom_limit": 80, "max_paths": 40, "small_bath_policy": "skip-closed-pairs", "out": "pvc6_benzene_search_v3.json"}`。
已扩展 160 个状态，找到 40 条游离苯候选；展示 3 条，延迟 0 条。
有限束宽与深度没有搜到的过程仍可能存在。

## 路径 1

游离苯碳映射：`[7, 8, 9, 10, 11, 12]`；HCl：3；H₂：0；吸光：0 次。
原始候选第 0 条，共 6 步；展示对应原步号 `[1, 2, 3, 4, 5, 6]`。
氯映射去向：`{"HCl": [18, 19, 20], "Cl_radical": [], "organic_or_other": [15, 16, 17, 21]}`；最终自由基中心：`['C13', 'C6']`。
最终全部组分（含两侧残链及 HCl）：$$F_{1}^{(p_{5})}{-}CH_{2}^{\bullet} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{3})}{-}CH^{\bullet}{-}F_{3}^{(p_{4})}$$
以上全部终态相对初始 PVC 有限窗口的形式总 ΔH：+513 kJ/mol。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{1}^{(p_{1})}{-}CH({-}Cl){-}CH_{2}{-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   实际物理键编辑：C11—C12: 1→2；C11—Cl20: 1→0；C12—H[本步序号29]: 1→0；H[本步序号29]—Cl20: 0→1。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

2. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{1})}{-}CH{=}CH{-}CH({-}F_{2}^{(p_{3})}){-}F_{3}^{(p_{4})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH^{\bullet} + F_{2}^{(p_{3})}{-}CH^{\bullet}{-}F_{3}^{(p_{4})}$$
   实际物理键编辑：C12—C13: 1→0。
   形式 ΔH +348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

3. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{5})}{-}CH_{2}{-}CH({-}F_{4}^{(p_{6})}){-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}\longrightarrow F_{1}^{(p_{5})}{-}CH_{2}^{\bullet} + F_{4}^{(p_{6})}{-}CH^{\bullet}{-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}$$
   实际物理键编辑：C6—C7: 1→0。
   形式 ΔH +348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

4. **自由基复合成键**（`radical recombination`；成键）
   $$F_{4}^{(p_{6})}{-}CH^{\bullet}{-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}\longrightarrow F_{4}^{(p_{1})}{-}CH{=}CH{-}CH({-}F_{4}^{(p_{6})}){-}F_{5}^{(p_{7})}$$
   实际物理键编辑：C7—C12: 0→1。
   形式 ΔH -348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

5. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{4}^{(p_{6})}{-}CH({-}F_{5}^{(p_{7})}){-}CH{=}CH{-}CH_{2}{-}CH({-}Cl){-}F_{4}^{(p_{8})}\longrightarrow F_{4}^{(p_{6})}{-}CH({-}F_{5}^{(p_{7})}){-}CH{=}CH{-}CH{=}CH{-}F_{4}^{(p_{8})} + HCl$$
   实际物理键编辑：C9—Cl19: 1→0；C9—C10: 1→2；Cl19—H[本步序号10]: 0→1；C10—H[本步序号10]: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

6. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$CH\langle e_{1}\rangle({-}CH_{2}{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}Cl\longrightarrow CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl$$
   实际物理键编辑：C7—Cl18: 1→0；C7—C8: 1→2；Cl18—H[本步序号4]: 0→1；C8—H[本步序号4]: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   共轭/芳香修正待定。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

## 路径 2

游离苯碳映射：`[6, 7, 8, 9, 10, 11]`；HCl：4；H₂：0；吸光：0 次。
原始候选第 13 条，共 7 步；展示对应原步号 `[1, 2, 3, 4, 5, 6, 7]`。
氯映射去向：`{"HCl": [18, 19, 20, 21], "Cl_radical": [], "organic_or_other": [15, 16, 17]}`；最终自由基中心：`['C12', 'C5']`。
最终全部组分（含两侧残链及 HCl）：$$F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{2})}{-}CH{=}CH^{\bullet} + HCl$$
以上全部终态相对初始 PVC 有限窗口的形式总 ΔH：+568 kJ/mol。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}CH({-}Cl){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   实际物理键编辑：C12—H[本步序号29]: 1→0；C12—C13: 1→2；H[本步序号29]—Cl21: 0→1；C13—Cl21: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

2. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{3})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{3})} + HCl$$
   实际物理键编辑：C10—H[本步序号24]: 1→0；C10—C11: 1→2；H[本步序号24]—Cl20: 0→1；C11—Cl20: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

3. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})} + HCl$$
   实际物理键编辑：C8—H[本步序号19]: 1→0；C8—C9: 1→2；H[本步序号19]—Cl19: 0→1；C9—Cl19: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

4. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{5})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{5})} + HCl$$
   实际物理键编辑：C6—H[本步序号14]: 1→0；C6—C7: 1→2；H[本步序号14]—Cl18: 0→1；C7—Cl18: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

5. **热 6π 电环化闭环**（`thermal 6pi electrocyclic closure`；成键、键级变化）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{5})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{5})}$$
   实际物理键编辑：C6—C7: 2→1；C6—C11: 0→1；C7—C8: 1→2；C8—C9: 2→1；C9—C10: 1→2；C10—C11: 2→1。
   形式 ΔH -82 kJ/mol；吸光 0；基元依据：model-compound support; local polymer transition state pending。
   来源及适用范围：`{"doi": ["10.1021/jp984710r", "10.1021/acs.joc.3c02103"], "method": "CASSCF potential surfaces and stationary structures for hexatriene/cyclohexadiene electrocyclization.", "reference_scope": "Neutral hexatriene models; reactive geometry, E/Z configuration, polymer constraints, transition state and kinetics pending."}`。

6. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{5})}\longrightarrow F_{1}^{(p_{5})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle + F_{2}^{(p_{2})}{-}CH{=}CH^{\bullet}$$
   实际物理键编辑：C11—C12: 1→0。
   形式 ΔH +348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

7. **自由基 β 断裂**（`beta scission`；断键、键级变化）
   $$F_{1}^{(p_{6})}{-}CH({-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle){-}F_{3}^{(p_{7})}\longrightarrow F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle$$
   实际物理键编辑：C5—C6: 1→0；C6—C11: 1→2。
   形式 ΔH +82 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。
   共轭/芳香修正待定。

## 路径 3

游离苯碳映射：`[7, 8, 9, 10, 11, 12]`；HCl：3；H₂：0；吸光：0 次。
原始候选第 6 条，共 7 步；展示对应原步号 `[1, 2, 3, 4, 5, 6, 7]`。
氯映射去向：`{"HCl": [18, 19, 20], "Cl_radical": [], "organic_or_other": [15, 16, 17, 21]}`；最终自由基中心：`['C13', 'C6']`。
最终全部组分（含两侧残链及 HCl）：$$F_{1}^{(p_{5})}{-}CH_{2}^{\bullet} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl + HCl + HCl + F_{2}^{(p_{3})}{-}CH^{\bullet}{-}F_{3}^{(p_{4})}$$
以上全部终态相对初始 PVC 有限窗口的形式总 ΔH：+513 kJ/mol。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{1}^{(p_{1})}{-}CH({-}Cl){-}CH_{2}{-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   实际物理键编辑：C11—C12: 1→2；C11—Cl20: 1→0；C12—H[本步序号29]: 1→0；H[本步序号29]—Cl20: 0→1。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

2. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{1})}{-}CH{=}CH{-}CH({-}F_{2}^{(p_{3})}){-}F_{3}^{(p_{4})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH^{\bullet} + F_{2}^{(p_{3})}{-}CH^{\bullet}{-}F_{3}^{(p_{4})}$$
   实际物理键编辑：C12—C13: 1→0。
   形式 ΔH +348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

3. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{1}^{(p_{5})}{-}CH_{2}{-}CH({-}F_{4}^{(p_{6})}){-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}\longrightarrow F_{1}^{(p_{5})}{-}CH_{2}^{\bullet} + F_{4}^{(p_{6})}{-}CH^{\bullet}{-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}$$
   实际物理键编辑：C6—C7: 1→0。
   形式 ΔH +348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

4. **自由基复合成键**（`radical recombination`；成键）
   $$F_{4}^{(p_{6})}{-}CH^{\bullet}{-}F_{5}^{(p_{7})}\ \Vert\ F_{4}^{(p_{1})}{-}CH{=}CH^{\bullet}\longrightarrow F_{4}^{(p_{1})}{-}CH{=}CH{-}CH({-}F_{4}^{(p_{6})}){-}F_{5}^{(p_{7})}$$
   实际物理键编辑：C7—C12: 0→1。
   形式 ΔH -348 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

5. **邻位协同脱 HCl**（`neutral beta-HCl elimination`；断键、成键、键级变化、氢转移）
   $$F_{4}^{(p_{6})}{-}CH({-}F_{5}^{(p_{7})}){-}CH{=}CH{-}CH_{2}{-}CH({-}Cl){-}F_{4}^{(p_{8})}\longrightarrow F_{4}^{(p_{6})}{-}CH({-}F_{5}^{(p_{7})}){-}CH{=}CH{-}CH{=}CH{-}F_{4}^{(p_{8})} + HCl$$
   实际物理键编辑：C9—Cl19: 1→0；C9—C10: 1→2；Cl19—H[本步序号10]: 0→1；C10—H[本步序号10]: 1→0。
   形式 ΔH +55 kJ/mol；吸光 0；基元依据：local concerted four-center graph candidate; geometry, surface and barrier pending。
   分子内迁氢候选环大小：[4]；几何与势垒待定。
   来源及适用范围：`{"grade": "pending", "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."}`。

6. **σ 键均裂**（`sigma homolysis`；断键）
   $$F_{4}^{(p_{6})}{-}CH({-}Cl){-}CH{=}CH{-}CH{=}CH{-}F_{4}^{(p_{8})}\longrightarrow F_{4}^{(p_{6})}{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}{-}F_{4}^{(p_{8})} + Cl^{\bullet}$$
   实际物理键编辑：C7—Cl18: 1→0。
   形式 ΔH +339 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。

7. **自由基受氢歧化**（`disproportionation / radical H acceptor`；断键、成键、键级变化、氢转移）
   $$CH\langle e_{1}\rangle{-}CH_{2}{-}CH^{\bullet}{-}CH{=}CH{-}CH\langle e_{1}\rangle + Cl^{\bullet}\longrightarrow CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle + HCl$$
   实际物理键编辑：Cl18—H[本步序号12]: 0→1；C7—C8: 1→2；C8—H[本步序号12]: 1→0。
   形式 ΔH -284 kJ/mol；吸光 0；基元依据：graph-local candidate; stationary point/connection not computed。
   共轭/芳香修正待定。
