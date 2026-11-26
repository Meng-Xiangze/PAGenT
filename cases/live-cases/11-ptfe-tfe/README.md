# Case 11: Thermal depolymerization of PTFE releasing tetrafluoroethylene

> Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-23 at 22:13 Asia/Shanghai (UTC+8). The archived run is 6c343ed99a0f, generated on commit 3adaf1f. One English prompt, no follow-up and no human steering. The run finished in 1 minute 10 seconds (70.26 s) after 11 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events: two representation expansions (`polymer.materialize_real_continuation`) and two elementary reaction steps — backbone C–C homolysis (`radical.sigma_homolysis`) then β-scission (`radical.beta_scission`). The first chemical step cleaves the PTFE backbone and creates two perfluoroalkyl chain-end radicals. The second chemical step releases a separate, free, neutral, closed-shell tetrafluoroethylene molecule (C₂F₄, CF₂=CF₂). The report shows the TFE molecule and the remaining polymer fragments, drawn with open continuation cuts. After that step each remaining chain is a polymer fragment (C₃F₆ in the expanded window) that carries one unpaired electron and one open continuation cut. The pathway uses no photons, and oxygen is not involved.

The model corrected its own tool mistakes without steering: one `verify_step` call failed an argument check (`state_id` required); one `verify_step` proposal was rejected (`continuation_required`), and later proposals were accepted; `submit_mechanism` was accepted on the first attempt. `review_paths` saved the selected path. `draw_chemistry` was not used.
