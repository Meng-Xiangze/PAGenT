# Case 36: Acetic acid cleaving another acetate group on cellulose acetate

> A cellulose acetate film is stored in moist air. Some acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-29 at 18:48 Asia/Shanghai (UTC+8). The archived run is 2ba7e2f0cdff, generated on commit 5c702eb. The figures in mechanism.html were exported from the same tree (5c702eb). One English prompt, no follow-up and no human steering. The run finished in 4 minutes 48 seconds (287.97 s) after 15 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 6 verified events, of which 6 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

3 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
