# Case 27: Release of HCl or a backbone double bond from moist, alkaline PVC

> Consider poly(vinyl chloride) (PVC) in contact with moist, slightly alkaline water in the dark, without added oxidants or light. Water and hydroxide are freely available. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) or leaves a C=C bond on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 20:44 Asia/Shanghai (UTC+8). The archived run is 5ddd25ac186b, generated on commit 4151263. The figures in mechanism.html were exported from the same tree (4151263). One English prompt, no follow-up and no human steering. The run finished in 1 minute 53 seconds (113.09 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 1 is an elementary reaction step. The chemical steps are `beta_elimination_e2`.

1 `verify_step` proposal was rejected. 4 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
