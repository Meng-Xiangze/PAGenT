# Qualitative acid-base direction reference

`conditions.acid_base_reference` defaults to `none`. Choosing `aqueous_qualitative` applies a limited local aqueous acidity prior to ordinary-state search screening and to the product-state endpoint check. The generator still records the candidate and a `proton_transfer_assessment`. Unknown sites stay unknown.

The intervals are engineering envelopes, not molecular pKa values. They are not converted into reaction energies or barriers, and they do not include nonbonded solvation. Extending monoalkyl carbonic acid data to an aryl or polymer site is explicitly pending. A strongly electron-withdrawing phenol is not forced onto the simple phenol reference.

- `local`: a transient phenoxide may be recorded, with an acid-base cleanup that can still continue.
- `products` / `cycle`: while this reference is on, a mixture that still has a supported favorable acid-base transfer is not marked complete.
- Charged products are not forbidden as a class. A small-molecule test with enough explicit base may keep a phenoxide endpoint.

The PC example allows both OH and O− at the aryloxy end and does not force the negative charge. The older fixed-phenoxide input is `examples/legacy_pc_phenoxide_original.json`, kept only for comparison.

```bash
python search_reaction_paths.py run --config examples/pc_hydrolysis_aqueous_prior.json --db work/pc.reference.checkpoint.json.gz --out work/pc.reference.result.json
python ../test/check_acid_base_reference.py
python ../test/check_acid_base_endpoint_policy.py
```

The PC path, atom maps, sources and the limits of the structural extrapolation are in `reports/pc_acid_base_fix`. An old checkpoint still has to match its original source. The historical 22-case table is not automatically reissued under the new reference.
