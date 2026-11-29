# Case 03: Thermal release of styrene from polystyrene

> Polystyrene is heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a neutral, closed-shell styrene molecule (C₆H₅–CH=CH₂). Stop the mechanism at the elementary step that releases styrene. Draw the styrene molecule and the polymer fragment from which it was released, as they exist immediately after that step. If the polymer fragment is a radical at that point, show the unpaired electron.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 18:21 Asia/Shanghai (UTC+8). The archived run is 8eb430ba6913, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 45 seconds (165.48 s) after 16 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 2 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.beta_scission`.

2 `verify_step` proposals were rejected. 3 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
