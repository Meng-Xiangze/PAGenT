# Case 37: PET ester cleavage led by an existing carboxylic-acid end

> A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester, giving a new carboxylic-acid end and a hydroxyl end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-29 at 10:02 Asia/Shanghai (UTC+8). The archived run is b6ea9d85d6f9, generated on commit 25ae39a. The figures in mechanism.html were exported from the 5c702eb workbench. One English prompt, no follow-up and no human steering. The run finished in 34 minutes 29 seconds (2069.26 s) after 50 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `concerted.pi_xy_addition`, then `concerted.pi_xy_elimination`.

4 `verify_step` proposals were rejected. 4 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry`, `define_material` were not used.
