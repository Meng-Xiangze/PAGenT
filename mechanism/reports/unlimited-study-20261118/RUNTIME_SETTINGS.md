# Inputs for the run without a wall-clock limit

`study_manifest.json` and `case_inputs/manifest.json` are the inputs that were executed. All 79 tasks have `search.time_budget_seconds` set to null, and the batch and worker deadlines are also null. At most two jobs run at once. Depth, state and candidate limits stay those of each original case. `worker_preflight.json` records the preflight that read the frozen jobs, and `scheduler_preflight.json` records the check that no timeout was waiting.

`regression/frozen_manifest.json` is the older list of 49 cases. Its `case_search_limit_seconds` and `suite_limit_seconds` describe that earlier time-limited run and are kept as provenance. They were not the schedule for this run. The tasks were read from `case_inputs`.
