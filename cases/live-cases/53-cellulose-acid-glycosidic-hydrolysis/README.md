# Case 53: Acid hydrolysis of a cellulose glycosidic bond

> Cellulose is in contact with dilute aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end. Both chain ends must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:02 Asia/Shanghai (UTC+8). The archived run is 87e5c6515d0d, generated on commit a170eb0. The figures in mechanism.html were exported from the same tree (a170eb0). One English prompt, no follow-up and no human steering. The run finished in 4 minutes 18 seconds (257.55 s) after 17 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 3 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `sp3_nucleophilic_substitution`, then `proton_transfer_hetero`.

3 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap` were not used.
