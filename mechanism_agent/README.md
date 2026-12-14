# PAGenT — mechanism agent

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, the agent-assisted path from a research question to a traceable mechanism.

A single DeepSeek agent selects tools to build, run, inspect and review tasks on the polymer mechanism kernel. This package handles candidate generation only.

Requests and replies are either Chinese or English. The reply follows the language of the question. `--language zh` / `--language en`, and the `language` argument, apply when the question does not show a clear language, and they do not override a language already chosen from the question on a later review turn. The workbench language button changes only the interface.

Install the mechanism kernel dependencies, then `pip install -e ./mechanism_agent` from the repository root.

```sh
polymer-mechanism-agent setup
polymer-mechanism-agent ask "Find one thermal pathway from repeat [*:1]CC[*:2] to C=C without light or oxygen." --language en --session work/demo
polymer-mechanism-agent resume --session work/demo
```

Python API: `from polymer_mechanism_agent import ask`, then `ask(text, session_directory, language="en")`.

Configure the model API with `setup` or `ConfigureModel.pyw`. Saved-key encryption is Windows-only (DPAPI); the key is shown masked and is never written into session files. On Linux and macOS the key must be provided as `DEEPSEEK_API_KEY`. Private settings and session logs are not repository content. Session intent no longer stores a leftover `oxygen_molecules` count; supplied oxygen is only the explicit reactant inventory.

For a target search, add `--strategy goal_directed` to let the configured model prioritize generated branches. Omitting the option keeps the default search. The Python interface accepts `search_strategy="goal_directed"`; an existing checkpoint resumes with its saved strategy.

Every material is a repeat SMILES with one or two * continuation ports, an explicit finite context, or a mixture of small molecules. Example job files under mechanism/examples are engine benchmarks. Ask for a free product, a motif on the chain, several products, or the first few steps of an untargeted reaction network. For several products, say whether each only has to form along the path or must remain at the end. A path counts only when all of them are satisfied. A request such as “find one path within three steps” stops at the first hit. Saved checkpoints support continuation.

All research tools stay visible. There is no required classifier turn. `inspect_structure` reads the modeled input or the canvas, and `inspect_paths` reads a saved path. Both return facts and leave the turn open. `submit_mechanism` sends an ordered pathway for an engine check when the agent is ready to deliver it. A rejection names the storage gate that blocked the path, such as a light-driven task with no photon absorption. After a real attempt, `report_infeasible` can end the run when the stated constraints cannot be met together; the workbench shows that as a model conclusion that the task is not achievable. `select_intermediate` continues from a verified mixture. After the steps are accepted, `summarize_step` records each step's title and summary; the engine shows the verified structures itself. A request for a mechanism, a pathway, an elementary step, or how a product forms or is released is answered through the engine: define the material or context, build the task, verify the steps, and `submit_mechanism`. The agent does not skip that path because the step looks simple or textbook-like, and an illustration is not that answer. If the user explicitly says to answer without tools or without the engine, in English or Chinese, the reply may be given from knowledge and must say that it is unverified. Receipts returned to the model are English. A refusal uses one shape: status, reason_code, message, and detail. message is one English line and detail holds the structured data. The reply to the user still follows the language of the question. A search started from the conversation keeps the prepared depth and budgets. An unset depth uses 12 and does not change those budgets.

`define_material` is a periodic linear repeat. A radical, charge, or defect written into `repeat_smiles` is copied with every unit. A one-off radical, defect, or local intermediate uses `define_explicit_context` on a finite structure. Optional cutoff pairs name a known finite model boundary. They keep chain identity and the double-slash drawing mark. They do not change the reaction. An infinite continuation stays a repeat port, drawn with a dashed tail.

The workbench uses this entry point for live, model-selected task generation and review. Drawing tools update one working canvas directly; edits can be undone, and closing the editor saves the sketch without a model turn or a search. Incomplete sketches stay available for discussion. A requested search that uses `current` validates and snapshots the visible structure at that moment. `define_material` accepts a repeat with one or two * ports. Atoms without * are real atoms. A structure-only request can come before a reaction target.

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The workbench develops the mechanism-generation part of that direction and keeps real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands stay for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

That article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
