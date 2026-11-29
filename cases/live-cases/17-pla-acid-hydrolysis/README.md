# Case 17: Acid-catalyzed hydrolysis of poly(lactic acid) to free lactic acid

> Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases one free lactic acid molecule.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:41 Asia/Shanghai (UTC+8). The archived run is 5ec987661fc3, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 14.56 s after 25 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 8 verified events, of which 8 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `concerted.double_hydrogen_shift`, then `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `concerted.double_hydrogen_shift`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
