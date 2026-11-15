# Polymer Pathway Toolkit

**Rule-based reaction-mechanism candidate generation for polymers with real chain continuation.**

The toolkit combines local reaction rules with explicit material/electronic bookkeeping and expandable polymer contexts. It supports specified products, optional intermediate constraints, untargeted network exploration and checkpointed continuation under thermal, photochemical, oxygen-dependent and restricted acid/base conditions.

## Academic review snapshot

- **22 groups / 24 models** returned accepted candidates in one unchanged-budget sweep, with PBAT AA/AT/TT separated.
- **76 events** were independently replayed, including representation changes; **53** are chemical bond/transfer events.
- **8 software-check scripts passed**, including 18 context unit tests and further condition/query/restart checks.
- **16 models retain review notes** for pending evidence or endpoint closure. Candidate reachability and bookkeeping are not confirmation of a quantum-chemical mechanism.
- No DFT, kinetics or lifetime model was run. This repository remains private.

[Installation and API](mechanism/README.md) · [Methods](mechanism/METHODS.md) · [Validation matrix](mechanism/VALIDATION.md) · [Chinese full pathways](mechanism/reports/academic_review/典型路径与能量.md) · [Machine-readable coverage](mechanism/reports/academic_review/coverage.json)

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
python validation/run_frozen_current_sweep.py
python validation/export_review_results.py
python validation/run_review_checks.py
```

Each model retains its original 120-second search limit and other bounds; the sweep has a one-hour envelope and does not automatically extend budgets. Full runtime networks/checkpoints are generated locally, while the repository stores compact, replayable representatives.

## Interpretation

The main distinction is polymer representation: continuation ports refer to real external structure, are not reagent atoms, and do not create capping H or artificial chain ends. A released molecular target is distinguished from a motif still attached to a polymer. PBAT sequence environments and shared exterior topology have explicit local models.

The supported main-group graph elements are C/H/O/N/S/F/Cl/Br/Si, with finite local reaction coverage. Only eligible neutral closed-shell parents absorb in the present model; unknown spin correlation does not automatically create a relaxation step. Average bond energies are approximate and unknown ionic/excited energies remain pending. See Methods for assumptions and the evidence index for substrate-specific gaps.

This is a hypothesis-generation tool rather than a validated predictor of dominant mechanisms or material lifetime. Historically labelled holdout structures were inspected during development and do not provide a blind generalization score. The shared-connectivity fixture is not validation of arbitrary crosslinked networks.

For scholarly use, cite this repository and the exact commit, and report the task inputs, rule selection and search bounds. No paper DOI or experimentally measured accuracy is claimed here.

## Historical material

`mechanism/` is the current entrypoint. Older `outputs/`, `scripts/` and historical example records remain for provenance and are not pooled into the current result counts. The [previous repository README](docs/legacy_README.md) and [development notes](mechanism/CHANGELOG.md) are explicitly historical.
