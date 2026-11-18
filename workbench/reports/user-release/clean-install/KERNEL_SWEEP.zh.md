# 内核维护检查逐项记录

候选源码 `0744580976fc8965a19202523c04c9e872819555` 的首次独立克隆运行包含 24 项，22 项通过、2 项失败。两项失败均因为脚本加载的旧结果与当前源码的 `photochemical_event_rules.py` 摘要不同。其余 44 个源码文件摘要一致。两项复核使用最终 retest 中同源码的 10 个已记录结果，未改变检查脚本断言，均通过。下表区分原运行与复核，完整日志和文件摘要见对应链接。

| 检查 | 内容 | 首次 | 当前结果复核 |
|---|---|---|---|
| `check_acid_base_endpoint_policy.py` | 酸碱产物终点 | 通过 (5.396 s) | — |
| `check_acid_base_reference.py` | 酸碱参考范围 | 通过 (1.200 s) | — |
| `check_activation_reference.py` | 能垒估算、未知与续搜 | 通过 (8.097 s) | — |
| `check_acyl_cycle_priority.py` | 酰基循环搜索排序 | 通过 (1.489 s) | — |
| `check_acyl_departure_fix.py` | 离去基与局部键变化 | 通过 (1.470 s) | — |
| `check_alpha_direct_products.py` | 羰基 α 断裂产物 | 通过 (1.903 s) | — |
| `check_aromatic_alignment.py` | 芳香表示对齐与开环 | 通过 (1.072 s) | — |
| `check_context_event_bridge.py` | 真实续链与事件衔接 | 通过 (10.054 s) | — |
| `check_context_merge.py` | 共享外部结构合并 | 通过 (1.083 s) | — |
| `check_continuation_radical_scope.py` | 无限续链自由基边界 | 通过 (1.351 s) | — |
| `check_endpoint_resume.py` | 终点与切片续搜 | 失败 (2.753 s) | 通过 (3.554 s) |
| `check_endpoint_revision.py` | 产物态及催化终点 | 通过 (3.012 s) | — |
| `check_kernel.py` | 内核、物料与恢复综合检查 | 通过 (20.641 s) | — |
| `check_local_rule_revision.py` | 局部质子转移与反例 | 通过 (1.137 s) | — |
| `check_mechanism_conditions.py` | 物料、条件与原子来源 | 通过 (1.294 s) | — |
| `check_net_hydrolysis_acceptance.py` | 净断链、水解和同位素来源 | 失败 (2.376 s) | 通过 (7.617 s) |
| `check_ordinary_state_pairing.py` | 普通态电荷／自由基配对 | 通过 (2.879 s) | — |
| `check_polymer_context.py` | 聚合物上下文与扩窗 | 通过 (1.084 s) | — |
| `check_protonation_compatibility.py` | 质子化态相容性 | 通过 (0.992 s) | — |
| `check_radical_photo_scission_fix.py` | 光裂解自由基电子数 | 通过 (1.085 s) | — |
| `check_ros_rules.py` | ROS 身份、反应及对照 | 通过 (11.098 s) | — |
| `check_rule_audit.py` | 规则适用范围与文献 | 通过 (1.251 s) | — |
| `check_substitution_readiness.py` | 亲核取代与电离约束 | 通过 (1.138 s) | — |
| `check_target_ranking.py` | 目标匹配与排序 | 通过 (1.072 s) | — |

首次全部检查的[合并日志](kernel-sweep-original.log)中保留两处失败。复核日志：[终点与续搜](check_endpoint_resume.current-fixtures.log)、[净水解](check_net_hydrolysis_acceptance.current-fixtures.log)。[首次逐项机器记录](kernel-sweep-original.json)、[复核机器记录](kernel-sweep-current-fixtures.json)、[复核结果文件 SHA-256](kernel-recheck-fixtures.json)。

复核执行 `check_kernel_suite.py` 的 `--fixtures` 选项，把 `mechanism/reports/user_release_20261118/retest/regression/publication` 中的当前版本结果复制到临时测试树，随后原样运行相关两个检查。首次运行中的分子级负对照与切片续搜已运行到旧结果摘要断言。复核进一步通过了当前结果回放、端点篡改拒绝及 10 个酯／酰胺／氨基甲酸酯模型的净断链审查。
