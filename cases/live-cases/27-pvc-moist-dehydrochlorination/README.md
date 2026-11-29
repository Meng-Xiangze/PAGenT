# Case 27: Release of HCl or a backbone double bond from moist, alkaline PVC

> Consider poly(vinyl chloride) (PVC) in contact with moist, slightly alkaline water in the dark, without added oxidants or light. Water and hydroxide are freely available. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) or leaves a C=C bond on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 16:25 Asia/Shanghai (UTC+8). The archived run is 94f60ed9d881, generated on commit 085322d. The figures in mechanism.html were exported from the same tree (085322d). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 59 seconds (119.20 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `beta_elimination_e2`, then `beta_elimination_e2`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
