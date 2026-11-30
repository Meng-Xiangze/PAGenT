# Case 64: Inert thermal dehydration of cellulose to a backbone alkene

> Cellulose (repeating anhydroglucose unit *OC1OC(CO)C(O)C(O)C1*) undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit and forms an unsaturated alkene in the cellulose backbone. Water must be released as a product.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 11:02 Asia/Shanghai (UTC+8). The archived run is 6cfe3c5bd2ae, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 53 seconds (113.04 s) after 6 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified events, of which 1 are elementary reaction steps. The chemical steps are `concerted.pi_xy_elimination`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap` were not used.
