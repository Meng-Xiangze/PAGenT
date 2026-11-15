# Current validation entrypoint

The current frozen-source results are in [VALIDATION.md](VALIDATION.md) and [reports/academic_review](reports/academic_review/coverage.json): 22 groups / 24 models, 76 events independently replayed. Pending chemistry is reported separately from graph/endpoint success.

The older `reports/current_typical_sweep` directory and its 21/24 family-filtered versus endpoint comparison are historical. PBAT net-edit acceptance and later PC/PMMA corrections are incorporated in the current snapshot; historical successes are not pooled into current counts.

```bash
python validation/run_frozen_current_sweep.py
python validation/export_review_results.py
python validation/run_review_checks.py
```
