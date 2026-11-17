# PAGenT

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, reflecting the agent-assisted workflow from a research question to traceable reaction mechanisms.

**PAGenT｜高分子老化基因组与机理生成工具集**。“Gen”兼指Genome（基因组）与Generation（生成），“T”代表Toolkits（工具集）；名称读起来呼应“Polymer Agent”，对应从研究问题出发、由agent调用工具探索机理的工作方式。

**Rule-based reaction-mechanism candidate generation for polymers with real chain continuation.**

The toolkit combines local reaction rules with explicit material/electronic bookkeeping and expandable polymer contexts. It supports specified products, optional intermediate constraints, untargeted network exploration and checkpointed continuation under thermal, photochemical, oxygen-dependent and restricted acid/base conditions.

## Current state

The current kernel contains the validated ordinary-state pairing and neutral-substitution-readiness corrections. **PLA, PC and PU were last rerun under unchanged budgets: 3/3 accepted candidates, 12 replayed events and four passing software-check scripts.** Only PLA changed in that last comparison.

Earlier frozen-source snapshots record 19 affected-model passes and a 24-model academic baseline. They remain available as history and are not added together or advertised as a fresh 24/24 result for this kernel.

[Methods and assumptions](mechanism/METHODS.md) · [Versioned validation](mechanism/VALIDATION.md) · [Latest PLA pathway and proton maps](mechanism/reports/pla_sn2_readiness_fix/PLA通用SN2准入修正与完整质子路径.md) · [PC/state-policy pathway correction](mechanism/reports/state_pairing_fix/公共配对策略修正与PC完整新路径.md)

This update synchronizes completed work; it does not extend rules, rerun searches, increase budgets or execute DFT. Specific potential-energy surfaces and dominant-mechanism questions remain for subsequent quantum-chemical validation. The repository remains private.

## Quick start

```bash
cd mechanism
python -m pip install -r requirements.txt
python search_reaction_paths.py capabilities
python search_reaction_paths.py run --config examples/current_typical_sweep/pmma_light_mma.job.json --db work/pmma.checkpoint.json.gz --out work/pmma.result.json
python search_reaction_paths.py verify work/pmma.result.json
```

The recorded environment is Python 3.14 with pinned dependencies. Reproduce the current tests from `mechanism/`:

```bash
python search_reaction_paths.py verify reports/pla_sn2_readiness_fix/representatives/pla_acid_lactic_acid.result.json.gz
python validation/run_review_checks.py
```

The optional current search reproduction command is `python validation/run_readiness_review.py`. Each of its three models retains its original 120-second search limit and other bounds; it does not automatically extend budgets. Full runtime networks/checkpoints are generated locally, while the repository stores compact, replayable representatives.

## Interpretation

The main distinction is polymer representation: continuation ports refer to real external structure, are not reagent atoms, and do not create capping H or artificial chain ends. A released molecular target is distinguished from a motif still attached to a polymer. PBAT sequence environments and shared exterior topology have explicit local models.

The supported main-group graph elements are C/H/O/N/S/F/Cl/Br/Si, with finite local reaction coverage. Only eligible neutral closed-shell parents absorb in the present model; unknown spin correlation does not automatically create a relaxation step. Average bond energies are approximate and unknown ionic/excited energies remain pending. See Methods for assumptions and the evidence index for substrate-specific gaps.

This is a hypothesis-generation tool rather than a validated predictor of dominant mechanisms or material lifetime. Historically labelled holdout structures were inspected during development and do not provide a blind generalization score. The shared-connectivity fixture is not validation of arbitrary crosslinked networks.

For scholarly use, cite this repository and the exact commit, and report the task inputs, rule selection and search bounds. No paper DOI or experimentally measured accuracy is claimed here.

## Historical material

`mechanism/` is the current entrypoint. Older `outputs/`, `scripts/` and historical example records remain for provenance and are not pooled into the current result counts. The [previous repository README](docs/legacy_README.md) and [development notes](mechanism/CHANGELOG.md) are explicitly historical.

## Local bilingual research workbench

The [PAGenT workbench](workbench/README.md) provides Chinese/English UI and agent dialogue, reviewable search tasks, real progress and stop/resume, uncapped polymer drawings, search figures and publication/handoff exports. Prebuilt frontend assets are included; ordinary users do not need Node.

```sh
python -m pip install -r mechanism/requirements.txt
python -m pip install -e mechanism_agent -e workbench
polymer-pathway-ui
```

Open http://127.0.0.1:8765. Windows users can also open `workbench/StartWorkbench.pyw` after installation.

Material abbreviations are shortcuts. New repeat structures can be described in natural language, drawn as explicit two-port polymer windows, and confirmed before task setup. The rule-library page separates per-rule sources, module references and citation gaps; AI can draft versioned declarative rules for local validation and explicit activation. No arbitrary generated Python is executed.

[Validation receipts](workbench/validation/README.zh.md) include 16 workbench tests, 8 agent checks, 18 kernel context tests, live bilingual PMMA generation/resume, a disabled AI rule draft, and two published-material language-to-structure experiments plus an ambiguous-network clarification. Historical PBAT AA/AT/TT and shared-exterior results remain labelled with their historical verification status.

SVG, 300/600 dpi PNG, printable HTML/PDF, bilingual reports, CSV and complete reaction/context handoff data are available. No DFT or 3D generation is executed.


## Name and conceptual reference

**PAGenT — Polymer Ageing Genome / Generation Toolkits** · 高分子老化基因组 · 机理生成工作台.

PAGenT develops the mechanism-generation component of the polymer aging genome direction through agent-assisted searches with real polymer continuation and traceable reaction records.

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This is the conceptual reference; individual reaction rules retain their own evidence. Existing Python package names and CLI commands remain available.


