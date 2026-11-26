# Case 04: Stepwise thermal release of (S,S)-L-lactide from PLLA

> Consider a hydroxyl-terminated poly(L-lactic acid) (PLLA) chain undergoing thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases a free, neutral (S,S)-L-lactide molecule. Show the structures of the released molecule and the resulting polymer chain end, including their stereochemistry. Resolve the mechanism into elementary steps rather than using an overall transformation.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 14:20 Asia/Shanghai (UTC+8). The archived run is a0beed5f8c12, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 7 minutes 39 seconds (459.42 s) after 67 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 3 are elementary reaction steps. The chemical steps are `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`.

13 `verify_step` proposals were rejected. 4 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap`, `define_material` were not used.
