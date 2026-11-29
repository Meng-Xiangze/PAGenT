# Case 16: Photo-oxidative release of terephthalic acid from poly(ethylene terephthalate)

> Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid (benzene-1,4-dicarboxylic acid). The precursor sequence that leads to the acid must include a Norrish-type cleavage intermediate.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-29 at 08:34 Asia/Shanghai (UTC+8). The archived run is 3e8a686db82d, generated on commit 25ae39a. The figures in mechanism.html were exported from the 5c702eb workbench. One English prompt, no follow-up and no human steering. The run finished in 29 minutes 55 seconds (1795.05 s) after 55 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 8 verified events, of which 5 are elementary reaction steps. The chemical steps are `photo.local_H_atom_abstraction`, then `radical.beta_scission`, then `photo.local_H_atom_abstraction`, then `radical.beta_scission`, then `radical.triplet_O2_H_abstraction`.

7 `verify_step` proposals were rejected. 2 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `draw_chemistry` were not used.
