# PAGenT 0.8.1 · first-session results

[Protocol](README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Review notes](review.csv)

Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.

| Outcome | Target prompts | Negative controls |
| --- | ---: | ---: |
| Sessions | 84 | 5 |
| Reported answers | 83 | 2 |
| Model declined the requested mechanism | 1 | 3 |
| Incomplete | 0 | 0 |
| Path confirmed | 83 | 2 |
| Declared endpoint verified | 83 | 2 |

## Structural checks on target prompts

| Post hoc query | Sessions |
| --- | ---: |
| matched | 84 |
| missing | 0 |
| unresolved | 0 |
| no steps | 0 |

83 of 84 target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.

## Use of evidence

| Observation | Count |
| --- | ---: |
| Model requests | 958 |
| Requests exposing the compute action | 958 |
| Requests containing the comparison cards | 845 |
| Requests containing primitive descriptions | 845 |
| Sessions invoking any evidence action | 0 |
| read calls | 0 |
| preview calls | 0 |
| compute calls | 0 |
| gap calls | 0 |
| paper calls | 0 |
| rejected calls | 0 |
| New numerical attempts | 0 |
| Completed | 0 |
| Failed | 0 |
| Finished after the answer | 0 |
| Explicit waits | 0 |
| Sessions receiving a new computed record before a subsequent model request | 0 |

Exposure counts measure what was provided. A returned record may or may not have influenced the answer. Independent solver checks are excluded.

## Work performed

271 retained steps, 12 withdrawals and 8 rejected step checks. The provider recorded 26,366,731 input tokens (22,573,440 cached) and 1,166,703 output tokens.

Recompute these tables from the repository root with `python test/assess_cases.py`.
