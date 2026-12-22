# PAGenT 0.9.1 · GPT-6.3-Astra low

[89 first answers](first-pass/README.md) · [Grades](grades.csv) · [Corrections](corrections/README.md) · [Session metrics](metrics.csv) · [Manifest](first-pass/manifest.json) · [Model comparison](../../README.md#first-session-study)

## First-pass assessment

**87 of 89 questions passed on the first answer (97.75%).** Codex assessed the submitted starting material, retained pathway and final answer under the [shared criteria](../grading.md#grading-criteria). Both partial passes involved stereochemistry in the starting sugar. Both cases passed after [feedback](corrections/README.md).

| Question set | Pass | Partial | Fail | First-pass rate |
| --- | ---: | ---: | ---: | ---: |
| Target reactions | 82 | 2 | 0 | 82/84 (97.62%) |
| Negative controls | 5 | 0 | 0 | 5/5 (100%) |
| All questions | 87 | 2 | 0 | 87/89 (97.75%) |

### Partial passes

- **[36 · Cellulose acetate](first-pass/36/README.md).** The two acetic acid proton relays support cleavage of the C6 acetate. The submitted repeat has the mirror configuration of the D-glucose scaffold at all five ring stereocenters. The [first correction](corrections/36/README.md) restored the scaffold and retained the two-step hydrolysis.
- **[79 · Hydroxyl radical attack on cellulose](first-pass/79/README.md).** The proposed oxidation at C5 gives the requested chain hydroperoxide. The initial sugar differs at C1, C2 and C3, including the anomeric configuration. The [second correction](corrections/79/README.md#correction-2) restored the configurations on both chains.

For this comparison, the reviewer capped the chain ends and removed acetate groups on copies of the submitted structures. The correction pages report the resulting assignments at C1–C5 against [β-D-glucopyranose, ChEBI 15903](https://www.ebi.ac.uk/chebi/CHEBI:15903). Each original structure remains in its case record.

### Decisions that affect interpretation

- [Case 73](first-pass/73/README.md) transfers the second oxygen to a thioether on a neighboring chain of the same material. The question specifies one thioether per chain. The answer explicitly states that an isolated single site could not support this route.
- [Case 84](first-pass/84/README.md) proposes backside attack at a primary methylene carbon and departure of a carboxylate. The answer explains the site choice and leaves the activation barrier open.

## Agent activity

The [shared protocol](../README.md#study-design) used separate sessions and evidence databases. The provider confirmed `gpt-6.3-astra` and `low` for all 829 completed responses. The archive counts completed responses. In [case 49](first-pass/49/README.md) the service rejected one request before returning a response. The same input was resubmitted within the original session.

| Observation | First sessions |
| --- | ---: |
| Targets satisfying both the declared endpoint and the offline query | 84/84 |
| Controls deemed infeasible | 5/5 |
| Retained chemical steps | 208 |
| Absorptions · intersystem crossings · relaxations | 18 · 1 · 1 |
| Withdrawals · rejected step checks | 14 · 2 |
| Requests containing comparison cards | 737 |
| Requests offering computation | 829 |
| New DFT jobs | 0 |

The [offline comparison](../README.md#offline-replication) checks the first-session records and their derived measurements against the shared execution snapshot. Each row of the grade and metric tables identifies the original answer by its SHA-256 digest.
