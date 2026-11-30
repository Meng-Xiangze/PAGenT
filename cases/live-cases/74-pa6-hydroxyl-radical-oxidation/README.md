# Case 74: Hydroxyl-radical formation of an N-vicinal hydroperoxide on PA6

> Polyamide 6 (PA6, nylon 6, repeating unit *CCCCCC(=O)N*, the same PA6 amide repeat used in published PAGenT nylon-6 cases) is exposed to hydroxyl radicals (HO•) in air. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-30 at 12:48 Asia/Shanghai (UTC+8). The archived run is 87c5df272927, generated on commit f8846f7. The figures in mechanism.html were exported from the same tree (f8846f7). One English prompt, no follow-up and no human steering. The run finished in 1 minutes 20 seconds (79.72 s) after 12 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 4 verified events, of which 3 are elementary reaction steps. The chemical steps are `radical.H_atom_abstraction`, then `radical.triplet_O2_radical_capture`, then `radical.H_atom_abstraction`.

2 `verify_step` proposals were rejected. 1 `submit_mechanism` attempt was rejected before an accepted submission. A single `submit_mechanism` was accepted. `review_paths` saved the selected path. `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
