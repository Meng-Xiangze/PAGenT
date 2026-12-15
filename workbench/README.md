# PAGenT — research workbench

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, reflecting the agent-assisted workflow from a research question to traceable reaction mechanisms.

Use the local workbench in Chinese or English to draw a polymer, search for a product, inspect the resulting steps and export a reaction scheme. Under the supplies you state, it tries to return at least one explicit reference pathway, including a non-definitive one, so you can compare materials and then check the route by quantum chemistry or characterization.

## Install and start

From the repository root:

```sh
python -m pip install -r requirements.txt -e ./mechanism_agent -e ./workbench
python PAGenT.py
```

Leave the terminal open while you work. Closing the browser keeps your search running. Ctrl+C saves search progress and shuts down the workbench. If the service stops, run `python PAGenT.py` again and return to the original tab or task history. Keep the same `--data` directory and `--port` for a custom instance. The installed `polymer-pathway-ui` command also remains available.

## 单模型工作台

**开始研究**　填写问题或选择“绘制结构”，可以粘贴 SMILES。输入区显示已配置的模型与推理强度。Enter 提交，Shift+Enter 换行。提交研究和调用绘图、笔记等模型助手可能产生服务商费用。

**看机理**　右侧按已接受步展示反应，点反应图放大。“本次依据”显示当时启用的笔记和计算短表，只标记最后一次模型回复中出现的资料行号。找不到旧会话的快照时会明确提示。拓扑示意图里的过渡态没有计算坐标。

**查计算资料**　“机理参考”是新研究使用的短表。“完整文献库”可以按官能团、反应或 DOI 检索，完整值附有模型、介质和方法等原文信息。“待查线索”单独保存缺口和待核实的理论文献，绝不自动加入提示。搜索和打开本地记录无需模型服务。

