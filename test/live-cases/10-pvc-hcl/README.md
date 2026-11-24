# Case 10: Thermal dehydrochlorination of PVC releasing HCl

> Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 18:43 Asia/Shanghai (UTC+8). The archived run is 1e9d7eab32a6, generated on commit 4151263. The figures in mechanism.html were exported from the same tree (4151263). One English prompt, no follow-up and no human steering. The run finished in 47 seconds (46.71 s) after 8 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 1 are elementary reaction steps. The chemical steps are `concerted.neutral_beta-HCl_elimination`.

There were no `verify_step` rejections. 1 `verify_step` call failed an argument check and was retried. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
