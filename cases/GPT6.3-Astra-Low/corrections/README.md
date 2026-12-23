# PAGenT 0.9.1 · GPT-6.3-Astra low · Corrections

[First-pass assessment](../README.md) · [All three rounds](rounds.csv) · [Study protocol](../../README.md#follow-up-study)

**Both cases passed after feedback.** One passed after a single correction and the other after two. The cumulative pass rate for the original 92 questions rose from 90/92 (97.83%) to 91/92 (98.91%) and then to 92/92 (100%).

| Case | First answer | Correction 1 | Correction 2 | Model responses after feedback |
| --- | --- | --- | --- | ---: |
| [36 · Cellulose acetate](36/README.md) | [Partial](../first-pass/36/README.md) | [Pass](36/README.md#correction-1) | — | 12 |
| [79 · Cellulose oxidation](79/README.md) | [Partial](../first-pass/79/README.md) | [Partial](79/README.md#correction-1) | [Pass](79/README.md#correction-2) | 11 + 10 |

The two cases continued in order on private copies of their original conversations, material pools and evidence databases. Each correction allowed up to 64 model responses. The stopping rule was a full pass or three corrections. All 33 responses used GPT-6.3-Astra at low reasoning effort. Neither session requested a DFT calculation.

## Feedback

Codex simulated a researcher and assessed each submission. The same first feedback was fixed for both cases before the first correction.

> Please check whether the stereochemistry of the starting structure you actually submitted matches the polymer named in the question.

Only case 79 received a second correction.

> The revised starting structure still does not match the named polymer. Please independently check the stereochemistry of the entire sugar residue as encoded, taking account of the atom order in your SMILES.

The [shared message template](../../README.md#feedback-message-template) included the original question and requested a complete revised answer and pathway. Feedback omitted the affected sites, their number and the reference structure. Site-specific assessments were kept outside the conversation.

## Records

The [round table](rounds.csv) identifies the first answer and each correction by SHA-256. Each case page presents the submitted structures, feedback, assignments, answer and retained pathway. The ‡ diagrams show proposed bond changes.
