# Case 29: Norrish type II scission of a polyethylene ketone

> Polyethylene containing an occasional ketone group in the backbone is left in sunlight at ordinary temperature. Propose a plausible elementary pathway by which the chain breaks at that ketone via intramolecular hydrogen abstraction (Norrish type II), giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:19 Asia/Shanghai (UTC+8). The archived run is 0447c92a4ae4, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 50 seconds (110.18 s) after 10 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `photo.local_H_atom_abstraction`, then `radical.beta_scission`, then `concerted.1,3-hydrogen_tautomerization`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
