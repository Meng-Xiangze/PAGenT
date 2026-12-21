# PAGenT 0.8.2 · first-session results

[Protocol](README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Review notes](review.csv)

Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.

| Outcome | Target prompts | Negative controls |
| --- | ---: | ---: |
| Sessions | 84 | 5 |
| Reported answers | 81 | 2 |
| Model declined the requested mechanism | 2 | 3 |
| Incomplete | 1 | 0 |
| Path confirmed | 81 | 2 |
| Declared endpoint verified | 81 | 2 |

## Structural checks on target prompts

| Post hoc query | Sessions |
| --- | ---: |
| matched | 83 |
| missing | 0 |
| unresolved | 0 |
| no steps | 1 |

81 of 84 target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.

## Use of evidence

| Observation | Count |
| --- | ---: |
| Model requests | 949 |
| Requests exposing the compute action | 949 |
| Requests containing the comparison cards | 848 |
| Requests containing primitive descriptions | 848 |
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

259 retained steps, 23 withdrawals and 6 rejected step checks. The provider recorded 24,624,445 input tokens (21,077,112 cached) and 1,158,371 output tokens.

Recompute these tables from the repository root with `python test/assess_cases.py`.
