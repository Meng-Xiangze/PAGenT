# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

[Browse 89 first answers](cases/first-pass/README.md) · [First-pass assessment](cases/grading.md) · [Multi-round assessment](cases/corrections/README.md) · [Study protocol](cases/README.md) · [Architecture](docs/architecture.md) · [Run locally](#run-the-workbench)

PAGenT is an AI agent for exploring polymer ageing and degradation. It turns a description of a material, its environment and an observed change into a proposed mechanism. The agent works on a numbered molecular graph, inspects the products of each proposed step and can revise its path before answering.

[![An excited backbone carbonyl followed by alpha cleavage to acyl and alkyl radical chain ends](cases/first-pass/60/path.svg)](cases/first-pass/60/README.md)

**[Case 60 · Photolysis of a PE ketone to acyl and alkyl radicals](cases/first-pass/60/README.md)** · The agent first proposes an n→π* excitation. It then cleaves the adjacent C–C bond. The ‡ diagram shows the proposed bond changes. [Case 59](cases/first-pass/59/README.md) starts from the same ketone and asks for different chain ends. There the agent proposes hydrogen transfer after absorption.

## First-session study

**PAGenT passed 72 of 89 questions on the first attempt (80.90%).** DeepSeek Flash ran at low reasoning effort in one session per question, with a separate material pool and computational database for each session. The [assessment](cases/grading.md) covers the answer and pathway retained at the end of each session. Only a full pass counts toward the first-pass rate.

| Question set | Pass | Partial | Fail | First-pass rate |
| --- | ---: | ---: | ---: | ---: |
| Target reactions | 67 | 8 | 9 | 67/84 (79.76%) |
| Negative controls | 5 | 0 | 0 | 5/5 (100%) |
| **All questions** | **72** | **8** | **9** | **72/89 (80.90%)** |

[All 89 grades (CSV)](cases/grades.csv) · [Comments on partial passes](cases/grading.md#partial) · [Comments on failures](cases/grading.md#fail)

### Structural checks and agent activity

| Observation | Result |
| --- | ---: |
| Target prompts matching the offline graph query | 84 / 84 |
| Target prompts matching both the declared endpoint and the offline query | 82 / 84 |
| Negative controls for which the agent declined the requested pathway | 3 / 5 |
| Chemical events retained across all sessions | 264 |
| Absorptions · intersystem crossings · relaxations | 18 · 0 · 1 |
| Local DFT jobs submitted · completed | 1 · 0 |

The graph checks measure structural agreement. For example, [case 31](cases/first-pass/31/README.md) matched both endpoint queries but received a partial grade because its starting polymer was missing a methylene group. On the five controls, the agent declined three requests and identified specific limitations in the two pathways it proposed. See [how the answers were graded](cases/grading.md#grading-criteria).

[Session metrics](cases/results.md) · [Per-case data](cases/metrics.csv) · [Offline replication](cases/README.md#offline-replication) · [Reproducibility manifest](cases/first-pass/manifest.json)

## Revisions after feedback

**15 of the 17 remaining cases passed after up to three corrections (88.24%).** Codex simulated a researcher's feedback by identifying issues without supplying a replacement mechanism. DeepSeek Flash continued those 17 sessions at low reasoning effort. The 72 cases that passed on the first attempt received no feedback.

| Feedback rounds completed | Newly passed | Cumulative pass rate |
| --- | ---: | ---: |
| 1 | 12 | 84/89 (94.38%) |
| 2 | 2 | 86/89 (96.63%) |
| 3 | 1 | **87/89 (97.75%)** |

In [case 16](cases/corrections/16/README.md), the first two revisions changed the explanation. Only the third changed the pathway. [Cases 64 and 73](cases/corrections/README.md#decisions-that-affect-interpretation) remained partial passes.

[Review all 17 cases](cases/corrections/README.md#case-reviews) · [Feedback and assessments for all 25 corrections (CSV)](cases/corrections/rounds.csv)

## How the agent works

| Question | Operation |
| --- | --- |
| What material is present? | The agent specifies molecules, electronic states, repeat units, continuation ports and available supplies. A sampled copolymer or network retains its neighbours after withdrawal. |
| What can change? | Ten topology primitives check chemical edits. Absorption, intersystem crossing and relaxation have their own electronic records. |
| What evidence would help? | The agent can inspect a conformation, compare reference data, preview a small model or request an independent PySCF calculation. |
| What accounts for the product? | The engine checks the declared endpoint against the final pool and traces contributing events through the path. |

## Run the workbench

The study environment uses Python 3.14 and Node.js 24. From a source checkout, run

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

Use **Settings** to configure a model connection for new research. The calculation worker uses a [separate Python environment](dft/README.md). The workbench also reads archived studies offline.

## Source map

| Area | Responsibility |
| --- | --- |
| [Agent](mechanism_agent/README.md) | Conversation, tool selection, commitment and withdrawal |
| [Engine](mechanism/README.md) | Graph edits, electronic events, material identity and expansion |
| [Evidence](evidence/README.md) · [DFT](dft/README.md) | Calculation data, stationary points, paths, scans and uncertainty |
| [Workbench](workbench/README.md) | Drawing, interactive molecular views and the case reader |
| [Study](cases/README.md) · [Scripts](scripts) | Questions, first sessions, export, replay and analysis |
| [Software tests](test/README.md) | Implementation and numerical checks |
