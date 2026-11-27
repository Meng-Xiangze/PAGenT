# Case 35: Norrish type I scission of a polyethylene ketone

> Consider polyethylene that already contains a ketone group in the backbone, exposed to sunlight. Light is freely available. Propose a plausible elementary pathway that cleaves the polymer chain at that ketone, leaving a chain-end acyl radical or aldehyde on one fragment and an alkyl radical end on the other.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 21:31 Asia/Shanghai (UTC+8). The archived run is f59c69a8e93e, generated on commit 4151263. The figures in mechanism.html were exported from the same tree (4151263). One English prompt, no follow-up and no human steering. The run finished in 1 minute 33 seconds (92.61 s) after 9 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 2 are elementary reaction steps. The chemical steps are `photo.absorption.carbonyl`, then `photo.excited_carbonyl_alpha_cleavage`.

There were no `verify_step` rejections. 1 `verify_step` call failed an argument check and was retried. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context` were not used.
