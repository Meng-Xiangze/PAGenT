# Case 23: Alkaline hydrolysis of bisphenol-A polycarbonate to a phenoxide terminus

> Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:39 Asia/Shanghai (UTC+8). The archived run is 899022f1be9e, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 18 seconds (138.04 s) after 10 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 2 are elementary reaction steps. The chemical steps are `nucleophilic_carbonyl_addition`, then `carbonyl_forming_elimination`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
