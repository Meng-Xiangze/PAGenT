# Case 57: Thermal release of hydrogen fluoride from PVDF

> Poly(vinylidene fluoride) is heated in the dark without oxygen. Propose a plausible elementary pathway that releases a free hydrogen fluoride molecule and leaves a carbon–carbon double bond in the polymer backbone. Free hydrogen fluoride must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 16:24 Asia/Shanghai (UTC+8). The archived run is 3d5b9c21bbc8, generated on commit 085322d. The figures in mechanism.html were exported from the same tree (085322d). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 9 seconds (68.78 s) after 9 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 1 are elementary reaction steps. The chemical steps are `concerted.pi_xy_elimination`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
