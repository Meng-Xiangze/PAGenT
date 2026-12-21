# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

PAGenT is an AI agent for proposing polymer ageing and degradation mechanisms. Give it a material, its environment and an observation. It builds a numbered molecular graph, proposes elementary events, inspects the consequences and can retract a choice. The resulting pathway can be followed atom by atom.

[Study protocol](cases/README.md) · [Architecture](docs/architecture.md) · [Workbench](workbench/README.md) · [Computational methods](dft/README.md)

## How the agent works

| Decision | What the system records |
| --- | --- |
| What material is present? | Starting molecules, electronic states, repeat units, continuation ports and available supplies. A sampled copolymer or network keeps the same neighbours after a rollback. |
| What can change? | The model names atoms and proposes an event. Ten topology primitives check chemical edits. Absorption, intersystem crossing and relaxation have their own electronic records. |
| What evidence would help? | The agent can inspect a conformation, compare literature data, preview a small reaction model and request an independent PySCF calculation. |
| Where does the pathway end? | The engine matches the declared endpoint against the retained material pool and traces relevant changes back through the path. |

PAGenT proposes hypotheses. Graph consistency, computed evidence and chemical judgement answer different questions.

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
