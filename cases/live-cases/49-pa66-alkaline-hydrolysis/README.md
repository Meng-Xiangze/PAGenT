# Case 49: Alkaline hydrolysis of nylon 6,6 to a carboxylate chain end

> Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:00 Asia/Shanghai (UTC+8). The archived run is 8acbe48522aa, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 53 seconds (173.23 s) after 14 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 3 are elementary reaction steps. The chemical steps are `nucleophilic_carbonyl_addition`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
