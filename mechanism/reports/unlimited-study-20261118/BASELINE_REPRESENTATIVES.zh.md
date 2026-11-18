# 已完成的 24 个基础案例：代表路径

本表读取本轮已完成的实际路径；每项展示搜索按冻结评价找到的第一条合格路径。省略号表示真实续链；局部链段目标仍与聚合物连接。元素符号后的数字是原子映射号，断键来自实际事件。中间的续链展开属于表示变化，不算化学步骤。

以下结果均通过各自冻结的端点筛查与路径回放。候选步骤的势垒未在本轮计算，表中另列需要具体审阅的步骤。

| 案例 | 实际化学步骤 | 目标 | 实际断键（原子映射） | 审阅要点 |
| --- | --- | --- | --- | --- |
| [pe_thermal_alkene](baseline-preview/pe_thermal_alkene.result.json.gz) · [判据](baseline-preview/pe_thermal_alkene.assessment.json) | 单键均裂 → 自由基歧化 | 局部链段／端基 | C1–C2, C8–H11 | 无单独审阅标记 |
| [pe_oxygen_hydroperoxide](baseline-preview/pe_oxygen_hydroperoxide.result.json.gz) · [判据](baseline-preview/pe_oxygen_hydroperoxide.assessment.json) | 单键均裂 → 三重态氧捕获 → 氢原子转移 | 局部链段／端基 | C1–C2, C1–H3 | 过氧基所连碳的 α-H 分子内迁移；几何与势垒待核 |
| [pp_thermal_alkene](baseline-preview/pp_thermal_alkene.result.json.gz) · [判据](baseline-preview/pp_thermal_alkene.assessment.json) | 单键均裂 → β 裂解 | 局部链段／端基 | C2–C3, C1–C11 | 断 C–CH₃ 生成甲基自由基；非主链引发 |
| [pmma_dark_mma](baseline-preview/pmma_dark_mma.result.json.gz) · [判据](baseline-preview/pmma_dark_mma.assessment.json) | 单键均裂 → β 裂解 | 游离目标 | C16–C23, C38–C31 | 无单独审阅标记 |
| [pmma_light_mma](baseline-preview/pmma_light_mma.result.json.gz) · [判据](baseline-preview/pmma_light_mma.assessment.json) | 羰基吸光激发 → 激发态羰基 α 断键 → β 裂解 → β 裂解 | 游离目标 | C25–O27, C23–C16, C38–C31 | 光激发与 α 断裂势能面待核 |
| [ps_thermal_styrene](baseline-preview/ps_thermal_styrene.result.json.gz) · [判据](baseline-preview/ps_thermal_styrene.assessment.json) | 单键均裂 → β 裂解 | 游离目标 | C1–C9, C25–C17 | 无单独审阅标记 |
| [pet_base_terephthalate](baseline-preview/pet_base_terephthalate.result.json.gz) · [判据](baseline-preview/pet_base_terephthalate.assessment.json) | 亲核取代 | 局部链段／端基 | C16–O17 | 取代的位阻与势垒待核 |
| [pbat_base_chain_carboxylate_AA](baseline-preview/pbat_base_chain_carboxylate_AA.result.json.gz) · [判据](baseline-preview/pbat_base_chain_carboxylate_AA.assessment.json) | 亲核取代 | 局部链段／端基 | C7–O1 | 取代的位阻与势垒待核 |
| [pbat_base_chain_carboxylate_AT](baseline-preview/pbat_base_chain_carboxylate_AT.result.json.gz) · [判据](baseline-preview/pbat_base_chain_carboxylate_AT.assessment.json) | 亲核取代 | 局部链段／端基 | C7–O1 | 取代的位阻与势垒待核 |
| [pbat_base_chain_carboxylate_TT](baseline-preview/pbat_base_chain_carboxylate_TT.result.json.gz) · [判据](baseline-preview/pbat_base_chain_carboxylate_TT.assessment.json) | 亲核取代 | 局部链段／端基 | C7–O1 | 取代的位阻与势垒待核 |
| [pla_acid_lactic_acid](baseline-preview/pla_acid_lactic_acid.result.json.gz) · [判据](baseline-preview/pla_acid_lactic_acid.assessment.json) | 质子转移 → 亲核取代 → 质子转移 | 局部链段／端基 | O29–H31, O10–C11, O29–H28 | 取代的位阻与势垒待核 |
| [pc_base_phenoxide_fragment](baseline-preview/pc_base_phenoxide_fragment.result.json.gz) · [判据](baseline-preview/pc_base_phenoxide_fragment.assessment.json) | 亲核加成羰基 → 四面体中间体消除 → 质子转移 | 局部链段／端基 | C6–O5, O35–H34 | 无单独审阅标记 |
| [pa6_acid_aminocaproate](baseline-preview/pa6_acid_aminocaproate.result.json.gz) · [判据](baseline-preview/pa6_acid_aminocaproate.assessment.json) | 质子转移 → 亲核加成羰基 → 质子转移 → 四面体中间体消除 → 质子转移 | 局部链段／端基 | O59–H60, O59–H61, C36–N1, O37–H60 | 无单独审阅标记 |
| [pu_acid_carbamic_fragment](baseline-preview/pu_acid_carbamic_fragment.result.json.gz) · [判据](baseline-preview/pu_acid_carbamic_fragment.assessment.json) | 质子转移 → 亲核加成羰基 → 质子转移 → 四面体中间体消除 → 质子转移 | 局部链段／端基 | O30–H32, O30–H31, C26–O25, O27–H32 | 无单独审阅标记 |
| [pvc_thermal_hcl](baseline-preview/pvc_thermal_hcl.result.json.gz) · [判据](baseline-preview/pvc_thermal_hcl.assessment.json) | 中性 β-HCl 消除 | 游离目标 | C1–H4, C2–Cl3 | 四处改键合写净脱 HCl；协同性待核 |
| [ptfe_thermal_tfe](baseline-preview/ptfe_thermal_tfe.result.json.gz) · [判据](baseline-preview/ptfe_thermal_tfe.assessment.json) | 单键均裂 → β 裂解 | 游离目标 | C1–C4, C10–C7 | 无单独审阅标记 |
| [brominated_sidechain_methoxide](baseline-preview/brominated_sidechain_methoxide.result.json.gz) · [判据](baseline-preview/brominated_sidechain_methoxide.assessment.json) | 亲核取代 | 局部链段／端基 | C3–Br4 | 取代的位阻与势垒待核 |
| [pdms_acid_silanol](baseline-preview/pdms_acid_silanol.result.json.gz) · [判据](baseline-preview/pdms_acid_silanol.assessment.json) | 酸促进硅氧键取代 → 质子转移 | 局部链段／端基 | Si1–O5, O12–H13, O16–H15 | Si—O 多处改键合并为候选步骤；协同/异步性与极小值待定 |
| [disulfide_thermal_scission](baseline-preview/disulfide_thermal_scission.result.json.gz) · [判据](baseline-preview/disulfide_thermal_scission.assessment.json) | 单键均裂 | 局部链段／端基 | S10–S11 | 无单独审阅标记 |
| [pps_peroxide_sulfoxide](baseline-preview/pps_peroxide_sulfoxide.result.json.gz) · [判据](baseline-preview/pps_peroxide_sulfoxide.assessment.json) | 过氧化物向硫醚转氧 | 局部链段／端基 | O13–O14, O13–H12 | 过氧化物氧转移的多改键候选；基元性及具体体系势能面待定 |
| [holdout_pbt_base_terephthalate](baseline-preview/holdout_pbt_base_terephthalate.result.json.gz) · [判据](baseline-preview/holdout_pbt_base_terephthalate.assessment.json) | 亲核取代 | 局部链段／端基 | C24–O25 | 取代的位阻与势垒待核 |
| [holdout_pa66_acid_adipic_acid](baseline-preview/holdout_pa66_acid_adipic_acid.result.json.gz) · [判据](baseline-preview/holdout_pa66_acid_adipic_acid.assessment.json) | 质子转移 → 亲核加成羰基 → 质子转移 → 四面体中间体消除 → 质子转移 | 局部链段／端基 | O40–H41, O40–H39, C38–N37, O2–H41 | 无单独审阅标记 |
| [holdout_mixed_siloxane_silanol](baseline-preview/holdout_mixed_siloxane_silanol.result.json.gz) · [判据](baseline-preview/holdout_mixed_siloxane_silanol.assessment.json) | 酸促进硅氧键取代 → 质子转移 | 局部链段／端基 | Si1–O5, O12–H14, O19–H18 | Si—O 多处改键合并为候选步骤；协同/异步性与极小值待定 |
| [holdout_shared_crosslink_cycle](baseline-preview/holdout_shared_crosslink_cycle.result.json.gz) · [判据](baseline-preview/holdout_shared_crosslink_cycle.assessment.json) | 单键均裂 → β 裂解 | 游离目标 | C2–C3, C1–C20 | 无单独审阅标记 |

