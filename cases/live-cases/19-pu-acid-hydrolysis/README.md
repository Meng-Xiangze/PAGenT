# Case 19: Acid-catalyzed hydrolysis of a polyurethane (PU) urethane linkage to a hydroxyl terminus

> Consider a polyurethane (PU) chain undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage to form a polymer fragment with a hydroxyl terminus.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:18 Asia/Shanghai (UTC+8). The archived run is 93abd06bede8, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 5 minutes 36 seconds (336.11 s) after 25 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 5 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `concerted.double_hydrogen_shift`, then `concerted.double_hydrogen_shift`.

There were no `verify_step` rejections. 2 `verify_step` calls failed an argument check and were retried. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry`, `define_material` were not used.
