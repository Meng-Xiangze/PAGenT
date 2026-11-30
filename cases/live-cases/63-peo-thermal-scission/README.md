# Case 63: Inert thermal radical chain scission of poly(ethylene oxide)

> Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary radical pathway that leads to chain scission and forms an aldehyde or ketone chain end, or a vinyl ether or methyl chain end, on the PEO fragments.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 11:12 Asia/Shanghai (UTC+8). The archived run is ba4cde161a8b, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 37 seconds (156.79 s) after 22 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.sigma_homolysis`, then `radical.H_atom_abstraction`, then `radical.beta_scission`.

3 `verify_step` proposals were rejected. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
