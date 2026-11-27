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

## Research workflow

1. Choose Chinese or English with the language button. The button shows the language you would switch to, and the choice is stored in the browser for the interface only. The agent's written answer follows the language of the question. Open model settings and configure the existing DeepSeek API. Saved-key encryption (DPAPI) is Windows-only and the key is never returned by the API. On Linux and macOS the key must come from `DEEPSEEK_API_KEY`; save the public settings without entering a key in the form.
2. Ask in English or Chinese. For example, **find one pathway for PMMA pyrolysis to free MMA without light or oxygen.**
3. The agent chooses tools to inspect available structures and build a task. A condition you state is followed. An unstated condition is a declared assumption, not a question, including a high-temperature channel used only because the product you asked for cannot be reached otherwise. An unlikely path is still returned. Wavelength, temperature, reaction time and absolute kinetics are out of scope. Conventional unlimited supplies are the polymer chain, O₂ under thermo-oxidation or photo-oxidation, photons under photolysis or photo-oxidation, H₃O⁺/water or OH⁻/water under acid or base catalysis, and any species you call abundant. Thermo-oxidative requests do not gain light, and reactive oxygen species are not added as external reactants. An explicit search request runs after the task is constructed; a prepare-only request leaves the settings available for review. Targets, materials, reagent counts, conditions, intermediates and stopping limits remain editable. Structure conditions retain their exact SMILES/SMARTS expression and separate-molecule, polymer-fragment or unrestricted local-match scope. A task can name several products. Each either only has to appear along the path or must still be in the mixture at the end, and a path counts only when all of them are. Intermediate requirements distinguish system-wide appearance from membership in the target dependency chain.
4. Stop and save at candidate boundaries. Continue from the actual checkpoint; increased limits require explicit confirmation. A single expensive enumeration or in-flight model response must return before a cooperative stop can take effect.
5. Inspect mapped structures, actual edits, evidence, complete inventory and replay verification. Mechanism drawings show only chemical steps. Chain continuation, materialization, activation, reservoir or species supply, and any other event without a chemical step index stay in the inventory and are not drawn. Molecules with open continuation remain attached polymer objects.
6. Export SVG, 300/600 dpi PNG, a printable vector report, or a research ZIP. Switch report language independently, including both language versions in a ZIP.

New conversations can get a short model-generated title in the interface language. Use Rename or ask in chat, for example, “Rename this conversation to Polymer notes.” A later automatic title does not replace a manual name.

The abbreviation shortcuts are PE, PP, PMMA, PS, PVC and PDMS; they do not restrict user-defined materials. For a new material, describe backbone connectivity, side groups and attachment positions, repeat connections, protonation and topology. Requested drawing edits update the working canvas directly and can be undone. Closing the editor saves the sketch and returns to the chat, including when its connectivity or chemistry still needs clarification. A valid current canvas is snapshotted when the user requests search; existing results keep their earlier structures. Ambiguous branch/crosslink connectivity triggers a question. Valid arbitrary kernel task/context JSON can also be imported. Structure-only requests do not require a reaction target yet. Existing PMMA, PBAT AA/AT/TT and shared-exterior-network results are bundled for display testing; their historical source versions are retained. Historical tasks that differ from current normalization are labelled **Historical · not verified on current source**, not silently rewritten or certified. Imported results do not fabricate checkpoints or time samples.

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

The repository's chemistry, agent and workbench tests are in `test/`. See [test/README.md](../test/README.md). The scenario runner and the archived live cases are in [cases/](../cases/README.md).

Live model sessions are not part of the automated suite. Live tests used DeepSeek-V4.1-Flash-1017 (API model name `deepseek-flash`), reasoning effort `max`, thinking mode on. The Windows x64 portable package and the Android preflight are described in [packaging/windows/README.md](../packaging/windows/README.md) and [packaging/android/README.md](../packaging/android/README.md).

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
The Rules & references page provides Chinese and English explanations of bond changes, applicability and approximations. Assigned sources include full bibliographic records and the inspected metadata/abstract level; missing assignments remain pending. Source-module references are retained as a technical index, not assigned as evidence to every rule. Curated reading data: `polymer_pathway_ui/rule_library.json`. This documentation layer does not alter executable chemistry. AI rule drafts are requested in both languages; imported user citations retain their user-provided status.

Bibliography style (PAGenT v1): Authors. Title. Journal, Year, Volume: Pages. DOI. Built-in and AI-assisted rules share the same normalizer. DOI metadata are resolved on draft save; unrecognized sources retain their original citation. User references retain their provenance status. Runtime IDs, source files, validation receipts and implementation module indices are kept in data and developer reports rather than rendered on rule cards.

CO/peroxy chemistry now records addition to CO followed by ordinary beta scission as two chemical events. The former combined oxygen-transfer shortcut is removed from both current neutral and typed-context generators. Two-step CO/HO2 and CO/CH3OO search examples are saved under the workbench validation receipts.

## Hand drawing

Use **Draw structure** to enter a new material directly, or collaborate with PAGenT on the same canvas. Closed-shell, radical and ionic starting structures, automatic/manual hydrogens, branches and explicit continuation connections are supported. [Drawing workflow and checks](DRAWING.md).
