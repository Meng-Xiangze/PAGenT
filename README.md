# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.9.1 · [**89 cases**](#89-cases) · [Run locally](#run-the-workbench) · [Cite](CITATION.cff) · [Apache 2.0](LICENSE) · [中文工作台指南](workbench/README.md)

PAGenT is an AI agent for exploring polymer ageing and degradation. It turns a description of a material, its environment and an observed change into a proposed mechanism. The agent works on a numbered molecular graph, inspects the products of each proposed step and can revise its path before answering.

## 89 cases

Select a model to browse all 89 original answers and reaction diagrams. The last column links to the feedback and revised pathways for cases that did not pass on the first answer.

| Model and case index | First answer | After up to three corrections |
| --- | ---: | ---: |
| [DeepSeek Flash low](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases/deepseek-flash-low/first-pass) | 72/89 (80.90%) | [87/89 (97.75%)](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases/deepseek-flash-low/corrections) |
| [GPT-6.3-Astra low](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases/GPT6.3-Astra-Low/first-pass) | 87/89 (97.75%) | [89/89 (100%)](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases/GPT6.3-Astra-Low/corrections) |

[Compare results](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130#first-session-study) · [Study protocol and data](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases) · [View a nine-step mechanism](https://github.com/Meng-Xiangze/PAGenT/tree/5ba02aae055b73ca695186d01bf315d383445130/cases/GPT6.3-Astra-Low/first-pass/56)

## Run the workbench

Use Python 3.14 and Node.js 24. [Download the source ZIP](https://github.com/Meng-Xiangze/PAGenT/archive/refs/heads/main.zip) and extract it, or clone the current source without the historical data.

```sh
git clone --depth 1 https://github.com/Meng-Xiangze/PAGenT.git
cd PAGenT
```

In the project directory, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\activate.bat` in Windows Command Prompt, `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

On subsequent launches, run **`python PAGenT.py`** in the same environment. The workbench opens in your browser. If its usual port is busy, it picks an available one. Starting it again opens the existing workspace.

1. In **Settings**, choose **ChatGPT** to sign in through your browser or **API key** for DeepSeek and compatible services. Select a model and reasoning level, then **Save and use**.
2. Describe your material, conditions and observation. You can attach a structure with the drawing tool. Sending a request uses the selected provider.
3. Open **Mechanism** to inspect the starting material and individual steps. Select a molecule for a 3D view. Export HTML to share a self-contained report.

Language, unsent drafts and research history stay in your local workspace. Use `--data PATH` for a separate workspace. Local quantum chemistry uses an optional [DFT environment](dft/README.md).

## How the agent works

| Question | Operation |
| --- | --- |
| What material is present? | The agent specifies molecules, electronic states, repeat units, continuation ports and available supplies. A sampled copolymer or network retains its neighbours after withdrawal. |
| What can change? | Ten topology primitives check chemical edits. Absorption, intersystem crossing and relaxation have their own electronic records. |
| What evidence would help? | The agent can inspect a conformation, compare reference data, preview a small model or request an independent PySCF calculation. |
| What accounts for the product? | The engine checks the declared endpoint against the final pool and traces contributing events through the path. |

## Source map

| Area | Responsibility |
| --- | --- |
| [Agent](mechanism_agent/README.md) | Conversation, tool selection, commitment and withdrawal |
| [Engine](mechanism/README.md) | Graph edits, electronic events, material identity and expansion |
| [Evidence](evidence/README.md) · [DFT](dft/README.md) | Calculation data, stationary points, paths, scans and uncertainty |
| [Workbench](workbench/README.md) | Model connections, drawing, interactive molecular views and reports |
| [Software tests](test/README.md) | Implementation checks |
