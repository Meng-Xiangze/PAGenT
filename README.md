# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 0.8.0 · [引用](CITATION.cff) · [Apache 2.0](LICENSE) · [English](#english)

给出材料、环境和待解释的现象，PAGenT 让一个 AI Agent 从起始结构开始，逐步提出聚合物老化与降解机理。模型选择反应位点、扩链、补料和撤回。引擎用十条拓扑基元检查每次成断键、电子与物料变化。研究者可以从产物追溯到具体原子，也可以查看模型中途放弃的步骤。

[查看全部 89 题](cases/first-pass/README.md) · [Agent 的选择与局限](cases/agent.md) · [研究设计与复核](cases/README.md) · [工作台](workbench/README.md) · [系统架构](docs/architecture.md)

## 模型如何改路线

[16 号 · 聚氧化乙烯热裂解](cases/first-pass/16/README.md)中，模型先断 C–C 键，走了三步仍未通过终点检查。它检查目标结构，撤回三步，再从 C–O 均裂出发得到醛端。对照[两次提案和回执](cases/first-pass/16/record.json)，可以查清它在什么时候改变了判断。

[03 号 · 暗热](cases/first-pass/03/README.md)和 [62 号 · 紫外照射](cases/first-pass/62/README.md)都得到 PVC 脱 HCl 的四中心消除。两条路径都生成目标产物，但 62 号没有解释光照怎样参与反应。

## 89 题的结果

同一版 DeepSeek Flash low 串行处理 84 道目标题和 5 道阴性对照。每题只取第一次会话，保留未完成的尝试。模型自行决定是否调用计算工具。

| 观测 | 结果 |
| --- | --- |
| 搜索过程 | 14 题发生撤回。14 个候选在提交前撤下，14 个已提交步骤随后回退，最终保留 253 步 |
| 结构终点 | 78/84 题同时满足路径已确认、声明终点通过、离线结构查询命中 |
| 阴性对照 | 3/5 题明确判为不可达，2 题给出带保留意见的路线 |
| 新计算 | 1 次原型预览因封端改变局部结构被拒，实际启动 0 次 |

**结构命中率不等于机理正确率。** 在这 78 题里，事后逐题复核标出了 26 题条件存疑、3 题起始立体结构有偏差。可直接核对[程序统计](cases/results.md)、[逐题指标](cases/metrics.csv)与[复核意见](cases/review.csv)。

## 启动

研究环境使用 Python 3.14 和 Node.js 24。在仓库根目录安装依赖并构建前端，之后直接运行最后一行。

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

打开 **任务历史 → 公开盲测记录** 即可离线阅读。新建研究时在设置中填写模型连接。量子化学计算另需[配置 PySCF](dft/README.md#保存与执行)。

仅复核研究数据时，只需 Python 依赖。下列命令分别重放整批会话、查看一次具体决策，不产生 API 费用。

```sh
python test/assess_cases.py
python cases/decisions.py --trace 16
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
| [cases](cases/README.md) | 原题、首次会话、观测指标与逐题分析 |
| [test](test/README.md) | 软件回归测试与冻结的离线评估程序 |

## English

PAGenT is a single-agent system for proposing polymer ageing and degradation mechanisms. The agent builds the starting material, proposes atom-level edits and can backtrack after checking their consequences. Ten graph primitives constrain bond and electron changes.

[All 89 sessions](cases/first-pass/README.md) include the original questions, first answers, retained pathways and machine-readable actions. [Agent decisions](cases/agent.md) connects proposals, feedback and subsequent choices. See the [protocol](cases/README.md#study-design), [structural results](cases/results.md) and [execution manifest](cases/first-pass/manifest.json). The local workbench supports English in the sidebar.
