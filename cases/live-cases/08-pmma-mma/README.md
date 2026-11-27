# Case 08: Thermal release of methyl methacrylate from PMMA

> Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule. Stop at its first release and draw the MMA molecule and the polymer fragment from which it was released.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-23 at 19:37 Asia/Shanghai (UTC+8). The archived run is d689a4c1f46c, generated on commit e9d128e. One English prompt, no follow-up and no human steering. The run finished in 2 minutes 56 seconds (176.19 s) after 14 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.beta_scission`. Two of the events are representation expansions (`polymer.materialize_real_continuation`). The first chemical step is backbone C–C homolysis; the second is β-scission. The second chemical step releases a separate, free, neutral, closed-shell methyl methacrylate molecule (C₅H₈O₂). The report shows the MMA structure and the remaining polymer fragment, drawn with finite continuation cuts. After that step the remaining chain carries one unpaired electron. The pathway uses no photons, and oxygen is not involved.

2 `verify_step` proposals were rejected (`mapped_state_mismatch` and `continuation_required`), and later proposals were accepted. 2 `submit_mechanism` calls were rejected (`returned_event_does_not_match` and `continuation_required`), then accepted on the third attempt. `review_paths` saved the selected path. `draw_chemistry` was used.
