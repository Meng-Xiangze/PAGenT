# Case 40: Acetic-acid cleavage of a nylon-6 amide in moist air

> A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond, giving a carboxylic-acid end and an amino or ammonium end.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:35 Asia/Shanghai (UTC+8). The archived run is 5c0d13a84189, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 12 minutes 4 seconds (724.2 s) after 18 API calls. The model produced the final explanation in the same run, not in a separate rewrite. The engine independently replayed the selected path (`review_paths` / verify_step chain).

The replayed pathway has 4 verified events, of which 4 are elementary reaction steps. The chemical steps are `proton_transfer_hetero`, then `nucleophilic_carbonyl_addition`, then `proton_transfer_hetero`, then `concerted.double_hydrogen_shift`.

There were no `verify_step` rejections. 1 `verify_step` call failed an argument check and was retried. `review_paths` saved the selected path. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context`, `draw_chemistry` were not used.
