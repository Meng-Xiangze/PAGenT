# Case 40: Acetic-acid cleavage of a nylon-6 amide in moist air

> A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond, giving a carboxylic-acid end and an amino or ammonium end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-28 at 18:26 Asia/Shanghai (UTC+8). The archived run is b7b705ffc424, generated on commit 3a276a7. The figures in mechanism.html were exported from the 5c702eb workbench. One English prompt, no follow-up and no human steering. The run finished in 4 minutes 28 seconds (267.82 s) after 20 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 6 verified events, of which 6 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
