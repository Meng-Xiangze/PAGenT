# Case 73: Hydroxyl-radical oxidation or scission of PMMA

> Poly(methyl methacrylate) (PMMA, repeating unit *CC(C)(C(=O)OC)*) is exposed to hydroxyl radicals (HO•) in air. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain or leads to oxidative chain scission with a carbonyl or radical chain end. The new oxidized group or chain end must be on the polymer at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:48 Asia/Shanghai (UTC+8). The archived run is bc3a8789f776, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 3 minutes 49 seconds (228.74 s) after 18 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 7 verified events, of which 5 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`, then `radical.sigma_homolysis`, then `radical.alkoxy_beta_scission`.

4 `verify_step` proposals were rejected. 2 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry`, `define_material` were not used.
