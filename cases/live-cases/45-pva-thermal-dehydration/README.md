# Case 45: Thermal dehydration of poly(vinyl alcohol)

> Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 16:26 Asia/Shanghai (UTC+8). The archived run is b97de7d5b66a, generated on commit 085322d. The figures in mechanism.html were exported from the same tree (085322d). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 4 seconds (63.90 s) after 6 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified events, of which 1 are elementary reaction steps. The chemical steps are `concerted.pi_xy_elimination`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
