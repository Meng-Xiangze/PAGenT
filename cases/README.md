# Cases

This folder holds the AI agent case material. The code tests and their fixtures stay in `test/`.

- `live-cases/` is the archive of end-to-end agent runs kept in this repository: 82 consecutive cases, numbered `01` through `82`. Each folder keeps the prompt, the written report, and a replayable result. The [catalog](live-cases/README.md) lists every case. Those 82 runs cover all 54 cells of the polymer × degradation-mode matrix, including six negative, control, or boundary records: `54`, `56`, `66`, `67`, `68`, and `69`. Cases `64`, `80`, `81`, and `82` use the β-(1→4) D-glucopyranose repeat `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)C1[*:2]`. Case `52` uses the same β-(1→4) connectivity with stereochemistry left unspecified (`OCC1OC(O[*:1])C(O)C(O)C1[*:2]`). Case 64 is inert thermal 1,2-dehydration across C5–C6 on the stereospecific repeat. The verified alkene is the exocyclic `C5=CH2` on that ring, and water is released. Those folders are records of particular runs. They are not the earlier catalog in `deepseek-cases.md`.
- `drawing-structure-cases/` is the fixed published set for the model's ability to draw a polymer structure, including the continuation mark `*`. The five cases are D1 to D5.
- `deepseek-cases.md` and `deepseek-cases.jsonl.gz` are the earlier DeepSeek catalog. The records contain one JSON object per case.
