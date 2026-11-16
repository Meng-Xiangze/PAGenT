# Change history

## Bilingual research workbench and explicit material/rule drafts (2026-11-16)

Add the local React/FastAPI workbench, independent workers, observational search hooks, polymer-specific mapped drawings and publication/handoff exports. Add semantic structure-only requests for new repeat units and an AI-assisted declarative rule library with references, model controls and explicit activation. Existing builtin reaction templates remain unchanged. Tests and live receipts are versioned under workbench/validation; historical substrate results are not pooled into current counts.


## Generation-only scope (2026-11-16)

Remove the DFT execution prototype and protocol plan. Retain the mechanism kernel, historical chemistry checks and a generation-only natural-language tool entrypoint. Stop online pilot computations and release cluster nodes. Eight local agent contract tests pass; no paid API or chemistry rerun is included in this cleanup.

## Ordinary-state pairing and substitution readiness

Integrate the already-validated local corrections: close admissible adjacent electronic pairs; reject intramolecular opposite charges while preserving explicit CO/O2/excitation and Lewis-identity handling; gate generic neutral-donor substitution by local leaving-group readiness. The latest three-task rerun changes PLA only and keeps search ranking, material and budgets unchanged. Publish detailed PC/PLA paths, provenance and existing tests. No new chemistry was added during this synchronization and no new search or DFT was run. Per-run receipts saying GitHub_updated=false describe their validation-time status before publication.

## Academic review snapshot

The current README, METHODS and VALIDATION describe one frozen source version and one bounded sweep. Earlier coverage files and case reports remain historical records and must not be added together to infer current-version validation.

Changes incorporated before this snapshot: net-edit hydrolysis acceptance (including alkyl-side substitution); local proton-transfer/resonance constraints; explicit product and catalyst-cycle endpoints; optional qualitative aqueous acid-base direction checks; radical-aware target ranking; exclusion of generic ground-state scission on explicit excited graphs; exclusion of on-atom radical multiplication; direct ordinary-radical products after the dedicated carbonyl alpha-cleavage template, with unresolved spin correlation kept as metadata.

This packaging update adds no reaction rules. It supplies the existing evaluator dependency, unifies the existing bounded sweep entrypoint, and binds hydrolysis regression fixtures to current same-source results instead of obsolete event metadata. The initial stale-fixture failure log is retained.

## Previous local development notes (historical, Chinese)

> 羰基α断键产物记账修正：已消费激发表示的单自由基产物直接输出，不再强制虚构“解关联/电子态弛豫”。小分子与高分子共用；自旋未知留元数据。PMMA光路线原预算约9.66秒命中，新选中C—O分支仍为势能面待定候选。见 reports/pmma_alpha_product_fix。

> PMMA 暗/光定向复测：原预算下约4.83秒/16.21秒命中。修正激发态套用普通断裂、同原子自由基叠加和目标释放排序；暗路线2个化学步骤，光路线1次吸光后专门α断键及两次普通β裂解。所有H连接逐步保持；具体激发态/自旋/能量仍待定。见 reports/pmma_rule_fix/PMMA暗光完整路径与通用修正.md。本轮未重跑其余22项。

> PC 酸碱方向修正：新增可显式选择的局部水相定性先验和产物酸碱收尾检查。PC例子的芳氧端允许OH/O−，本轮约3.6秒得到酚端＋碳酸单酯阴离子；具体芳基端pKa仍为结构外推，未跑DFT。见 ACID_BASE_REFERENCE.md。

> 水解验收已改为净断键、真实物料/同位素来源与指定端点，不要求羰基加成或指定中间体。AA/AT/TT 重新运行均在约0.85秒通过一步烷基侧SN2候选；规则与排序未改，预算未增加，未跑DFT。见 reports/net_hydrolysis_fix。

> 当前 22 项已定额重跑（24 模型）：冻结机制族验收21/24；独立端点及回放审查24/24。PBAT三条端点命中被旧机制族筛选排除，已单列争议；10个模型有额外审查标记。未跑DFT，不宣称化学机理已全部确认。见 CURRENT_TYPICAL_SWEEP.md。

> 闭环排序回归修复：PLA 在原 120 秒预算内约 93.5 秒、64 个展开状态找到四步候选闭环；PU 约 4.8 秒、5 个展开状态保持五步闭环。未跑 DFT；仅两项定向复测，不宣称全套 22 项重新通过。见 reports/pla_sort_fix。

> 本次通用规则修正：已重跑 11 个受影响/对照模型，38 个化学步骤、45 个含表示变化事件均回放通过。旧 22/22 为历史记录，含已纠正的验收假阳性，不代表本版本全套机理合理性。见 reports/rule_revision/修正规则与代表路径.md。旧检查点不能混用新源码；本轮新检查点在 ../rule_revision。

