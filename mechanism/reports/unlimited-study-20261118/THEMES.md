# Themes

The theme assignments come from the original study manifest. Links point to the inputs used for the unlimited run. Related holdouts are listed separately. Theme membership does not add cases to the study denominator.

| Theme | Tasks | Holdout |
| --- | --- | --- |
| 1. Chain initiation, beta-scission and oxygen capture | [pe_thermal_alkene](case_inputs/baseline/pe_thermal_alkene.job.json), [pp_thermal_alkene](case_inputs/baseline/pp_thermal_alkene.job.json), [pe_oxygen_hydroperoxide](case_inputs/baseline/pe_oxygen_hydroperoxide.job.json) | — |
| 2. PMMA release and path constraints | [pmma_dark_mma](case_inputs/baseline/pmma_dark_mma.job.json), [pmma_light_mma](case_inputs/baseline/pmma_light_mma.job.json) and the constraint jobs under `case_inputs/intermediate_constraints/` | — |
| 3. PBAT segments and explicit reagents | PBAT AA, AT and TT baseline jobs and the methanolysis jobs under `case_inputs/deep/` | — |
| 4. Transfer to other linkages and shared networks | PBT, PA66, mixed siloxane and shared-exterior holdouts | — |
| 5. Singlet-oxygen ene reaction | [pb_singlet_ene](case_inputs/deep/pb_singlet_ene.job.json), [pb_triplet_control](case_inputs/deep/pb_triplet_control.job.json), [ene_no_allylic_H](case_inputs/deep/ene_no_allylic_H.job.json) | [pb_branched_holdout](case_inputs/deep/pb_branched_holdout.job.json) |
| 7. Singlet oxygen and a thioether | sulfide water and methanol jobs | [sulfide_branched_holdout](case_inputs/deep/sulfide_branched_holdout.job.json) |
| 8. Superoxide | polyester, polycarbonate, protonation, ether, amide and hydroperoxyl controls | [carbonate_substituted_holdout](case_inputs/deep/carbonate_substituted_holdout.job.json) |
