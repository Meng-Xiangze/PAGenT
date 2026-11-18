# PAGenT 本轮冻结案例与交付

核心源码摘要：`77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`。49 个输入、预期及执行时源码副本见 [frozen_manifest.json](frozen_manifest.json)。

- 基础模型 24/24、深入案例/对照/留出 19/19、中间体约束与续搜 6/6 通过，逐项结果见 [中文表](COVERAGE.zh.md) 和 [CSV](coverage.csv)。
- 24 个基础模型的完整网络回放核验了 1468 个事件与 1583 个混合物转换；所有 49 个紧凑投影回放通过。44 项有实际路径，5 项无路径；无路径的负对照或约束通过不等于穷尽所有化学可能性。
- [中文逐步路径](PATHS.zh.md)、[逐步 CSV](steps.csv) 和 `publication/` 中的 49 份紧凑结果来自本轮数据。完整网络在 `baseline/`、`deep/` 和 `intermediate_constraints/`。
- [量化交接包](QM_HANDOFF.zip) 和 [清单](QM_MANIFEST.json) 保存未执行请求、物料库存与事件顺序；未执行 DFT 或三维计算。

## 非共轭二烯对照

本次搜索按原 `120 s` 上限停止于 `wall_time_budget`，保存 0 条路径及 0 个所禁止的二烯规则事件。最初驱动的 160 秒外层限时终止了搜索后的导出或回放；[原始超时记录](diene_original_timeout.json) 保留。随后仅从同源码检查点导出并完整回放 1640 个事件和 2203 个转换，没有继续搜索；原搜索的精确耗时未记录。详见 [恢复回执](diene_checkpoint_recovery.json) 与 [驱动版本说明](driver_revision.json)。原 160 秒包装限制已移除，复现仍使用单案搜索 120 秒、全批 3600 秒。

## 解释边界

显式供给 ¹O₂ 或 O₂·⁻ 不等于模拟其产生。两条硫醚代表路径中的水和甲醇未参与化学改键；溶剂参与的完整下游循环仍未完成。PDMS、混合硅氧烷和 PPS 的部分多改键候选仍需基元性审查。留出结构已在开发期间见过，不能作为盲测准确率。路径、物料和状态回放不证明势能面、速率或主导机理。

## 独立复现

在新检出且依赖已安装的仓库 `mechanism/` 目录中，设置一个未使用的新目录：

```powershell
$env:MECHANISM_AGENT_RELEASE_OUT='reports/my_new_run'
python -B validation/run_agent_release.py freeze
python -B validation/run_agent_release.py run
$env:MECHANISM_ROS_RELEASE_OUT=$env:MECHANISM_AGENT_RELEASE_OUT
python -B validation/export_ros_academic.py
python -B validation/export_ros_reading_reports.py
```

确认逐案输出和退出状态；这些命令产生新实验，不覆盖本目录中的历史结果。
