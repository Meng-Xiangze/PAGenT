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

## Research and reproduction

- [Workbench guide](workbench/README.md)
- [Mechanism kernel](mechanism/README.md)
- [Mechanism agent](mechanism_agent/README.md)
- [DeepSeek research cases](test/deepseek-cases.md)
- [Chemistry tests](test/README.md)

PAGenT combines local chemical rules, explicit reactant inventories and expandable polymer structures. Each selected path records how a product forms and whether it is released from the chain. The name connects the polymer ageing **genome** with pathway **generation** and echoes “Polymer Agent.”

Meng, X.; Yang, R. *Polymer aging genome: from lifetime prediction to lifetime control.* Chinese Science Bulletin (2025). [Concept paper](https://doi.org/10.1360/CSB-2025-5626)
