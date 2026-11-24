# Case 17: Acid-catalyzed hydrolysis of poly(lactic acid) to free lactic acid

> Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases one free lactic acid molecule.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 17:19 Asia/Shanghai (UTC+8). The archived run is d2c3017404db, generated on commit 0725489. The figures in mechanism.html were exported from the same tree (0725489). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 54 seconds (174.32 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 11 verified events, of which 11 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `carbonyl_nucleophilic_addition`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `tetrahedral_carbonyl_elimination`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `carbonyl_nucleophilic_addition`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `tetrahedral_carbonyl_elimination`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
