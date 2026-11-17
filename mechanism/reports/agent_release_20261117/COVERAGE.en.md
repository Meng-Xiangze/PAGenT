# Results for the 49 current cases

## 基础模型 / Baseline

| Case | Expected | Status | Target hit | Seconds | Stop |
|---|---|---|---|---:|---|
| pe_thermal_alkene | hit | passed | True | 2.266 | path_limit |
| pe_oxygen_hydroperoxide | hit | passed | True | 3.774 | path_limit |
| pp_thermal_alkene | hit | passed | True | 3.405 | path_limit |
| pmma_dark_mma | hit | passed | True | 5.330 | path_limit |
| pmma_light_mma | hit | passed | True | 11.416 | path_limit |
| ps_thermal_styrene | hit | passed | True | 4.776 | path_limit |
| pet_base_terephthalate | hit | passed | True | 0.820 | path_limit |
| pbat_base_chain_carboxylate_AA | hit | passed | True | 1.008 | path_limit |
| pbat_base_chain_carboxylate_AT | hit | passed | True | 1.015 | path_limit |
| pbat_base_chain_carboxylate_TT | hit | passed | True | 1.006 | path_limit |
| pla_acid_lactic_acid | hit | passed | True | 4.671 | path_limit |
| pc_base_phenoxide_fragment | hit | passed | True | 3.569 | path_limit |
| pa6_acid_aminocaproate | hit | passed | True | 7.982 | path_limit |
| pu_acid_carbamic_fragment | hit | passed | True | 4.574 | path_limit |
| pvc_thermal_hcl | hit | passed | True | 0.830 | path_limit |
| ptfe_thermal_tfe | hit | passed | True | 2.196 | path_limit |
| brominated_sidechain_methoxide | hit | passed | True | 1.356 | path_limit |
| pdms_acid_silanol | hit | passed | True | 2.657 | path_limit |
| disulfide_thermal_scission | hit | passed | True | 1.440 | path_limit |
| pps_peroxide_sulfoxide | hit | passed | True | 0.933 | path_limit |
| holdout_pbt_base_terephthalate | hit | passed | True | 0.803 | path_limit |
| holdout_pa66_acid_adipic_acid | hit | passed | True | 10.591 | path_limit |
| holdout_mixed_siloxane_silanol | hit | passed | True | 3.371 | path_limit |
| holdout_shared_crosslink_cycle | hit | passed | True | 1.663 | path_limit |

## 深入、对照与留出 / Deep, controls and holdouts

| Case | Expected | Status | Target hit | Seconds | Stop |
|---|---|---|---|---:|---|
| pb_singlet_ene | hit | passed | True | 3.704 | path_limit |
| pb_triplet_control | no_singlet_rule | passed | True | 9.824 | path_limit |
| ene_no_allylic_H | no_ene_rule | passed | False | 0.540 | frontier_exhausted |
| diene_singlet_cycle | hit | passed | True | 35.042 | path_limit |
| diene_nonconjugated_control | no_diene_rule | passed | False | not recorded | wall_time_budget |
| sulfide_singlet_water | hit | passed | True | 4.426 | path_limit |
| sulfide_singlet_methanol | hit | passed | True | 21.966 | path_limit |
| superoxide_polyester | hit | passed | True | 3.653 | path_limit |
| superoxide_polycarbonate | hit | passed | True | 4.659 | path_limit |
| superoxide_protonation | hit | passed | True | 0.566 | path_limit |
| superoxide_ether_control | no_superoxide_substitution | passed | True | 1.509 | path_limit |
| superoxide_amide_control | no_superoxide_substitution | passed | True | 0.801 | path_limit |
| hydroperoxyl_ester_control | no_superoxide_rule | passed | True | 1.599 | path_limit |
| pb_branched_holdout | hit | passed | True | 5.566 | path_limit |
| sulfide_branched_holdout | hit | passed | True | 30.650 | path_limit |
| carbonate_substituted_holdout | hit | passed | True | 5.429 | path_limit |
| pbat_methanolysis_AA | hit | passed | True | 10.364 | path_limit |
| pbat_methanolysis_AT | hit | passed | True | 8.883 | path_limit |
| pbat_methanolysis_TT | hit | passed | True | 8.387 | path_limit |

## 中间体约束与恢复 / Intermediate constraints and resume

| Case | Expected | Status | Target hit | Seconds | Stop |
|---|---|---|---|---:|---|
| constraints_unordered | hit | passed | True | 9.510 | path_limit |
| constraints_ordered | hit | passed | True | 9.328 | path_limit |
| constraints_reverse_order | not_hit | passed | False | 18.063 | depth_limit |
| constraints_missing_intermediate | not_hit | passed | False | 14.811 | depth_limit |
| constraints_sidebranch_appearance | hit | passed | True | 6.610 | path_limit |
| constraints_sidebranch_dependency | not_hit | passed | False | 20.901 | depth_limit |

