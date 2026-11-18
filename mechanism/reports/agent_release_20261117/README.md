# PAGenT frozen cases for this run

Source digest: `77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`. The 49 inputs and the source digest recorded with them are in [frozen_manifest.json](frozen_manifest.json).

- Baseline 24/24, deep cases and controls 19/19, and intermediate-constraint or resume checks 6/6 passed. The case table is [COVERAGE.md](COVERAGE.md) and [coverage.csv](coverage.csv).
- Replay of the 24 baseline networks checked 1468 events and 1583 mixture transitions. All 49 compact projections replayed. Forty-four cases have a path and five do not. A passing negative control is not proof that every chemical possibility was searched.
- [Stepwise paths](PATHS.md), [steps.csv](steps.csv) and the 49 compact results in `publication/` come from this run. The full networks are in `baseline/`, `deep/` and `intermediate_constraints/`.
- [QM_HANDOFF.zip](QM_HANDOFF.zip) and [QM_MANIFEST.json](QM_MANIFEST.json) store unexecuted requests, inventories and event order. No DFT or three-dimensional calculation was run.

## Nonconjugated diene control

The search stopped at the original 120 s limit (`wall_time_budget`) with 0 paths and 0 forbidden diene-rule events. An outer 160 s limit then stopped export or replay. The [original timeout](diene_original_timeout.json) is kept. A later export from the same checkpoint replayed 1640 events and 2203 transitions and did not continue the search. The exact search time was not recorded. See [diene_checkpoint_recovery.json](diene_checkpoint_recovery.json) and [driver_revision.json](driver_revision.json). Reproduction uses 120 s per case and 3600 s for the batch.

## Limits of interpretation

Supplying ¹O₂ or O₂·⁻ does not simulate how they are formed. In the two sulfide paths, water and methanol do not change bonds. The solvent-involved downstream cycle is unfinished. Some multi-edit candidates for PDMS, mixed siloxane and PPS still need an elementarity review. Holdout structures were seen during development and are not a blind score. Replay of paths, inventory and state does not prove a surface, a rate or a dominant mechanism.

## Reproduction

From `mechanism/` in a fresh checkout:

```bash
python -m pytest tests
```

This directory stores that run. It is not an entry point that repeats the search.
