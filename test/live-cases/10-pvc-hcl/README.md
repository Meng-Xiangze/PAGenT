# Case 10: Thermal dehydrochlorination of PVC releasing HCl

> Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-23 at 21:52 Asia/Shanghai (UTC+8). The archived run is c101d35997c2, generated on commit 8cd2a26. One English prompt, no follow-up and no human steering. The run finished in 1 minute 9 seconds (69.18 s) after 9 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events: one representation expansion (`polymer.materialize_real_continuation`) and one elementary reaction step, a concerted neutral β-HCl elimination (`concerted.neutral_beta-HCl_elimination`). The chemical step releases a separate, free, neutral, closed-shell hydrogen chloride molecule (HCl) and leaves a carbon–carbon double bond on the polymer backbone. The report shows the HCl molecule and the remaining polymer fragment, drawn with open continuation cuts at both ends. After that step the remaining chain is a closed-shell polymer fragment (C₆H₈Cl₂ in the expanded window). The pathway uses no photons, and oxygen is not involved.

The model corrected its own tool mistakes without steering: both `verify_step` calls were accepted; two `submit_mechanism` calls were rejected (`step_not_accepted`), then accepted on the third attempt. `review_paths` saved the selected path. `draw_chemistry` was not used.
