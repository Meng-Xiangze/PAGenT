# User-specified intermediates / 用户指定中间产物

These cases test explicit user constraints. Their intermediate selectors are
search requirements, never initial reactants. They are separate from the
unconstrained ROS mechanism benchmarks.

这些案例专门检验用户主动指定的中间产物。中间产物仅作为路径约束，
不加入初始物料；ROS机理发现案例仍默认不设置必经中间体。

| Case | Requirement / 验收要求 |
|---|---|
| constraints_unordered | Both intermediates on the target dependency chain; either order / 两者均在目标生成依赖链上，不限顺序 |
| constraints_ordered | Adduct before methoxy radical; resume must preserve order and paths / 加合物先于甲氧自由基；中断恢复保持约束与路径 |
| constraints_reverse_order | Reverse order must not hit within the frozen three-step budget / 同一三步限制内，反向顺序不能误命中 |
| constraints_missing_intermediate | Nitrogen-containing requirement cannot be met by nitrogen-free inventory / 无氮物料不能满足含氮中间产物要求 |
| constraints_sidebranch_appearance | Intermediates appearing in an independent branch can satisfy appearance scope / 独立旁支可满足“体系出现过” |
| constraints_sidebranch_dependency | The same branch cannot satisfy target-dependency scope within three steps / 同一旁支不能在三步内冒充目标生成依赖链 |

The test substrate mixture is CO and methylperoxy radical. The selected
intermediates are the peroxycarbonyl adduct (`COO[C]=O`) and methoxy radical
(`C[O]`); formaldehyde is the main positive-case target. Independent disulfide
cleavage supplies the side-branch target for the scope comparison.

测试使用CO和甲基过氧自由基；指定中间产物为过氧羰基加合物与甲氧自由基，
正例目标为甲醛。作用域对照额外使用独立二硫键断裂作为目标支路。
反序与旁支负例的结论均受冻结的三步深度限制。

Run from the repository working directory:

```powershell
python outputs/mechanism_kernel/validation/check_intermediate_constraints.py
```

Actual results are written to
`reports/ros_academic/intermediate_constraints/summary.json` and replayable
compressed standard result files. Expected outcomes above are not run results.
