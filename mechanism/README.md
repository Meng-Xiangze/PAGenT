# Polymer Pathway Toolkit

**Rule-based generation of reaction-mechanism candidates with explicit polymer continuation.**

The toolkit explores local chemistry while retaining a polymer's unreacted surroundings, real continuation ports and external connectivity. It supports specified products, optional unordered/ordered intermediate constraints, untargeted network expansion and checkpointed continuation. Thermal, photochemical, oxygen-dependent and restricted acid/base channels use the same material and event bookkeeping.

This is a finite-rule hypothesis generator. It does not determine a dominant mechanism, rate, quantum-chemical barrier or material lifetime.

## Current review snapshot

- **22 validation groups / 24 models:** all returned an accepted candidate within their unchanged budgets; PBAT AA, AT and TT were run separately.
- **76 events independently replayed**, including representation operations; 53 are chemical bond/transfer events. Photon absorption is recorded separately.
- **8 software-check scripts passed**, including 18 context unit tests in the core check and checks for conditions, constraints, restart equivalence and recent chemical-policy corrections.
- **16 models carry explicit review notes**, including pending evidence and endpoint/catalyst steps outside the target-feature slice. These are not 24 experimentally or quantum-chemically confirmed mechanisms.
- No DFT was run. The sum of per-model worker times was **82.82 s** in the recorded environment; this is not a hardware-independent speed claim.

[Validation and coverage](VALIDATION.md) · [Methods and assumptions](METHODS.md) · [Chinese stepwise paths](reports/academic_review/典型路径与能量.md) · [Machine-readable results](reports/academic_review/coverage.json) · [Changes](CHANGELOG.md)

## Installation and a minimal example

The recorded environment uses Python 3.14 and the pinned packages in `requirements.txt`.

```bash
python -m pip install -r requirements.txt
python search_reaction_paths.py capabilities
python search_reaction_paths.py run --config examples/current_typical_sweep/pmma_light_mma.job.json --db work/pmma.checkpoint.json.gz --out work/pmma.result.json
python search_reaction_paths.py verify work/pmma.result.json
```

Commands in this document run from the `mechanism/` directory in the GitHub repository. The example supplies a closed-shell polymer and no radical or obligatory intermediate seed. Its initial window has real continuation rather than hydrogen-capped ends.

Python API:

```python
from mechanism_api import run_task, resume_task, verify_result, query_capabilities

job = {
    "reactants": ["CC"],
    "target": {"smiles": "[CH3]", "scope": "molecule"},
    "conditions": {"enable_ionic": False},
    "search": {"depth": 1, "budget": 1, "stop_after_paths": 1,
               "time_budget_seconds": 10},
}
result = run_task(job)
verification = verify_result(result)
```

Set `mode="network"` and omit `target` to explore without stopping at a product. `constraints.via` and `constraints.ordered` are optional and empty by default. Molecular targets must be released molecules; `scope="polymer_fragment"` describes material still attached to continuation ports. These queries never add missing reagents or intermediate seeds.

`resume_task` continues a saved compatible checkpoint. Changing rules/source requires a fresh run; increasing a search width cannot recover candidates that were never saved. Quantum-chemistry input export exists, but this release does not execute PySCF or DFT.

## Reproduce this snapshot

```bash
python validation/run_frozen_current_sweep.py
python validation/export_review_results.py
python validation/run_review_checks.py
python search_reaction_paths.py verify reports/academic_review/representatives/pmma_light_mma.result.json.gz
```

The sweep runs the 24 frozen example jobs once, sequentially. Every search retains its original 120-second limit, other input limits and one-representative stopping rule; the sweep has a one-hour envelope. There is no automatic budget escalation. Full runtime networks/checkpoints go to ignored `outputs/academic_review_sweep/`; compact verified representatives and reports go to `reports/academic_review/`.

The hydrolysis fixture check uses these current exported representatives. Historical result compatibility is not silently interpreted as current chemical correctness. See VALIDATION for the initial fixture failure and its correction.

## Scope and limitations

Supported graph elements are C/H/O/N/S/F/Cl/Br/Si. Local templates cover selected radical, ionic, photochemical, oxidation and heteroatom reactions; element support is not exhaustive chemistry coverage. Solvents are explicit reacting molecules only. Existing radicals and O2 are not directly photoexcited. O2 electronic terms are tracked separately from its graph notation.

Average bond energies are estimates, not barriers or measured photon energies. Unknown ionic/excited-state contributions stay pending. Polymer-specific surfaces, stereogeometry and many concerted candidates remain unvalidated. Structures historically named holdout cases have already been inspected during development, so their results are transfer checks, not a blind generalization score. The shared-exterior fixture is a limited connectivity proxy, not validation of arbitrary crosslinked networks.

The current mainline is in-memory search. Existing disk, scheduling and legacy modules remain for compatibility/experiments; this review does not expand their commitments. Kinetics, properties, lifetime prediction, nonbonded solvation and metal coordination are outside this release.

For scholarly use, cite the repository **and the exact commit**, and state the selected rules, inputs and budgets. No publication DOI or experimentally measured accuracy is claimed.
