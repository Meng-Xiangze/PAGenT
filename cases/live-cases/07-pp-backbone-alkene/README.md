# Case 07: Thermal formation of a backbone double bond in polypropylene

> Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone. Show the unsaturated polymer fragment and any coproducts formed in that step.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-23 at 18:48 Asia/Shanghai (UTC+8). The archived run is 44d28b0a77f8, generated on commit e9d128e. One English prompt, no follow-up and no human steering. The run finished in 1 minute 50 seconds (110.01 s) after 11 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.radical_disproportionation`. Two of the events are representation expansions (`polymer.materialize_real_continuation`). The first chemical step is backbone C–C homolysis; the second is radical disproportionation. The second chemical step forms a carbon–carbon double bond on one chain fragment and leaves a saturated coproduct (C₄H₉). The report shows the unsaturated polymer fragment, drawn with finite continuation cuts, and that coproduct. The pathway uses no photons, and oxygen is not involved.

No tool call was rejected. `submit_mechanism` was accepted on its only attempt. `review_paths` saved the selected path. `draw_chemistry` was used.
