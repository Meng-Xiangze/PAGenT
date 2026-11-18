# PAGenT chemistry study · 18 November 2026

The study contains 49 controlled regression cases, 24 ordinary user-ranking runs and six paired inputs. All use the reaction generator and recorded material inventories. The [revised results](retest/RESULTS.en.md), [Chinese results](retest/RESULTS.zh.md), [case design and references](CASE_DESIGN.md), and [stepwise review](REVIEW.en.md) are entry points to the figures and saved paths.

## What was run

The initial frozen core was `77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`. Its 49 controlled checks passed. The ordinary PS search failed while processing an aromatic candidate, and two newly constructed network inputs failed provider-content validation. Those failures and their inputs are retained in [initial receipts](public_receipts/initial/).

The aromatic representation was corrected and the two network inputs were serialized canonically. The revised core was frozen at 2026-11-18 10:44:24 China Standard Time as `c1e4f9396e1f8231c6632b6f178d4d222cf1ed0f756a7d2164dfca043faea7a5`. The revised study executed 49 controlled checks, 24 ordinary ranking jobs and six paired jobs within the original shared deadline. Initial and revised outcomes are reported separately. The revised execution order was PS and network repairs, 49 regression cases, then the remaining ranking and paired cases.

The controlled regression uses its frozen reference acceptor. The ordinary runs call `run_task` without that acceptor and evaluate returned paths afterward. The numbers in the results tables describe the named graph, replay and reference-family criteria. A mismatch of family labels is reviewed against actual bond edits. Unknown barriers and evidence questions are listed separately.

The recorded runs used the engine's 120 s search threshold, checked at candidate boundaries. Eight of 79 revised driver intervals exceeded 120 s; their recorded scopes include initialization, export or replay. Exact search-only durations were not recorded. The complete initial-to-revised interval was 2750.272 s. See the [time-budget audit](TIME_BUDGET.en.md) for every case and measurement scope. The driver actually used in both recorded runs is preserved in [frozen_driver](frozen_driver/run_user_release.py).

Raw full search networks and checkpoints remain in the run directory. The repository includes replayable path projections with complete coexisting inventories, step tables, bilingual equations, SVG mechanisms, compressed QM handoff data and sanitized receipts. Selected search-history and network figures illustrate PMMA, PBAT AA and singlet oxygen. No private conversation, API context or key is included.

## Reproduce on a fresh checkout

Install the repository as described in its main README. From the repository root, choose a **new or empty** output directory:

```bash
python mechanism/validation/run_final_study.py freeze --out work/my-study
python mechanism/validation/run_final_study.py check --out work/my-study
python mechanism/validation/run_final_study.py run --out work/my-study
```

The first command freezes code and inputs. The second validates all six paired inputs and the frozen core. The third runs the 49 controlled, 24 ordinary and six paired jobs with a shared one-hour deadline and two concurrent jobs. For future reproductions it also stops each worker after 120 wall-clock seconds, including initialization, search, export and assessment. Completed files and timeout records are retained. A [synthetic one-second check](HARD_TIMEOUT_SMOKE.json) exercised the worker cutoff. It never inserts reference intermediates into the ordinary search. This independent reproduction queues 49 → 24 → 6; the recorded run used the repair-first order and engine threshold above, so wall-clock cutoffs can expose different numbers of candidates.

For full figures, reports and handoff packages set `MECHANISM_ROS_RELEASE_OUT` to the absolute path of `work/my-study/regression`, then run `mechanism/validation/export_ros_academic.py` and `mechanism/validation/export_ros_reading_reports.py`. Run `mechanism/reports/user_release_20261118/export_additional.py work/my-study` for user-ranked and paired paths. These operations use the saved results and do not repeat search. The scripts require the installed workbench dependencies for rendering.

References are mapped to their original small-molecule or model scope in [CASE_DESIGN](CASE_DESIGN.md) and the [ROS evidence index](../../examples/ros_academic/EVIDENCE.json). Eight deep themes overlap with the 49 entries and are not additional independent samples. The old development fixtures are regression material, while the six paired inputs have their own recorded design.
