# Case 15: Photochemical release of methyl methacrylate from poly(methyl methacrylate)

> Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions in which light absorption contributes to the release of a free, neutral methyl methacrylate (MMA) molecule.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:49 Asia/Shanghai (UTC+8). The archived run is f2ff040df58b, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt plus 1 follow-up message(s) in the same conversation; their texts are listed in verified-run.json. The run finished in 5 minutes 8 seconds (308.44 s) after 22 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 6 verified events, of which 3 are elementary reaction steps. The chemical steps are `photo.excited_carbonyl_alpha_cleavage`, then `radical.beta_scission`, then `radical.beta_scission`.

4 `verify_step` proposals were rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_gap`, `draw_chemistry` were not used.
