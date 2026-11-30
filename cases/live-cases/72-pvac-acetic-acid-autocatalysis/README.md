# Case 72: Acetic-acid-assisted deacetylation of PVAc

> Poly(vinyl acetate) (PVAc, repeating unit *CC(OC(C)=O)*) is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway for acetic-acid-assisted, autocatalytic deacetylation that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is regenerated.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:48 Asia/Shanghai (UTC+8). The archived run is acabd352d2a8, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 51 seconds (111.12 s) after 10 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 2 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `beta_elimination_e2`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
