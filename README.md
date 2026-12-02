# PAGenT

**Polymer Ageing Genome / Generation Toolkits**

Describe or draw a polymer, set the reaction conditions and the target product, and search candidate mechanisms. Inspect each bond change and where a product comes from, then export figures and research data. PAGenT’s purpose is to give at least one plausible, comparable reference pathway under the supplies you state, for example why material A releases CO₂ and material B does not, so the pathway does not have to be guessed. That pathway is explicit and may be non-definitive; you check it afterwards by quantum chemistry or characterization, such as EPR of intermediates. A lab that measures CO₂ from aging but cannot explain its origin can use the proposed pathway’s intermediates, such as alkoxyl radicals and carbonyl products, as concrete targets for EPR or pyrolysis-GC/MS. Detecting them fills in the CO₂ pathway, and calculation and experiment cross-validate each other. The workbench is in Chinese or English. The language control in the top bar changes the interface and is remembered in the browser. The written answer follows the language of the question.

## Research vision: extensible chemical knowledge

Polymer ageing research often investigates individual reactions, products, or material-specific mechanisms in isolation. Demonstrating that a reaction is possible does not establish that it is the unique or dominant pathway. PAGenT aims to make these scattered findings reusable as explicit chemical knowledge, so that researchers can generate comparable mechanistic hypotheses under stated conditions rather than having to guess a complete pathway from scratch.

The current toolkit focuses on generating traceable candidate pathways. The longer-term goal is to let researchers extend the reaction rules according to their own scientific questions, without requiring the original developers to anticipate every polymer, reaction family, or ageing environment.

A proposed workflow is:

1. Describe a material, reaction conditions, and a research target.
2. Explore candidate pathways using the existing rules.
3. If a relevant reaction is missing, use the agent to help formulate a new local rule, including its applicability, bond and electronic-state changes, evidence, and positive and negative test cases.
4. Test and review the rule before enabling it, then use it together with existing rules to explore further pathways.
5. Refine the chemical hypothesis and its supporting rules in light of quantum-chemical calculations and experimental characterization.

The aim is to turn individual research findings into executable, versioned and reusable chemical rules. A rule developed for one polymer may thereby support investigations of other materials with compatible local chemistry. Over time, shared and independently reviewed rules could help connect previously isolated studies and build a growing body of polymer ageing knowledge. Rule sharing, attribution and community review are longer-term directions, not established services.

**Added rules.** Built-in steps stay the reaction engine. A literature rule or a user rule uses that same mapped template and is stored in `added_rules.json` in the PAGenT data folder, not in the package. The checks are written once in [docs/rule-standard.md](docs/rule-standard.md). The model sees that text when it proposes a rule. A literature rule is stored only when it parses, balances, is one elementary step, cites a source, and fires on the test molecule. A user rule may skip the citation and the elementary-step requirement; a failed elementary check is a warning, and any step that uses it is labelled user-asserted, not literature-verified. The Rule library page lists both kinds. Its + button opens a chat on the same session machinery. A task can include or leave out the added rules.

A rule passing software checks is not proof of physical feasibility, and a generated pathway is not a unique mechanism or a prediction of its contribution to ageing. Quantum chemistry and experiments remain essential to distinguish competing hypotheses. This distinction is central to the polymer ageing genome vision: from isolated explanations toward cumulative, testable chemical knowledge that may ultimately support lifetime control.

## Quick start

From the repository root. The first line is needed once. The recorded environment uses Python 3.14. The web interface ships with the package.

```sh
python -m pip install -r requirements.txt -e ./mechanism_agent -e ./workbench
python PAGenT.py
```

Leave the terminal open. In the browser, open **Model settings** and configure DeepSeek. On Windows the API key can be saved encrypted with DPAPI. That encryption is Windows-only: on Linux and macOS the key must come from the `DEEPSEEK_API_KEY` environment variable, and the form should be saved without typing the key. Then enter a request such as:

> Find one thermal pathway from repeat [*:1]CC[*:2] to C=C without light or oxygen.

Click a step to see the bond edits and products. In the same conversation you can ask “Which atoms gained or lost a bond in step 2?” or “Where did the oxygen go on that branch?” PAGenT reads the saved structures. **Export** saves the figure, data, or a report in the selected language. The home page also opens saved examples.

The command-line agent takes the same choice:

```sh
polymer-mechanism-agent ask "Find one thermal pathway from repeat [*:1]CC[*:2] to C=C without light or oxygen." --language en --session work/demo
```

For a target-product search, add “use goal-directed search” to your request or pass
`--strategy goal_directed` to the agent. With this option, your configured DeepSeek
model chooses which generated branches to explore next. The default adaptive search
uses the local queue. Both use the same reaction rules and product checks.

### Writing a task prompt

Name the starting material, which reactants are present, and which of them are in unlimited supply. Also name the product or products to form or release. You can name several. For each one, say whether it only has to appear along the way or must still be in the mixture at the end. A path counts only when every one is satisfied.

