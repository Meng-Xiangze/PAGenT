# PAGenT

**Polymer Ageing Genome / Generation Toolkits**

Describe or draw a polymer, set the reaction conditions and the target product, and search candidate mechanisms. Inspect each bond change and where a product comes from, then export figures and research data. The workbench is in Chinese or English. The language control in the top bar changes the interface and is remembered in the browser. The written answer follows the language of the question.

## Quick start

From the repository root. The first line is needed once. The recorded environment uses Python 3.14. The web interface ships with the package.

```sh
python -m pip install -r mechanism/requirements.txt -e ./mechanism_agent -e ./workbench
python PAGenT.py
```

Leave the terminal open. In the browser, open **Model settings** and configure DeepSeek. On Windows the API key can be saved encrypted with DPAPI. That encryption is Windows-only: on Linux and macOS the key must come from the `DEEPSEEK_API_KEY` environment variable, and the form should be saved without typing the key. Then enter a request such as:

> Find one pathway from PMMA to free MMA by pyrolysis without light or oxygen.

Click a step to see the bond edits and products. In the same conversation you can ask “Which atoms gained or lost a bond in step 2?” or “Where did the oxygen go on that branch?” PAGenT reads the saved structures. **Export** saves the figure, data, or a report in the selected language. The home page also opens saved examples.

The command-line agent takes the same choice:

```sh
polymer-mechanism-agent ask "Find one pathway from PMMA to free MMA by pyrolysis without light or oxygen." --language en --session work/demo
```

For a target-product search, add “use goal-directed search” to your request or pass
`--strategy goal_directed` to the agent. With this option, your configured DeepSeek
model chooses which generated branches to explore next. The default adaptive search
uses the local queue. Both use the same reaction rules and product checks.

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

## How a turn uses tools

The agent sees its research tools on every turn. There is no required classifier turn before it can answer, draw, model, or search. `inspect_structure` and `inspect_paths` return facts in that same turn and do not end it. When a pathway is ready to deliver, the agent calls `submit_mechanism` with the ordered mapped steps. `select_intermediate` continues from a verified mixture without rebuilding the task. `draw_chemistry` inserts a structure or a reaction drawing into the chat. Tool receipts sent back to the model are English. The written answer still follows the language of the question, and the workbench stays bilingual.

`define_material` defines a periodic linear repeat. Every feature in that repeat, including a radical or a charge, is copied into each unit. A single local radical, defect, or intermediate belongs in `define_explicit_context`: a finite connected structure, with the active region away from artificial ends. A known finite model cutoff can be recorded on that structure. Figures mark the omitted finite segment with a double slash and mark an infinite repeat continuation with a dashed tail. The cutoff records a known boundary for identity and drawing. It does not change the reaction.

## Questions, live cases, and the scenario runner

`test/scenarios.json` is a fixed list of 26 questions (S1–S26). `test/scenarios.md` is the same list as a table. It is the question list the runner reads. `python test/run_scenarios.py` sends those questions through the same agent loop as the workbench and the command-line agent. By default it writes the run outside the repository, under the per-user PAGenT data directory (`scenario-scratch/results`: the model's answer, path figures, and a gzip result that keeps the reported paths). It does not grade the chemistry and it does not write a result archive into the repository.

The kept archive of end-to-end agent runs is [test/live-cases/](test/live-cases/). Each case has its prompt, written report, and replayable result. That archive is separate from the scenario question list. The earlier DeepSeek catalog remains in [test/deepseek-cases.md](test/deepseek-cases.md).

The recorded configuration is DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on. The runner does not add a time limit. `--effort` overrides reasoning effort for that process; omit it to keep the saved default. The key is read only from `DEEPSEEK_API_KEY`.

```sh
DEEPSEEK_API_KEY=... python test/run_scenarios.py --model deepseek-flash --effort max
python test/run_scenarios.py --only S3,S12 --effort max
python test/run_scenarios.py --skip-done --effort max
```

`--out DIR` chooses another result directory. The default, and the search checkpoints, stay in the per-user PAGenT data directory (`scenario-scratch`), not in the repository. The suite adds no time limit. The agent loop stops when the model gives its final answer, the user presses Stop, or an error occurs. A model call has no read timeout, so a long reasoning response is not cut off; connecting still times out, and a transient network error is retried. Ctrl+C records the current scenario as an error and stops; `--skip-done` runs it again later.

## Windows portable build

`packaging/windows/build.py` assembles the Windows x64 portable package. The package name on this line is `PAGenT-0.7.1-Windows-x64`. GitHub Actions builds it when `release/v0.7.1` is updated. See [packaging/windows/README.md](packaging/windows/README.md).

## Research and reproduction

- [Workbench guide](workbench/README.md)
- [Mechanism kernel](mechanism/README.md)
- [Mechanism agent](mechanism_agent/README.md)
- [Scenario questions](test/scenarios.md)
- [Archived live cases](test/live-cases/)
- [Earlier DeepSeek catalog](test/deepseek-cases.md)
- [Chemistry tests](test/README.md)
- [Windows portable build](packaging/windows/README.md)

PAGenT combines local chemical rules, explicit reactant inventories and expandable polymer structures. Each selected path records how a product forms and whether it is released from the chain. The name connects the polymer ageing **genome** with pathway **generation** and echoes “Polymer Agent.”

Meng, X.; Yang, R. *Polymer aging genome: from lifetime prediction to lifetime control.* Chinese Science Bulletin (2025). [Concept paper](https://doi.org/10.1360/CSB-2025-5626)
