# 初始冻结版化学案例结果

[案例设计与文献](CASE_DESIGN.zh.md) · [修订版回归逐步路径](retest/regression/PATHS.zh.md) · [修订版文字机理](retest/ADDITIONAL_READING.zh.md) · [原子映射方程](retest/ADDITIONAL_PATHS.zh.md) · [机器结果与图形](retest/additional_publication/)

回归组使用原有参考条件筛选。默认排序组使用普通公开接口生成候选，完成后再做同样的图结构和条件评价。

## 原有 49 项回归

| 案例 | 结果 | 秒 | 停止原因 |
|---|---|---:|---|
| pe_thermal_alkene | 通过 | 2.75 | path_limit |
| pe_oxygen_hydroperoxide | 通过 | 4.31 | path_limit |
| pp_thermal_alkene | 通过 | 3.68 | path_limit |
| pmma_dark_mma | 通过 | 6.35 | path_limit |
| pmma_light_mma | 通过 | 14.41 | path_limit |
| ps_thermal_styrene | 通过 | 6.12 | path_limit |
| pet_base_terephthalate | 通过 | 1.01 | path_limit |
| pbat_base_chain_carboxylate_AA | 通过 | 1.30 | path_limit |
| pbat_base_chain_carboxylate_AT | 通过 | 1.41 | path_limit |
| pbat_base_chain_carboxylate_TT | 通过 | 1.31 | path_limit |
| pla_acid_lactic_acid | 通过 | 5.43 | path_limit |
| pc_base_phenoxide_fragment | 通过 | 4.18 | path_limit |
| pa6_acid_aminocaproate | 通过 | 8.78 | path_limit |
| pu_acid_carbamic_fragment | 通过 | 5.06 | path_limit |
| pvc_thermal_hcl | 通过 | 0.90 | path_limit |
| ptfe_thermal_tfe | 通过 | 2.42 | path_limit |
| brominated_sidechain_methoxide | 通过 | 1.50 | path_limit |
| pdms_acid_silanol | 通过 | 3.25 | path_limit |
| disulfide_thermal_scission | 通过 | 1.69 | path_limit |
| pps_peroxide_sulfoxide | 通过 | 1.21 | path_limit |
| holdout_pbt_base_terephthalate | 通过 | 1.04 | path_limit |
| holdout_pa66_acid_adipic_acid | 通过 | 14.54 | path_limit |
| holdout_mixed_siloxane_silanol | 通过 | 4.59 | path_limit |
| holdout_shared_crosslink_cycle | 通过 | 2.60 | path_limit |
| pb_singlet_ene | 通过 | 4.85 | path_limit |
| pb_triplet_control | 通过 | 12.32 | path_limit |
| ene_no_allylic_H | 通过 | 0.79 | frontier_exhausted |
| diene_singlet_cycle | 通过 | 41.74 | path_limit |
| diene_nonconjugated_control | 通过 | 373.47 | wall_time_budget |
| sulfide_singlet_water | 通过 | 4.65 | path_limit |
| sulfide_singlet_methanol | 通过 | 21.64 | path_limit |
| superoxide_polyester | 通过 | 3.27 | path_limit |
| superoxide_polycarbonate | 通过 | 4.71 | path_limit |
| superoxide_protonation | 通过 | 0.55 | path_limit |
| superoxide_ether_control | 通过 | 1.60 | path_limit |
| superoxide_amide_control | 通过 | 0.77 | path_limit |
| hydroperoxyl_ester_control | 通过 | 1.36 | path_limit |
| pb_branched_holdout | 通过 | 4.52 | path_limit |
| sulfide_branched_holdout | 通过 | 30.60 | path_limit |
| carbonate_substituted_holdout | 通过 | 8.30 | path_limit |
| pbat_methanolysis_AA | 通过 | 18.59 | path_limit |
| pbat_methanolysis_AT | 通过 | 11.18 | path_limit |
| pbat_methanolysis_TT | 通过 | 10.28 | path_limit |
| constraints_unordered | 通过 | 9.96 | path_limit |
| constraints_ordered | 通过 | 11.15 | path_limit |
| constraints_reverse_order | 通过 | 41.62 | depth_limit |
| constraints_missing_intermediate | 通过 | 21.59 | depth_limit |
| constraints_sidebranch_appearance | 通过 | 8.55 | path_limit |
| constraints_sidebranch_dependency | 通过 | 26.58 | depth_limit |

