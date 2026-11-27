# Case 30: Norrish type II scission of a polyethylene ketone

> Polyethylene containing an occasional ketone group in the backbone is left in sunlight at ordinary temperature. Propose a plausible elementary pathway by which the chain breaks at that ketone via intramolecular hydrogen abstraction (Norrish type II), giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:44 Asia/Shanghai (UTC+8). The archived run is a3535b182a24, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 3 minutes 3 seconds (183.11 s) after 42 API calls. The model produced the final explanation in the same run, not in a separate rewrite. The engine independently replayed the selected path (`review_paths` / verify_step chain).

The replayed pathway has 7 verified events, of which 4 are elementary reaction steps. The chemical steps are `photo.absorption.carbonyl`, then `photo.local_H_atom_abstraction`, then `radical.beta_scission`, then `concerted.1,3-hydrogen_tautomerization`.

12 `verify_step` proposals were rejected. 1 `verify_step` call failed an argument check and was retried. 1 `submit_mechanism` attempt was rejected before an accepted submission. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_material` were not used.
