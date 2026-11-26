# Case 42: Acid-catalyzed release of formaldehyde from a polyoxymethylene hemiacetal end

> A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and some moisture. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:47 Asia/Shanghai (UTC+8). The archived run is a02888e08174, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 51 seconds (171.39 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

2 `verify_step` proposals were rejected. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_material` were not used.
