# Case 56: Photo-Fries rearrangement of BPA polycarbonate with a proton source present

> Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains dilute acetic acid. Water and acetic acid are abundant. Propose a plausible elementary pathway for the photo-Fries rearrangement that starts with cleavage of a carbonate C–O bond next to an aromatic ring and forms a phenyl salicylate unit, an aromatic ring that carries both a hydroxyl group and an ortho ester carbonyl group. The phenyl salicylate unit must still be in the polymer at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-28 at 18:03 Asia/Shanghai (UTC+8). The archived run is 9f094377bcc6, generated on commit 3a276a7. The figures in mechanism.html were exported from the 5c702eb workbench. One English prompt, no follow-up and no human steering. The run finished in 4 minutes 28 seconds (268.05 s) after 32 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 7 verified events, of which 5 are elementary reaction steps. The chemical steps are `photo.excited_carbonyl_alpha_cleavage`, then `radical.photo_fries_recombination`, then `proton_transfer_hetero`, then `concerted.double_hydrogen_shift`, then `proton_transfer_hetero`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
