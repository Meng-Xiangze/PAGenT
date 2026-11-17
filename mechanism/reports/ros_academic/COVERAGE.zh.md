# 本轮典型体系与ROS实际结果

## 24个基础模型

| 模型 | 结果 | 秒 | 停止原因 | 基元性审阅标记 |
|---|---|---:|---|---|
| pe_thermal_alkene | passed | 2.341 | path_limit | — |
| pe_oxygen_hydroperoxide | passed | 3.843 | path_limit | — |
| pp_thermal_alkene | passed | 3.770 | path_limit | — |
| pmma_dark_mma | passed | 6.171 | path_limit | — |
| pmma_light_mma | passed | 12.416 | path_limit | — |
| ps_thermal_styrene | passed | 5.162 | path_limit | — |
| pet_base_terephthalate | passed | 0.803 | path_limit | — |
| pbat_base_chain_carboxylate_AA | passed | 1.079 | path_limit | — |
| pbat_base_chain_carboxylate_AT | passed | 1.103 | path_limit | — |
| pbat_base_chain_carboxylate_TT | passed | 1.066 | path_limit | — |
| pla_acid_lactic_acid | passed | 5.176 | path_limit | — |
| pc_base_phenoxide_fragment | passed | 4.074 | path_limit | — |
| pa6_acid_aminocaproate | passed | 8.681 | path_limit | — |
| pu_acid_carbamic_fragment | passed | 4.906 | path_limit | — |
| pvc_thermal_hcl | passed | 0.936 | path_limit | — |
| ptfe_thermal_tfe | passed | 2.338 | path_limit | — |
| brominated_sidechain_methoxide | passed | 1.365 | path_limit | — |
| pdms_acid_silanol | passed | 2.883 | path_limit | 第2步：Si—O 多处改键合并为候选步骤；协同/异步性与极小值待定 |
| disulfide_thermal_scission | passed | 1.583 | path_limit | — |
| pps_peroxide_sulfoxide | passed | 1.010 | path_limit | 第2步：过氧化物氧转移的多改键候选；基元性及具体体系势能面待定 |
| holdout_pbt_base_terephthalate | passed | 0.937 | path_limit | — |
| holdout_pa66_acid_adipic_acid | passed | 11.761 | path_limit | — |
| holdout_mixed_siloxane_silanol | passed | 3.566 | path_limit | 第2步：Si—O 多处改键合并为候选步骤；协同/异步性与极小值待定 |
| holdout_shared_crosslink_cycle | passed | 1.803 | path_limit | — |

## 19个深入任务与留出结构

| 任务 | 结果 | 目标命中 | 秒 | 停止原因 |
|---|---|---|---:|---|
| pb_singlet_ene | passed | True | 5.162 | path_limit |
| pb_triplet_control | passed | True | 11.838 | path_limit |
| ene_no_allylic_H | passed | False | 0.554 | frontier_exhausted |
| diene_singlet_cycle | passed | True | 36.928 | path_limit |
| diene_nonconjugated_control | failed | True | 63.923 | path_limit |
| sulfide_singlet_water | passed | True | 4.394 | path_limit |
| sulfide_singlet_methanol | passed | True | 19.813 | path_limit |
| superoxide_polyester | passed | True | 3.021 | path_limit |
| superoxide_polycarbonate | passed | True | 4.157 | path_limit |
| superoxide_protonation | passed | True | 0.507 | path_limit |
| superoxide_ether_control | passed | True | 1.385 | path_limit |
| superoxide_amide_control | passed | True | 0.719 | path_limit |
| hydroperoxyl_ester_control | passed | True | 1.234 | path_limit |
| pb_branched_holdout | passed | True | 5.108 | path_limit |
| sulfide_branched_holdout | passed | True | 29.911 | path_limit |
| carbonate_substituted_holdout | passed | True | 7.029 | path_limit |
| pbat_methanolysis_AA | passed | True | 15.514 | path_limit |
| pbat_methanolysis_AT | passed | True | 13.721 | path_limit |
| pbat_methanolysis_TT | passed | True | 12.707 | path_limit |

## 结果解释

基础模型状态：{'passed': 24}；完整网络核验1468条事件、1583条混合物转换。
深入任务状态：{'passed': 18, 'failed': 1}；留出状态：{'passed': 3}。
部分负对照虽然命中其他产物路径，但未触发所禁止的反应族，故对应规则选择性检查通过。

非共轭二烯负对照：先热脱H₂生成共轭结构，再¹O₂加成、双自由基闭环。初始结构直接规则检查通过；整条搜索的原负对照失败，未改判。

硫醚：两条亚砜代表路线均经具名过硫氧化物向第二个硫转氧；水／醇在这两条选中路径中未参与。显式溶剂加成可执行，完整溶剂参与的下游循环仍缺。

完整质子／原子来源、吸光、能量粗估、映射结构和库存见[逐步路径](PATHS.zh.md)。
每案预算未增加，无DFT。
