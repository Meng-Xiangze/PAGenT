# How the agent chose a direction

[Questions and first answers](first-pass/README.md) · [Protocol](README.md) · [Outcome tables](results.md) · [Decision counts](decisions.py)

PAGenT 0.8.1 records which edits the agent proposed, which ones passed a provisional check, and which ones the agent ultimately kept. Each of the 89 questions received one session. A session includes every correction and withdrawal before its first answer. The [transmission log](README.md#请求与回执) identifies the interrupted transmissions separately.

## Two decisions in the original sessions

| Case | Proposal | Subsequent action |
| --- | --- | --- |
| [01 · Polyethylene](first-pass/01/README.md) | At turn 8 the agent requested `reverse` for the homolysis/recombination primitive on C2 and C5. | Turn 9 committed the proposed direction. The C2–C5 bond order rose from 1 to 2 and the two unpaired electrons paired. [Record](first-pass/01/record.json) |
| [32 · Polyamide 66](first-pass/32/README.md) | At turn 5 both directions of a polar three-centre relay matched the roles a=10, b=9 and c=8. The tool returned `ambiguous_direction` without changing the pool. | At turn 6 the agent added only `direction="forward"`. Turn 7 committed cleavage of N8–C9 and formation of C9=O10. [Record](first-pass/32/record.json) |

The direction is relative to the edits listed in the [primitive library](../mechanism/pagent_engine/rule_library.json). A request without a direction can proceed if exactly one direction fits. An explicit request is checked in that direction alone. The accepted `commit_step` refers to the preview by `check_id`.

## Decisions across 89 sessions

| Action | Observations | Sessions |
| --- | ---: | ---: |
| Established the material pool | 88 | 87 |
| Established it after an error or rejection | 19 | 19 |
| Expanded a polymer chain | 45 | 35 |
| Added materials from the environment | 37 | 28 |
| Received an explicitly requested geometry measurement | 10 | 5 |
| Proposed a step that passed the provisional check | 286 | 86 |
| Explicit forward direction | 180 | 70 |
| Explicit reverse direction | 48 | 37 |
| Only forward matched when no direction was specified | 58 | 24 |
| Only reverse matched when no direction was specified | 0 | 0 |
| Received an ambiguous-direction response | 2 | 2 |
| Withdrew a proposal before commitment | 9 | 7 |
| Committed step | 277 | 86 |
| Withdrew a previously committed step | 6 | 3 |
| Retained step | 271 | 86 |
| Confirmation rejected | 3 | 3 |
| Confirmed after rejection | 2 | 2 |
| Started a new calculation | 0 | 0 |

The four direction rows partition the 286 successful provisional checks. An explicit choice can also occur when only one direction is available. Cases with an omitted direction and two matches were [32](first-pass/32/README.md), [37](first-pass/37/README.md). Each of those responses left the pool unchanged. The next proposal kept the rule and atom roles and added only a direction. These turn numbers refer to the recorded calls within each session.

| Case | Direction omitted | Revised proposal | Direction added | Accepted commit |
| --- | ---: | ---: | --- | ---: |
| [32](first-pass/32/record.json) | 5 | 6 | `forward` | 7 |
| [37](first-pass/37/record.json) | 11 | 12 | `forward` | 13 |

For each accepted commit, [the counting script](decisions.py) checks that the direction is identical to the one in the linked preview. The records retain withdrawn proposals and later reversals.

## Outcomes

Of 84 target prompts, 83 had a confirmed path, a verified declared endpoint and a match to the offline query. [Per-case results](metrics.csv) separate those three observations. The [case index](review.csv) contains factual descriptions for navigation. Judging the chemistry requires reading the original question and pathway.

| Other target sessions | Agent status | Confirmed path | Declared endpoint verified | Offline query |
| --- | --- | --- | --- | --- |
| [69](first-pass/69/README.md) | `not_achievable` | no | no | matched |

| Negative controls | Sessions |
| --- | --- |
| Declined | [06](first-pass/06/README.md), [40](first-pass/40/README.md), [41](first-pass/41/README.md) |
| Reported | [42](first-pass/42/README.md), [43](first-pass/43/README.md) |
| Incomplete | None |

## Did the agent initiate a calculation?

The agent had access to the compute action in all 958 exchanges with a complete reply. It received comparison cards in 845 of those exchanges. No session called the evidence tool. The agent did not request any new DFT calculations. [Evidence counts](results.md#use-of-evidence) distinguish the information provided from the actions taken.

## Replay

Run these commands at the root of the [frozen study checkout](https://github.com/Meng-Xiangze/PAGenT/tree/ea269d6efdb1a9567e01c5783a5ccda31db361fc) with the [Python dependencies](../README.md#启动). The first counts actions. The next two reconstruct original tool responses and the reasons recorded when committing steps. The last reports the automatic distance feedback after replaying the archive.

```sh
python cases/decisions.py
python cases/decisions.py --trace 01
python cases/decisions.py --trace 32
python cases/decisions.py --geometry
```

Use `python test/assess_cases.py` to verify the execution snapshot, all records, and the structural tables. A graph edit alone gives no barrier or preference between competing channels.
