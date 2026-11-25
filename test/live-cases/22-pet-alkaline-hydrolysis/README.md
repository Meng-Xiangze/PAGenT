# Case 22: Alkaline hydrolysis of poly(ethylene terephthalate) to free terephthalate

> Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:24 Asia/Shanghai (UTC+8). The archived run is 10028d9c174a, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 29 seconds (149.32 s) after 21 API calls. The model produced the final explanation in the same run, not in a separate rewrite. The engine independently replayed the selected path (`review_paths` / verify_step chain).

The replayed pathway has 7 verified events, of which 6 are elementary reaction steps. The chemical steps are `nucleophilic_carbonyl_addition`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`.

There were no `verify_step` rejections. 3 `verify_step` calls failed an argument check and were retried. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context` were not used.
