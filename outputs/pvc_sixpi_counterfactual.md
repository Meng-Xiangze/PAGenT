# PVC 热解 6π 路径：额外一次 HCl 消除的反事实核查

从原饱和 PVC 起点，删除原路径中 C12/C13–Cl21 处的一次 HCl 消除，其余步骤逐项从当前图由规则重新枚举；氢按同一映射供体/受体匹配等价氢。
这是**有引导的反事实重放**，不是自由搜索结果。无氧、无光，未运行 DFT。

原路径：4 HCl，形式总 ΔH +568 kJ/mol。
删去一次消除后：3 HCl，形式总 ΔH +513 kJ/mol；差值 +55 kJ/mol。
两条都产生同一映射 C6–C11 的游离苯；未消除的 Cl21 保留在右侧残链上。
下述能量比较对象包括苯、所有 HCl 与两侧残链，不是苯的单独生成焓。
原路径两侧残链：`['[CH:12]=[CH:13][CH3:14]', '[CH2:1]([CH2:2][CH:3]([CH2:4][CH:5][Cl:17])[Cl:16])[Cl:15]']`。
反事实两侧残链：`['[CH2:12][CH:13]([CH3:14])[Cl:21]', '[CH2:1]([CH2:2][CH:3]([CH2:4][CH:5][Cl:17])[Cl:16])[Cl:15]']`。
两条路径的链端自由基均位于 C5·、C12·；前述残链以带原子映射的 SMILES 表示。

1. **邻位协同脱 HCl**（`neutral beta-HCl elimination`）
   $$F_{1}^{(p_{1})}{-}CH_{2}{-}CH({-}Cl){-}F_{2}^{(p_{2})}\longrightarrow F_{1}^{(p_{1})}{-}CH{=}CH{-}F_{2}^{(p_{2})} + HCl$$
   实际物理键编辑：C10—H[本步序号24]: 1→0；C10—C11: 1→2；H[本步序号24]—Cl20: 0→1；C11—Cl20: 1→0；形式 ΔH +55 kJ/mol；吸光 0。

2. **邻位协同脱 HCl**（`neutral beta-HCl elimination`）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{3})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{3})} + HCl$$
   实际物理键编辑：C8—H[本步序号19]: 1→0；C8—C9: 1→2；H[本步序号19]—Cl19: 0→1；C9—Cl19: 1→0；形式 ΔH +55 kJ/mol；吸光 0。

3. **邻位协同脱 HCl**（`neutral beta-HCl elimination`）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH({-}Cl){-}CH_{2}{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})} + HCl$$
   实际物理键编辑：C6—H[本步序号14]: 1→0；C6—C7: 1→2；H[本步序号14]—Cl18: 0→1；C7—Cl18: 1→0；形式 ΔH +55 kJ/mol；吸光 0。

4. **热 6π 电环化闭环**（`thermal 6pi electrocyclic closure`）
   $$F_{2}^{(p_{2})}{-}CH{=}CH{-}CH{=}CH{-}CH{=}CH{-}F_{1}^{(p_{4})}\longrightarrow F_{2}^{(p_{2})}{-}CH\langle e_{1}\rangle{-}CH({-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle){-}F_{1}^{(p_{4})}$$
   实际物理键编辑：C6—C7: 2→1；C6—C11: 0→1；C7—C8: 1→2；C8—C9: 2→1；C9—C10: 1→2；C10—C11: 2→1；形式 ΔH -82 kJ/mol；吸光 0。

5. **σ 键均裂**（`sigma homolysis`）
   $$F_{1}^{(p_{4})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH\langle e_{1}\rangle{-}CH_{2}{-}F_{2}^{(p_{5})}\longrightarrow F_{1}^{(p_{4})}{-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle + F_{2}^{(p_{5})}{-}CH_{2}^{\bullet}$$
   实际物理键编辑：C11—C12: 1→0；形式 ΔH +348 kJ/mol；吸光 0。

6. **自由基 β 断裂**（`beta scission`）
   $$F_{1}^{(p_{6})}{-}CH({-}CH\langle e_{1}\rangle{-}CH{=}CH{-}CH{=}CH{-}CH^{\bullet}\langle e_{1}\rangle){-}F_{3}^{(p_{7})}\longrightarrow F_{1}^{(p_{6})}{-}CH^{\bullet}{-}F_{3}^{(p_{7})} + CH\langle e_{1}\rangle{=}CH{-}CH{=}CH{-}CH{=}CH\langle e_{1}\rangle$$
   实际物理键编辑：C5—C6: 1→0；C6—C11: 1→2；形式 ΔH +82 kJ/mol；吸光 0。

A 为活动区，Fᵢ 是原图中的冻结连接部分，pⱼ 是真实跨界键；∥ 表示由冻结部分仍然相连。
键能差不是活化势垒；适用的构象、自旋、芳香与共轭修正需另行验证。
