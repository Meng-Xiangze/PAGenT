# Case 77: Hydroxyl-radical oxidation or scission of PEO

> Poly(ethylene oxide) (PEO, repeating unit *CCO*) is exposed to hydroxyl radicals (HO•) in air. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain or leads to oxidative chain scission with a formate or aldehyde chain end. The new oxidized group or chain end must be on the polymer fragments at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:52 Asia/Shanghai (UTC+8). The archived run is 2d9b0d6c7edf, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 52 seconds (171.84 s) after 11 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 6 verified events, of which 5 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`, then `radical.sigma_homolysis`, then `radical.alkoxy_beta_scission`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
