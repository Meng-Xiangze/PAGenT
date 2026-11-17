# Validation across frozen revisions

The current kernel includes ordinary-state pairing and substitution-readiness corrections. Validation outcomes are version-specific:

- **Current frozen release:** 24/24 baseline, 19/19 deep tasks and controls, and 6/6 intermediate/resume checks met their frozen criteria; 49 compact projections replayed. Twenty-two maintenance script entries and four driver-integrity tests passed; entries overlap and are not an additive unit-test count. [Results and limits](reports/agent_release_20261117/README.zh.md).
- **Earlier SN2-readiness revision:** PLA/PC/PU 3/3 accepted, 12 events replayed, 4 relevant software scripts passed. PLA explicitly uses acid activation before alkyl-side substitution; proton/catalyst and O-atom maps are retained. [Results](reports/pla_sn2_readiness_fix/verification_and_comparison.json), [full PLA route](reports/pla_sn2_readiness_fix/PLA通用SN2准入修正与完整质子路径.md).
- **Prior pairing revision:** 19/19 affected models and controls, 55 events and 153 actual path states checked, 9 software scripts passed. [Results](reports/state_pairing_fix/comparison_and_verification.json).
- **Historical baseline:** the 24-model table below belongs to the earlier source version. It is not presented as a new full-suite test of the latest kernel.

The current 49 cases were searched on the frozen current kernel; no DFT was run. Pending surfaces, steric barriers, acid activation/cleavage alternatives and Si/S/halogen elementary assignments remain pending; graph validity is not a measured mechanism accuracy.

Current commands (from mechanism/):

```bash
python search_reaction_paths.py verify reports/agent_release_20261117/publication/pmma_dark_mma.result.json.gz
python validation/check_kernel.py
```

The [current release report](reports/agent_release_20261117/README.zh.md) gives the fresh-run commands and source/input hashes. `python validation/run_readiness_review.py` repeats the earlier three-job experiment and is not the 49-case release.

---

# Historical 24-model academic baseline

## Frozen experiment and result

One sweep of **22 groups / 24 models**, with PBAT AA/AT/TT separated: **24 accepted candidates, 0 not-hit, 0 execution errors**. All 76 saved events (53 chemical bond/transfer events plus photon/representation records) passed independent representative replay. This is a graph/endpoint result, not a chemical accuracy score.

Each original job retains 120 seconds, depth/beam/local limits and one-accepted-path stopping. No automatic continuation, intermediate seeds, radical end-group seeds or DFT was added. The one-hour sweep envelope was retained. Summed per-model worker time was 82.82 seconds; the table gives the actual worker times and is not a cross-hardware performance comparison.

