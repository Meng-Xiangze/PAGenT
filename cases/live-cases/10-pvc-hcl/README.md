# Case 10: Thermal dehydrochlorination of PVC releasing HCl

> Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 16:25 Asia/Shanghai (UTC+8). The archived run is 6eb0bfbe9ef4, generated on commit 085322d. The figures in mechanism.html were exported from the same tree (085322d). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 21 seconds (141.03 s) after 18 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `concerted.pi_xy_elimination`, then `concerted.pi_xy_elimination`.

2 `verify_step` proposals were rejected. 4 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