## PMMA、PBAT 与单线态氧的阅读提示

- PMMA 暗反应先均裂，再由链自由基 β 裂解释放游离 MMA；光路径另见逐步记录中的吸光与后续断键。
- PBAT 的 AA、AT、TT 分列；三者的选中路线均为氢氧根对酯的烷基侧进攻，形成羧酸盐端与醇端。水在库存中，但未进入这一步的化学改键。
- 下方另附本轮聚丁二烯与单线态氧的实际净烯反应，氧气由库存提供，吸光次数为零。

## 逐案方程式

## pe_thermal_alkene

目标：`[#6]=[#6]`；局部链段／端基。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**2．自由基歧化**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pe_thermal_alkene.result.json.gz) · [冻结判据与回放结果](baseline-preview/pe_thermal_alkene.assessment.json)

## pe_oxygen_hydroperoxide

目标：`[#6]-[O]-[O;H1]`；局部链段／端基。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**2．三重态氧捕获**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ {}^{3}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

**3．氢原子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right)\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pe_oxygen_hydroperoxide.result.json.gz) · [冻结判据与回放结果](baseline-preview/pe_oxygen_hydroperoxide.assessment.json)

## pp_thermal_alkene

目标：`[#6]=[#6]`；局部链段／端基。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\cdots \\ {}+ \mathrm{CH}_{3}^{\bullet}\end{gathered}
$$

