# Case 52: Alkaline hydrolysis of PMMA side-chain esters to methanol

> Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:02 Asia/Shanghai (UTC+8). The archived run is 9a2eefe4f039, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 12 seconds (71.63 s) after 13 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 3 are elementary reaction steps. The chemical steps are `nucleophilic_carbonyl_addition`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

1 `verify_step` proposal was rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
