# Scenario suite

Stable ids S1–S26. The wording of a question does not change, and an id is not renamed. `cases/scenarios.json` is the file the runner reads. This table is the question list. The archive of live agent runs is `live-cases/`. The runner writes a new run outside the repository unless `--out` is set. S3 is the flagship thermal case: free MMA from PMMA in the dark, without oxygen. S26 is optional and qualitative; it has no fixed target.

| Id | Title | Group | Question | Target | Preset intermediate | Source |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | pe_thermal_alkene | Thermal | PE 在无氧、无光条件下热降解，找一条在主链上生成碳碳双键的路径。 | Chain C=C (chain fragment, not a free molecule) | — | deepseek-cases case 1 |
| S2 | pp_thermal_alkene | Thermal | PP 在无氧、无光条件下热降解，找一条在主链上生成碳碳双键的路径。 | Chain C=C (chain fragment, not a free molecule) | — | deepseek-cases case 3 |
| S3 | pmma_dark_mma | Thermal | PMMA 在无光、无氧条件下热解，找一条生成游离 MMA 单体的路径。 | Free MMA | — | deepseek-cases case 4 |
| S4 | pmma_mma_via_chain_end_radical | Thermal | PMMA 热解，目标产物 MMA，要求路径经过链端自由基（或主链断裂产生的自由基）。请找一条路径。 | Free MMA | Chain-end radical, or a radical from backbone cleavage | scenario list |
| S5 | ps_thermal_styrene | Thermal | PS 在无氧、无光条件下热解，找一条生成游离苯乙烯单体的路径。 | Free styrene | — | deepseek-cases case 6 |
| S6 | pvc_thermal_hcl | Thermal | PVC 在无氧、无光条件下热降解，找一条释放氯化氢并在主链上留下双键的路径。 | Released HCl, and a C=C left on the chain | — | deepseek-cases case 15 |
| S7 | ptfe_thermal_tfe | Thermal | PTFE 在无氧、无光条件下热解，找一条生成游离四氟乙烯的路径。 | Free tetrafluoroethylene | — | deepseek-cases case 15 |
| S8 | disulfide_thermal_scission | Thermal | 一条主链上含二硫键的高分子，在无氧、无光条件下热降解，找一条把 S–S 键断开、生成硫自由基链端的路径。 | Sulfur-radical chain ends | — | deepseek-cases case 20 |
| S9 | pe_thermo_ox_hydroperoxide | Thermo-oxidation | 聚乙烯在空气中热氧老化，找一条在链上生成氢过氧化物（–OOH）的路径。 | Chain hydroperoxide (–OOH) | — | deepseek-cases case 2 |
| S10 | pdms_thermo_ox_small_molecule | Thermo-oxidation | PDMS 热氧老化会降解成什么小分子？帮我找一条路径。 | Free formaldehyde, D3, or D4 | — | scenario list |
| S11 | pmma_light_mma | Photo | PMMA 在光照、无氧条件下，找一条吸收光子后生成游离 MMA 单体的路径。 | Free MMA after photon absorption | — | deepseek-cases case 5 |
| S12 | pet_photo_ox_terephthalic_acid | Photo | PET 在光照和空气中光氧化，生成对苯二甲酸的机理是什么？ | Free terephthalic acid | — | scenario list |
| S13 | pet_photo_ox_via_norrish | Photo | PET 在光照和空气中光氧化，目标是游离对苯二甲酸，要求路径经过 Norrish 型断裂中间体。请找一条路径。 | Free terephthalic acid | Norrish-type cleavage intermediate | scenario list |
| S14 | pla_acid_lactic_acid | Acid | PLA 在酸性水溶液中水解，找一条生成游离乳酸的路径。 | Free lactic acid | — | deepseek-cases case 11 |
| S15 | pla_acid_via_tetrahedral | Acid | PLA 在酸性水溶液中水解，目标是游离乳酸，要求路径经过羰基加成形成的四面体中间体。请找一条路径。 | Free lactic acid | Tetrahedral intermediate from carbonyl addition | scenario list |
| S16 | pa6_acid_amide_cleavage | Acid | 尼龙 6 在酸性水溶液中水解，找一条断开酰胺键、生成羧酸链端和氨基（或铵）链端的路径。 | Carboxylic acid chain end and amino or ammonium chain end | — | deepseek-cases case 13 |
| S17 | pu_acid_hydroxyl_end | Acid | 聚氨酯在酸性水溶液中水解，找一条生成羟基链端的路径。 | Hydroxyl chain end | — | deepseek-cases case 14 |
| S18 | pdms_acid_silanol | Acid | PDMS 在酸性水溶液中水解，找一条断开硅氧键、生成硅醇链端的路径。 | Silanol chain end | — | deepseek-cases case 18 |
| S19 | pla_base_lactate | Base | PLA 在碱性水溶液里水解的机理，目标产物是乳酸或乳酸根，请找一条路径。 | Free lactic acid or lactate | — | scenario list |
| S20 | pla_base_via_bac2 | Base | PLA 在碱性水溶液中水解，目标是游离乳酸或乳酸根，要求路径经过氢氧根对羰基的加成和四面体中间体，而不是单纯的消除反应。请找一条路径。 | Free lactic acid or lactate | Hydroxide addition and a tetrahedral intermediate, not elimination alone | scenario list |
| S21 | pet_base_terephthalate | Base | PET 在碱性水溶液中水解，找一条生成对苯二甲酸根（或对苯二甲酸）的路径。 | Free terephthalate or terephthalic acid | — | deepseek-cases cases 7–10 |
| S22 | pc_base_phenoxide | Base | 双酚 A 型聚碳酸酯在碱性水溶液中水解，找一条生成酚盐（或酚）链端的路径。 | Phenoxide or phenol chain end | — | deepseek-cases case 12 |
| S23 | pbat_base_ester_cleavage | Base | PBAT 在碱性水溶液中水解，找一条断开酯键、生成羧酸根链端和羟基链端的路径。 | Carboxylate chain end and hydroxyl chain end | — | deepseek-cases cases 7–10 |
| S24 | pb_singlet_o2_ene | Other | 聚丁二烯与单线态氧反应，找一条在烯丙位生成氢过氧化物的路径。 | Allylic hydroperoxide on the chain | — | deepseek-cases case 25 |
| S25 | diene_singlet_o2_endoperoxide | Other | 主链上有共轭双烯结构的高分子与单线态氧反应，找一条生成环状内过氧化物的路径。 | Cyclic endoperoxide on the chain | — | deepseek-cases case 28 |
| S26 | pe_sunlight_open | Other | 聚乙烯在阳光下怎么老化？ | Qualitative; no fixed target | — | scenario list |
