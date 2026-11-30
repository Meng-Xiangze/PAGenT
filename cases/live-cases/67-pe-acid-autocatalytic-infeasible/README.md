# Case 67: Acid-autocatalytic backbone scission of saturated polyethylene

> Saturated polyethylene (PE, repeating unit *CC*) is in contact with a trace of acetic acid or hydrogen chloride, in the dark, under anaerobic conditions, at mild to moderate temperature. Propose a plausible elementary pathway for acid-autocatalytic backbone chain scission of the polyethylene chain.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:38 Asia/Shanghai (UTC+8). The archived run is 1e78fc35f3a8, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 7 minutes 1 seconds (420.98 s) after 25 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 8 verified events, of which 5 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.H_atom_abstraction`, then `radical.acyloxy_decarboxylation`, then `radical.H_atom_abstraction`, then `radical.beta_scission`.

4 `verify_step` proposals were rejected. 2 `submit_mechanism` attempts were rejected. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
