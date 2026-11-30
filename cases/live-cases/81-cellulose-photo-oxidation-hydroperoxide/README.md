# Case 81: Photo-oxidative formation of a ring-carbon hydroperoxide on β-(1→4)-cellulose

> β-(1→4)-linked cellulose, repeating unit OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)C1* (a β-D-anhydroglucose pyranose with the glycosidic connections at the anomeric C1 and at C4, free hydroxyls at C2, C3 and the C6 hydroxymethyl, and the ring oxygen between C5 and C1), undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the anhydroglucose unit. The hydroperoxide must still be on the cellulose chain at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 13:22 Asia/Shanghai (UTC+8). The archived run is 3fa0ec4fd28b, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 41 seconds (160.81 s) after 13 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
