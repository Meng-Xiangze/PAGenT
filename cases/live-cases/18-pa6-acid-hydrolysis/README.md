# Case 18: Acid-catalyzed hydrolysis of nylon 6 (PA6) to carboxylic acid and ammonium termini

> Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond to form a carboxylic acid terminus and an amino or ammonium terminus.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-28 at 22:40 Asia/Shanghai (UTC+8). The archived run is 0991059062e8, generated on commit 1c837a3. The figures in mechanism.html were exported from the 5c702eb workbench. One English prompt, no follow-up and no human steering. The run finished in 3 minutes 12 seconds (192.22 s) after 20 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 6 verified events, of which 6 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `carbonyl_forming_elimination`, then `proton_transfer_hetero`, then `proton_transfer_hetero`.

2 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
