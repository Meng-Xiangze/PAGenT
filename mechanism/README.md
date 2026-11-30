# PAGenT



**Rule-based generation of reaction-mechanism candidates with explicit polymer continuation.**



The toolkit explores local chemistry while retaining a polymer's unreacted surroundings, real continuation ports and external connectivity. It supports specified products, optional unordered/ordered intermediate constraints, untargeted network expansion and checkpointed continuation. Thermal, photochemical, oxygen-dependent and restricted acid/base channels use the same material and event bookkeeping.



For each pathway, inspect the atoms involved, the bonds that change and the products released.



## Validation

Run the [chemistry tests](../test/README.md) against the current source. The figures below belong to earlier revisions.

### Historical results



| Snapshot | Search results | Replayed events | Software checks |
|---|---|---:|---|
| November 17 release | 24/24 baseline, 19/19 deep tasks/controls and 6/6 intermediate/resume checks | 1468 baseline network events; all 49 projections replayed | 22 maintenance script entries; 4 driver-integrity tests |
| SN2-readiness revision | PLA, PC and PU: 3/3 accepted candidates; only PLA route changed | 12 | 4 scripts, including 18 core context tests and 12 substitution model controls |
| Prior ordinary-state pairing revision | 19/19 affected models and controls; only PC route changed | 55 | 9 scripts |
| Historical academic baseline | 22 groups / 24 models, PBAT AA/AT/TT separate: 24/24 accepted candidates | 76 | 8 scripts |



These are successive frozen-source experiments and are not additive. That release used the original per-case budgets and no DFT. Its maintenance script entries overlap and are not an independent unit-test count. Polymer-specific barriers and several elementary assignments remain pending.



[November 17 results and reproduction](reports/agent_release_20261117/README.md) · [Earlier PLA route and proton accounting](reports/pla_sn2_readiness_fix/PLA_SN2.md) · [Earlier verification](reports/pla_sn2_readiness_fix/verification_and_comparison.json) · [Prior PC/state-policy correction](reports/state_pairing_fix/STATE_PAIRING.md) · [Methods](METHODS.md) · [Validation history](VALIDATION.md)



## Installation and a minimal example



The recorded environment uses Python 3.14 and the pinned packages in the repository-root `requirements.txt`.



