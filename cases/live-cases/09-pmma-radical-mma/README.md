# Case 09: Thermal backbone cleavage of PMMA and release of MMA

> Consider poly(methyl methacrylate) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that starts with cleavage of the polymer backbone to generate a radical, and then releases free methyl methacrylate. Show where the radical originates and draw the species present immediately after the first methyl methacrylate release.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:24 Asia/Shanghai (UTC+8). The archived run is 2028b5d75d9f, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 52 seconds (112.49 s) after 15 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.beta_scission`.

2 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
