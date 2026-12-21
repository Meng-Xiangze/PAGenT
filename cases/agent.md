# How the agent revised a mechanism

[All 89 sessions](first-pass/README.md) · [Study protocol](README.md) · [Outcome tables](results.md) · [Decision counts](decisions.py)

PAGenT 0.8.2 records proposed edits, tool responses, committed steps and withdrawals. The final diagram shows only the steps the agent retained. The operation record also shows how it got there. Turn numbers below count model replies, starting at one.

## Changing the initiation step

In [case 02, polypropylene thermolysis](first-pass/02/README.md), the agent committed cleavage of C1–C2 at turn 5 and proposed a radical relay at turn 6. Two withdrawals changed the route. Turn 7 discarded the pending relay. Turn 8 removed the committed C1–C2 cleavage. In turns 9–12 the agent chose C8–H homolysis followed by a step that formed C8=C9 and broke C9–C2. The final diagram contains only this second sequence. [Inspect the two withdrawal receipts](first-pass/02/record.json).

## Choosing a proton relay

In [case 14, dehydration of poly(vinyl alcohol)](first-pass/14/README.md), the question calls for free water and a backbone alkene. The agent examined three proposals before committing one.

| Turns | Observed action |
| --- | --- |
| 2–4 | A four-centre proposal passed the graph check. After an unsuccessful withdrawal request, the agent discarded it. |
| 5–9 | The agent expanded the chain, obtained an O3···O5 distance measurement and proposed a six-centre relay through O5. It discarded that proposal too. |
| 10–12 | The agent expanded the other end and requested measurements for O3···O9 and C1···O9. |
| 13–15 | The agent proposed a relay through O9, committed the step and confirmed the path. The retained step forms C1=C2 and water at O3. O9 exchanges H12 for H13. |

The [commit rationale at turn 14](first-pass/14/record.json) cites the minimum O3···O9 separation of 2.70 Å. The corresponding proposal returned a median of 4.23 Å across 32 usable reactant conformers. These are sampled distances in a capped fragment. They establish neither a transition state nor an energetic preference for this relay.

## Resolving the direction of an edit

A rule describes graph edits in a reference direction. The agent may request `forward` or `reverse`. If the agent omits the direction and both choices fit, the tool returns `ambiguous_direction` and leaves the pool unchanged.

In [case 32](first-pass/32/record.json) and [case 33](first-pass/33/record.json), turn 5 proposed a polar three-centre relay without specifying a direction. After the ambiguity response, the agent kept the original atom roles and added `direction="forward"` at turn 6. Turn 7 committed the revised proposal in each session. The same sequence of decisions affected different bonds, C9–N8 in case 32 and C4–O6 in case 33. Direction refers to the edits in the [rule library](../mechanism/pagent_engine/rule_library.json). It conveys no kinetic preference.

The same correction occurred with a four-centre edit in [case 81, turns 11–13](first-pass/81/record.json) and a polar relay in [case 84, turns 9–11](first-pass/84/record.json).

## Retained reactions with unconfirmed endpoints

In [case 05, dehydrofluorination](first-pass/05/README.md), the agent specified `[CH:1]=[CF:2]` for the chain product. The final check matched both required bond cleavages and free HF. The chain query failed because the second bracket in this SMARTS expression requires carbon and fluorine on the same atom. The agent identified the transcription problem and ended the session with `not_achievable`. The [operation record](first-pass/05/record.json) preserves both the step and the failed confirmation. The status describes this session under its declared target.

In [case 72, addition of singlet oxygen to a conjugated diene](first-pass/72/README.md), the agent required a six-membered ring with a `C-C-C-C` segment. Its retained reaction formed a ring with `C-C=C-C` along the carbon segment. After the first failed check it withdrew the step and tried to replace the segment with `*`. The target remained locked. The [final response](first-pass/72/record.json) explains the mismatch. It is preserved as unconfirmed text under `needs_attention`.

## An input error recognised after commitment

[Case 85](first-pass/85/README.md) asks for a polymer peroxyl radical, BHT and air. All three components entered the pool. The agent wrote `OO[O]` on the chain, adding one oxygen to the requested `O[O]` group. It committed a hydrogen transfer, failed the endpoint check and withdrew the step. The agent then identified the transcription error. A first commitment locks the starting material even after withdrawal. The [session](first-pass/85/record.json) ended with no retained steps and a report explaining the error.

## Decisions across 89 sessions

| Observation | Actions or steps | Sessions |
| --- | ---: | ---: |
| Built the material pool | 89 | 88 |
| Built the pool after a rejected or erroneous attempt | 12 | 12 |
| Expanded the chain | 48 | 35 |
| Added material from the environment | 23 | 21 |
| Obtained a requested geometry measurement | 3 | 1 |
| Passed a provisional step check | 282 | 86 |
| Specified forward on a valid proposal | 194 | 68 |
| Specified reverse on a valid proposal | 40 | 35 |
| Omitted the direction when only forward matched | 48 | 25 |
| Received an ambiguous-direction response | 4 | 4 |
| Discarded a pending proposal | 16 | 13 |
| Committed a step | 266 | 86 |
| Removed a committed step | 7 | 7 |
| Retained a step | 259 | 85 |
| Received a rejected path confirmation | 11 | 6 |
| Confirmed a path after a rejection | 3 | 3 |

A session can contribute several actions. The 23 successful withdrawals in 19 sessions removed 16 pending proposals and seven committed steps. The three sessions with confirmation after rejection were [17](first-pass/17/record.json), [46](first-pass/46/record.json) and [67](first-pass/67/record.json).

### Automatic distance measurements

The step checker can supply distances without a separate request. A proposal counts once even if the receipt mentions several pairs. The three successful measurements requested explicitly in case 14 are counted separately above.

| Receipt on a valid proposal | Proposals | Discarded before commitment | Removed afterwards | Retained |
| --- | ---: | ---: | ---: | ---: |
| Distance returned | 45 | 8 | 3 | 34 |
| Distance unavailable | 6 | 1 | 0 | 5 |
| No distance information | 231 | 7 | 4 | 220 |

The proposals differ in structure and chemistry. These counts describe the recorded decisions and cannot establish the effect of showing distances.

### Evidence and calculation

The agent could request a calculation in all 949 exchanges. The comparison cards appeared in 848 exchanges. The agent made no calls to the evidence tool and requested no new DFT calculation. The [usage table](results.md#use-of-evidence) separates access to evidence, explicit requests and returned results.

## Replay

Run the following commands from the repository root with the [Python dependencies](../README.md#启动). The trace reconstructs tool feedback and the reasons recorded at commitment. The geometry summary groups automatic distance feedback by the subsequent decision on each checked proposal.

```sh
python test/assess_cases.py
python cases/decisions.py
python cases/decisions.py --trace 02
python cases/decisions.py --trace 14
python cases/decisions.py --trace 05
python cases/decisions.py --geometry
```
