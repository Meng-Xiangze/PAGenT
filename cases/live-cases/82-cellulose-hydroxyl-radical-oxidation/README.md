# Case 82: Hydroxyl-radical oxidation of β-(1→4)-cellulose

> β-(1→4)-linked cellulose. You MUST define the polymer with this exact repeat-unit SMILES, leaving every stereochemical label unchanged (the same β-D-glucopyranose repeat already used in published PAGenT cellulose cases 52, 64, 80 and 81): OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)C1[*:2]. This is a β-D-anhydroglucose pyranose with the glycosidic connections at the anomeric C1 (the O[*:1] attachment) and at C4 (the [*:2] attachment), free hydroxyls at C2, C3 and the C6 hydroxymethyl, and the ring oxygen between C5 and C1. Do not drop the C1 stereo, and do not invert the C2 or C3 stereo. The material is exposed to hydroxyl radicals (HO•) in air. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the anhydroglucose unit, or that leads to glycosidic or ring cleavage of the cellulose chain. The new oxidized group or cleavage product must be present at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 13:32 Asia/Shanghai (UTC+8). The archived run is 782ede9dd48a, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 2 minutes 40 seconds (160.32 s) after 16 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
