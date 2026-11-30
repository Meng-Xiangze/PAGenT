# Case 64: Inert thermal dehydration of β-(1→4)-cellulose to an unsaturated anhydroglucose ring

> β-(1→4)-linked cellulose, repeating unit OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)C1* (a β-D-anhydroglucose pyranose with the glycosidic connections at the anomeric C1 and at C4, free hydroxyls at C2, C3 and the C6 hydroxymethyl, and the ring oxygen between C5 and C1), undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit and forms an unsaturated alkene in that anhydroglucose ring (for example a 1,2-dehydration across C2–C3, or loss of the C6 hydroxyl to give a C5=C6 double bond). Water must be released as a product, and the double bond must remain on the polymer.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:15 Asia/Shanghai (UTC+8). The archived run is 85da037daa78, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 25 seconds (85.14 s) after 5 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 1 verified events, of which 1 are elementary reaction steps. The chemical steps are `concerted.pi_xy_elimination`.

A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
