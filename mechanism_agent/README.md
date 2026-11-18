# PAGenT — mechanism agent

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, reflecting the agent-assisted workflow from a research question to traceable reaction mechanisms.

**PAGenT｜高分子老化基因组与机理生成工具集**。“Gen”兼指Genome（基因组）与Generation（生成），“T”代表Toolkits（工具集）；名称读起来呼应“Polymer Agent”，对应从研究问题出发、由agent调用工具探索机理的工作方式。

A single DeepSeek agent selects tools to build, run, inspect and review tasks using the existing polymer mechanism kernel. This package handles candidate generation only.

Install the mechanism kernel dependencies, then `pip install -e mechanism_agent`. In this workspace the directory is `outputs/mechanism_agent`.

```sh
polymer-mechanism-agent setup
polymer-mechanism-agent ask "研究PMMA无光无氧热解生成MMA的机理，找一条" --session work/demo
polymer-mechanism-agent resume --session work/demo
```

Python API: `from polymer_mechanism_agent import ask`; call `ask(text, session_directory)`.

Configure the model API with `setup` or `ConfigureModel.pyw`. Saved Windows API keys remain encrypted and are shown as a mask. Alternatively use `DEEPSEEK_API_KEY`. Private settings and session logs are not repository content.

The starter model catalog contains PE, PP, PMMA, PS, PVC and PDMS. The underlying kernel supports additional task configurations. Missing material, target or conditions cause a clarification question. Search settings support minimum path count or fixed depth, and an independent wall-clock limit. Saved checkpoints support approved continuation. Reaction rules and existing benchmark records are unchanged.

The bilingual workbench now uses this entry point for live model-selected task generation and review. Material abbreviations are shortcuts. AI drawing tools update one working canvas directly; edits can be undone, and closing the editor saves the sketch without starting a model turn or search. Incomplete sketches remain available for discussion. A user-requested search using `current` validates and snapshots the visible structure at that point; named catalog materials remain separate choices. `define_material` also accepts explicitly described two-port repeats. Structure-only requests can precede a reaction target. See the sibling workbench validation records for bilingual PMMA, checkpoint resume and published-material language experiments.

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

中文名称：**PAGenT｜高分子老化基因组 · 机理生成工作台**。上述文章是研究理念来源；具体反应规则的证据仍分别记录。