```bash

python -m pip install -r ../requirements.txt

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



From the repository root, run `pytest test/`. For dependencies, expected paths and the polymer matrix, see the [test README](../test/README.md).

Archived results retain their original event IDs and rule versions. Use the original revision for exact replay of superseded rules.

## Chemical scope



Resonance is bookkeeping, not a step and not a rule. For a fixed connectivity, total charge and radical count, the engine enumerates Lewis drawings and matches rule sites on every drawing. `resonance_form` on an inspection or a step only chooses which drawing to show. Formal-charge and radical moves that come from that redrawing are recorded on the event (`resonance_charge_edits`, `resonance_radical_edits`) and are filled in at validation when a proposal lists only the bond changes. A search stops enumerating when `search.time_budget_seconds` is reached and returns the events already kept.

Current radical rules cover cage recombination, photo-Fries coupling of an acyl radical at an ortho or para C–H of a phenoxy drawing, acyl decarbonylation, alkoxy β-scission and acyloxy decarboxylation. The older CHOCl generator does not emit a second recombination or photo-Fries event. Intramolecular O–H or N–H addition to a nitrile or imine closes a five- or six-membered ring. The X–Y π family allows a cumulene and does not wait on a pyrolysis flag, so a urethane eliminates to an isocyanate and an alcohol under the same conditions as the other ground-state steps, and the alcohol can add back. `scripts/resonance_dryrun.py` prints the drawings and the matched sites without a language model; the table is in [docs/resonance-dry-run.md](../docs/resonance-dry-run.md).

Supported graph elements are C/H/O/N/S/F/Cl/Br/Si. The local rules cover radical, ionic, photochemical, oxidation and heteroatom reactions. Solvents are explicit reacting molecules only. Existing radicals and O2 are not directly photoexcited. O2 electronic terms are tracked separately from its graph notation. Neutral, closed-shell C–halogen and halogen–halogen single bonds involving supported F, Cl or Br can generate conditional one-photon homolysis candidates. A neutral closed-shell organic S–S single bond does the same: a small-molecule disulfide and a disulfide in a polymer backbone or crosslink absorb one photon and cleave to two sulfur radicals in that step. A thioether or a thiol is not that channel. The model does not assign a wavelength, rate, or quantum yield or predict that any given light source drives those candidates. Its job is a comparable reference pathway under given supplies, not a final assignment of the mechanism; quantum chemistry or characterization checks that pathway. Specific wavelength, temperature, reaction time and other absolute experimental kinetics are out of scope. A stated thermal or thermo-oxidative regime needs no temperature. Four-centre X–Y addition and elimination are enumerated with the other ground-state steps. An unlikely path, such as ground-state backbone homolysis when light was requested but the chromophore does not absorb, is still a valid output when the assumption says photons were not used and the channel was invoked only to reach the product.

The default candidate policy skips generated products containing more than two oxygen atoms in one directly O–O-connected component, including rings and independent of bond order. Separate O–O groups are allowed. This topology filter is a modeling default, not a general claim about chemical stability or a ban on representing explicitly supplied structures. An explicitly requested investigation can set `conditions.allow_extended_oxygen: true`; that bypasses only the filter, not the requirement for a registered mechanism or valid graph. Neither it nor the references below adds elementary rules for every known exception.

**Evidence and scope.** PE thermo-oxidation directly measured ordinary hydroperoxides ([Da Cruz et al., 2016](https://doi.org/10.1002/app.43287)); the PP study also measured and modeled hydroperoxide build-up ([Richaud et al., 2007](https://doi.org/10.1016/j.polymdegradstab.2006.08.010)). Neither establishes a universal O–O cap. Primary 1,2,3-ozonides ([Epstein and Donahue, 2008](https://doi.org/10.1021/jp807682y)), atmospheric ROOOH ([Berndt et al., 2022](https://doi.org/10.1126/science.abn6012)) and gas-phase Russell tetroxides ([2026 study](https://doi.org/10.1126/sciadv.aeb6495)) are counterexamples, not prevalence estimates for bulk aging. An earlier PE/PP study proposed a primary-ozonide pathway but did not independently detect that intermediate ([Gugumus, 2002](https://doi.org/10.1016/S0141-3910(02)00093-9)). A secondary 1,2,4-ozonide has three total O atoms but does not have a connected O–O component of size three.

**Disulfide photo candidates.** Dimethyl disulfide at 248 nm undergoes direct S–S scission to two CH₃S radicals ([Lee, Chiu, and Lin, 1994](https://doi.org/10.1063/1.466881)). Ultraviolet irradiation of poly(alkylene polysulfide)s, including poly(ethylene disulfide), is the polymer observation ([Isaacs and Fox, 1965](https://doi.org/10.1002/app.1965.070091025)). These examples do not assign a wavelength or a yield for a new substrate.

**Halogen photo candidates.** Direct model-substrate observations include [CH₃Cl](https://doi.org/10.1063/5.0282223), [C–Cl and C–Br in halothane](https://doi.org/10.1021/acs.jpca.0c02800), [F-atom loss from difluoroethylene](https://doi.org/10.1021/jp970846y), [F₂](https://doi.org/10.1016/S0009-2614(99)00393-0), [Cl₂](https://doi.org/10.1063/1.463285), [Br₂](https://doi.org/10.1063/1.1410977) and [BrCl](https://doi.org/10.1063/1.1615951). A polymer example used photogenerated Cl radicals from a solvent to initiate scission ([Wang, Agrachev, Kim, Truong, Choi, Jeschke, and Anastasaki, 2025](https://doi.org/10.1126/science.adr1637)); it is not evidence for direct light cleavage of the polymer and is not cited on the carbon–halogen rule. These examples do not validate a wavelength, branching ratio or yield for a new substrate.



Reaction enthalpies are estimated from average bond energies. Barriers are recorded separately. Ionic and excited-state contributions without a reference are marked as unknown. The historical holdout cases were inspected during development and test rule transfer. The shared-exterior example tests two ports connected to one external fragment.



The default search runs in memory.



To cite a run, include the repository, commit, inputs, rules and search settings.




## PAGenT and the polymer aging genome

**PAGenT — Polymer Ageing Genome / Generation Toolkits** is an agent-assisted reaction pathway generator for polymers. The current workbench develops the mechanism-generation component of the polymer aging genome direction, retaining real chain continuation, rule provenance and replayable reaction records. Existing package names and CLI commands are retained for compatibility.

### Conceptual reference

Meng, X.; Yang, R. **Polymer aging genome: from lifetime prediction to lifetime control.** *Chinese Science Bulletin* (2025). DOI: [10.1360/CSB-2025-5626](https://doi.org/10.1360/CSB-2025-5626).

This article motivates the research direction; individual chemical rules retain their own evidence and references.

The article motivates the research direction. Evidence for each chemical rule is recorded with that rule.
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
[scope, references and before/after pathways](reports/h2_scope_barrier/REPORT.md).

The later [November 17 run](reports/agent_release_20261117/README.md)
uses one source hash for all 49 cases and reports 24/24, 19/19 and 6/6 under
their respective criteria. The bounded nonconjugated control, its earlier
failed result, and the post-search timeout/recovery are recorded separately.

