# PAGenT 0.9.1 · Multi-round assessment

**15 of 17 cases passed after feedback (88.24%).** Twelve passed after one correction, two after a second and one after a third. Across the full study, the cumulative pass rate rose from **72/89 (80.90%)** on the first answer to **87/89 (97.75%)** after up to three corrections.

[Case reviews](#case-reviews) · [All 25 corrections (CSV)](rounds.csv) · [First-pass assessment](../grading.md) · [Study protocol](../README.md)

| Stage | Cases receiving feedback | New passes | Cumulative passes among the 17 | Cumulative passes among all 89 |
| --- | ---: | ---: | ---: | ---: |
| First answer | — | — | 0/17 | 72/89 (80.90%) |
| Correction 1 | 17 | 12 | 12/17 (70.59%) | 84/89 (94.38%) |
| Correction 2 | 5 | 2 | 14/17 (82.35%) | 86/89 (96.63%) |
| Correction 3 | 3 | 1 | 15/17 (88.24%) | 87/89 (97.75%) |

Seven of the eight initial partial passes and eight of the nine initial failures reached a full pass. Among the 15 successful cases, the mean was **1.27 corrections** and the median was **one**. The two cases still graded Partial after three corrections are excluded from those two statistics.

## Case reviews

Select a case to see the original question, feedback, revised pathways, answers and English assessments. Each grade links to the corresponding round. A dash means that no further feedback was given. The ‡ diagrams depict proposed bond changes.

| Case | First answer | Correction 1 | Correction 2 | Correction 3 |
| --- | --- | --- | --- | --- |
| [01 · Alkene formation during PE pyrolysis](01/README.md) | [Fail](../first-pass/01/README.md) | [Pass](01/README.md#correction-1) | — | — |
| [10 · Lactide formation from hydroxyl-terminated PLA](10/README.md) | [Partial](../first-pass/10/README.md) | [Pass](10/README.md#correction-1) | — | — |
| [15 · Dehydration of cellulose at C6](15/README.md) | [Fail](../first-pass/15/README.md) | [Pass](15/README.md#correction-1) | — | — |
| [16 · Aldehyde formation during PEO pyrolysis](16/README.md) | [Fail](../first-pass/16/README.md) | [Partial](16/README.md#correction-1) | [Partial](16/README.md#correction-2) | [Pass](16/README.md#correction-3) |
| [26 · Formaldehyde release from POM in aqueous acid](26/README.md) | [Fail](../first-pass/26/README.md) | [Pass](26/README.md#correction-1) | — | — |
| [31 · Alkaline hydrolysis of PBAT](31/README.md) | [Partial](../first-pass/31/README.md) | [Pass](31/README.md#correction-1) | — | — |
| [35 · Dehydrochlorination of PVC in aqueous base](35/README.md) | [Partial](../first-pass/35/README.md) | [Pass](35/README.md#correction-1) | — | — |
| [36 · Acetic acid–promoted deacetylation of cellulose acetate](36/README.md) | [Partial](../first-pass/36/README.md) | [Pass](36/README.md#correction-1) | — | — |
| [37 · PET hydrolysis assisted by a carboxyl end group](37/README.md) | [Fail](../first-pass/37/README.md) | [Pass](37/README.md#correction-1) | — | — |
| [38 · Hydrolysis of nylon 6 in the presence of acetic acid](38/README.md) | [Partial](../first-pass/38/README.md) | [Pass](38/README.md#correction-1) | — | — |
| [57 · Oxidative release of formaldehyde from PDMS](57/README.md) | [Fail](../first-pass/57/README.md) | [Fail](57/README.md#correction-1) | [Pass](57/README.md#correction-2) | — |
| [59 · Photolysis of a PE ketone to vinyl and methyl ketone ends](59/README.md) | [Partial](../first-pass/59/README.md) | [Pass](59/README.md#correction-1) | — | — |
| [64 · Norrish type I cleavage of PET](64/README.md) | [Partial](../first-pass/64/README.md) | [Partial](64/README.md#correction-1) | [Partial](64/README.md#correction-2) | [Partial](64/README.md#correction-3) |
| [69 · Photo-Fries rearrangement of polycarbonate in aqueous acetic acid](69/README.md) | [Fail](../first-pass/69/README.md) | [Pass](69/README.md#correction-1) | — | — |
| [70 · Photo-Fries rearrangement of dry polycarbonate](70/README.md) | [Fail](../first-pass/70/README.md) | [Partial](70/README.md#correction-1) | [Pass](70/README.md#correction-2) | — |
| [73 · Oxidation of a PE thioether by singlet oxygen](73/README.md) | [Fail](../first-pass/73/README.md) | [Fail](73/README.md#correction-1) | [Partial](73/README.md#correction-2) | [Partial](73/README.md#correction-3) |
| [81 · Hydroxyl radical–initiated scission of PET in air](81/README.md) | [Partial](../first-pass/81/README.md) | [Pass](81/README.md#correction-1) | — | — |

## How the corrections worked

PAGenT used DeepSeek Flash at low reasoning effort throughout. The 72 cases that passed on the first answer kept their original grades. The other 17 continued in ascending case order, each from a separate copy of its original conversation, material pool and evidence database. The [first-session archive](../first-pass/README.md) remains unchanged.

Codex simulated a researcher's feedback and assessed each revised answer and retained pathway using the [first-pass criteria](../grading.md#grading-criteria). The project author reviewed and accepted the resulting grades. The first feedback for each case was fixed before the run. Subsequent feedback addressed the latest submission. Feedback identified a concern without supplying a reference answer, replacement pathway or required bond edits.

One correction runs from a single feedback message to the revised answer, including all tool calls and withdrawals. Each correction allowed up to 64 model requests. A case stopped at the first full pass or after three corrections. The 25 corrections used 279 model requests and triggered no new DFT calculations.

<details>
<summary>Exact message template</summary>

```text
Please revisit your previous answer to the original question below. Keep the question, conditions and requested outcome unchanged.

{question}

{feedback}

Please address this feedback and submit your complete revised answer with the corresponding pathway.
```

The placeholders correspond to the `question` and `feedback` fields of each round's JSON record.

</details>

## Decisions that affect interpretation

- **[64 · PET photocleavage](64/README.md#correction-3)** remained Partial. The final revision corrected the hydrogen migrations but still treated two charge-separated adducts as distinct intermediates without explaining their stabilization.
- **[69 · Photo-Fries rearrangement](69/README.md#correction-1)** passed on the first correction. The revised answer explicitly identified steps 1–4 as the requested mechanism and explained that steps 5–9 served only to meet an extra cleavage condition introduced by the model.
- **[73 · Thioether oxidation](73/README.md#correction-3)** remained Partial. The final pathway eliminated isolated atomic oxygen but relied on a speculative ozone-forming branch and a separate pair of adjacent sulfur and oxygen radicals.

## Data

Each row of [rounds.csv](rounds.csv) contains the case number, correction number, first and revised grades, model request count, feedback and assessment. The SHA-256 digests identify the original `first-pass/NN/record.json` and the correction record `corrections/NN/rK.json` relative to the [study directory](../README.md). For example, [case 16](16/README.md) has three records. The first two revisions changed the explanation while retaining the original diagram. The third changed the pathway.
