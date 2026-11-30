# Case 70: UV photolysis of PVC to HCl and a backbone alkene

> Poly(vinyl chloride) (PVC, repeating unit *CC(Cl)*) is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that begins with C–Cl photohomolysis and leads to dehydrochlorination, releasing hydrogen chloride (HCl) and leaving a C=C bond on the PVC backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:38 Asia/Shanghai (UTC+8). The archived run is 850bcebb0e1d, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 34 seconds (93.92 s) after 9 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 1 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
