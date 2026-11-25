# Case 42: Acid-catalyzed release of formaldehyde from a polyoxymethylene hemiacetal end

> A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and some moisture. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 10:43 Asia/Shanghai (UTC+8). The archived run is 2672d7aab3a8, generated on commit 74453cd. The figures in mechanism.html were exported from the same tree (74453cd). One English prompt, no follow-up and no human steering. The run finished in 5 minutes 55 seconds (354.87 s) after 46 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 2 are elementary reaction steps. The chemical steps are `protonated_acetal_heterolysis`, then `proton_transfer_hetero`.

5 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `catalog`, `inspect_structure`, `search_gap`, `draw_chemistry`, `define_material` were not used.
