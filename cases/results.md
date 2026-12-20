# PAGenT 0.8.0 · first-session results

[Protocol](README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Review notes](review.csv)

Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.

| Outcome | Target prompts | Negative controls |
| --- | ---: | ---: |
| Sessions | 84 | 5 |
| Reported answers | 79 | 2 |
| Model declined the requested mechanism | 3 | 3 |
| Incomplete | 2 | 0 |
| Path confirmed | 79 | 2 |
| Declared endpoint verified | 78 | 2 |

## Structural checks on target prompts

| Post hoc query | Sessions |
| --- | ---: |
| matched | 83 |
| missing | 0 |
| unresolved | 0 |
| no steps | 1 |

78 of 84 target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.

## Use of evidence

| Observation | Count |
| --- | ---: |
| Model requests | 959 |
| Requests exposing the compute action | 959 |
| Requests containing the comparison cards | 848 |
| Requests containing primitive descriptions | 848 |
| Sessions invoking any evidence action | 1 |
| read calls | 0 |
| preview calls | 0 |
| compute calls | 0 |
| gap calls | 0 |
| paper calls | 0 |
| rejected calls | 1 |
| New numerical attempts | 0 |
| Completed | 0 |
| Failed | 0 |
| Finished after the answer | 0 |
| Explicit waits | 0 |
| Sessions receiving a new computed record before a subsequent model request | 0 |

Exposure counts measure what was provided. A returned record may or may not have influenced the answer. Independent solver checks are excluded.

## Work performed

253 retained steps, 21 withdrawals and 0 rejected step checks. The provider recorded 26,591,101 input tokens (22,854,912 cached) and 1,176,793 output tokens.

Recompute these tables from the repository root with `python test/assess_cases.py`.
