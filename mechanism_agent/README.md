# PAGenT — mechanism agent

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, the agent-assisted path from a research question to a traceable mechanism.

A single DeepSeek agent selects tools to build, run, inspect and review tasks on the polymer mechanism kernel. This package handles candidate generation only.

Requests and replies are either Chinese or English. Pass `language` to the Python API, or `--language zh` / `--language en` on the command line. The workbench language button sends the same choice. Omitting it keeps the language already stored in the session; a new session starts in Chinese until you choose English.

Install the mechanism kernel dependencies, then `pip install -e ./mechanism_agent` from the repository root.

```sh
polymer-mechanism-agent setup
polymer-mechanism-agent ask "Find one PMMA pyrolysis pathway to MMA without light or oxygen." --language en --session work/demo
polymer-mechanism-agent ask "研究PMMA无光无氧热解生成MMA的机理，找一条" --language zh --session work/demo-zh
polymer-mechanism-agent resume --session work/demo
```

Python API: `from polymer_mechanism_agent import ask`, then `ask(text, session_directory, language="en")`.

Configure the model API with `setup` or `ConfigureModel.pyw`. Saved Windows API keys stay encrypted and are shown masked. `DEEPSEEK_API_KEY` also works. Private settings and session logs are not repository content.

The starter catalog contains PE, PP, PMMA, PS, PVC and PDMS. The kernel accepts further task configurations. Missing material, target or conditions produce a clarification question in the selected language. Search settings support a minimum path count or a fixed depth, plus an independent wall-clock limit. Saved checkpoints support an approved continuation. Reaction rules and recorded benchmark results are unchanged.

The workbench uses this entry point for live, model-selected task generation and review. Material abbreviations are shortcuts. Drawing tools update one working canvas directly; edits can be undone, and closing the editor saves the sketch without a model turn or a search. Incomplete sketches stay available for discussion. A requested search that uses `current` validates and snapshots the visible structure at that moment. Named catalog materials remain separate choices. `define_material` also accepts an explicitly described two-port repeat. A structure-only request can come before a reaction target.

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The workbench develops the mechanism-generation part of that direction and keeps real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands stay for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

That article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
