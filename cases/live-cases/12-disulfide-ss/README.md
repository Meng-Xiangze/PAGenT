# Case 12: Thermal cleavage of a backbone disulfide to thiyl radicals

> Consider a polymer containing disulfide bonds in its backbone, heated in the dark without oxygen. Propose a plausible elementary pathway for cleavage of a backbone S–S bond to give sulfur-centered radicals at the newly formed termini.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-24 at 07:36 Asia/Shanghai (UTC+8). The archived run is 35ed7059b066, generated on commit 0df1265. One English prompt, no follow-up and no human steering. The run finished in 41 seconds (41.34 s) after 6 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified event, of which 1 is an elementary reaction step. The chemical steps are `radical.sigma_homolysis`. That step is thermal backbone S–S homolysis. The model defined a periodic poly(disulfide) with `define_material` (repeat unit –CH₂–CH₂–S–S–CH₂–, both ends kept as infinite continuations) and did not hand-write a capped finite segment. The one chemical step cleaves one backbone disulfide and splits the chain into two polymer fragments. Each new terminus is a neutral sulfur-centered (thiyl) radical, and each fragment keeps one open infinite continuation. The two thiyl fragments are stored as separate products (C₅H₁₀S₃ and C₄H₈S₃ in the expanded window). The pathway uses no photons, and oxygen is not involved.

`verify_step` and `submit_mechanism` were each accepted on the first attempt. `review_paths` saved the selected path. `define_explicit_context` and `draw_chemistry` were not used.