A condition you state is followed exactly. A condition you leave out is filled with a reasonable reading and shown as an assumed condition; the run does not stop to ask. State the reactants that matter. You do not need a wavelength, a temperature, a reaction time, or a rate: those absolute kinetics are out of scope. PAGenT does not assign a bond-dissociation energy, a quantum yield, or a required light source. An unlikely path is still reported, with the assumption that says why it was used. A later energy calculation can judge feasibility.

These supplies are unlimited when the regime calls for them, unless you say otherwise:

- the ordinary polymer chain
- O₂ under thermo-oxidative or photo-oxidative conditions
- photons under photolysis or photo-oxidation (no wavelength means terrestrial sunlight)
- H₃O⁺ and water under acid catalysis, or OH⁻ and water under base catalysis
- any species you call abundant, for example “ample hydroxyl radicals” means HO• is unlimited

Anything else is not added from outside unless you name it or it forms in the mechanism. Thermo-oxidative conditions do not add light. ¹O₂, HO• and O₂·⁻ are not added as external reactants; they appear only if an earlier step makes them. Resonance is not a step. The engine redraws a fixed connectivity and matches the same rules on every drawing; a proposal that lists only bond changes still receives the charge and radical moves that redrawing implies. `scripts/resonance_dryrun.py` lists those drawings for a set of SMILES without calling a model. Thermal or thermo-oxidative aging does not need a temperature. Four-centre X–Y addition and elimination are enumerated with the other ground-state steps, and the model decides whether that step is the path. A ground-state C–C homolysis when you asked only for light and the polymer does not absorb is written as an assumed condition: the channel was used to reach the product, and photons were not used.

The prompt should describe one normal, well-defined pathway, for example “starts with backbone cleavage, then releases free methyl methacrylate.” Do not offer alternative routes in the same prompt.

Avoid ambiguous wording. “X or Y” options, vague hedges, and parenthetical asides can steer the model toward an unintended structure. Do not write, for example, “…passes through a polymer-terminal radical or a radical generated by backbone cleavage…”

> Consider poly(methyl methacrylate) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that starts with cleavage of the polymer backbone to generate a radical, and then releases free methyl methacrylate. Show where the radical originates and draw the species present immediately after the first methyl methacrylate release.

### Reopening your research

- Closing the browser leaves the search running. Reopen the address shown in the terminal and use the task history.
- Press **Ctrl+C** in the terminal to save and stop. The next launch continues the same task.
- If the page says the connection was lost, run `python PAGenT.py` again and leave the page open.
- Task data goes to the per-user PAGenT folder (`%LOCALAPPDATA%\PAGenT` on Windows, `~/Library/Application Support/PAGenT` on macOS, `$XDG_DATA_HOME/PAGenT` or `~/.local/share/PAGenT` on Linux). `--data` and `POLYMER_UI_DATA` override that. If this repository already has `work/polymer_ui`, that folder is kept and the terminal says so once. A relative `--data` path is resolved from the current terminal.

## Optional public-web sources

Start PAGenT with `TAVILY_API_KEY` in its environment to enable the read-only
`web_search` and `read_source` tools. The key is separate from the DeepSeek key;
it is never placed in task records or sent to the model. Public search terms
and requested public URLs go to Tavily; the source focus is applied locally.
Do not use the tools for unpublished or private research details. Search
snippets are leads, not evidence. Source failures or suspicious bodies are
reported separately. The first version reads source text only: figures and
image-only PDFs are not inspected. Returned image links are unverified leads. Use an accessible primary source or ask
for the missing figure instead of inferring a structure from its caption.

## Harness design philosophy: hypothesize boldly, verify rigorously

PAGenT aims to make full use of the native reasoning capabilities of large language models. Its guiding principle is **trust the model's reasoning, rigorously verify its results**: give the agent room to formulate hypotheses, select tools, explore alternatives, reconsider assumptions and recover from failed attempts, while using deterministic chemical tools to check structures, bond edits, material inventories, electronic-state bookkeeping and pathway consistency.

The harness is developed by generalization and simplification rather than by accumulating case-specific patches. Tests are valuable for exposing failures, identifying underlying causes and assessing transfer to unfamiliar problems; they should not become instructions for how the model must reason about each individual case. Prefer improvements to general tool contracts, chemical rules and informative feedback over special-case prompts, hard-coded workflows or additional orchestration layers. Where possible, remove redundant instructions, unnecessary restrictions and intermediate decision steps rather than adding them. Stability through subtraction is a design objective, not a claim that every current implementation already achieves it.

Scientific exploration requires the freedom to propose hypotheses that may be wrong. The harness should make those hypotheses testable, errors discoverable and unsuccessful attempts recoverable, rather than attempt to prevent every incorrect hypothesis in advance. **Hypothesize boldly, verify rigorously.**

## How a turn uses tools

