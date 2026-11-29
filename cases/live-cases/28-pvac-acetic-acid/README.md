# Case 28: Thermal release of acetic acid from poly(vinyl acetate)

> Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 20:58 Asia/Shanghai (UTC+8). The archived run is 3fdc61f3ca45, generated on commit 4151263. The figures in mechanism.html were exported from the same tree (4151263). One English prompt, no follow-up and no human steering. The run finished in 1 minute 15 seconds (75.47 s) after 7 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified event, of which 1 is an elementary reaction step. The chemical steps are `concerted.closed-shell_six-center_elimination`.

There were no `verify_step` rejections. 1 `verify_step` call failed an argument check and was retried. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
