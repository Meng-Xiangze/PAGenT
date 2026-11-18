# Time budget

The first batch recorded 1258.124 s and the revised batch 1272.586 s. From the first start to the end of the revision was 2750.272 s, including the repair and refreeze.

Every input set a 120 s search budget. The kernel checks time at candidate boundaries, so one candidate can cross a checkpoint. The files do not record the exact search-only duration, so `wall_time_budget` only means that boundary check fired.

The table is the interval each driver actually recorded. Baseline replay, export and some initialization can be included. A second intermediate-constraint run is not in the first-round times. A record over 120 s cannot be split into an exact search time.

| Group | Case | Recorded seconds | Stop | What the timer includes |
|---|---|---:|---|---|
| baseline | pe_thermal_alkene | 2.635 | path_limit | search, export and representative-path replay |
| baseline | pe_oxygen_hydroperoxide | 4.414 | path_limit | search, export and representative-path replay |
| baseline | pp_thermal_alkene | 4.193 | path_limit | search, export and representative-path replay |
| baseline | pmma_dark_mma | 6.731 | path_limit | search, export and representative-path replay |
| baseline | pmma_light_mma | 14.593 | path_limit | search, export and representative-path replay |
| baseline | ps_thermal_styrene | 6.054 | path_limit | search, export and representative-path replay |
| baseline | pet_base_terephthalate | 0.921 | path_limit | search, export and representative-path replay |
| baseline | pbat_base_chain_carboxylate_AA | 1.258 | path_limit | search, export and representative-path replay |
| baseline | pbat_base_chain_carboxylate_AT | 1.316 | path_limit | search, export and representative-path replay |
| baseline | pbat_base_chain_carboxylate_TT | 1.221 | path_limit | search, export and representative-path replay |
| baseline | pla_acid_lactic_acid | 6.336 | path_limit | search, export and representative-path replay |
| baseline | pc_base_phenoxide_fragment | 4.757 | path_limit | search, export and representative-path replay |
| baseline | pa6_acid_aminocaproate | 10.716 | path_limit | search, export and representative-path replay |
| baseline | pu_acid_carbamic_fragment | 6.209 | path_limit | search, export and representative-path replay |
| baseline | pvc_thermal_hcl | 1.074 | path_limit | search, export and representative-path replay |
| baseline | ptfe_thermal_tfe | 2.625 | path_limit | search, export and representative-path replay |
| baseline | brominated_sidechain_methoxide | 1.460 | path_limit | search, export and representative-path replay |
| baseline | pdms_acid_silanol | 3.580 | path_limit | search, export and representative-path replay |
| baseline | disulfide_thermal_scission | 1.993 | path_limit | search, export and representative-path replay |
| baseline | pps_peroxide_sulfoxide | 1.064 | path_limit | search, export and representative-path replay |
| baseline | holdout_pbt_base_terephthalate | 0.976 | path_limit | search, export and representative-path replay |
| baseline | holdout_pa66_acid_adipic_acid | 13.378 | path_limit | search, export and representative-path replay |
| baseline | holdout_mixed_siloxane_silanol | 4.157 | path_limit | search, export and representative-path replay |
| baseline | holdout_shared_crosslink_cycle | 2.372 | path_limit | search, export and representative-path replay |
| deep | pb_singlet_ene | 5.022 | path_limit | search, export and full-network replay |
| deep | pb_triplet_control | 13.898 | path_limit | search, export and full-network replay |
| deep | ene_no_allylic_H | 0.756 | frontier_exhausted | search, export and full-network replay |
| deep | diene_singlet_cycle | 46.226 | path_limit | search, export and full-network replay |
| deep | diene_nonconjugated_control | 273.819 | wall_time_budget | search, export and full-network replay |
| deep | sulfide_singlet_water | 6.199 | path_limit | search, export and full-network replay |
| deep | sulfide_singlet_methanol | 25.682 | path_limit | search, export and full-network replay |
| deep | superoxide_polyester | 3.784 | path_limit | search, export and full-network replay |
| deep | superoxide_polycarbonate | 5.039 | path_limit | search, export and full-network replay |
| deep | superoxide_protonation | 0.615 | path_limit | search, export and full-network replay |
| deep | superoxide_ether_control | 1.883 | path_limit | search, export and full-network replay |
| deep | superoxide_amide_control | 0.888 | path_limit | search, export and full-network replay |
| deep | hydroperoxyl_ester_control | 1.683 | path_limit | search, export and full-network replay |
| deep | pb_branched_holdout | 5.956 | path_limit | search, export and full-network replay |
| deep | sulfide_branched_holdout | 31.103 | path_limit | search, export and full-network replay |
| deep | carbonate_substituted_holdout | 5.635 | path_limit | search, export and full-network replay |
| deep | pbat_methanolysis_AA | 10.457 | path_limit | search, export and full-network replay |
| deep | pbat_methanolysis_AT | 10.718 | path_limit | search, export and full-network replay |
| deep | pbat_methanolysis_TT | 9.475 | path_limit | search, export and full-network replay |
| ordinary | pe_thermal_alkene | 8.062 | path_limit | task run, including initialization and export |
| ordinary | pe_oxygen_hydroperoxide | 9.797 | path_limit | task run, including initialization and export |
| ordinary | pp_thermal_alkene | 3.814 | path_limit | task run, including initialization and export |
| ordinary | pmma_dark_mma | 122.454 | wall_time_budget | task run, including initialization and export |
| ordinary | pmma_light_mma | 122.977 | wall_time_budget | task run, including initialization and export |
| ordinary | ps_thermal_styrene | 122.142 | wall_time_budget | task run, including initialization and export |
| ordinary | pet_base_terephthalate | 6.960 | path_limit | task run, including initialization and export |
| ordinary | pbat_base_chain_carboxylate_AA | 4.064 | path_limit | task run, including initialization and export |
| ordinary | pbat_base_chain_carboxylate_AT | 3.912 | path_limit | task run, including initialization and export |
| ordinary | pbat_base_chain_carboxylate_TT | 3.985 | path_limit | task run, including initialization and export |
| ordinary | pla_acid_lactic_acid | 122.288 | wall_time_budget | task run, including initialization and export |
| ordinary | pc_base_phenoxide_fragment | 7.151 | path_limit | task run, including initialization and export |
| ordinary | pa6_acid_aminocaproate | 31.369 | path_limit | task run, including initialization and export |
| ordinary | pu_acid_carbamic_fragment | 121.971 | wall_time_budget | task run, including initialization and export |
| ordinary | pvc_thermal_hcl | 57.306 | path_limit | task run, including initialization and export |
| ordinary | ptfe_thermal_tfe | 121.851 | wall_time_budget | task run, including initialization and export |
| ordinary | brominated_sidechain_methoxide | 96.518 | path_limit | task run, including initialization and export |
| ordinary | pdms_acid_silanol | 3.535 | path_limit | task run, including initialization and export |
| ordinary | disulfide_thermal_scission | 8.806 | path_limit | task run, including initialization and export |
| ordinary | pps_peroxide_sulfoxide | 17.160 | path_limit | task run, including initialization and export |
| ordinary | holdout_pbt_base_terephthalate | 10.915 | path_limit | task run, including initialization and export |
| ordinary | holdout_pa66_acid_adipic_acid | 23.144 | path_limit | task run, including initialization and export |
| ordinary | holdout_mixed_siloxane_silanol | 4.854 | path_limit | task run, including initialization and export |
| ordinary | holdout_shared_crosslink_cycle | 5.123 | path_limit | task run, including initialization and export |
| extra | new_exterior_shared | 1.832 | path_limit | task run, including initialization and export |
| extra | new_exterior_split | 1.484 | path_limit | task run, including initialization and export |
| extra | new_ene_singlet | 1.545 | path_limit | task run, including initialization and export |
| extra | new_ene_triplet | 5.233 | path_limit | task run, including initialization and export |
| extra | new_ester_water_16 | 5.035 | path_limit | task run, including initialization and export |
| extra | new_ester_water_18 | 122.159 | wall_time_budget | task run, including initialization and export |