**做一次本地计算**　进入“本地计算”，添加小模型后选择“运行下一项”。默认关闭自动计算，开启后仅在本次工作台服务运行期间生效。关闭自动计算允许当前任务结束。模型排队和手工排队使用相同的本地数据库。若计算环境独立，启动前将 `PAGENT_DFT_PYTHON` 设为该 Python 解释器的完整路径。见[计算限制及安装](../docs/barrier-db-notes/flash-evidence.md#本地入口)。

**比较结构**　在“计算资料”里打开自算记录 L1，或打开一项已完成的真实计算。拖动旋转，滚轮或双指缩放。点击原子或通过下拉框选择两个编号，切换初始结构、优化结构或鞍点两端，比较同一对原子的距离。球棍连线只表示近邻。无 WebGL 时使用可转动的投影。可下载包含原始坐标和计算结果的 JSON。

[八张架构图](../docs/architecture.md) · [工作台前端](frontend/src/) · [本地接口](polymer_pathway_ui/research_library.py)

## Research workflow

Write a question or draw a structure. Set the model connection in Settings. Inspect the retained steps in the mechanism panel and open **Study sources** for the original notes and evidence snapshot. The evidence library distinguishes references available to the model, the full catalog and unverified leads. The local calculation queue supports one-off or automatic processing while the server runs. Compare real calculated geometries by selecting two atoms and switching between structures. No paid model request is needed to inspect stored records.

The export and additional-rule features below include tools for older saved search results. A single-model conversation can always be exported as HTML. Available actions depend on the type of record.

## Publication and handoff exports

Infinite periodic chains are marked by dashed continuation tails directly attached to their actual backbone atoms; they are labelled as uncapped local windows. A recorded finite cutoff is a double slash on the omitted segment. That mark records a known model boundary and does not change the reaction. Shared exterior networks use paired connection identifiers instead of falsely asserting an infinite linear chain. Real finite side groups are never replaced by continuation symbols.

- Standalone SVG retains editable text and bonds, an embedded OFL font subset, explicit continuation labels, and selected map overlays. Single/double column widths are 85/180 mm. Figure controls include orientation, size, monochrome and title offset. Single-column (85 mm) exports stack reactants and products vertically; double-column (180 mm) exports use a side-by-side layout. Only chemical steps are drawn, and their numbers are unchanged when bookkeeping events are omitted. Shared exterior ports get the same external-connection identifier, preserved through composite-context aliases. Repeat-chain ports remain infinite after context merging.
- PNG export rasterizes the same SVG in the browser at the selected physical width and 300/600 dpi, using a pixel size that matches that resolution so the lines stay sharp. The backend adds PNG resolution metadata. Printable HTML retains vector figures, gives each step a break-safe section, and can be saved as PDF through the browser. Figures and reports open with the polymer or task name and the task date. Dioxygen is drawn as O=O. Exports do not draw energies.
- ZIP contains the full standard result, selected paths with original ranks, task and provenance, verification, layout, SVGs, bilingual HTML/Markdown reports and CSV tables. Checkpoints are opt-in. It contains no credentials, agent API context, temporary directories or model reasoning transcripts.
- `handoff/requests.json` reuses the public QM-request exporter and includes ordered event references, complete step inventories, atom provenance, explicit electron/charge data, real continuation snapshots and source hashes. It performs no calculation and assigns no functional, basis, cap or 3D geometry. Closed molecules additionally have mapped SMILES and explicitly labelled **2D display SDF**. Open polymer contexts remain authoritative JSON.
- Each chemical step includes a graph-derived condensed structural equation and a short bond-change description, with wrapping LaTeX on screen and copyable text/source. SVG/PNG and reading reports retain the equation; research ZIPs additionally include `equations.json`. Branches, charge, radicals and real continuation are retained.
- Unknown energies stay empty. Exports do not draw energy or enthalpy profiles.

Search diagrams are generated from saved observations. Time plots use actual samples and execution events. Historical runs without time samples can show recorded layer/candidate counts; missing data remain missing. Network nodes are complete coexisting mixtures, with event instances on edges; alternative branches are never merged into fictitious reactant inventories. Display filters do not change the generator result.

## Rule library and AI-assisted additions

The **Rules & references** page inventories recorded builtin events, source-template families and dynamic rule modules. These are catalog entries, not an asserted count of distinct elementary channels. Direct per-rule sources, module-level references and missing assignments are distinguished. Existing gaps remain visible as pending.

Users describe one step in the rule-library chat, or the research agent may propose a missing step. `propose_added_rule` only prepares a declarative template (mapped SMARTS and local edits). The workbench shows the proposal and its check; the rule is saved only after Confirm, and Discard drops it. A disabled rule stays off: an equivalent template, after canonicalisation, is not saved and is not used on a later task. Bibliography supplied by the user or the model is marked user-provided, not automatically verified.

The first custom-rule adapter supports ordinary-state thermal/ionic local changes with one or two actual reactants. Unsupported photochemical/cross-state proposals require further rule design rather than arbitrary script execution. When a task is created, the ids of added rules that are enabled at that moment are stored on the task. That task, including resume, keeps using those rules. Turning a rule on or off in the library changes only tasks started afterwards. Existing checkpoints keep the definitions they were searched with. Added rules still participate in source/input provenance and replay.

## Development and verification

Prebuilt frontend assets are committed, so Node is unnecessary for ordinary installation.

```sh
cd workbench/frontend
npm ci
npm run build
```

```sh
# Repository root
python -m pytest test/
python test/check_kernel.py
```

The backend extends `mechanism_api.run_task` and `resume_task` with optional `progress_callback` and `stop_requested` arguments. Without hooks, their existing chemistry and stopping policy are unchanged. UI-specific `ask` options add language, task review and cooperative stop; existing CLI use remains valid.

The repository's chemistry, agent and workbench tests are in `test/`. See [test/README.md](../test/README.md). The archived live cases are in [cases/](../cases/README.md).

Live model sessions are not part of the automated suite. Live tests used DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on. The Windows x64 portable package is described in [packaging/windows/README.md](../packaging/windows/README.md).

## Fonts

The bundled subset is derived at weight 400 from Noto Sans SC, covering the interface and figure labels. Source: https://github.com/google/fonts/tree/main/ofl/notosanssc . License: SIL Open Font License 1.1; see `polymer_pathway_ui/static/fonts/LICENSE.txt`. Other user text can use system font fallback. No proprietary font is bundled.

Published-material language checks used two literature descriptions and one ambiguous crosslinked description. No structure reference was supplied to the model.

## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

## Conversation archive

Task history separates active and archived conversations, with title search, rename, and delete. Archive/restore preserves messages, search results and checkpoints. Running tasks must be stopped before archiving or deleting. Delete asks for confirmation and removes that task folder. Metadata is stored separately in each task directory as `archive.json`.

Saved search results are gzip-compressed and keep the reported paths plus the mixtures those paths use. The full explored graph stays in the checkpoint, which continue and resume still read. An older plain `result.json` still opens.


### Bilingual rule library
The Rules & references page provides Chinese and English explanations of bond changes, applicability and approximations. Assigned sources include full bibliographic records; missing assignments remain pending. Source-module references are retained as a technical index, not assigned as evidence to every rule. Curated reading data: `polymer_pathway_ui/rule_library.json`. This documentation layer does not alter executable chemistry. AI rule drafts are requested in both languages; imported user citations retain their user-provided status.

Bibliography style (PAGenT v1): Authors. Title. Journal, Year, Volume: Pages. DOI. Built-in and AI-assisted rules share the same normalizer. DOI metadata are resolved on draft save; unrecognized sources retain their original citation. User references retain their provenance status. Runtime IDs, source files, validation receipts and implementation module indices are kept in data and developer reports rather than rendered on rule cards.

CO/peroxy chemistry now records addition to CO followed by ordinary beta scission as two chemical events. The former combined oxygen-transfer shortcut is removed from both current neutral and typed-context generators. Two-step CO/HO2 and CO/CH3OO search examples are saved under the workbench validation receipts.

## Hand drawing

Use **Draw structure** to enter a new material directly, or collaborate with PAGenT on the same canvas. Closed-shell, radical and ionic starting structures, automatic/manual hydrogens, branches and explicit continuation connections are supported. [Drawing workflow and checks](DRAWING.md).