统计：passed 49。

非共轭二烯对照如因时间停止，结论限于已保存网络。水和甲醇有无进入真实改键，需要查看路径的条件参与记录。

## 默认排序的 24 个输入

下表的“符合”表示通过预先固定的回放、参考反应族和相关净变化检查。反应族名称不符须核对实际改键；没有能垒数据的步骤保留待定。具体审阅见[逐步审阅](REVIEW.zh.md)。

| 案例 | 路径数 | 首条筛查 | 首条证据待审 | 前三条中符合数 | 停止原因 |
|---|---:|---|---|---:|---|
| pe_thermal_alkene | 3 | 参考反应族或条件未满足 | — | 2 | path_limit |
| pe_oxygen_hydroperoxide | 3 | 符合 | — | 3 | path_limit |
| pp_thermal_alkene | 3 | 参考反应族或条件未满足 | — | 1 | path_limit |
| pmma_dark_mma | 2 | 符合 | — | 1 | wall_time_budget |
| pmma_light_mma | 2 | 符合 | — | 1 | wall_time_budget |
| ps_thermal_styrene | — | error | — | — | rdkit.Chem.rdchem.AtomKekulizeException: non-ring atom 1 marked aromatic |
| pet_base_terephthalate | 3 | 符合 | — | 2 | path_limit |
| pbat_base_chain_carboxylate_AA | 3 | 符合 | — | 1 | path_limit |
| pbat_base_chain_carboxylate_AT | 3 | 符合 | — | 1 | path_limit |
| pbat_base_chain_carboxylate_TT | 3 | 符合 | — | 1 | path_limit |
| pla_acid_lactic_acid | 1 | 符合 | — | 1 | wall_time_budget |
| pc_base_phenoxide_fragment | 3 | 符合 | — | 1 | path_limit |
| pa6_acid_aminocaproate | 3 | 符合 | — | 1 | path_limit |
| pu_acid_carbamic_fragment | 2 | 符合 | — | 1 | wall_time_budget |
| pvc_thermal_hcl | 3 | 符合 | — | 2 | path_limit |
| ptfe_thermal_tfe | 2 | 符合 | — | 1 | wall_time_budget |
| brominated_sidechain_methoxide | 3 | 符合 | — | 3 | path_limit |
| pdms_acid_silanol | 3 | 符合 | 多键步骤的基元性待审 | 3 | path_limit |
| disulfide_thermal_scission | 3 | 所要求的键未断裂 | — | 1 | path_limit |
| pps_peroxide_sulfoxide | 3 | 符合 | 多键步骤的基元性待审 | 1 | path_limit |
| holdout_pbt_base_terephthalate | 3 | 符合 | — | 2 | path_limit |
| holdout_pa66_acid_adipic_acid | 3 | 符合 | — | 1 | path_limit |
| holdout_mixed_siloxane_silanol | 3 | 符合 | 多键步骤的基元性待审 | 3 | path_limit |
| holdout_shared_crosslink_cycle | 3 | 符合 | — | 3 | path_limit |

实际完成 23/24；首条通过固定筛查 20/24（完成项中 20/23），前三条至少一条通过 23/24（完成项中 23/23），无路径 0/23。

## 六个新增成对输入

| 案例 | 保存的路径 | 补充观察 | 停止原因 |
|---|---:|---|---|
| new_ene_singlet | 1 | 含目标反应族的候选数 1 | path_limit |
| new_ene_triplet | 1 | 禁用单线态规则事件数 0 | path_limit |
| new_ester_water_16 | 1 | 原始水氧连接聚合物碳的路径数 0 | path_limit |
| new_ester_water_18 | 0 | 未命中，无法观察产物中的水氧 | wall_time_budget |
| new_exterior_shared | — | error | disk_backend.src.polymer_context.PolymerContextError: Provider content differs from the saved context |
| new_exterior_split | — | error | disk_backend.src.polymer_context.PolymerContextError: Provider content differs from the saved context |

原始完整网络与检查点保留在运行目录，本仓库交付包含完整共存物料的可回放路径投影。
