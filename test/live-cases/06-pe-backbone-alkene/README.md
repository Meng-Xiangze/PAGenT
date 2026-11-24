# Case 06: Thermal formation of a backbone double bond in polyethylene

> Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone. Show the unsaturated polymer fragment and any coproducts formed in the step that creates the double bond.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 17:11 Asia/Shanghai (UTC+8). The archived run is 3fc0e5fc05dc, generated on commit 0725489. The figures in mechanism.html were exported from the same tree (0725489). One English prompt, no follow-up and no human steering. The run finished in 1 minute 32 seconds (91.58 s) after 11 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.radical_disproportionation`.

There were no `verify_step` rejections. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
