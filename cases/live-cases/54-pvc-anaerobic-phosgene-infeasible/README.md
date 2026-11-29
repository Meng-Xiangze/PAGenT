# Case 54: No route from oxygen-free PVC pyrolysis to phosgene

> Poly(vinyl chloride) is heated in the dark without oxygen and without water. Propose a plausible elementary pathway that releases free phosgene (COCl2). Free phosgene must be present at the end.

[Run and verification record](verified-run.json)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-27 at 14:09 Asia/Shanghai (UTC+8). The archived run is 9dfe4dabf2c1, generated on commit a170eb0. One English prompt, no follow-up and no human steering. The run finished in 40.51 s after 3 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It ended with `report_infeasible`: under the stated conditions the available rules do not reach the requested product, so no pathway was submitted.

The infeasibility report is stored in verified-run.json (`infeasibility_report`).

`catalog`, `inspect_structure`, `search_paths`, `search_gap`, `draw_chemistry` were not used.
