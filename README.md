# PAGenT

**Polymer Ageing Genome / Generation Toolkits**

在本分支，描述聚合物、反应环境和想解释的现象，或直接画起始结构。DeepSeek Flash low 提出候选机理，引擎按十条拓扑基元逐步核对。结果页可以放大反应图、查看本次资料、追问原子去向。缺少可比数据时可保留假说，或在本机提交小模型计算。

[工作台使用说明](workbench/README.md) · [八张架构图](docs/architecture.md) · [文献资料、补算与 89 例离线核对](docs/barrier-db-notes/flash-evidence.md)

![单模型工作台概览](docs/architecture.svg)

A single model proposes one candidate route under the stated conditions. The engine checks atom-level transformations. The model can consult a compact snapshot of computed evidence and request local calculations. Each step remains a hypothesis about the chemistry. Structural checks alone cannot establish the dominant pathway.

The main conversation has no separate reviewer, search over candidate routes or chemistry-specific rule authoring. The workbench retains dedicated editors and readers for earlier research records.

## Quick start

From the repository root. The first line is needed once. The recorded environment uses Python 3.14. The web interface ships with the package.

```sh
python -m pip install -r requirements.txt -e ./mechanism_agent -e ./workbench
python PAGenT.py
```

A fresh configuration selects `deepseek-flash` with low reasoning effort. Existing settings are preserved. Keep the server running. Use **Settings** for the model connection and language. On Windows you can save an encrypted API key. On Linux and macOS set the `DEEPSEEK_API_KEY` environment variable. Sending a research request or using a model-assisted editor can incur provider charges. Browsing saved calculations and running PySCF locally do not require a model call.

### Writing a task prompt

Describe the material, the temperature or illumination, available species and the observation to explain. State which supplies can be replenished and any restriction on the target position. You can also draw the starting structure or paste SMILES. A chain continuation mark alone cannot establish a functional group beyond the visible atoms.

### Reopening your research

Select the conversation in the sidebar or use task history. A saved conversation uses its original evidence snapshot. Data is stored in the per-user PAGenT folder unless you set `POLYMER_UI_DATA`. An existing `expert_notes.json` takes priority over the short notes bundled on this branch.

## How a turn uses tools

In a fresh research session, Flash reads the problem and records the material and observable structural goal with `define_structure`. The numbered pool unlocks the reaction tools, rule cards, notes and calculation table. The same model proposes an atom-mapped step with `check_steps`, then decides on the temporary product with `decide_rearrangement`. A successful decision advances the pool. An accepted step can be withdrawn. The engine derives captions from the committed steps. The model confirms the current path with `confirm_path`. The engine checks declared structural targets against the final pool and marks open questions as unverified. [Architecture and implementation links](docs/architecture.md)

The [material pool](docs/architecture.md#03物料池) supports known repeat units and explicitly assumed statistical samples. A sample fixes the graph before any site is opened. Changing the order of expansion or withdrawing a step preserves its neighbours.

The optional `evidence` tool shares a local queue with the GUI. Only a small curated selection from the full catalog is included in the prompt. Unverified leads, incomplete jobs and new calculations are never added automatically. The interface provides separate views of the full catalog and the material available in a specific session.

## Live cases

The [case archive](cases/live-cases/) includes 89 questions and two historical sets of Flash low sessions. [Offline replay](docs/barrier-db-notes/flash-evidence.md#89-例离线验证) checks the retained decisions, 469 steps in total, through the engine and conversation protocol. These are historical choices. These replays do not measure independent model performance.

## Windows portable build

`packaging/runtime_manifest.py` chooses the files in the Windows zip: the mechanism engine, the `mechanism_agent` and `workbench` packages, bundled examples, `PAGenT.py`, and the root `LICENSE`. The workbench listens on `127.0.0.1:8765`. Reports, the removed legacy engine, and API keys stay out of the zip.

`packaging/windows/build.py` assembles the Windows x64 portable zip. The package name on this line is `PAGenT-0.7.1-Windows-x64`. GitHub Actions builds it when `release/v0.7.1` is updated, and on a pull request or a manual run. See [packaging/windows/README.md](packaging/windows/README.md). The package version stays 0.7.1 so the zip name and the `release/v0.7.1` branch stay aligned; the pip packages themselves are still version 0.1.0.

## Research and reproduction

- [Workbench guide](workbench/README.md)
- [Mechanism kernel](mechanism/README.md)
- [Mechanism agent](mechanism_agent/README.md)
- [Optional DFT worker and installation](dft/README.md)
- [Archived live cases](cases/live-cases/)
- [Earlier DeepSeek catalog](cases/deepseek-cases.md)
- [Chemistry tests](test/README.md)
- [Windows portable build](packaging/windows/README.md)

PAGenT combines local chemical rules, explicit reactant inventories and expandable polymer structures. Each selected path records how a product forms and whether it is released from the chain. The name connects the polymer ageing **genome** with pathway **generation** and echoes “Polymer Agent.”

Meng, X.; Yang, R. *Polymer aging genome: from lifetime prediction to lifetime control.* Chinese Science Bulletin (2025). [Concept paper](https://doi.org/10.1360/CSB-2025-5626)

## License

PAGenT is released under the Apache License, Version 2.0 (`Apache-2.0`). See [LICENSE](LICENSE).
