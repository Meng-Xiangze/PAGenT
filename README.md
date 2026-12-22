# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

[Model comparison](#first-session-study) · [Feedback rounds](#revisions-after-feedback) · [Case archives](cases/README.md) · [Architecture](docs/architecture.md) · [Run locally](#run-the-workbench)

PAGenT is an AI agent for exploring polymer ageing and degradation. It turns a description of a material, its environment and an observed change into a proposed mechanism. The agent works on a numbered molecular graph, inspects the products of each proposed step and can revise its path before answering.

[![An excited backbone carbonyl followed by alpha cleavage to acyl and alkyl radical chain ends](cases/first-pass/60/path.svg)](cases/first-pass/60/README.md)

**[Flash case 60 · Photolysis of a PE ketone to acyl and alkyl radicals](cases/first-pass/60/README.md)** · The agent first proposes an n→π* excitation. It then cleaves the adjacent C–C bond. The ‡ diagram shows the proposed bond changes. [Case 59](cases/first-pass/59/README.md) starts from the same ketone and asks for different chain ends. There the agent proposes hydrogen transfer after absorption.

## First-session study

With the same PAGenT 0.9.1 agent, **GPT-6.3-Astra passed 87 of 89 questions (97.75%)** on the first answer and **DeepSeek Flash passed 72 (80.90%)**. Both ran at low reasoning effort. Each model received the [same 89 questions](cases/questions.jsonl) in order, with a fresh material pool and evidence database for each question. The agent could test and withdraw steps before submitting its answer. Only a [full pass](cases/grading.md#grading-criteria) counts toward the pass rate.

| First answer | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | ---: | ---: |
| Target reactions passed | 67/84 (79.76%) | 82/84 (97.62%) |
| Negative controls passed | 5/5 | 5/5 |
| Partial passes | 8 | 2 |
| Failures | 9 | 0 |
| **Overall pass rate** | **72/89 (80.90%)** | **87/89 (97.75%)** |
| Case records | [Flash first answers](cases/first-pass/README.md) | [Astra first answers](cases/astra/first-pass/README.md) |
| Assessments | [Flash grades](cases/grading.md) | [Astra grades](cases/astra/README.md#first-pass-assessment) |

With the agent, chemistry engine and initial inputs held constant, model choice appears to be the main driver of the 16.85 percentage point gap. Both models passed 71 questions. Astra alone passed 16, and Flash alone passed one.

Both earned partial credit on **case 36** for different reasons. [Flash](cases/first-pass/36/README.md) proposed a strained proton transfer during ester cleavage. [Astra](cases/astra/first-pass/36/README.md) used acetic acid to relay the proton but inverted all five stereocenters of the starting sugar.

## Revisions after feedback

Codex simulated a researcher's feedback for each partial pass or failure. The feedback identified a concern without giving a replacement structure or pathway. Each case continued from its own first session until it passed or received three corrections. The denominator stays at 89 throughout.

| Cumulative passes | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | ---: | ---: |
| First answer | 72/89 (80.90%) | 87/89 (97.75%) |
| After one correction | 84/89 (94.38%) | 88/89 (98.88%) |
| After two corrections | 86/89 (96.63%) | **89/89 (100%)** |
| After up to three corrections | **87/89 (97.75%)** | 89/89 (no further corrections) |
| Cases that passed after feedback | [15/17 (88.24%)](cases/corrections/README.md) | [2/2 (100%)](cases/astra/corrections/README.md) |
| Individual rounds | [25 corrections](cases/corrections/rounds.csv) | [3 corrections](cases/astra/corrections/rounds.csv) |

[Flash cases 64 and 73](cases/corrections/README.md#decisions-that-affect-interpretation) remained partial after three corrections. Astra corrected [case 36](cases/astra/corrections/36/README.md) after one round. In [case 79](cases/astra/corrections/79/README.md) its first revision inverted a previously correct center. The second revision corrected both cellulose chains.

### Structural checks and agent activity

| First-session observation | DeepSeek Flash low | GPT-6.3-Astra low |
| --- | ---: | ---: |
| Target products matching the offline query | 84/84 | 84/84 |
| Targets matching both the declared endpoint and the offline query | 82/84 | 84/84 |
| Controls explicitly deemed infeasible | 3/5 | 5/5 |
| Model responses | 1,014 | 829 |
| Retained chemical steps | 264 | 208 |
| Absorptions · intersystem crossings · relaxations | 18 · 0 · 1 | 18 · 1 · 1 |
| Rejected step checks | 14 | 2 |
| Local DFT attempts · completed | 1 · 0 | 0 · 0 |
| Per-case measurements | [Flash CSV](cases/metrics.csv) | [Astra CSV](cases/astra/metrics.csv) |

The identical offline product counts conceal differences in starting structures and elementary steps. Chemical review also considered the stated conditions and the limitations acknowledged in each answer. These results describe one run per model under the [shared protocol](cases/README.md). [Replay both studies offline](cases/README.md#offline-replication).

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
