# Case 61: Thermo-oxidative formation of a hydroperoxide on PMMA

> Poly(methyl methacrylate) (PMMA, repeating unit *CC(C)(C(=O)OC)*) undergoes thermo-oxidative aging in air in the dark, with ordinary thermal radical initiation and no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone or on an ester side chain. The hydroperoxide must still be on the polymer at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 10:53 Asia/Shanghai (UTC+8). The archived run is 6f462b8ab277, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 32 seconds (92.09 s) after 13 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It selected the mapped path with `review_paths`, which the engine independently replayed.

The replayed pathway has 6 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.triplet_O2_H_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

2 `verify_step` proposals were rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