**2．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pp_thermal_alkene.result.json.gz) · [冻结判据与回放结果](baseline-preview/pp_thermal_alkene.assessment.json)

## pmma_dark_mma

目标：`C=C(C)C(=O)OC`；游离目标。

![本轮实际路径](baseline-preview/pmma_dark_mma.zh.svg)

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**2．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pmma_dark_mma.result.json.gz) · [冻结判据与回放结果](baseline-preview/pmma_dark_mma.assessment.json)

## pmma_light_mma

目标：`C=C(C)C(=O)OC`；游离目标。

![本轮实际路径](baseline-preview/pmma_light_mma.zh.svg)

**1．羰基吸光激发**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ \overset{h\nu}{\downarrow} \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

**2．激发态羰基 α 断键**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

**3．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)=\mathrm{C}=\mathrm{O} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**4．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pmma_light_mma.result.json.gz) · [冻结判据与回放结果](baseline-preview/pmma_light_mma.assessment.json)

## ps_thermal_styrene

目标：`C=Cc1ccccc1`；游离目标。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**2．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{CH}{ - }\allowbreak \mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}\left(:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right)\end{gathered}
$$

[映射结构与完整物料](baseline-preview/ps_thermal_styrene.result.json.gz) · [冻结判据与回放结果](baseline-preview/ps_thermal_styrene.assessment.json)

## pet_base_terephthalate

目标：`[CX3](=[OX1])[O-]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pet_base_terephthalate.result.json.gz) · [冻结判据与回放结果](baseline-preview/pet_base_terephthalate.assessment.json)

## pbat_base_chain_carboxylate_AA

目标：`[CX3](=[OX1])[O-]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pbat_base_chain_carboxylate_AA.result.json.gz) · [冻结判据与回放结果](baseline-preview/pbat_base_chain_carboxylate_AA.assessment.json)

## pbat_base_chain_carboxylate_AT

目标：`[CX3](=[OX1])[O-]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pbat_base_chain_carboxylate_AT.result.json.gz) · [冻结判据与回放结果](baseline-preview/pbat_base_chain_carboxylate_AT.assessment.json)

## pbat_base_chain_carboxylate_TT

目标：`[CX3](=[OX1])[O-]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pbat_base_chain_carboxylate_TT.result.json.gz) · [冻结判据与回放结果](baseline-preview/pbat_base_chain_carboxylate_TT.assessment.json)

## pla_acid_lactic_acid

目标：`[CX3](=[OX1])[O;+0;H1]`；局部链段／端基。

**1．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{OH}_{2}^{+}\right){ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

**3．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}_{2}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pla_acid_lactic_acid.result.json.gz) · [冻结判据与回放结果](baseline-preview/pla_acid_lactic_acid.assessment.json)

## pc_base_phenoxide_fragment

目标：`[O+0H1X2,O-1X1]-[c]`；局部链段／端基。

**1．亲核加成羰基**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

**2．四面体中间体消除**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

**3．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pc_base_phenoxide_fragment.result.json.gz) · [冻结判据与回放结果](baseline-preview/pc_base_phenoxide_fragment.assessment.json)

## pa6_acid_aminocaproate

目标：`[CX3](=[OX1])[O;+0;H1]`；局部链段／端基。

**1．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．亲核加成羰基**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots\end{gathered}
$$

**3．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

**4．四面体中间体消除**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{NH}_{2}\end{gathered}
$$

**5．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{NH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{3}^{+} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pa6_acid_aminocaproate.result.json.gz) · [冻结判据与回放结果](baseline-preview/pa6_acid_aminocaproate.assessment.json)

## pu_acid_carbamic_fragment

目标：`[O;+0;H1]-[CX4;H2]`；局部链段／端基。

