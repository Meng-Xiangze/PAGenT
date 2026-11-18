# 本次无时限运行的输入口径

本次执行以 `study_manifest.json` 和 `case_inputs/manifest.json` 为准。79 个任务的 `search.time_budget_seconds` 为 `null`，批次和 worker 的墙钟截止也为 `null`，并行上限为 2。其他深度、状态和候选限制沿用各原始案例。`worker_preflight.json` 记录五类入口读取冻结 job 的预检，`scheduler_preflight.json` 记录无超时等待检查。

`regression/frozen_manifest.json` 是沿用的旧 49 案来源清单，其 `case_search_limit_seconds` 和 `suite_limit_seconds` 描述原限时任务，用于保存来源。该清单中的时间字段不作为本轮调度或输入；实际任务从 `case_inputs` 读取。`run.stdout.log` 和各组 `.process.log` 为本轮运行记录。
