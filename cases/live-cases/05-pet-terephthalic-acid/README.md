# Case 05: Photo-oxidative release of terephthalic acid from PET

> Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid (benzene-1,4-dicarboxylic acid) from the polymer. Show how light absorption and molecular oxygen contribute to forming the acid. Stop at the step that first releases it, and draw the acid and the polymer fragments produced in that step.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:28 Asia/Shanghai (UTC+8). The archived run is 51905c8e2ddf, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 25 minutes 28 seconds (1527.53 s) after 36 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 14 verified events, of which 7 are elementary reaction steps. The chemical steps are `radical.triplet_O2_H_abstraction`, then `radical.radical_recombination`, then `radical.H_atom_abstraction`, then `radical.sigma_homolysis`, then `radical.H_atom_abstraction`, then `radical.radical_addition_to_pi_bond`, then `radical.beta_scission`.

7 `verify_step` proposals were rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_gap`, `draw_chemistry` were not used.
