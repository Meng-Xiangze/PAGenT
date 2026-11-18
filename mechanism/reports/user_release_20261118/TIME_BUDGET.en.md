# Time-budget audit

The initial batch recorded 1258.124 s, the revised batch 1272.586 s, and the complete interval from first launch to revised completion was 2750.272 s, including the repair and refreeze interval.

Every input sets a 120 s search budget. The engine checks this threshold at candidate and combination boundaries; a candidate-generation call can cross that boundary. The saved results do not contain a separately measured search duration. A wall_time_budget stop identifies the boundary condition rather than an exact elapsed time.

The table records the interval measured by each driver. Initialization, export and replay may be included. The intermediate-constraint resume is a separate run outside its listed first-run duration.

| Suite | Case | Recorded seconds | Stop reason | Measurement scope |
|---|---|---:|---|---|
| baseline | pe_thermal_alkene | 2.635 | path_limit | run_job + representative replay |
| baseline | pe_oxygen_hydroperoxide | 4.414 | path_limit | run_job + representative replay |
| baseline | pp_thermal_alkene | 4.193 | path_limit | run_job + representative replay |
| baseline | pmma_dark_mma | 6.731 | path_limit | run_job + representative replay |
| baseline | pmma_light_mma | 14.593 | path_limit | run_job + representative replay |
| baseline | ps_thermal_styrene | 6.054 | path_limit | run_job + representative replay |
| baseline | pet_base_terephthalate | 0.921 | path_limit | run_job + representative replay |
| baseline | pbat_base_chain_carboxylate_AA | 1.258 | path_limit | run_job + representative replay |
| baseline | pbat_base_chain_carboxylate_AT | 1.316 | path_limit | run_job + representative replay |
| baseline | pbat_base_chain_carboxylate_TT | 1.221 | path_limit | run_job + representative replay |
| baseline | pla_acid_lactic_acid | 6.336 | path_limit | run_job + representative replay |
| baseline | pc_base_phenoxide_fragment | 4.757 | path_limit | run_job + representative replay |
| baseline | pa6_acid_aminocaproate | 10.716 | path_limit | run_job + representative replay |
| baseline | pu_acid_carbamic_fragment | 6.209 | path_limit | run_job + representative replay |
| baseline | pvc_thermal_hcl | 1.074 | path_limit | run_job + representative replay |
| baseline | ptfe_thermal_tfe | 2.625 | path_limit | run_job + representative replay |
| baseline | brominated_sidechain_methoxide | 1.460 | path_limit | run_job + representative replay |
| baseline | pdms_acid_silanol | 3.580 | path_limit | run_job + representative replay |
| baseline | disulfide_thermal_scission | 1.993 | path_limit | run_job + representative replay |
| baseline | pps_peroxide_sulfoxide | 1.064 | path_limit | run_job + representative replay |
| baseline | holdout_pbt_base_terephthalate | 0.976 | path_limit | run_job + representative replay |
| baseline | holdout_pa66_acid_adipic_acid | 13.378 | path_limit | run_job + representative replay |
| baseline | holdout_mixed_siloxane_silanol | 4.157 | path_limit | run_job + representative replay |
| baseline | holdout_shared_crosslink_cycle | 2.372 | path_limit | run_job + representative replay |
| deep | pb_singlet_ene | 5.022 | path_limit | run_job + full network replay |
| deep | pb_triplet_control | 13.898 | path_limit | run_job + full network replay |
| deep | ene_no_allylic_H | 0.756 | frontier_exhausted | run_job + full network replay |
| deep | diene_singlet_cycle | 46.226 | path_limit | run_job + full network replay |
| deep | diene_nonconjugated_control | 273.819 | wall_time_budget | run_job + full network replay |
| deep | sulfide_singlet_water | 6.199 | path_limit | run_job + full network replay |
| deep | sulfide_singlet_methanol | 25.682 | path_limit | run_job + full network replay |
| deep | superoxide_polyester | 3.784 | path_limit | run_job + full network replay |
| deep | superoxide_polycarbonate | 5.039 | path_limit | run_job + full network replay |
| deep | superoxide_protonation | 0.615 | path_limit | run_job + full network replay |
| deep | superoxide_ether_control | 1.883 | path_limit | run_job + full network replay |
| deep | superoxide_amide_control | 0.888 | path_limit | run_job + full network replay |
| deep | hydroperoxyl_ester_control | 1.683 | path_limit | run_job + full network replay |
| deep | pb_branched_holdout | 5.956 | path_limit | run_job + full network replay |
| deep | sulfide_branched_holdout | 31.103 | path_limit | run_job + full network replay |
| deep | carbonate_substituted_holdout | 5.635 | path_limit | run_job + full network replay |
| deep | pbat_methanolysis_AA | 10.457 | path_limit | run_job + full network replay |
| deep | pbat_methanolysis_AT | 10.718 | path_limit | run_job + full network replay |
| deep | pbat_methanolysis_TT | 9.475 | path_limit | run_job + full network replay |
| intermediate_constraints | constraints_unordered | 11.159 | path_limit | first run_task; separate resume check excluded |
| intermediate_constraints | constraints_ordered | 10.082 | path_limit | first run_task; separate resume check excluded |
| intermediate_constraints | constraints_reverse_order | 19.952 | depth_limit | first run_task; separate resume check excluded |
| intermediate_constraints | constraints_missing_intermediate | 15.871 | depth_limit | first run_task; separate resume check excluded |
| intermediate_constraints | constraints_sidebranch_appearance | 5.907 | path_limit | first run_task; separate resume check excluded |
| intermediate_constraints | constraints_sidebranch_dependency | 21.695 | depth_limit | first run_task; separate resume check excluded |
| ordinary | pe_thermal_alkene | 8.062 | path_limit | run_task including initialization and result export |
| ordinary | pe_oxygen_hydroperoxide | 9.797 | path_limit | run_task including initialization and result export |
| ordinary | pp_thermal_alkene | 3.814 | path_limit | run_task including initialization and result export |
| ordinary | pmma_dark_mma | 122.454 | wall_time_budget | run_task including initialization and result export |
| ordinary | pmma_light_mma | 122.977 | wall_time_budget | run_task including initialization and result export |
| ordinary | ps_thermal_styrene | 122.142 | wall_time_budget | run_task including initialization and result export |
| ordinary | pet_base_terephthalate | 6.960 | path_limit | run_task including initialization and result export |
| ordinary | pbat_base_chain_carboxylate_AA | 4.064 | path_limit | run_task including initialization and result export |
| ordinary | pbat_base_chain_carboxylate_AT | 3.912 | path_limit | run_task including initialization and result export |
| ordinary | pbat_base_chain_carboxylate_TT | 3.985 | path_limit | run_task including initialization and result export |
| ordinary | pla_acid_lactic_acid | 122.288 | wall_time_budget | run_task including initialization and result export |
| ordinary | pc_base_phenoxide_fragment | 7.151 | path_limit | run_task including initialization and result export |
| ordinary | pa6_acid_aminocaproate | 31.369 | path_limit | run_task including initialization and result export |
| ordinary | pu_acid_carbamic_fragment | 121.971 | wall_time_budget | run_task including initialization and result export |
| ordinary | pvc_thermal_hcl | 57.306 | path_limit | run_task including initialization and result export |
| ordinary | ptfe_thermal_tfe | 121.851 | wall_time_budget | run_task including initialization and result export |
| ordinary | brominated_sidechain_methoxide | 96.518 | path_limit | run_task including initialization and result export |
| ordinary | pdms_acid_silanol | 3.535 | path_limit | run_task including initialization and result export |
| ordinary | disulfide_thermal_scission | 8.806 | path_limit | run_task including initialization and result export |
| ordinary | pps_peroxide_sulfoxide | 17.160 | path_limit | run_task including initialization and result export |
| ordinary | holdout_pbt_base_terephthalate | 10.915 | path_limit | run_task including initialization and result export |
| ordinary | holdout_pa66_acid_adipic_acid | 23.144 | path_limit | run_task including initialization and result export |
| ordinary | holdout_mixed_siloxane_silanol | 4.854 | path_limit | run_task including initialization and result export |
| ordinary | holdout_shared_crosslink_cycle | 5.123 | path_limit | run_task including initialization and result export |
| extra | new_exterior_shared | 1.832 | path_limit | run_task including initialization and result export |
| extra | new_exterior_split | 1.484 | path_limit | run_task including initialization and result export |
| extra | new_ene_singlet | 1.545 | path_limit | run_task including initialization and result export |
| extra | new_ene_triplet | 5.233 | path_limit | run_task including initialization and result export |
| extra | new_ester_water_16 | 5.035 | path_limit | run_task including initialization and result export |
| extra | new_ester_water_18 | 122.159 | wall_time_budget | run_task including initialization and result export |

The recorded interval exceeds 120 s in 8/79 cases. The exact search portions cannot be recovered from these saved results.
