# Change history

## Single engine (2026-11-27)

There is one mechanism engine. The archived tree `mechanism/legacy_engine_661c/` and the `--legacy` / `--legacy-engine` launchers are removed. Checkpoints written by that engine are not supported. Python dependencies are listed once, in the repository-root `requirements.txt`.

## Generation-only scope (2026-11-16)

Remove the DFT execution prototype and protocol plan. Retain the mechanism kernel, historical chemistry checks and a generation-only natural-language tool entrypoint. Stop online pilot computations and release cluster nodes. Eight local agent contract tests pass; no paid API or chemistry rerun is included in this cleanup.

## Ordinary-state pairing and substitution readiness

Integrate the already-validated local corrections: close admissible adjacent electronic pairs; reject intramolecular opposite charges while preserving explicit CO/O2/excitation and Lewis-identity handling; gate generic neutral-donor substitution by local leaving-group readiness. The latest three-task rerun changes PLA only and keeps search ranking, material and budgets unchanged. Publish detailed PC/PLA paths, provenance and existing tests. No new chemistry was added during this synchronization and no new search or DFT was run. Per-run receipts saying GitHub_updated=false describe their validation-time status before publication.

## Academic review snapshot

The current README, METHODS and VALIDATION describe one frozen source version and one bounded sweep. Earlier coverage files and case reports remain historical records and must not be added together to infer current-version validation.

Changes incorporated before this snapshot: net-edit hydrolysis acceptance (including alkyl-side substitution); local proton-transfer/resonance constraints; explicit product and catalyst-cycle endpoints; optional qualitative aqueous acid-base direction checks; radical-aware target ranking; exclusion of generic ground-state scission on explicit excited graphs; exclusion of on-atom radical multiplication; direct ordinary-radical products after the dedicated carbonyl alpha-cleavage template, with unresolved spin correlation kept as metadata.

This packaging update adds no reaction rules. It supplies the existing evaluator dependency, unifies the existing bounded sweep entrypoint, and binds hydrolysis regression fixtures to current same-source results instead of obsolete event metadata. The initial stale-fixture failure log is retained.

## Earlier local notes

> Carbonyl alpha-cleavage bookkeeping: a consumed excitation that leaves one radical is written directly. The search no longer invents a separate electronic relaxation. Small molecules and polymers share the rule. Unknown spin stays in the metadata. The PMMA light route hit on its original budget in about 9.66 seconds. The selected C–O branch is still a pending surface candidate. See `reports/pmma_alpha_product_fix`.

> PMMA dark and light reruns hit in about 4.83 and 16.21 seconds on the original budgets. Excited graphs no longer take a generic ground-state scission, radicals are not stacked on one atom, and target release is ranked separately. The dark route has two chemical steps. The light route absorbs one photon, uses the dedicated alpha cleavage, then two ordinary beta scissions. Hydrogen connectivity is kept. The excited surface, spin and energy remain pending. The other 22 cases were not rerun. See `reports/pmma_rule_fix`.

> PC acid-base direction: an optional local aqueous prior and a product acid-base cleanup check were added. The PC aryloxy end may be OH or O−. This run reached a phenol end plus a monocarbonate anion in about 3.6 seconds. The aryl pKa is a structural extrapolation. No DFT was run. See `ACID_BASE_REFERENCE.md`.

> Hydrolysis acceptance now checks net bond cleavage, real material and isotope origin, and the declared endpoint. It does not require carbonyl addition or a named intermediate. AA, AT and TT each passed a one-step alkyl-side SN2 candidate in about 0.85 seconds. Rules, ranking and budgets were unchanged. No DFT was run. See `reports/net_hydrolysis_fix`.

> The 22-group, 24-model rerun accepted 21/24 on the frozen family check and 24/24 on the independent endpoint and replay check. Three PBAT endpoint hits were excluded by the older family filter and are listed as disputed. Ten models carry an extra review flag. No DFT was run, and the mechanisms are not claimed to be confirmed. See `CURRENT_TYPICAL_SWEEP.md`.

> Closure ranking: PLA found a four-step cycle candidate in about 93.5 seconds and 64 expanded states inside the original 120 second budget. PU kept a five-step cycle in about 4.8 seconds and 5 expanded states. No DFT was run. Only these two cases were rerun. See `reports/pla_sort_fix`.

> A general rule correction reran 11 affected or control models. All 38 chemical steps and 45 events that include a representation change replayed. The older 22/22 record is historical and includes acceptance false positives that were later corrected. An old checkpoint cannot be resumed on the new source. See `reports/rule_revision`.
