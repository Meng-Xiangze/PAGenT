# PAGenT — research workbench

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, reflecting the agent-assisted workflow from a research question to traceable reaction mechanisms.

**PAGenT｜高分子老化基因组与机理生成工具集**。“Gen”兼指Genome（基因组）与Generation（生成），“T”代表Toolkits（工具集）；名称读起来呼应“Polymer Agent”，对应从研究问题出发、由agent调用工具探索机理的工作方式。

A bilingual, local web UI for the existing polymer mechanism generator and single DeepSeek agent. It covers task interpretation, reviewable search settings, real search progress, stop/resume, polymer-context drawings and publication exports. It does not execute quantum calculations.

## Install and start

From the cloned repository root (Python 3.10+; the recorded chemistry environment uses Python 3.14):

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r mechanism/requirements.txt
python -m pip install -e mechanism_agent -e workbench
polymer-pathway-ui
```

Open **http://127.0.0.1:8765**. The server is loopback-only. Use `--port 8766` or `--data /path/to/local/tasks` when needed. Browser closure does not stop the server or independent workers. Reopen a task URL or task history to reconnect. Keep the local server process running during work.

This workspace uses `outputs/mechanism_kernel`, `outputs/mechanism_agent` and `outputs/workbench` instead of the repository directory names above. Install those corresponding paths locally.

Windows launch without a terminal window: double-click `StartWorkbench.pyw`. The launcher opens the existing server if already available and otherwise starts one hidden process. Command-line startup works on other platforms.

## Research workflow / 中文

1. Choose 中文 or EN. Open model settings and configure the existing DeepSeek API. Windows keys are encrypted with DPAPI and shown as saved, never returned by the API. On other platforms set `DEEPSEEK_API_KEY` in the environment and save public settings without entering the key in the form.
2. Ask, for example: **研究PMMA无光无氧热解生成MMA的机理，找一条路径。** / **Find one pathway for PMMA pyrolysis to free MMA, without light or oxygen.**
3. The agent chooses tools to inspect available structures and build a task. Missing material, target or qualitative conditions cause a question. An explicit search request runs after the task is constructed; a prepare-only request leaves the settings available for review. Targets, materials, reagent counts, conditions, intermediates and stopping limits remain editable. Structure conditions retain their exact SMILES/SMARTS expression and separate-molecule, polymer-fragment or unrestricted local-match scope. Intermediate requirements distinguish system-wide appearance from membership in the target dependency chain.
4. Stop and save at candidate boundaries. Continue from the actual checkpoint; increased limits require explicit confirmation. A single expensive enumeration or in-flight model response must return before a cooperative stop can take effect.
5. Inspect mapped structures, actual edits, evidence, complete inventory and replay verification. Representation expansion is visually distinct from chemistry. Molecules with open continuation remain attached polymer objects.
6. Export SVG, 300/600 dpi PNG, a printable vector report, or a research ZIP. Switch report language independently, including both language versions in a ZIP.

The abbreviation shortcuts are PE, PP, PMMA, PS, PVC and PDMS; they do not restrict user-defined materials. For a new material, describe backbone connectivity, side groups and attachment positions, repeat connections, protonation and topology. Requested drawing edits update the working canvas directly and can be undone. Closing the editor saves the sketch and returns to the chat, including when its connectivity or chemistry still needs clarification. A valid current canvas is snapshotted when the user requests search; existing results keep their earlier structures. Ambiguous branch/crosslink connectivity triggers a question. Valid arbitrary kernel task/context JSON can also be imported. Structure-only requests do not require a reaction target yet. Existing PMMA, PBAT AA/AT/TT and shared-exterior-network results are bundled for display testing; their historical source versions are retained. Historical tasks that differ from current normalization are labelled **Historical · not verified on current source**, not silently rewritten or certified. Imported results do not fabricate checkpoints or time samples.

## Publication and handoff exports

Infinite periodic chains are marked by continuation tails directly attached to their actual backbone atoms; they are labelled as uncapped local windows. Shared exterior networks use paired connection identifiers instead of falsely asserting an infinite linear chain. Real finite side groups are never replaced by continuation symbols.

- Standalone SVG retains editable text and bonds, an embedded OFL font subset, explicit continuation labels, and selected map overlays. Single/double column widths are 85/180 mm. Figure controls include orientation, size, monochrome and title offset. Single-column (85 mm) exports stack reactants and products vertically; double-column (180 mm) exports use a side-by-side layout. Representation expansion has no chemical step number. Shared exterior ports get the same external-connection identifier, preserved through composite-context aliases. Repeat-chain ports remain infinite after context merging.
- PNG export rasterizes the same SVG in the browser at the selected physical width and 300/600 dpi. The backend adds PNG resolution metadata. Printable HTML retains vector figures, gives each step a break-safe section, and can be saved as PDF through the browser.
- ZIP contains the full standard result, selected paths with original ranks, task and provenance, verification, layout, SVGs, bilingual HTML/Markdown reports and CSV tables. Checkpoints are opt-in. It contains no credentials, agent API context, temporary directories or model reasoning transcripts.
- `handoff/requests.json` reuses the public QM-request exporter and includes ordered event references, complete step inventories, atom provenance, explicit electron/charge data, real continuation snapshots and source hashes. It performs no calculation and assigns no functional, basis, cap or 3D geometry. Closed molecules additionally have mapped SMILES and explicitly labelled **2D display SDF**. Open polymer contexts remain authoritative JSON.
- Each chemical step includes a graph-derived condensed structural equation and a short bond-change description, with wrapping LaTeX on screen and copyable text/source. SVG/PNG and reading reports retain the equation; research ZIPs additionally include `equations.json`. Branches, charge, radicals and real continuation are retained.
- Unknown energies stay empty. Energy figures use average-bond-energy estimates and never draw uncomputed transition-state peaks.

Search diagrams are generated from saved observations. Time plots use actual samples and execution events. Historical runs without time samples can show recorded layer/candidate counts; missing data remain missing. Network nodes are complete coexisting mixtures, with event instances on edges; alternative branches are never merged into fictitious reactant inventories. Display filters do not change the generator result.

## Rule library and AI-assisted additions

The **Rules & references / 规则与文献** page inventories recorded builtin events, source-template families and dynamic rule modules. These are catalog entries, not an asserted count of distinct elementary channels. Direct per-rule sources, module-level references and missing assignments are distinguished. Existing gaps remain visible as pending.

Users can supply a local elementary-process description and references for DeepSeek to draft a **declarative** rule: connected reactant SMARTS, mapped bond/electron edits, applicability, references and positive/negative model tests. The AI never executes Python or silently edits builtin rules. Drafts remain disabled until common conservation/valence/electronic-policy checks and model tests pass and the user confirms activation. Bibliography supplied by the user/model is marked user-provided, not automatically verified.

The first custom-rule adapter supports ordinary-state thermal/ionic local changes with one or two actual reactants. Unsupported photochemical/cross-state proposals require further rule design rather than arbitrary script execution. Activated rule versions are copied into new task configurations and participate in source/input provenance and replay. Existing checkpoints keep their pinned definitions. Disabling or editing a rule affects new tasks, not completed records.

## Development and verification

Prebuilt frontend assets are committed, so Node is unnecessary for ordinary installation.

```sh
cd workbench/frontend
npm ci
npm run build
```

```sh
# Repository root
python -m unittest discover -s workbench/tests -v
python -m unittest discover -s mechanism_agent/tests -v
python mechanism/validation/check_kernel.py
```

The backend extends `mechanism_api.run_task` and `resume_task` with optional `progress_callback` and `stop_requested` arguments. Without hooks, their existing chemistry and stopping policy are unchanged. UI-specific `ask` options add language, task review and cooperative stop; existing CLI use remains valid.

Validation records are under `validation/`; the display revision records 53 passing workbench tests and five existing display cases in `validation/display_revision/`. They separate live agent tests, deterministic checks and historical display cases. No new polymer chemistry rule was added for this workbench.

The delivery-source test-discovery runs recorded 154/154 workbench tests and 8/8 agent tests passing. The 22 runtime Python source files matched the pre-run manifest when checked afterward; test and fixture snapshots were captured after testing. [Software receipt](reports/agent_release_20261117/SOFTWARE_RECEIPT.md) · [Test design](reports/agent_release_20261117/TEST_DESIGN.md). The [fresh GitHub installation receipt](reports/agent_release_20261117/CLEAN_INSTALL.md) records an isolated-environment 154/8 rerun and live same-conversation GUI recovery. The current live-model results comprise 20 direct scenarios/37 requests plus one browser scenario/three requests: 21 scenarios and 40 requests. The [earlier browser receipt](reports/agent_release_20261117/ui/README.md) is historical. Software counts do not include the separately reported chemical cases or kernel-maintenance script entries.

## Fonts

The bundled subset is derived at weight 400 from Noto Sans SC, covering the interface and figure labels. Source: https://github.com/google/fonts/tree/main/ofl/notosanssc . License: SIL Open Font License 1.1; see `polymer_pathway_ui/static/fonts/LICENSE.txt`. Other user text can use system font fallback. No proprietary font is bundled.

Published-material language tests: two explicit descriptions derived from 10.1038/nchem.2391 and 10.1016/j.matt.2021.01.014 yielded correct repeat connectivity; an ambiguous crosslinked description prompted clarification. See `validation/new_materials/` for inputs and independent connectivity checks. No structure reference was supplied to the model.

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

中文名称：**PAGenT｜高分子老化基因组 · 机理生成工作台**。上述文章是研究理念来源；具体反应规则的证据仍分别记录。

## Conversation archive / 对话存档

Task history separates active and archived conversations, with title search and rename. Archive/restore preserves messages, search results and checkpoints. Running tasks must be stopped and saved before archiving; restore before continuing an archived session. Metadata is stored separately in each task directory as `archive.json`.

在任务历史中切换“当前对话／已归档”，可检索标题、重命名、归档及恢复；任务详情也提供管理入口。归档不删除科研数据。


### Bilingual rule library
The Rules & references page provides Chinese and English explanations of bond changes, applicability and approximations. Assigned sources include full bibliographic records and the inspected metadata/abstract level; missing assignments remain pending. Source-module references are retained as a technical index, not assigned as evidence to every rule. Curated reading data: `polymer_pathway_ui/rule_library.json`. This documentation layer does not alter executable chemistry. AI rule drafts are requested in both languages; imported user citations retain their user-provided status.

Bibliography style (PAGenT v1): Authors. Title. Journal, Year, Volume: Pages. DOI. Built-in and AI-assisted rules share the same normalizer. DOI metadata are resolved on draft save; unrecognized sources retain their original citation. User references retain their provenance status. Runtime IDs, source files, validation receipts and implementation module indices are kept in data and developer reports rather than rendered on rule cards.

CO/peroxy chemistry now records addition to CO followed by ordinary beta scission as two chemical events. The former combined oxygen-transfer shortcut is removed from both current neutral and typed-context generators. Two-step CO/HO2 and CO/CH3OO search examples are saved under the workbench validation receipts.

## Hand drawing / 手绘结构

Use **绘制结构 / Draw structure** to enter a new material directly, or collaborate with PAGenT on the same canvas. Closed-shell, radical and ionic starting structures, automatic/manual hydrogens, branches and explicit continuation connections are supported. [Drawing workflow and checks](DRAWING.md).
