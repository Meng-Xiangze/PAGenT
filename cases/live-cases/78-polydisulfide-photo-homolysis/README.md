# Case 78: UV photohomolysis of an aliphatic polydisulfide to thiyl ends

> An aliphatic polydisulfide with backbone S–S bonds (repeating unit *CCSS*, the same –CH2CH2–SS– repeat used in the published PAGenT disulfide thermal-scission case) is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond undergoes photohomolysis and forms sulfur-centered (thiyl) radical chain ends.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 14:33 Asia/Shanghai (UTC+8). The archived run is aade2bd9fe0d, generated on commit 563c274. The figures in mechanism.html were exported from the same tree (563c274). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 54 seconds (174.43 s) after 8 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified events, of which 1 are elementary reaction steps. The chemical steps are `photo.absorption.disulfide`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_gap` were not used.
