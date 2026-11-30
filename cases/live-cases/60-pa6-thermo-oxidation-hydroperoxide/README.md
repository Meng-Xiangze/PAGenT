# Case 60: Thermo-oxidative formation of an N-vicinal hydroperoxide on polyamide 6

> Polyamide 6 (PA6, nylon 6, repeating unit *CCCCCC(=O)N*) undergoes thermo-oxidative aging in air in the dark, with ordinary thermal radical initiation and no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 10:51 Asia/Shanghai (UTC+8). The archived run is fb1ee53dba18, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 57 seconds (116.58 s) after 19 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 5 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.triplet_O2_H_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

1 `verify_step` proposal was rejected. 2 `submit_mechanism` attempts were rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
