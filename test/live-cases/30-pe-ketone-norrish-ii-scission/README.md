# Case 30: 30-pe-ketone-norrish-ii-scission

> Polyethylene containing an occasional ketone group in the backbone is left in sunlight at ordinary temperature. Propose a plausible elementary pathway by which the chain breaks at that ketone via intramolecular hydrogen abstraction (Norrish type II), giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 23:42 Asia/Shanghai (UTC+8). The archived run is 03362cc334de, generated on commit db8c2b9. The figures in mechanism.html were exported from the same tree (db8c2b9). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 6 seconds (125.97 s) after 15 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 4 are elementary reaction steps. The chemical steps are `photo.absorption.carbonyl`, then `photo.local_H_atom_abstraction`, then `radical.beta_scission`, then `concerted.1,3-hydrogen_tautomerization`.

There were no `verify_step` rejections. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
