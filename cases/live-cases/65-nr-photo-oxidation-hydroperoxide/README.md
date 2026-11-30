# Case 65: Photo-oxidative formation of an allylic hydroperoxide on natural rubber

> Natural rubber, cis-1,4-polyisoprene (repeating unit *CC=C(C)C*), undergoes photo-oxidation under UV light in air. Assume a trace backbone hydroperoxide or a carbonyl chromophore/photosensitizer is already present to start the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 11:15 Asia/Shanghai (UTC+8). The archived run is 9c229d214081, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 3 minutes 39 seconds (219.28 s) after 28 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
