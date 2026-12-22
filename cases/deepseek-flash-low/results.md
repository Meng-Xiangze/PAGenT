# PAGenT 0.9.1 · DeepSeek Flash low · First-session results

[Protocol](../README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Offline queries](../criteria.json)

Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.

| Outcome | Target prompts | Negative controls |
| --- | ---: | ---: |
| Sessions | 84 | 5 |
| Reported answers | 82 | 2 |
| Model declined the requested mechanism | 2 | 3 |
| Incomplete | 0 | 0 |
| Path confirmed | 82 | 2 |
| Declared endpoint verified | 82 | 2 |

## Structural checks on target prompts

| Post hoc query | Sessions |
| --- | ---: |
| matched | 84 |
| missing | 0 |
| unresolved | 0 |
| no steps | 0 |

82 of 84 target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.

## Use of evidence

| Observation | Count |
| --- | ---: |
| Model requests | 1014 |
| Requests exposing the compute action | 1014 |
| Requests containing the comparison cards | 897 |
| Requests containing primitive descriptions | 897 |
| Sessions invoking any evidence action | 1 |
| read calls | 0 |
| preview calls | 1 |
| compute calls | 1 |
| gap calls | 0 |
| paper calls | 0 |
| rejected calls | 1 |
| New numerical attempts | 1 |
| Completed | 0 |
| Failed | 1 |
| Finished after the answer | 0 |
| Explicit waits | 1 |
| Sessions receiving a new computed record before a subsequent model request | 0 |

Exposure counts measure what was provided. A returned record may or may not have influenced the answer. Independent solver checks are excluded.

## Work performed

283 retained events (264 chemical steps, 18 absorptions, 0 intersystem crossings and 1 relaxations), 8 withdrawals and 14 rejected step checks. The provider recorded 28,095,696 input tokens (24,070,784 cached) and 1,204,288 output tokens.

Recompute these tables from the repository root with `python cases/assess.py cases/deepseek-flash-low/first-pass`.
