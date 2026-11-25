# Case 16: Photo-oxidative release of terephthalic acid from poly(ethylene terephthalate)

> Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid (benzene-1,4-dicarboxylic acid). The precursor sequence that leads to the acid must include a Norrish-type cleavage intermediate.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:02 Asia/Shanghai (UTC+8). The archived run is 6dd3a711045e, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 11 minutes 19 seconds (679.27 s) after 48 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 16 verified events, of which 12 are elementary reaction steps. The chemical steps are `photo.absorption.carbonyl`, then `photo.excited_carbonyl_alpha_cleavage`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`, then `photo.absorption.peroxide`, then `radical.H_atom_abstraction`, then `photo.absorption.carbonyl`, then `photo.excited_carbonyl_alpha_cleavage`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`, then `photo.absorption.peroxide`, then `radical.H_atom_abstraction`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