The agent sees its research tools on every turn. There is no required classifier turn before it can answer, draw, model, or search. `inspect_structure` and `inspect_paths` return facts in that same turn and do not end it. A request for a mechanism, a pathway, an elementary step, or how a product forms or is released goes through the engine: define the material or context, build the task, verify the steps, and `submit_mechanism`. The agent does not treat that request as a knowledge question because it looks like one textbook step, and an illustration is not the answer. An explicit instruction to answer without tools or without the engine, in English or Chinese, is the only exception, and that reply must say it is unverified. When a pathway is ready to deliver, the agent calls `submit_mechanism` with the ordered mapped steps. `select_intermediate` continues from a verified mixture without rebuilding the task. `draw_chemistry` inserts a structure or a reaction drawing into the chat. Tool receipts sent back to the model are English. A refusal names its cause with status, reason_code, message, and detail. message is one English line. The written answer still follows the language of the question, and the workbench stays bilingual.

`define_material` defines a periodic linear repeat. Every feature in that repeat, including a radical or a charge, is copied into each unit. Backbone bond cleavage (chain scission) on that repeat-defined chain is supported directly: the engine materializes the needed window and keeps open infinite continuation ports on both sides. Prefer a repeat unit for a polymer chain, and do not hand-write a capped finite segment to stand in for an infinite chain. A single local radical, defect, or intermediate belongs in `define_explicit_context`: a finite connected structure, with the active region away from artificial ends. Use that tool only for a genuinely specific finite structure or defined end groups. A known finite model cutoff can be recorded on that structure. Figures mark the omitted finite segment with a double slash and mark an infinite repeat continuation with a dashed tail. The cutoff records a known boundary for identity and drawing. It does not change the reaction.

## Questions, live cases, and the scenario runner

`cases/scenarios.json` is a fixed list of 26 questions (S1–S26). `cases/scenarios.md` is the same list as a table. It is the question list the runner reads. `python cases/run_scenarios.py` sends those questions through the same agent loop as the workbench and the command-line agent. By default it writes the run outside the repository, under the per-user PAGenT data directory (`scenario-scratch/results`: the model's answer, path figures, and a gzip result that keeps the reported paths). It does not grade the chemistry and it does not write a result archive into the repository.

The kept archive of end-to-end agent runs is [cases/live-cases/](cases/live-cases/): 82 consecutive cases, numbered `01` through `82`. Each case has its prompt, written report, and replayable result. The [catalog](cases/live-cases/README.md) lists every case. Those 82 runs cover all 54 cells of the polymer × degradation-mode matrix, including six negative, control, or boundary records: `54`, `56`, `66`, `67`, `68`, and `69`. That archive is separate from the scenario question list. The earlier DeepSeek catalog remains in [cases/deepseek-cases.md](cases/deepseek-cases.md).

The recorded configuration is DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on. The runner does not add a time limit. `--effort` overrides reasoning effort for that process; omit it to keep the saved default. The key is read only from `DEEPSEEK_API_KEY`.

```sh
DEEPSEEK_API_KEY=... python cases/run_scenarios.py --model deepseek-flash --effort max
python cases/run_scenarios.py --only S3,S12 --effort max
python cases/run_scenarios.py --skip-done --effort max
```

`--out DIR` chooses another result directory. The default, and the search checkpoints, stay in the per-user PAGenT data directory (`scenario-scratch`), not in the repository. The suite adds no time limit. The agent loop stops when the model gives its final answer, the user presses Stop, or an error occurs. A model call has no read timeout, so a long reasoning response is not cut off; connecting still times out, and a transient network error is retried. Ctrl+C records the current scenario as an error and stops; `--skip-done` runs it again later.

## Windows portable build

`packaging/runtime_manifest.py` chooses the files in the Windows zip: the mechanism engine, the `mechanism_agent` and `workbench` packages, bundled examples, `PAGenT.py`, and the root `LICENSE`. The workbench listens on `127.0.0.1:8765`. Reports, the removed legacy engine, and API keys stay out of the zip.

`packaging/windows/build.py` assembles the Windows x64 portable zip. The package name on this line is `PAGenT-0.7.1-Windows-x64`. GitHub Actions builds it when `release/v0.7.1` is updated, and on a pull request or a manual run. See [packaging/windows/README.md](packaging/windows/README.md). The package version stays 0.7.1 so the zip name and the `release/v0.7.1` branch stay aligned; the pip packages themselves are still version 0.1.0.

## Research and reproduction

- [Workbench guide](workbench/README.md)
- [Mechanism kernel](mechanism/README.md)
- [Mechanism agent](mechanism_agent/README.md)
- [Scenario questions](cases/scenarios.md)
- [Archived live cases](cases/live-cases/)
- [Earlier DeepSeek catalog](cases/deepseek-cases.md)
- [Chemistry tests](test/README.md)
- [Windows portable build](packaging/windows/README.md)

PAGenT combines local chemical rules, explicit reactant inventories and expandable polymer structures. Each selected path records how a product forms and whether it is released from the chain. The name connects the polymer ageing **genome** with pathway **generation** and echoes “Polymer Agent.”

Meng, X.; Yang, R. *Polymer aging genome: from lifetime prediction to lifetime control.* Chinese Science Bulletin (2025). [Concept paper](https://doi.org/10.1360/CSB-2025-5626)

## License

PAGenT is released under the Apache License, Version 2.0 (`Apache-2.0`). See [LICENSE](LICENSE).
