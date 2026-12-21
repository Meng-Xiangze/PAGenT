# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.8.2 · [引用](CITATION.cff) · [Apache 2.0](LICENSE) · [English](#english)

给出材料、环境和待解释的现象，PAGenT 让一个 AI Agent 从起始结构开始，逐步提出聚合物老化与降解机理。模型选择反应位点、扩链、补料和撤回。引擎用十条拓扑基元检查每次成断键、电子与物料变化。研究者可以从产物追溯到具体原子，也可以查看模型中途放弃的步骤。

[查看全部 89 题](cases/first-pass/README.md) · [Agent 的选择](cases/agent.md) · [研究设计与复核](cases/README.md) · [工作台](workbench/README.md) · [系统架构](docs/architecture.md)

## 模型如何选择反应方向

[01 号 · 聚乙烯热解](cases/first-pass/01/README.md)的第 8 轮，两个相邻碳原子各有一个未配对电子。模型选择 `reverse`，让 C2–C5 的键级从 1 升到 2。第 9 轮提交时保持了这个方向。[查看原始调用](cases/first-pass/01/record.json)

[32 号 · PA66 水解](cases/first-pass/32/README.md)的第 5 轮，模型没有指定方向，两个方向都能执行。工具返回歧义，物料池保持不变。第 6 轮模型保留规则和原子角色，补上 `forward`，第 7 轮提交。该步断开 N8–C9 并恢复 C9=O10。[查看原始调用](cases/first-pass/32/record.json)

## 89 题的结果

[PAGenT 0.8.1](https://github.com/Meng-Xiangze/PAGenT/commit/6e09be1de1bfd5e19a36c2eae8968c59c08aec4c) 使用 DeepSeek Flash low 串行处理 84 道目标题和 5 道阴性对照。每题只取第一次会话，保留未完成的尝试。模型自行决定是否调用计算工具。

| 观测 | 结果 |
| --- | --- |
| 搜索过程 | 9 题发生撤回。9 个候选在提交前撤下，6 个已提交步骤随后回退，最终保留 271 步 |
| 方向选择 | 286 个通过预检的提案中，模型指定正向 180 次、逆向 48 次。其余 58 次由规则唯一确定 |
| 歧义处理 | 2 次预检需要补选方向。模型保留原规则和原子角色，补选后重新预检并提交。[查看轮次](cases/agent.md#decisions-across-89-sessions) |
| 结构终点 | 83/84 题同时满足路径已确认、声明终点通过、离线结构查询命中 |
| 阴性对照 | 3 题由模型报告不可达，2 题提交路线，0 题未完成 |
| 新计算 | 模型在全部 958 轮完整交互中都能调用计算工具，本轮没有提交计算请求 |

结构检查只覆盖所记录的原子图与目标约束。机理和反应条件可结合[全部首答](cases/first-pass/README.md)、[程序统计](cases/results.md)、[逐题指标](cases/metrics.csv)与[复核索引](cases/review.csv)自行评价。

## 启动

研究环境使用 Python 3.14 和 Node.js 24。在仓库根目录安装依赖并构建前端，之后直接运行最后一行。

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

打开 **任务历史 → 公开盲测记录** 即可离线阅读。新建研究时在设置中填写模型连接。量子化学计算另需[配置 PySCF](dft/README.md#保存与执行)。

0.8.2 在建池时检查必断键，并完整读取点分隔的物料。公开研究保留了 0.8.1 的全部首答。复核时在独立目录使用[同批源码与数据](https://github.com/Meng-Xiangze/PAGenT/tree/ea269d6efdb1a9567e01c5783a5ccda31db361fc)，只需 Python 依赖，无 API 费用。

```sh
git worktree add --detach ../PAGenT-0.8.1 ea269d6efdb1a9567e01c5783a5ccda31db361fc
cd ../PAGenT-0.8.1
python test/assess_cases.py
python cases/decisions.py --trace 32
```

## 源码导览

| 目录 | 职责 |
| --- | --- |
| [mechanism_agent](mechanism_agent/README.md) | 会话、起始建模、工具选择、提交与撤回 |
| [mechanism](mechanism/README.md) | 分子图、基元、物料池与续链端口 |
| [evidence](evidence/README.md) | 研究开始时可用的文献对照与计算原型 |
| [dft](dft/README.md) | 按需执行极小点、反应路径和距离扫描 |
| [workbench](workbench/README.md) | 会话、分子绘制、三维视图与公开案例阅读 |
| [scripts](scripts) | 批次执行、归档、回放与本机计算管理 |
| [cases](cases/README.md) | 原题、首次会话、观测指标与逐题索引 |
| [test](test/README.md) | 软件回归测试与冻结的离线评估程序 |

## English

PAGenT is a single-agent system for proposing polymer ageing and degradation mechanisms. The agent builds the starting material, proposes atom-level edits and can backtrack after checking their consequences. Ten graph primitives constrain bond and electron changes.

[All 89 sessions](cases/first-pass/README.md) include the original questions, first answers, retained pathways and machine-readable actions. [Agent decisions](cases/agent.md) connects proposals, feedback and subsequent choices. See the [protocol](cases/README.md#study-design), [structural results](cases/results.md) and [execution manifest](cases/first-pass/manifest.json). The local workbench supports English in the sidebar.
