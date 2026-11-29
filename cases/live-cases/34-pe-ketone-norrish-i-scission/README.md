# Case 34: Norrish type I scission of a polyethylene ketone

> Consider polyethylene that already contains a ketone group in the backbone, exposed to sunlight. Light is freely available. Propose a plausible elementary pathway that cleaves the polymer chain at that ketone, leaving a chain-end acyl radical or aldehyde on one fragment and an alkyl radical end on the other.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:20 Asia/Shanghai (UTC+8). The archived run is d5e255de4e6f, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 44 seconds (103.53 s) after 11 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 1 are elementary reaction steps. The chemical steps are `photo.excited_carbonyl_alpha_cleavage`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
