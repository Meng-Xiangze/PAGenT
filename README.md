# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.8.2 · [引用](CITATION.cff) · [Apache 2.0](LICENSE) · [English](#english)

给出材料、环境和待解释的现象，PAGenT 让一个 AI Agent 从起始结构开始，逐步提出聚合物老化与降解机理。模型选择反应位点、扩链、补料和撤回。引擎用十条拓扑基元检查每次成断键、电子与物料变化。研究者可以从产物追溯到具体原子，也可以查看模型中途放弃的步骤。

[查看全部 89 题](cases/first-pass/README.md) · [Agent 的选择](cases/agent.md) · [研究设计与复核](cases/README.md) · [工作台](workbench/README.md) · [系统架构](docs/architecture.md)

## 从提案到机理

[14 号 · 聚乙烯醇脱水](cases/first-pass/14/README.md)的最终路径只有一步。查看[操作记录](cases/first-pass/14/record.json)会看到模型先撤下四中心提案，扩链并测距，又撤下一个六中心提案。它从另一端继续扩链，最后选择邻近羟基 O9 参与质子接力。第 14 轮的提交理由引用了 O3···O9 的最短采样距离 2.70 Å。该距离来自反应物片段的构象采样。

[02 号 · 聚丙烯热解](cases/first-pass/02/README.md)展示了另一种改选。模型先提交 C1–C2 断裂，随后撤掉待定的下一步，再回退已提交的断裂，改从 C8–H 均裂出发。两次撤回的区别可以在[第 7、8 轮回执](cases/first-pass/02/record.json)中核对。

## 89 题首次会话

**[First-pass rate](cases/grading.md) · 68/89 (76.40%)** · 11 partial · 10 failed · [Grades and reasons (CSV)](cases/grades.csv)

[PAGenT 0.8.2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.8.2) 使用 DeepSeek Flash low 从 01 到 89 串行运行。每题只发送原题，使用独立会话和独立计算库，保留第一次会话的全部尝试。模型可见共享的基元示例、专家笔记和计算对照。离线查询仅在事后使用。

| 观测 | 本批结果 |
| --- | --- |
| 84 道目标题 | **81/84** 题同时满足路径已确认、声明终点通过、离线结构查询命中。单看离线查询为 **83/84** |
| 5 道阴性对照 | [06](cases/first-pass/06/README.md)、[40](cases/first-pass/40/README.md)、[41](cases/first-pass/41/README.md) 报告不可达。[42](cases/first-pass/42/README.md)、[43](cases/first-pass/43/README.md) 提交了路线 |
| 提案与撤回 | 282 个提案通过预检，16 个在提交前撤下，266 个已提交步骤中又回退 7 个，最终保留 **259 步** |
| 方向选择 | 4 次遇到正逆方向歧义，模型均保留原子角色，补选方向后重新预检并提交 |
| 计算 | 949 轮均可发起计算，848 轮含计算对照。模型未调用证据工具，也未提交新 DFT 任务 |

[05 号](cases/first-pass/05/README.md)与 [72 号](cases/first-pass/72/README.md)的产物命中离线查询，但模型写下的目标没有通过。[85 号](cases/first-pass/85/README.md)在起始侧基中多写了一个氧，撤回后没有保留步骤。结构统计只衡量图和约束的匹配。读者可用[逐题指标](cases/metrics.csv)、[程序统计](cases/results.md)和[原始记录](cases/first-pass/README.md)复核每个结果。

## 启动

研究环境使用 Python 3.14 和 Node.js 24。在仓库根目录安装依赖并构建前端，之后直接运行最后一行。

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

打开 **任务历史 → 公开盲测记录** 即可离线阅读。新建研究时在设置中填写模型连接。量子化学计算另需[配置 PySCF](dft/README.md#保存与执行)。

## 离线复核

[v0.8.2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.8.2) 同时保存运行源码、模型首答和复核数据。只需 Python 依赖即可在仓库根目录重放全部会话并复算统计。第二条命令展示单题的提案、回执和提交依据。把 `01` 换成任意题号即可。

```sh
python test/assess_cases.py
python cases/decisions.py --trace 01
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

Version 0.8.2 records 89 consecutive first sessions with DeepSeek Flash at low reasoning effort. The [first-pass rate](cases/grading.md) was **68/89 (76.40%)**, with 11 partial grades and 10 failures.

**Structural checks.** Of the 84 target prompts, 81 had a confirmed path that satisfied both the declared endpoint and the offline query. Two additional paths matched only the offline query. The five controls are reported separately. The agent requested no new DFT calculations.

[All 89 sessions](cases/first-pass/README.md) include the original questions, first answers, retained pathways and machine-readable actions. The [decision analysis](cases/agent.md) connects proposals, feedback and subsequent choices. See the [protocol](cases/README.md#study-design), [structural results](cases/results.md) and [execution manifest](cases/first-pass/manifest.json). The local workbench supports English in the sidebar.
