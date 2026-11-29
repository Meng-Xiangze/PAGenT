# Case 36: Hydrogen chloride lengthening a conjugated polyene on PVC

> A PVC chain already contains a short conjugated polyene, and some hydrogen chloride is present. The sample is kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and lengthens the polyene.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 19:15 Asia/Shanghai (UTC+8). The archived run is e64ea2fa1187, generated on commit 799b3c1. The figures in mechanism.html were exported from the same tree (799b3c1). One English prompt, no follow-up and no human steering. The run finished in 45.11 s after 46 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 3 are elementary reaction steps. The chemical steps are `concerted.pi_xy_addition`, then `concerted.pi_xy_elimination`, then `concerted.pi_xy_elimination`.

1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_gap`, `draw_chemistry`, `define_material` were not used.
