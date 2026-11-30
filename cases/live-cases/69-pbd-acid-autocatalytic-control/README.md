# Case 69: Acid-autocatalytic degradation of 1,4-polybutadiene

> 1,4-Polybutadiene (repeating unit *CC=CC*, the same 1,4-PBD repeat used in published PAGenT polybutadiene cases) is in contact with a trace of acetic acid or hydrogen chloride, in the dark, under anaerobic conditions, at mild temperature. Propose a plausible elementary pathway for acid-autocatalytic chain scission or acid-catalyzed cross-infection degradation of the polybutadiene backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:38 Asia/Shanghai (UTC+8). The archived run is 395fcd2d2ce0, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 9 minutes 42 seconds (582.19 s) after 24 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 7 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.H_atom_abstraction`.

3 `verify_step` proposals were rejected. 1 `submit_mechanism` attempt was rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
