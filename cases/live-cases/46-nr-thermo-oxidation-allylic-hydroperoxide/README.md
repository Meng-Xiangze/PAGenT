# Case 46: Thermo-oxidative formation of an allylic hydroperoxide on natural rubber

> Natural rubber, cis-1,4-polyisoprene, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that starts by removing an allylic hydrogen from a backbone CH2 group and forms an allylic hydroperoxide group (C–OOH) on the chain. The hydroperoxide must still be on the polyisoprene chain at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 13:59 Asia/Shanghai (UTC+8). The archived run is c715f86fc340, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 58 seconds (117.53 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.triplet_O2_H_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
