# Revised chemical study results

[Case design and references](../CASE_DESIGN.md) · [Revised regression paths](regression/PATHS.en.md) · [Revised equations](ADDITIONAL_READING.en.md) · [Mapped paths](ADDITIONAL_PATHS.en.md) · [Data and figures](additional_publication/)

The regression uses its historical reference-based acceptor. User-ranked candidates were generated using the ordinary public API and assessed after generation.

## Regression

| Case | Outcome | Seconds | Stop reason |
|---|---|---:|---|
| pe_thermal_alkene | passed | 2.63 | path_limit |
| pe_oxygen_hydroperoxide | passed | 4.41 | path_limit |
| pp_thermal_alkene | passed | 4.19 | path_limit |
| pmma_dark_mma | passed | 6.73 | path_limit |
| pmma_light_mma | passed | 14.59 | path_limit |
| ps_thermal_styrene | passed | 6.05 | path_limit |
| pet_base_terephthalate | passed | 0.92 | path_limit |
| pbat_base_chain_carboxylate_AA | passed | 1.26 | path_limit |
| pbat_base_chain_carboxylate_AT | passed | 1.32 | path_limit |
| pbat_base_chain_carboxylate_TT | passed | 1.22 | path_limit |
| pla_acid_lactic_acid | passed | 6.34 | path_limit |
| pc_base_phenoxide_fragment | passed | 4.76 | path_limit |
| pa6_acid_aminocaproate | passed | 10.72 | path_limit |
| pu_acid_carbamic_fragment | passed | 6.21 | path_limit |
| pvc_thermal_hcl | passed | 1.07 | path_limit |
| ptfe_thermal_tfe | passed | 2.62 | path_limit |
| brominated_sidechain_methoxide | passed | 1.46 | path_limit |
| pdms_acid_silanol | passed | 3.58 | path_limit |
| disulfide_thermal_scission | passed | 1.99 | path_limit |
| pps_peroxide_sulfoxide | passed | 1.06 | path_limit |
| holdout_pbt_base_terephthalate | passed | 0.98 | path_limit |
| holdout_pa66_acid_adipic_acid | passed | 13.38 | path_limit |
| holdout_mixed_siloxane_silanol | passed | 4.16 | path_limit |
| holdout_shared_crosslink_cycle | passed | 2.37 | path_limit |
| pb_singlet_ene | passed | 5.02 | path_limit |
| pb_triplet_control | passed | 13.90 | path_limit |
| ene_no_allylic_H | passed | 0.76 | frontier_exhausted |
| diene_singlet_cycle | passed | 46.23 | path_limit |
| diene_nonconjugated_control | passed | 273.82 | wall_time_budget |
| sulfide_singlet_water | passed | 6.20 | path_limit |
| sulfide_singlet_methanol | passed | 25.68 | path_limit |
| superoxide_polyester | passed | 3.78 | path_limit |
| superoxide_polycarbonate | passed | 5.04 | path_limit |
| superoxide_protonation | passed | 0.61 | path_limit |
| superoxide_ether_control | passed | 1.88 | path_limit |
| superoxide_amide_control | passed | 0.89 | path_limit |
| hydroperoxyl_ester_control | passed | 1.68 | path_limit |
| pb_branched_holdout | passed | 5.96 | path_limit |
| sulfide_branched_holdout | passed | 31.10 | path_limit |
| carbonate_substituted_holdout | passed | 5.63 | path_limit |
| pbat_methanolysis_AA | passed | 10.46 | path_limit |
| pbat_methanolysis_AT | passed | 10.72 | path_limit |
| pbat_methanolysis_TT | passed | 9.47 | path_limit |
| constraints_unordered | passed | 11.16 | path_limit |
| constraints_ordered | passed | 10.08 | path_limit |
| constraints_reverse_order | passed | 19.95 | depth_limit |
| constraints_missing_intermediate | passed | 15.87 | depth_limit |
| constraints_sidebranch_appearance | passed | 5.91 | path_limit |
| constraints_sidebranch_dependency | passed | 21.70 | depth_limit |

## User-ranked candidates

| Case | Paths | First-path criteria | First-path evidence pending | Paths meeting criteria in top three | Stop reason |
|---|---:|---|---|---:|---|
| pe_thermal_alkene | 3 | reference_family_or_condition_not_met | — | 2 | path_limit |
| pe_oxygen_hydroperoxide | 3 | met | — | 3 | path_limit |
| pp_thermal_alkene | 3 | reference_family_or_condition_not_met | — | 1 | path_limit |
| pmma_dark_mma | 1 | met | — | 1 | wall_time_budget |
| pmma_light_mma | 2 | met | — | 1 | wall_time_budget |
| ps_thermal_styrene | 2 | met | — | 1 | wall_time_budget |
| pet_base_terephthalate | 3 | met | — | 2 | path_limit |
| pbat_base_chain_carboxylate_AA | 3 | met | — | 1 | path_limit |
| pbat_base_chain_carboxylate_AT | 3 | met | — | 1 | path_limit |
| pbat_base_chain_carboxylate_TT | 3 | met | — | 1 | path_limit |
| pla_acid_lactic_acid | 1 | met | — | 1 | wall_time_budget |
| pc_base_phenoxide_fragment | 3 | met | — | 1 | path_limit |
| pa6_acid_aminocaproate | 3 | met | — | 1 | path_limit |
| pu_acid_carbamic_fragment | 2 | met | — | 1 | wall_time_budget |
| pvc_thermal_hcl | 3 | met | — | 2 | path_limit |
| ptfe_thermal_tfe | 2 | met | — | 1 | wall_time_budget |
| brominated_sidechain_methoxide | 3 | met | — | 3 | path_limit |
| pdms_acid_silanol | 3 | met | multi-bond elementary status pending | 3 | path_limit |
| disulfide_thermal_scission | 3 | required_bond_not_cleaved | — | 1 | path_limit |
| pps_peroxide_sulfoxide | 3 | met | multi-bond elementary status pending | 1 | path_limit |
| holdout_pbt_base_terephthalate | 3 | met | — | 2 | path_limit |
| holdout_pa66_acid_adipic_acid | 3 | met | — | 1 | path_limit |
| holdout_mixed_siloxane_silanol | 3 | met | multi-bond elementary status pending | 3 | path_limit |
| holdout_shared_crosslink_cycle | 3 | met | — | 3 | path_limit |

24/24 finished; the first candidate met the frozen criteria in 21/24 (21/24 finished); at least one of the first three met them in 24/24 (24/24 finished); 0/24 returned no path. A family-name mismatch requires inspection of actual bond edits; an unknown barrier remains pending.

## Paired cases

| Case | Paths | Stop reason |
|---|---:|---|
| new_exterior_shared | 1 | path_limit |
| new_exterior_split | 1 | path_limit |
| new_ene_singlet | 1 | path_limit |
| new_ene_triplet | 1 | path_limit |
| new_ester_water_16 | 1 | path_limit |
| new_ester_water_18 | 0 | wall_time_budget |

Detailed isotope and exterior-connectivity observations are available as JSON beside the figures. Saved path projections preserve complete coexisting inventories.
