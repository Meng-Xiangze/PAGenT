# Case 17: Acid-catalyzed hydrolysis of poly(lactic acid) to free lactic acid

> Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases one free lactic acid molecule.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:14 Asia/Shanghai (UTC+8). The archived run is 973d1fe780ef, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 3 minutes 23 seconds (202.59 s) after 27 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 10 verified events, of which 10 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`.

There were no `verify_step` rejections. 1 `verify_step` call failed an argument check and was retried. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
