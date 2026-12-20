# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · [引用](CITATION.cff) · [Apache 2.0](LICENSE)

输入材料、环境和待解释的现象，或直接画出起始分子。PAGenT 让一个模型提出聚合物老化与降解机理，用十条拓扑基元逐步检查成断键、电子和物料连通性。研究者可以检查起始结构、追踪每个原子，再对照模型的解释和计算证据。

[工作台使用指南](workbench/README.md) · [系统架构](docs/architecture.md) · [文献与自算数据](evidence/README.md) · [DFT 方法](dft/README.md) · [案例协议](cases/README.md)

## 研究数据

[89 道原题](cases/questions.jsonl)覆盖 84 道目标题和 5 道阴性对照。使用 DeepSeek Flash low 串行完成每题的单次会话。模型自行决定是否请求计算、是否等待以及如何使用所得证据。

## 启动

在仓库根目录执行以下命令。研究环境使用 Python 3.14 和 Node.js 24。首次使用时构建前端，之后直接运行最后一行。

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

阅读公开案例、资料和已有任务可离线进行。新建研究时在设置里填写模型连接。运行量子化学计算另需[配置 PySCF](dft/README.md#保存与执行)。

## 源码导览

| 目录 | 研究流程 |
| --- | --- |
| [mechanism](mechanism/README.md) | 分子图、基元、物料池与续链端口 |
| [mechanism_agent](mechanism_agent/README.md) | 会话、材料抽样、目标表达、候选检查和提交 |
| [evidence](evidence/README.md) | 文献计算摘录、竞争通道与参考原型 |
| [dft](dft/README.md) | 极小点、反应路径、扫描和数值验收 |
| [workbench](workbench/README.md) | 本地研究界面、三维视图与公开记录阅读器 |
| [scripts](scripts) | 计算队列、批次执行、归档与重放 |
| [cases](cases/README.md) | 原题、逐题数据、统计与解读 |
| [test](test/README.md) | 软件回归、结构查询与数值测试 |

## English

PAGenT proposes mechanisms for polymer ageing and degradation. A single model edits an atom-level material pool through ten checked graph primitives. It can consult computed evidence or submit a local quantum calculation. The workbench shows the original structure, retained edits, endpoint checks and interpretation side by side. Use the commands above to launch it and select English in the sidebar.

[Study design](cases/README.md) · [Computational methods](dft/README.md) · [Reproduction instructions](test/README.md)