| Model | Result | Endpoint | Events | Photons | Worker s | Review notes |
|---|---|---|---:|---:|---:|---|
| [PE thermal](reports/academic_review/representatives/pe_thermal_alkene.result.json.gz) | accepted candidate | local | 4 | 0 | 2.10 | no specific extra flag |
| [PE + O2](reports/academic_review/representatives/pe_oxygen_hydroperoxide.result.json.gz) | accepted candidate | local | 4 | 0 | 3.27 | no specific extra flag |
| [PP thermal](reports/academic_review/representatives/pp_thermal_alkene.result.json.gz) | accepted candidate | local | 5 | 0 | 2.80 | no specific extra flag |
| [PMMA dark -> MMA](reports/academic_review/representatives/pmma_dark_mma.result.json.gz) | accepted candidate | local | 3 | 0 | 4.37 | no specific extra flag |
| [PMMA light -> MMA](reports/academic_review/representatives/pmma_light_mma.result.json.gz) | accepted candidate | local | 5 | 1 | 9.60 | yes |
| [PS -> styrene](reports/academic_review/representatives/ps_thermal_styrene.result.json.gz) | accepted candidate | local | 4 | 0 | 4.04 | no specific extra flag |
| [PET base](reports/academic_review/representatives/pet_base_terephthalate.result.json.gz) | accepted candidate | products | 1 | 0 | 0.67 | yes |
| [PBAT AA](reports/academic_review/representatives/pbat_base_chain_carboxylate_AA.result.json.gz) | accepted candidate | products | 1 | 0 | 0.86 | yes |
| [PBAT AT](reports/academic_review/representatives/pbat_base_chain_carboxylate_AT.result.json.gz) | accepted candidate | products | 1 | 0 | 0.85 | yes |
| [PBAT TT](reports/academic_review/representatives/pbat_base_chain_carboxylate_TT.result.json.gz) | accepted candidate | products | 1 | 0 | 0.87 | yes |
| [PLA acid cycle](reports/academic_review/representatives/pla_acid_lactic_acid.result.json.gz) | accepted candidate | cycle | 3 | 0 | 8.48 | yes |
| [PC base](reports/academic_review/representatives/pc_base_phenoxide_fragment.result.json.gz) | accepted candidate | products | 5 | 0 | 8.75 | yes |
| [PA6 acid](reports/academic_review/representatives/pa6_acid_aminocaproate.result.json.gz) | accepted candidate | products | 5 | 0 | 9.10 | yes |
| [PU acid cycle](reports/academic_review/representatives/pu_acid_carbamic_fragment.result.json.gz) | accepted candidate | cycle | 5 | 0 | 4.93 | yes |
| [PVC HCl elimination](reports/academic_review/representatives/pvc_thermal_hcl.result.json.gz) | accepted candidate | products | 2 | 0 | 0.72 | yes |
| [PTFE -> TFE](reports/academic_review/representatives/ptfe_thermal_tfe.result.json.gz) | accepted candidate | local | 4 | 0 | 1.92 | no specific extra flag |
| [Brominated side chain](reports/academic_review/representatives/brominated_sidechain_methoxide.result.json.gz) | accepted candidate | products | 2 | 0 | 1.04 | yes |
| [PDMS](reports/academic_review/representatives/pdms_acid_silanol.result.json.gz) | accepted candidate | cycle | 3 | 0 | 2.24 | yes |
| [Disulfide linkage](reports/academic_review/representatives/disulfide_thermal_scission.result.json.gz) | accepted candidate | local | 4 | 0 | 1.19 | no specific extra flag |
| [Sulfide oxidation](reports/academic_review/representatives/pps_peroxide_sulfoxide.result.json.gz) | accepted candidate | products | 2 | 0 | 0.76 | yes |
| [PBT transfer check](reports/academic_review/representatives/holdout_pbt_base_terephthalate.result.json.gz) | accepted candidate | products | 1 | 0 | 0.70 | yes |
| [PA66 transfer check](reports/academic_review/representatives/holdout_pa66_acid_adipic_acid.result.json.gz) | accepted candidate | products | 5 | 0 | 9.52 | yes |
| [Mixed siloxane](reports/academic_review/representatives/holdout_mixed_siloxane_silanol.result.json.gz) | accepted candidate | cycle | 3 | 0 | 2.73 | yes |
| [Shared-exterior topology proxy](reports/academic_review/representatives/holdout_shared_crosslink_cycle.result.json.gz) | accepted candidate | local | 3 | 0 | 1.31 | no specific extra flag |

16 models have explicit review notes: these include evidence labelled pending, Si/S concerted multi-edit hypotheses, and product/catalyst completion steps outside the target-feature slice. The latter can be necessary endpoint closure rather than a removable branch. Absence of a specific flag is not evidence of a validated potential-energy surface.

## What was checked

- Event atom/isotope/map inventory, total charge/electron bookkeeping, valence and generated-product replay; full coexisting mixture replay from supplied material.
- Actual new target formation and free-product versus open-port semantics. Hydrolysis checks net original-link cleavage, explicit reagent O incorporation, target dependency and the declared endpoint, not a compulsory carbonyl-addition route.
- An actual S-S cut for the disulfide case; actual Si-O/S-containing reactions rather than element parsing; distinct triplet/singlet O2 channels.
- Negative/control checks for missing material, isotope provenance, no direct radical/O2 excitation, unsupported remote proton transfer, carboxylic resonance identity, inverse addition, spectator substitution and endpoint protonation/catalyst distinctions.
- PMMA dark/light routes without original end-group seeds; dedicated carbonyl alpha cleavage rather than generic excited-graph scission; no compulsory post-cleavage relaxation or artificial on-atom radical multiplication.
- Continuation expansion, shared exterior consistency, saved-query constraints and checkpoint/continuous equivalence in the existing software tests.

## Software checks

