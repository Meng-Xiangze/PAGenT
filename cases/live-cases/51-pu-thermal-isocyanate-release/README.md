# Case 51: Thermal dissociation of a polyurethane linkage to isocyanate and alcohol ends

> A linear polyurethane made from an aliphatic diisocyanate and an aliphatic diol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end. Both chain ends must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:01 Asia/Shanghai (UTC+8). The archived run is 2de30cb76687, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 41 seconds (160.71 s) after 10 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.radical_disproportionation`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
