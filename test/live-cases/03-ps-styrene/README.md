# Case 03: Thermal release of styrene from polystyrene

> Polystyrene is heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a neutral, closed-shell styrene molecule (C₆H₅–CH=CH₂). Stop the mechanism at the elementary step that releases styrene. Draw the styrene molecule and the polymer fragment from which it was released, as they exist immediately after that step. If the polymer fragment is a radical at that point, show the unpaired electron.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-23 at 15:46 Asia/Shanghai (UTC+8). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 4 seconds (123.57 s) after 13 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events: two representation expansions (`polymer.materialize_real_continuation`) and two elementary reaction steps — backbone C–C homolysis (`radical.sigma_homolysis`) then β-scission of the benzylic chain-end radical (`radical.beta_scission`). The second chemical step releases a separate, neutral, closed-shell styrene molecule. The report shows the styrene structure and the newly formed polymer ends. After that step the remaining polymer is two chain fragments, each carrying one unpaired electron. The pathway uses no photons.

The model corrected its own tool mistakes without steering: one `build_search_task` call was rejected for an unexpected `clarification` field and succeeded on retry; two `verify_step` proposals were rejected until the required real-chain continuation was materialized; one `draw_chemistry` call was rejected because the drawn reactants did not match the recorded state, then redrawn as an illustration.