| Script | Result |
|---|---|
| [check_kernel.py](validation/check_kernel.py) | passed |
| [check_acid_base_reference.py](validation/check_acid_base_reference.py) | passed |
| [check_acid_base_endpoint_policy.py](validation/check_acid_base_endpoint_policy.py) | passed |
| [check_acyl_departure_fix.py](validation/check_acyl_departure_fix.py) | passed |
| [check_radical_photo_scission_fix.py](validation/check_radical_photo_scission_fix.py) | passed |
| [check_alpha_direct_products.py](validation/check_alpha_direct_products.py) | passed |
| [check_net_hydrolysis_acceptance.py](validation/check_net_hydrolysis_acceptance.py) | passed |
| [check_local_rule_revision.py](validation/check_local_rule_revision.py) | passed |

The core script contains 18 context unit tests and additional condition/query/ranking/restart checks; the eight entries above are scripts, not a claim of eight unit tests. Logs and exact outcomes are in [software_checks](reports/academic_review/software_checks/summary.json).

The first hydrolysis regression run failed while replaying a historical PET fixture against newer event metadata. The archived record was not overwritten or counted as a current result. The test was bound to ten current same-source representatives and rerun successfully; it still checks isotope incorporation, missing reagent, wrong endpoint, reverse addition and spectator rejection, and requires examples of both acyl and alkyl families. The initial failure log is retained. No chemistry rule, sweep acceptance or budget was changed to obtain the pass.

## Reproduction and data

From `mechanism/`, install `requirements.txt`, then run:

```bash
python validation/run_frozen_current_sweep.py
python validation/export_review_results.py
python validation/run_review_checks.py
```

These historical commands describe the baseline workflow; use its matching source commit for the original counts.

- [Frozen inputs](examples/current_typical_sweep/) and [source/job/evaluator hashes](reports/academic_review/frozen_run_manifest.json).
- [Current coverage](reports/academic_review/coverage.json), [stepwise structures/energies/photons](reports/academic_review/典型路径与能量.md) and [evidence index](reports/academic_review/rule_evidence.json).
- [Compact standard representatives](reports/academic_review/representatives/) retain atom maps, continuation providers, actual mixture ancestry and replay results. They are pruned path networks, not the entire explored network. Large runtime checkpoints are excluded from Git.

The packaged archive was additionally extracted to an isolated directory: the README Python API example, capabilities CLI, representative verification CLI and current hydrolysis fixture check all passed. See [isolated package checks](reports/academic_review/software_checks/isolated_package_checks.json).

## Remaining limits

The polymer-specific excited surfaces, barriers, geometric feasibility and many ionic/Si/S/halogen candidate elementary assignments remain pending. BDE values are rough estimates and do not supply missing ionic or excited-state energetics. No kinetic dominance or experimental agreement was measured. Labels historically called holdout cases were inspected during development; no blind generalization result is claimed. The network case is a finite shared-connectivity proxy. Old per-case reports and old all-pass statements remain historical and are not pooled into this snapshot.
## Prior frozen ROS and academic cases — 2026-11-17

The preceding pre-H2 run produced 24/24 baseline model hits and 18/19 deep
task/control passes, including 3/3 ROS structural holdouts. Six explicit
intermediate-constraint and checkpoint-continuation checks passed. Thirteen ROS
local/state tests and six bilingual rule-documentation tests passed. Full
baseline replay checked 1468 events and 1583 mixture transitions; all 49 exported
result projections passed replay.

The frozen nonconjugated-diene full-search control failed after thermal H2
elimination produced a conjugated segment. Its initial direct-rule negative
check passed. Sulfide product paths leave supplied water/methanol untouched;
the executable solvent-addition branch does not yet supply a complete
solvent-involved downstream elementary cycle. State-resolved superoxide
disproportionation is not implemented. These outcomes are retained in the
[full case report](reports/ros_academic/README.md).
## H2 scope and activation references

Only three tasks from the frozen ROS suite had saved events from the old
generic H2-loss template. All three were searched with unchanged settings and
120-second limits. Acyclic H2 events fell from 38/4/4 to zero. The nonconjugated
diene no longer hit the endoperoxide target within that limit; singlet-O2 ene
and triplet-O2 radical-path representatives were retained. Full replay passed
for 2120 events and 2853 mixture transitions. Eight activation/scope/resume
checks and thirteen existing ROS checks passed.

Search and post-search validation source summaries are stored separately:
completed searches were exported from their checkpoints after a metadata-only
validation correction, without further search. The earlier 24-model results
remain the preceding frozen version. See
[the actual report](reports/h2_scope_barrier/REPORT.zh.md).
