# PAGenT 0.9.1 · GPT-6.3-Astra low · First-session results

[Protocol](../README.md) · [All first answers](first-pass/README.md) · [Per-case measurements](metrics.csv) · [Offline queries](../criteria.json)

Each prompt contributes one session, including unsuccessful attempts. The endpoint test uses the target declared in that session. The offline query uses a separately specified graph pattern. Neither checks the full chemical mechanism.

| Outcome | Target prompts | Negative controls |
| --- | ---: | ---: |
| Sessions | 90 | 5 |
| Reported answers | 90 | 0 |
| Model declined the requested mechanism | 0 | 5 |
| Incomplete | 0 | 0 |
| Path confirmed | 90 | 0 |
| Declared endpoint verified | 90 | 0 |

## Structural checks on target prompts

| Post hoc query | Sessions |
| --- | ---: |
| matched | 90 |
| missing | 0 |
| unresolved | 0 |
| no steps | 0 |

90 of 90 target prompts satisfied both their declared endpoint and the offline query. A match can occur on an incorrectly transcribed starting structure.

## Use of evidence

| Observation | Count |
| --- | ---: |
| Model requests | 910 |
| Requests exposing the compute action | 910 |
| Requests containing the comparison cards | 812 |
| Requests containing primitive descriptions | 812 |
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

256 retained events (226 chemical steps, 21 absorptions, 4 intersystem crossings, 1 relaxation, 1 radiation excitation, 1 ionization and 2 electron captures), 15 withdrawals and 3 rejected step checks. The provider recorded 15,435,437 input tokens (5,017,600 cached) and 127,822 output tokens.

Recompute these tables from the repository root with `python cases/assess.py cases/GPT6.3-Astra-Low/first-pass`.
