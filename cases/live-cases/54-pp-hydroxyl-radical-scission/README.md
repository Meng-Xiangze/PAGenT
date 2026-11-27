# Case 54: Hydroxyl-radical attack on polypropylene leading to chain scission

> Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. Propose a plausible elementary pathway in which a hydroxyl radical removes a tertiary hydrogen from the backbone and the resulting radical undergoes β-scission that cuts the chain and leaves a C=C double bond at one new chain end. The chain end carrying the C=C double bond must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:04 Asia/Shanghai (UTC+8). The archived run is 197744a66ec1, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 20 seconds (79.77 s) after 10 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.beta_scission`.

1 `submit_mechanism` attempt was rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
