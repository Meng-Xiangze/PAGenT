# Case 36: Hydrogen chloride lengthening a conjugated polyene on PVC

> A PVC chain already contains a short conjugated polyene, and some hydrogen chloride is present. The sample is kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and lengthens the polyene.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 13:13 Asia/Shanghai (UTC+8). The archived run is 2228a0023fa9, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 18 seconds (138.11 s) after 12 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 2 verified events, of which 1 is an elementary reaction step. The chemical steps are `concerted.double_hydrogen_shift`.

3 `verify_step` proposals were rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry`, `define_material` were not used.
