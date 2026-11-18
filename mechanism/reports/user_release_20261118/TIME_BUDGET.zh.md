# 时间预算核对

初版批次记录 1258.124 秒，修订版批次记录 1272.586 秒。从首次启动到修订版结束共 2750.272 秒，包含修复与重新冻结的间隔。

所有输入设置的搜索预算为 120 秒。内核在候选组合和候选边界检查时间，单次候选生成可跨过检查点。结果没有单独记录搜索开始到停止的精确耗时，故停止原因为 `wall_time_budget` 只能说明触发了该边界检查。

下表是各驱动实际记录的计时范围。基准中的完整回放、结果导出，以及部分案例的初始化均可能包含在此数值中。中间体续搜测试另有第二次运行，未计入表内首轮计时。超过 120 秒的记录不能拆算出准确搜索时间。

| 组 | 案例 | 记录秒数 | 停止原因 | 计时范围 |
|---|---|---:|---|---|
| baseline | pe_thermal_alkene | 2.635 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pe_oxygen_hydroperoxide | 4.414 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pp_thermal_alkene | 4.193 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pmma_dark_mma | 6.731 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pmma_light_mma | 14.593 | path_limit | 搜索、导出与代表路径回放 |
| baseline | ps_thermal_styrene | 6.054 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pet_base_terephthalate | 0.921 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pbat_base_chain_carboxylate_AA | 1.258 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pbat_base_chain_carboxylate_AT | 1.316 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pbat_base_chain_carboxylate_TT | 1.221 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pla_acid_lactic_acid | 6.336 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pc_base_phenoxide_fragment | 4.757 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pa6_acid_aminocaproate | 10.716 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pu_acid_carbamic_fragment | 6.209 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pvc_thermal_hcl | 1.074 | path_limit | 搜索、导出与代表路径回放 |
| baseline | ptfe_thermal_tfe | 2.625 | path_limit | 搜索、导出与代表路径回放 |
| baseline | brominated_sidechain_methoxide | 1.460 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pdms_acid_silanol | 3.580 | path_limit | 搜索、导出与代表路径回放 |
| baseline | disulfide_thermal_scission | 1.993 | path_limit | 搜索、导出与代表路径回放 |
| baseline | pps_peroxide_sulfoxide | 1.064 | path_limit | 搜索、导出与代表路径回放 |
| baseline | holdout_pbt_base_terephthalate | 0.976 | path_limit | 搜索、导出与代表路径回放 |
| baseline | holdout_pa66_acid_adipic_acid | 13.378 | path_limit | 搜索、导出与代表路径回放 |
| baseline | holdout_mixed_siloxane_silanol | 4.157 | path_limit | 搜索、导出与代表路径回放 |
| baseline | holdout_shared_crosslink_cycle | 2.372 | path_limit | 搜索、导出与代表路径回放 |
| deep | pb_singlet_ene | 5.022 | path_limit | 搜索、导出与完整网络回放 |
| deep | pb_triplet_control | 13.898 | path_limit | 搜索、导出与完整网络回放 |
| deep | ene_no_allylic_H | 0.756 | frontier_exhausted | 搜索、导出与完整网络回放 |
| deep | diene_singlet_cycle | 46.226 | path_limit | 搜索、导出与完整网络回放 |
| deep | diene_nonconjugated_control | 273.819 | wall_time_budget | 搜索、导出与完整网络回放 |
| deep | sulfide_singlet_water | 6.199 | path_limit | 搜索、导出与完整网络回放 |
| deep | sulfide_singlet_methanol | 25.682 | path_limit | 搜索、导出与完整网络回放 |
| deep | superoxide_polyester | 3.784 | path_limit | 搜索、导出与完整网络回放 |
| deep | superoxide_polycarbonate | 5.039 | path_limit | 搜索、导出与完整网络回放 |
| deep | superoxide_protonation | 0.615 | path_limit | 搜索、导出与完整网络回放 |
| deep | superoxide_ether_control | 1.883 | path_limit | 搜索、导出与完整网络回放 |
| deep | superoxide_amide_control | 0.888 | path_limit | 搜索、导出与完整网络回放 |
| deep | hydroperoxyl_ester_control | 1.683 | path_limit | 搜索、导出与完整网络回放 |
| deep | pb_branched_holdout | 5.956 | path_limit | 搜索、导出与完整网络回放 |
| deep | sulfide_branched_holdout | 31.103 | path_limit | 搜索、导出与完整网络回放 |
| deep | carbonate_substituted_holdout | 5.635 | path_limit | 搜索、导出与完整网络回放 |
| deep | pbat_methanolysis_AA | 10.457 | path_limit | 搜索、导出与完整网络回放 |
| deep | pbat_methanolysis_AT | 10.718 | path_limit | 搜索、导出与完整网络回放 |
| deep | pbat_methanolysis_TT | 9.475 | path_limit | 搜索、导出与完整网络回放 |
| intermediate_constraints | constraints_unordered | 11.159 | path_limit | 首次运行，续搜另计 |
| intermediate_constraints | constraints_ordered | 10.082 | path_limit | 首次运行，续搜另计 |
| intermediate_constraints | constraints_reverse_order | 19.952 | depth_limit | 首次运行，续搜另计 |
| intermediate_constraints | constraints_missing_intermediate | 15.871 | depth_limit | 首次运行，续搜另计 |
| intermediate_constraints | constraints_sidebranch_appearance | 5.907 | path_limit | 首次运行，续搜另计 |
| intermediate_constraints | constraints_sidebranch_dependency | 21.695 | depth_limit | 首次运行，续搜另计 |
| ordinary | pe_thermal_alkene | 8.062 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pe_oxygen_hydroperoxide | 9.797 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pp_thermal_alkene | 3.814 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pmma_dark_mma | 122.454 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | pmma_light_mma | 122.977 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | ps_thermal_styrene | 122.142 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | pet_base_terephthalate | 6.960 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pbat_base_chain_carboxylate_AA | 4.064 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pbat_base_chain_carboxylate_AT | 3.912 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pbat_base_chain_carboxylate_TT | 3.985 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pla_acid_lactic_acid | 122.288 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | pc_base_phenoxide_fragment | 7.151 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pa6_acid_aminocaproate | 31.369 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pu_acid_carbamic_fragment | 121.971 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | pvc_thermal_hcl | 57.306 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | ptfe_thermal_tfe | 121.851 | wall_time_budget | 任务运行，包含初始化与结果导出 |
| ordinary | brominated_sidechain_methoxide | 96.518 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pdms_acid_silanol | 3.535 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | disulfide_thermal_scission | 8.806 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | pps_peroxide_sulfoxide | 17.160 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | holdout_pbt_base_terephthalate | 10.915 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | holdout_pa66_acid_adipic_acid | 23.144 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | holdout_mixed_siloxane_silanol | 4.854 | path_limit | 任务运行，包含初始化与结果导出 |
| ordinary | holdout_shared_crosslink_cycle | 5.123 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_exterior_shared | 1.832 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_exterior_split | 1.484 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_ene_singlet | 1.545 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_ene_triplet | 5.233 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_ester_water_16 | 5.035 | path_limit | 任务运行，包含初始化与结果导出 |
| extra | new_ester_water_18 | 122.159 | wall_time_budget | 任务运行，包含初始化与结果导出 |

共 8/79 项的已记录区间超过 120 秒。每个具体区间的原始值仍在逐案回执中。
