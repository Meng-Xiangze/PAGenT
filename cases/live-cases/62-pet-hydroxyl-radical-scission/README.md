# Case 62: Hydroxyl-radical-initiated oxidative chain scission of PET

> Poly(ethylene terephthalate) (PET, repeating unit *OCCOC(=O)c1ccc(C(=O)*)cc1) is exposed to hydroxyl radicals (HO•) in air. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid or aldehyde chain end on the PET fragments.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 10:53 Asia/Shanghai (UTC+8). The archived run is 34be0c9af4fa, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 8 minutes 42 seconds (522.32 s) after 37 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.radical_addition_to_pi_bond`, then `radical.beta_scission`.

8 `verify_step` proposals were rejected. 3 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
