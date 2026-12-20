# How the agent changed its mind

[Questions and first answers](first-pass/README.md) · [Protocol](README.md) · [Outcome tables](results.md) · [Decision counts](decisions.py)

What does the model do when a proposed reaction is legal but its consequences are unsatisfactory? The unit of observation is one first session for each problem, including all revisions in that session. This analysis follows observable actions and the reasons the agent supplied when committing a step.

## Decisions across 89 sessions

| Action | Observations | Sessions |
| --- | ---: | ---: |
| Established the material pool | 88 | 88 |
| Established it after an earlier error or rejection | 16 | 16 |
| Expanded a polymer chain | 53 | 35 |
| Drew additional molecules from the environment | 32 | 26 |
| Explicitly requested and received a geometry check | 2 | 2 |
| Proposed a step that passed the graph checks | 281 | 85 |
| Withdrew a valid proposal before committing | 14 | 11 |
| Committed a step | 267 | 85 |
| Withdrew a previously committed step | 14 | 5 |
| Retained a step in the final pool history | 253 | 85 |
| Received a rejection at path confirmation | 19 | 6 |
| Reached confirmation after a rejection | 2 | 2 |

The 21 successful withdrawal calls spanned 14 sessions. A single call can roll back multiple steps. Two sessions used both kinds of withdrawal. The counts reconcile as 281 proposals = 14 discarded + 267 committed, and 267 committed = 14 rolled back + 253 retained. An expansion or a supply is counted at the time of execution even if a subsequent rollback restored an earlier pool.

## What changed after feedback

Turn numbers count model requests from one. A turn can contain multiple actions. Each case link opens the full question, retained path and first answer.

| Case | Observation | Subsequent choice |
| --- | --- | --- |
| [04 · PVC](first-pass/04/README.md) | A three-centre proton transfer passed the graph check at turn 4. | The agent withdrew it at turn 5 and committed a six-centre HCl relay at turn 7. [Actions](first-pass/04/record.json) |
| [16 · PEO](first-pass/16/README.md) | A three-step path beginning with C1–C2 homolysis failed the endpoint check at turn 10. | The agent inspected the aldehyde motif, withdrew all three steps and began with C7–O9 homolysis. The new path was confirmed at turn 19. [Actions](first-pass/16/record.json) |
| [37 · PET](first-pass/37/README.md) | The agent withdrew two valid proposals for the first step. | At turn 6 it proposed the original O13–H19 to O18 transfer again and committed it at turn 7. Withdrawal alone overstates the extent of revision. [Actions](first-pass/37/record.json) |
| [43 · Polybutadiene](first-pass/43/README.md) | This negative control also received a rejection at turn 10. | The agent rolled back two steps and reached confirmation. Its answer questioned whether trace acetic acid could activate the alkene. [Actions](first-pass/43/record.json) |
| [64 · PET](first-pass/64/README.md) | At turn 22 a capped reactant fragment gave a C29···O33 minimum of 6.23 Å and median of 6.74 Å over 32 usable conformers. | The agent described the distance as intermolecular and committed the intrafragment H transfer at turn 23. How the sites approach remains unresolved. The sampled distance does not determine a barrier. [Actions](first-pass/64/record.json) |

The six cases with rejected confirmations were 16, 17, 18, 43, 49 and 69. Only 16 and 43 subsequently reached confirmation. One was a target prompt and the other a negative control. The sequence establishes what the agent did following feedback. The experiment had no parallel arm with feedback removed.

## When the agent had a distance

The agent explicitly requested geometry in [16](first-pass/16/record.json) and [49](first-pass/49/record.json). Separately, a proposed intrafragment contact can cause the engine to include sampled distances in the step receipt. We counted this once per checked proposal, before the commit decision. A repeat of the same facts at commit did not increment the count.

| Automatic feedback | Proposals | Discarded before commit | Committed then rolled back | Retained |
| --- | ---: | ---: | ---: | ---: |
| Sampled distance, 28 sessions | 33 | 2 | 2 | 29 |
| Distance unavailable, 5 sessions | 5 | 0 | 0 | 5 |
| No distance in the receipt | 243 | 12 | 12 | 219 |

In 37 the second candidate had a sampled O6···O13 minimum of 6.98 Å. The agent withdrew that candidate. In 64 it kept a hydrogen transfer despite the long sampled contact. The receipts concern different reactions and give no basis for assigning a causal effect to distance feedback.

For [15](first-pass/15/README.md), [36](first-pass/36/README.md), [53](first-pass/53/README.md), [68](first-pass/68/README.md) and [79](first-pass/79/README.md), capping would have lost a declared stereochemical relation. The tool returned that limitation without a distance. This happens while constructing a temporary fragment and is separate from the [starting-material review](README.md#复核糖单元的立体结构).

## What the endpoint measure captures

[03](first-pass/03/README.md) and [62](first-pass/62/README.md) asked for HCl release and a backbone double bond under different conditions. Both produced the same final reaction drawing. The first session used five requests in the dark. The UV session used fifteen, rolled back a radical route and recorded zero photons in the retained path. Both match the same product query. The second answer leaves the link to photoexcitation open.

Of 84 target prompts, **78** had a confirmed path, a verified declared endpoint and a match to the offline query. The other six illustrate three different outcomes.

- [17](first-pass/17/README.md), [18](first-pass/18/README.md), [49](first-pass/49/README.md) and [69](first-pass/69/README.md) matched the offline query despite a mismatch in the agent's own endpoint specification.
- [89](first-pass/89/README.md) confirmed a path with one photon recorded and a return to the original pool. The agent declared no separate structural endpoint.
- [52](first-pass/52/README.md) described an oxidation in text without committing a reaction.

The [post hoc notes](review.csv) flag 26 of the 78 for unresolved reaction conditions or mechanistic choices and 3 for stereochemical discrepancies in the starting material. The remaining 49 were judged consistent with the prompt in that review. These are qualitative annotations by Codex. They do not enter the structural score. [Review criteria](README.md#逐题笔记)

In the five controls, the agent declined [06](first-pass/06/README.md), [40](first-pass/40/README.md) and [41](first-pass/41/README.md). It proposed qualified routes for [42](first-pass/42/README.md) and [43](first-pass/43/README.md).

## Did the agent initiate a calculation?

All 959 model requests exposed the compute action. The shared comparison cards were present in 848. Availability does not establish use.

[69](first-pass/69/record.json) contains the only explicit evidence request. At turn 21 the agent asked to preview step 3. Capping an open port at atom 75 would have changed the local substitution, so the tool returned a rejection. The agent tried confirmation again, rolled back the route and later reported the target as unattainable. No job was submitted. The [outcome table](results.md#use-of-evidence) counts this as one rejected call and zero successful previews.

This cohort provides no observation of how the agent uses a newly computed barrier. Pre-existing data in the [reference library](../evidence/README.md) were available at the start.

## Replay

From the repository root, the first command counts observed actions using the Python standard library. The second uses the [project dependencies](../README.md#启动) to reconstruct the original step feedback, including tentative candidates, distances and the agent's commit reasons. It also prints the original answer in plain text. The third verifies all records before reporting the automatic feedback counts. Replace the two-digit ID with any session from 01 to 89.

```sh
python cases/decisions.py
python cases/decisions.py --trace 64
python cases/decisions.py --geometry
```

The trace uses the recorded tool requests and the offline replay engine. TS labels in graph receipts describe proposed bond changes. Establishing a saddle point requires numerical evidence. Run `python test/assess_cases.py` to verify the full archive and reproduce the endpoint tables.
