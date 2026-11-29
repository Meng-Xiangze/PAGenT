# Case 32: Carboxylic acid from hydroperoxidized polyethylene in humid air

> Polyethylene aging in warm, humid air in the dark; some hydroperoxide groups have already formed on the chain. Propose a plausible elementary pathway that forms a carboxylic acid on or from the chain.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 19:08 Asia/Shanghai (UTC+8). The archived run is b4a0572ee3d8, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 11 minutes 21 seconds (680.90 s) after 43 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 9 verified events, of which 5 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.H_atom_abstraction`, then `concerted.double_hydrogen_shift`, then `radical.radical_addition_to_pi_bond`, then `radical.beta_scission`.

2 `verify_step` proposals were rejected. 3 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_gap`, `draw_chemistry`, `define_material` were not used.
