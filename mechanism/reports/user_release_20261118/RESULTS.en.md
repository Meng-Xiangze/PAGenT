# Initial frozen chemical study results

[Case design and references](CASE_DESIGN.md) · [Revised regression paths](retest/regression/PATHS.en.md) · [Revised equations](retest/ADDITIONAL_READING.en.md) · [Mapped paths](retest/ADDITIONAL_PATHS.en.md) · [Data and figures](retest/additional_publication/)

The regression uses its historical reference-based acceptor. User-ranked candidates were generated using the ordinary public API and assessed after generation.

## Regression

| Case | Outcome | Seconds | Stop reason |
|---|---|---:|---|
| pe_thermal_alkene | passed | 2.75 | path_limit |
| pe_oxygen_hydroperoxide | passed | 4.31 | path_limit |
| pp_thermal_alkene | passed | 3.68 | path_limit |
| pmma_dark_mma | passed | 6.35 | path_limit |
| pmma_light_mma | passed | 14.41 | path_limit |
| ps_thermal_styrene | passed | 6.12 | path_limit |
| pet_base_terephthalate | passed | 1.01 | path_limit |
| pbat_base_chain_carboxylate_AA | passed | 1.30 | path_limit |
| pbat_base_chain_carboxylate_AT | passed | 1.41 | path_limit |
| pbat_base_chain_carboxylate_TT | passed | 1.31 | path_limit |
| pla_acid_lactic_acid | passed | 5.43 | path_limit |
| pc_base_phenoxide_fragment | passed | 4.18 | path_limit |
| pa6_acid_aminocaproate | passed | 8.78 | path_limit |
| pu_acid_carbamic_fragment | passed | 5.06 | path_limit |
| pvc_thermal_hcl | passed | 0.90 | path_limit |
| ptfe_thermal_tfe | passed | 2.42 | path_limit |
| brominated_sidechain_methoxide | passed | 1.50 | path_limit |
| pdms_acid_silanol | passed | 3.25 | path_limit |
| disulfide_thermal_scission | passed | 1.69 | path_limit |
| pps_peroxide_sulfoxide | passed | 1.21 | path_limit |
| holdout_pbt_base_terephthalate | passed | 1.04 | path_limit |
| holdout_pa66_acid_adipic_acid | passed | 14.54 | path_limit |
| holdout_mixed_siloxane_silanol | passed | 4.59 | path_limit |
| holdout_shared_crosslink_cycle | passed | 2.60 | path_limit |
| pb_singlet_ene | passed | 4.85 | path_limit |
| pb_triplet_control | passed | 12.32 | path_limit |
| ene_no_allylic_H | passed | 0.79 | frontier_exhausted |
| diene_singlet_cycle | passed | 41.74 | path_limit |
| diene_nonconjugated_control | passed | 373.47 | wall_time_budget |
| sulfide_singlet_water | passed | 4.65 | path_limit |
| sulfide_singlet_methanol | passed | 21.64 | path_limit |
| superoxide_polyester | passed | 3.27 | path_limit |
| superoxide_polycarbonate | passed | 4.71 | path_limit |
| superoxide_protonation | passed | 0.55 | path_limit |
| superoxide_ether_control | passed | 1.60 | path_limit |
| superoxide_amide_control | passed | 0.77 | path_limit |
| hydroperoxyl_ester_control | passed | 1.36 | path_limit |
| pb_branched_holdout | passed | 4.52 | path_limit |
| sulfide_branched_holdout | passed | 30.60 | path_limit |
| carbonate_substituted_holdout | passed | 8.30 | path_limit |
| pbat_methanolysis_AA | passed | 18.59 | path_limit |
| pbat_methanolysis_AT | passed | 11.18 | path_limit |
| pbat_methanolysis_TT | passed | 10.28 | path_limit |
| constraints_unordered | passed | 9.96 | path_limit |
| constraints_ordered | passed | 11.15 | path_limit |
| constraints_reverse_order | passed | 41.62 | depth_limit |
| constraints_missing_intermediate | passed | 21.59 | depth_limit |
| constraints_sidebranch_appearance | passed | 8.55 | path_limit |
| constraints_sidebranch_dependency | passed | 26.58 | depth_limit |

## User-ranked candidates

| Case | Paths | First-path criteria | First-path evidence pending | Paths meeting criteria in top three | Stop reason |
|---|---:|---|---|---:|---|
| pe_thermal_alkene | 3 | reference_family_or_condition_not_met | — | 2 | path_limit |
| pe_oxygen_hydroperoxide | 3 | met | — | 3 | path_limit |
| pp_thermal_alkene | 3 | reference_family_or_condition_not_met | — | 1 | path_limit |
| pmma_dark_mma | 2 | met | — | 1 | wall_time_budget |
| pmma_light_mma | 2 | met | — | 1 | wall_time_budget |
| ps_thermal_styrene | — | error | — | — | rdkit.Chem.rdchem.AtomKekulizeException: non-ring atom 1 marked aromatic |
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

23/24 finished; the first candidate met the frozen criteria in 20/24 (20/23 finished); at least one of the first three met them in 23/24 (23/23 finished); 0/23 returned no path. A family-name mismatch requires inspection of actual bond edits; an unknown barrier remains pending.

## Paired cases

| Case | Paths | Stop reason |
|---|---:|---|
| new_ene_singlet | 1 | path_limit |
| new_ene_triplet | 1 | path_limit |
| new_ester_water_16 | 1 | path_limit |
| new_ester_water_18 | 0 | wall_time_budget |
| new_exterior_shared | — | disk_backend.src.polymer_context.PolymerContextError: Provider content differs from the saved context |
| new_exterior_split | — | disk_backend.src.polymer_context.PolymerContextError: Provider content differs from the saved context |

Detailed isotope and exterior-connectivity observations are available as JSON beside the figures. Saved path projections preserve complete coexisting inventories.
