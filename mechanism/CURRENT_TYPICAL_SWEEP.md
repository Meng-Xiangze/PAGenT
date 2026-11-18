# Current validation entrypoint

The current frozen-source results are in [reports/agent_release_20261117](reports/agent_release_20261117/README.zh.md): 24/24 baseline, 19/19 deep tasks and controls, and 6/6 intermediate/resume checks. All 49 compact projections replayed. Twenty-two maintenance script entries passed; they overlap and are not an independent test count. Pending chemistry is reported separately from graph/endpoint success.

The [academic-review snapshot](reports/academic_review/coverage.json), with 76 independently replayed representative events, and the older `reports/current_typical_sweep` 21/24 family-filtered comparison are historical. Their counts are not pooled into the current release.

```bash
python -m pytest tests
```
