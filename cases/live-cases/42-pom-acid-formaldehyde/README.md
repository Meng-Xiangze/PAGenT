# Case 42: Acid-catalyzed release of formaldehyde from a polyoxymethylene hemiacetal end

> A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and some moisture. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 19:08 Asia/Shanghai (UTC+8). The archived run is 6c9c0ab2433b, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 16.66 s after 22 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 3 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

1 `verify_step` proposal was rejected. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry`, `define_material` were not used.
