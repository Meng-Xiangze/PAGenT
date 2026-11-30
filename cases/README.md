# Cases

This folder holds the AI agent case material. The code tests and their fixtures stay in `test/`.

- `live-cases/` is the archive of end-to-end agent runs kept in this repository: 66 consecutive cases, numbered `01` through `66`. Each folder keeps the prompt, the written report, and a replayable result. Three are negative or control cases that do not submit a pathway: `54`, `56`, and `66`. Case 64 is inert thermal 1,2-dehydration across C5–C6 on the intact β-(1→4) anhydroglucose repeat `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)C1[*:2]` (the same β-(1→4) connectivity as case 52). The verified alkene is the exocyclic `C5=CH2` on that ring, and water is released. Those folders are records of particular runs. They are not the scenario question list, and they are not the earlier catalog in `deepseek-cases.md`.
- `scenarios.json` is the fixed question list (S1–S26). `scenarios.md` is the same list as a table. `run_scenarios.py` runs that list through the agent.
- `deepseek-cases.md` and `deepseek-cases.jsonl.gz` are the earlier DeepSeek catalog. The records contain one JSON object per case.

## Scenario runner

`python cases/run_scenarios.py` runs the question list through the agent. The default result directory is `scenario-scratch/results` in the per-user PAGenT data directory, outside this repository. `--out DIR` selects another directory. The runner does not grade the chemistry, does not add a time limit, and does not write a result archive into the repository. It reads `DEEPSEEK_API_KEY` from the environment and does not store the key. Search checkpoints stay in the same per-user directory.

```sh
python cases/run_scenarios.py --only S3 --effort max
python cases/run_scenarios.py --skip-done --effort max
```
