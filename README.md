# PAGenT

**PAGenT — Polymer Ageing Genome / Generation Toolkits.** The name connects the polymer ageing genome with reaction pathway generation: “Gen” links *Genome* and *Generation*, and “T” stands for *Toolkits*. Spoken aloud, PAGenT echoes **Polymer Agent**, reflecting the agent-assisted workflow from a research question to traceable reaction mechanisms.

**PAGenT｜高分子老化基因组与机理生成工具集**。“Gen”兼指Genome（基因组）与Generation（生成），“T”代表Toolkits（工具集）；名称读起来呼应“Polymer Agent”，对应从研究问题出发、由agent调用工具探索机理的工作方式。

**Rule-based reaction-mechanism candidate generation for polymers with real chain continuation.**

The toolkit combines local reaction rules with explicit material/electronic bookkeeping and expandable polymer contexts. It supports specified products, optional intermediate constraints, untargeted network exploration and checkpointed continuation under thermal, photochemical, oxygen-dependent and restricted acid/base conditions.

## Current state

The ROS extension is connected to molecular and real-continuation search:
explicit ¹O₂ ene net chemistry, diene diradical addition/closure, sulfide
persulfoxides and solvent addition, and O₂·⁻ protonation/O-alkyl substitution.

On the frozen current kernel and unchanged search budgets, **24/24 baseline
models**, **19/19 deep tasks and controls**, and **6/6 explicit intermediate
and resume checks** met their recorded criteria. All 49 compact result
projections passed replay; 44 contain paths and five are expected no-path
controls or constraints. The same kernel passed **22 maintenance script
entries** and four driver-integrity tests. Script entries overlap and are not
an independent unit-test count. Final-source software discovery recorded
**162/162 tests**: **154/154 workbench** and **8/8 agent**; the 22 runtime
Python files match their pre-run manifest. A [fresh GitHub checkout](workbench/reports/agent_release_20261117/CLEAN_INSTALL.md)
passed the same 154/8 tests and dependency check in an isolated environment.

Separately, **20 direct live-model scenarios** (12 drawing, one concept,
seven research) passed their recorded checks using **37 requests**. The
drawing and research batches recorded no tool errors. Some research cases
prepared tasks without searching. A fresh-clone browser recovery used three
requests and returned one replayed, two-step, zero-photon PMMA path: **21
scenarios and 40 requests** in total. The [earlier browser receipt](workbench/reports/agent_release_20261117/ui/README.md)
is retained as history.
[Drawing results](mechanism_agent/reports/agent_release_20261117/drawing_acceptance.md) ·
[Concept case](mechanism_agent/reports/agent_release_20261117/drawing_concept_acceptance.md) ·
[Research results](mechanism_agent/reports/agent_release_20261117/research_live_report.md).

The nonconjugated-diene control stopped at its original search limit. An
external 160-second wrapper interrupted post-search work; the completed
checkpoint was exported and replayed without resuming search. No forbidden
diene event was found in that bounded saved network; this is not an exhaustive
negative result. The [preceding frozen suite](mechanism/reports/ros_academic/README.md)
retains its original 18/19 result and failed full-search control. Supplied
water or methanol remains unused in the two selected sulfide paths, and
incomplete downstream ROS channels remain explicit.

[Results overview](workbench/reports/agent_release_20261117/RESULTS.md) ·
[Current chemistry and reproduction](mechanism/reports/agent_release_20261117/README.zh.md) ·
[Complete coverage table](mechanism/reports/agent_release_20261117/COVERAGE.zh.md) ·
[Chinese stepwise paths](mechanism/reports/agent_release_20261117/PATHS.zh.md) ·
[English paths](mechanism/reports/agent_release_20261117/PATHS.en.md) ·
[Rule evidence](mechanism/examples/ros_academic/EVIDENCE.json) ·
[Methods](workbench/reports/agent_release_20261117/METHODS.en.md)

No DFT was run. Historical snapshots remain separate. The repository is private.

## Quick start

```bash
cd mechanism
python -m pip install -r requirements.txt
python search_reaction_paths.py capabilities
python search_reaction_paths.py run --config examples/current_typical_sweep/pmma_light_mma.job.json --db work/pmma.checkpoint.json.gz --out work/pmma.result.json
python search_reaction_paths.py verify work/pmma.result.json
```

The frozen chemistry run used Python 3.14.6 and RDKit 2026.09.2; kernel
dependencies are pinned in `mechanism/requirements.txt`. To replay the
current compact PMMA representative from `mechanism/`:

```bash
python search_reaction_paths.py verify reports/agent_release_20261117/publication/pmma_dark_mma.result.json.gz
```

The [reproduction guide](workbench/reports/agent_release_20261117/REPRODUCE.md)
describes a fresh, separately named 49-case run. Recorded searches, source
hashes, individual outcomes and the bounded control's recovery remain in the
current report; historical snapshots are not pooled into these counts.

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

Material abbreviations are shortcuts. New structures can be described in natural language or edited on one working canvas. Requested AI edits apply directly and can be undone. Closing the editor saves the sketch and returns to chat. A user-requested search validates and snapshots its selected structure; incomplete sketches remain available for discussion. The rule-library page separates per-rule sources, module references and citation gaps; AI can draft versioned declarative rules for local validation and explicit activation. No arbitrary generated Python is executed.

[Test design and results](workbench/reports/agent_release_20261117/TEST_DESIGN.md)
separate deterministic software and UI checks, real-model interactions, and
chemical cases. The [software receipt](workbench/reports/agent_release_20261117/SOFTWARE_RECEIPT.md)
records the 17 November version's 154/8 software results, log hashes and matching pre/post
runtime source manifest. Test and fixture hashes were sampled afterward.
The [fresh-install receipt](workbench/reports/agent_release_20261117/CLEAN_INSTALL.md)
records current-source GUI recovery; the earlier browser receipt preserves
synthetic fixtures and its previous PMMA task. Older
[validation records](workbench/validation/README.zh.md) remain historical.
Archived examples retain their original source-version status.

SVG, 300/600 dpi PNG, printable HTML/PDF, bilingual reports, CSV and complete reaction/context handoff data are available. No DFT or 3D generation is executed.


## Name and conceptual reference

**PAGenT — Polymer Ageing Genome / Generation Toolkits** · 高分子老化基因组 · 机理生成工作台.

PAGenT develops the mechanism-generation component of the polymer aging genome direction through agent-assisted searches with real polymer continuation and traceable reaction records.

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This is the conceptual reference; individual reaction rules retain their own evidence. Existing Python package names and CLI commands remain available.



The [direct-canvas interaction receipt](workbench/reports/drawing-interaction-20261118/README.md) records the 18 November revision: 172 Python checks, native structure interchange and activity checks, browser save/return/undo checks, and a one-request real-model alternating-copolymer example.
