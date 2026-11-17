# PAGenT



**Rule-based generation of reaction-mechanism candidates with explicit polymer continuation.**



The toolkit explores local chemistry while retaining a polymer's unreacted surroundings, real continuation ports and external connectivity. It supports specified products, optional unordered/ordered intermediate constraints, untargeted network expansion and checkpointed continuation. Thermal, photochemical, oxygen-dependent and restricted acid/base channels use the same material and event bookkeeping.



This is a finite-rule hypothesis generator. It does not determine a dominant mechanism, rate, quantum-chemical barrier or material lifetime.



## Current validated scope and historical snapshots



| Snapshot | Search results | Replayed events | Software checks |
|---|---|---:|---|
| **Current frozen release** | 24/24 baseline, 19/19 deep tasks/controls and 6/6 intermediate/resume checks | 1468 baseline network events; all 49 projections replayed | 22 maintenance script entries; 4 driver-integrity tests |
| SN2-readiness revision | PLA, PC and PU: 3/3 accepted candidates; only PLA route changed | 12 | 4 scripts, including 18 core context tests and 12 substitution model controls |
| Prior ordinary-state pairing revision | 19/19 affected models and controls; only PC route changed | 55 | 9 scripts |
| Historical academic baseline | 22 groups / 24 models, PBAT AA/AT/TT separate: 24/24 accepted candidates | 76 | 8 scripts |



These are successive frozen-source experiments and are not additive. The current release used the original per-case budgets and no DFT. Its maintenance script entries overlap and are not an independent unit-test count. Polymer-specific barriers and several elementary assignments remain pending.



[Current frozen results and reproduction](reports/agent_release_20261117/README.zh.md) · [Earlier PLA route and proton accounting](reports/pla_sn2_readiness_fix/PLA通用SN2准入修正与完整质子路径.md) · [Earlier verification](reports/pla_sn2_readiness_fix/verification_and_comparison.json) · [Prior PC/state-policy correction](reports/state_pairing_fix/公共配对策略修正与PC完整新路径.md) · [Methods](METHODS.md) · [Validation history](VALIDATION.md)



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



## Reproduction



The recorded compact result can be verified without a new search:



```bash

python search_reaction_paths.py verify reports/pla_sn2_readiness_fix/representatives/pla_acid_lactic_acid.result.json.gz

python validation/run_review_checks.py

```



The four-script check entrypoint now matches the current revision. Historical nine/eight-script outcomes remain tied to their recorded source hashes. To explicitly reproduce the current three-case searches later:



```bash

python validation/run_readiness_review.py

```



This uses the existing worker/acceptor and original jobs: no obligatory intermediates, no automatic budget escalation, 120 seconds per search and a 160-second process envelope. Runtime networks/checkpoints go to ignored `outputs/pla_sn2_readiness_fix/`. This GitHub synchronization itself does not rerun searches.



The older 24-case sweep entrypoint remains available, but rerunning it on this source is a new experiment and does not reproduce the historical table merely by retaining its name.



## Scope and limitations



Supported graph elements are C/H/O/N/S/F/Cl/Br/Si. Local templates cover selected radical, ionic, photochemical, oxidation and heteroatom reactions; element support is not exhaustive chemistry coverage. Solvents are explicit reacting molecules only. Existing radicals and O2 are not directly photoexcited. O2 electronic terms are tracked separately from its graph notation.



Average bond energies are estimates, not barriers or measured photon energies. Unknown ionic/excited-state contributions stay pending. Polymer-specific surfaces, stereogeometry and many concerted candidates remain unvalidated. Structures historically named holdout cases have already been inspected during development, so their results are transfer checks, not a blind generalization score. The shared-exterior fixture is a limited connectivity proxy, not validation of arbitrary crosslinked networks.



The current mainline is in-memory search. Existing disk, scheduling and legacy modules remain for compatibility/experiments; this review does not expand their commitments. Kinetics, properties, lifetime prediction, nonbonded solvation and metal coordination are outside this release.



For scholarly use, cite the repository **and the exact commit**, and state the selected rules, inputs and budgets. No publication DOI or experimentally measured accuracy is claimed.




## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

中文名称：**PAGenT｜高分子老化基因组 · 机理生成工作台**。上述文章是研究理念来源；具体反应规则的证据仍分别记录。
# Frozen ROS case suite (before H2 scope revision)

The 2026-11-17 source was used for a fresh bounded run: **24/24 baseline
models**, **18/19 deep tasks and controls**, and **6/6 explicit-intermediate
constraint checks**. The failed nonconjugated full-search control and the
incomplete solvent-involved sulfurane product cycle are reported separately.
See [results, evidence and reproduction](reports/ros_academic/README.md).

The subsequent H2-scope revision restricted the thermal H2-loss template to
six-membered diene aromatization. Activation references are separate from
reaction-enthalpy estimates; missing values remain pending. Three affected
cases were searched with their original budgets. See the
[scope, references and before/after pathways](reports/h2_scope_barrier/REPORT.zh.md).

The later [current frozen run](reports/agent_release_20261117/README.zh.md)
uses one source hash for all 49 cases and reports 24/24, 19/19 and 6/6 under
their respective criteria. The bounded nonconjugated control, its earlier
failed result, and the post-search timeout/recovery are recorded separately.

