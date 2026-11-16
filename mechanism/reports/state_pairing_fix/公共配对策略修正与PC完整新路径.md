# 普通态配对与单分子电荷分离策略：修正与受影响项重跑

本次只改通用状态/事件处理；不按高分子名称分支，不增加预算，不运行DFT，不更新GitHub。

## 公共口径

- 普通态中已通过真实键相邻、价态允许的两个自由基配对并提高键级；可通过相邻成键消除的异号电荷同样归并。
- 复用已有羧酸Lewis共振归并，H始终留在原来的O上。不能归并的单分子异号电荷状态默认拒绝，净电荷不为0也不放行。
- 配对并入原事件的实际净改键，`ordinary_pairing_adjustments`保留原始归并明细，不另造中间体/中和步骤。初始输入或扩窗引入的等价画法归并另存来源元数据，不计反应或光子。
- 激发态保留显式形式双自由基，不应用普通自由基配对；但激发标签不是任意电荷分离的豁免。内部共振表示服务可以查看Lewis画法，不代表可把它注册成普通反应状态。
- CO的必要Lewis表示、独立O2的电子态服务保留。独立离子和离子对不强行连共价键；已有单符号电荷的离子、合理酸碱过程仍允许。
- 已知在外部重新连通的聚合物片段按真实连通组核对，不能靠窗口切分藏起单分子异号电荷。

## 结果

19/19模型在原预算内命中，分别是此前16个带标记模型，以及PMMA暗反应、PE有氧和S—S断裂3个对照。其余未选中的模型本次未重跑，不拼接成当前24/24结论。

代表结构/反应顺序仅PC发生变化，其余18条相同；事件新增的策略/版本元数据不计作新路径。所有代表独立逐步回放并检查实际路径状态。

## PC新路线（每步吸光均为0）

`P_L–Ar_L–O5–C6(=O7)–O39–Ar_R–P_R`为真实碳酸酯连接，两侧P为无限续链。O39及其邻域通过真实扩窗得到，非封端。

1. **真实续链展开**：仅表示操作；能量不适用，无吸光。

2. **OH−进攻羰基**：

```text
P_L–Ar_L–O5–C6(=O7)–O39–Ar_R–P_R + [O35–H34]−
→ P_L–Ar_L–O5–C6(O7−)(O35–H34)–O39–Ar_R–P_R
```

只含一个负电荷的四面体中间体，不再生成`C(O−)(OH2+)`。离子能量待定，不用平均中性键能补零。

3. **四面体消除、断碳酸酯链**：

```text
上述四面体中间体
→ P_L–Ar_L–O5− + HO35–C6(=O7)–O39–Ar_R–P_R
```

O7恢复羰基，C6–O5断开。负电荷位于一个独立酚氧组分，另一组分为中性碳酸单酯酸，没有把正负电荷留在同一分子。能量待定。

4. **两个产物之间的真实质子转移**：

```text
P_L–Ar_L–O5− + HO35–C6(=O7)–O39–Ar_R–P_R
→ P_L–Ar_L–O5–H34 + −O35–C6(=O7)–O39–Ar_R–P_R
```

H34来自初始OH−，最后留在酚端O5；OH−的O35留在碳酸单酯阴离子。原供给水O37/H36/H38不参与这条代表路线，作为旁观物保留。总电荷从初始到终点均为−1。

此步已有定性水相酸碱先验给出有利方向，但具体芳基/高分子酸性仍为外推，不能转换为精确反应能。能量待定。没有额外吸光、电子态弛豫或催化再生步骤。

旧路线的“中性水加成生成同分子O−/OH2+”“同分子保留O−/O+”“两个O−加一个O+”三个产物状态均不再准入。原5个记录（含扩窗）变为4个记录（含扩窗），化学过程为加成、消除、产物间质子转移。

## 没变的疑点

PLA仍先由中性水作烷基侧取代，生成两个独立的羧酸盐/醇氧鎓组分，随后形成羧酸、醇并再生H3O+。这不是单分子内电荷分离，故本次策略不会自动删去。其起始取代的反应性疑点仍保留，不能宣称已经修好。

PMMA光路线的酯C—O光断裂、PVC/Si/S过程的势能面与基元性待定也未因此被确认。本次只解决指定的状态范围和配对口径。

## 文件与复现

`comparison_and_verification.json`含19项状态、路径差异、回放及旧违规结构；`changed_path_atom_tracking.json`含PC各步原子映射、能量、质子去向与证据。`representatives/`为标准格式、保留真实共存物料的紧凑结果；完整检查点在本目录原始运行文件中。

当前公共检查与新策略检查见`tests/`；旧学术审阅快照仍作为历史结果，不以新规则静默续跑旧检查点。

| 模型 | 命中 | 路径变化 | 秒 |
|---|---|---|---:|
| pe_oxygen_hydroperoxide | passed | 无 | 3.31 |
| pmma_dark_mma | passed | 无 | 4.80 |
| pmma_light_mma | passed | 无 | 10.33 |
| pet_base_terephthalate | passed | 无 | 0.67 |
| pbat_base_chain_carboxylate_AA | passed | 无 | 0.92 |
| pbat_base_chain_carboxylate_AT | passed | 无 | 0.94 |
| pbat_base_chain_carboxylate_TT | passed | 无 | 0.92 |
| pla_acid_lactic_acid | passed | 无 | 5.10 |
| pc_base_phenoxide_fragment | passed | PC上述新路线 | 3.32 |
| pa6_acid_aminocaproate | passed | 无 | 7.04 |
| pu_acid_carbamic_fragment | passed | 无 | 4.25 |
| pvc_thermal_hcl | passed | 无 | 0.75 |
| brominated_sidechain_methoxide | passed | 无 | 1.13 |
| pdms_acid_silanol | passed | 无 | 2.36 |
| disulfide_thermal_scission | passed | 无 | 1.26 |
| pps_peroxide_sulfoxide | passed | 无 | 0.78 |
| holdout_pbt_base_terephthalate | passed | 无 | 0.71 |
| holdout_pa66_acid_adipic_acid | passed | 无 | 9.55 |
| holdout_mixed_siloxane_silanol | passed | 无 | 3.04 |

最终核验：55个事件、153个实际路径状态通过；9个软件检查脚本通过（公共检查含18个上下文单元测试）。额外验证了聚合物脱羰产生CO仍可保留必要Lewis表示。旧测试对硝基图的酸性查询改为只调用参考服务，不将其作为未声明例外的普通反应物准入；未新增硝基等例外。具体失败/复测日志保留在tests中。
