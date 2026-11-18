# Comparing the two search runs

同一组 79 个任务使用同一套化学规则。早期批次设有 120 秒时间预算，本批次按原有深度、状态预算、束宽及目标命中数停止。受控回归采用原评价器。24 项普通搜索保存生成器返回的顺序，并在生成后评价。六项配对中的阴性结果只针对实际探索到的网络。

The comparison reads the **executed job** from each published result. It checks all normalized input fields, the initial mixture, the atom-mapped input inventory, and the hashes of the chemical rule source. Only the time limit may change. For paths at the same rank it compares the saved path ID, target, ordered rule IDs, stepwise reactants and products, bond edits and photon counts. A newly returned path is counted even when its chemical steps fail the reference checks.

From the repository root after installing PAGenT:

```sh
python mechanism/reports/unlimited-study-20261118/compare_runs.py mechanism/reports/user_release_20261118/retest mechanism/reports/unlimited-study-20261118 work/study-comparison.csv
```

`previous_count` and `current_count` are the numbers of saved paths. `shared_leading_paths` counts consecutive matching ranks from rank one. `identical_order` also requires equal path counts. A result with zero paths can still be a valid negative control. A recorded runtime error leaves the current count and comparisons blank. Inspect the per-case assessment for the stop reason.