**1．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．亲核加成羰基**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots\end{gathered}
$$

**3．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

**4．四面体中间体消除**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

**5．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pu_acid_carbamic_fragment.result.json.gz) · [冻结判据与回放结果](baseline-preview/pu_acid_carbamic_fragment.assessment.json)

## pvc_thermal_hcl

目标：`Cl`；游离目标。

**1．中性 β-HCl 消除**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{Cl}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ \mathrm{ClH}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pvc_thermal_hcl.result.json.gz) · [冻结判据与回放结果](baseline-preview/pvc_thermal_hcl.assessment.json)

## ptfe_thermal_tfe

目标：`C(=C(F)F)(F)F`；游离目标。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right)\end{gathered}
$$

**2．β 裂解**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \mathrm{F}{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)=\mathrm{C}\left(\mathrm{F}\right){ - }\allowbreak \mathrm{F}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/ptfe_thermal_tfe.result.json.gz) · [冻结判据与回放结果](baseline-preview/ptfe_thermal_tfe.assessment.json)

## brominated_sidechain_methoxide

目标：`[#6]-[OX2]-[#6]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{Br}\right){ - }\cdots \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ {}+ \mathrm{Br}^{-}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/brominated_sidechain_methoxide.result.json.gz) · [冻结判据与回放结果](baseline-preview/brominated_sidechain_methoxide.assessment.json)

## pdms_acid_silanol

目标：`[Si]-[O;+0;H1]`；局部链段／端基。

**1．酸促进硅氧键取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{Si}\left(\mathrm{CH}_{3}\right)\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{Si}\left(\mathrm{CH}_{3}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}_{2}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pdms_acid_silanol.result.json.gz) · [冻结判据与回放结果](baseline-preview/pdms_acid_silanol.assessment.json)

## disulfide_thermal_scission

目标：`[S;D1;H0]`；局部链段／端基。

**1．单键均裂**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{S}^{\bullet}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/disulfide_thermal_scission.result.json.gz) · [冻结判据与回放结果](baseline-preview/disulfide_thermal_scission.assessment.json)

## pps_peroxide_sulfoxide

目标：`[S;+0](=[O;+0;H0])`；局部链段／端基。

**1．过氧化物向硫醚转氧**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\cdots \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pps_peroxide_sulfoxide.result.json.gz) · [冻结判据与回放结果](baseline-preview/pps_peroxide_sulfoxide.assessment.json)

## holdout_pbt_base_terephthalate

目标：`[CX3](=[OX1])[O-]`；局部链段／端基。

**1．亲核取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/holdout_pbt_base_terephthalate.result.json.gz) · [冻结判据与回放结果](baseline-preview/holdout_pbt_base_terephthalate.assessment.json)

## holdout_pa66_acid_adipic_acid

目标：`[CX3](=[OX1])[O;+0;H1]`；局部链段／端基。

**1．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．亲核加成羰基**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots\end{gathered}
$$

**3．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

**4．四面体中间体消除**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH}\end{gathered}
$$

**5．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{3}^{+} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/holdout_pa66_acid_adipic_acid.result.json.gz) · [冻结判据与回放结果](baseline-preview/holdout_pa66_acid_adipic_acid.assessment.json)

## holdout_mixed_siloxane_silanol

目标：`[Si]-[O;+0;H1]`；局部链段／端基。

**1．酸促进硅氧键取代**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{Si}\left(\mathrm{CH}_{3}\right)\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{Si}\left(\mathrm{CH}_{3}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

**2．质子转移**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}_{2}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/holdout_mixed_siloxane_silanol.result.json.gz) · [冻结判据与回放结果](baseline-preview/holdout_mixed_siloxane_silanol.assessment.json)

## holdout_shared_crosslink_cycle

目标：`C=C`；游离目标。

**1．单键均裂**

$$
\begin{gathered}\mathrm{CH}_{2}{}^{\langle 1\rangle}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{}^{\langle 1\rangle}\right) \\ \downarrow \\ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

**2．β 裂解**

$$
\begin{gathered}\mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \mathrm{CH}_{2}=\mathrm{CH}_{2} \\ {}+ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

[映射结构与完整物料](baseline-preview/holdout_shared_crosslink_cycle.result.json.gz) · [冻结判据与回放结果](baseline-preview/holdout_shared_crosslink_cycle.assessment.json)

## 聚丁二烯与单线态氧

真实库存提供 `¹O₂`；所选净烯反应未吸光。

**单线态氧烯反应（净过程）**

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right){ - }\cdots\end{gathered}
$$

[映射结构与完整物料](baseline-preview/pb_singlet_ene.result.json.gz) · [冻结判据与回放结果](baseline-preview/pb_singlet_ene.assessment.json)
