# Case 76: Acid hydrolysis of POM to free formaldehyde

> Polyoxymethylene (POM, repeating unit *CO*) is placed in aqueous acid (water and hydronium, H3O+) in the dark, under anaerobic conditions. Propose a plausible elementary pathway for acid-catalyzed acetal cleavage and depolymerization that releases a free formaldehyde molecule (CH2O).

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:52 Asia/Shanghai (UTC+8). The archived run is e548ba0bd36d, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 15 seconds (135.45 s) after 21 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 7 verified events, of which 6 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `sp3_nucleophilic_substitution`, then `proton_transfer_hetero`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
