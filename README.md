# PAGenT

**Polymer Ageing Genome / Generation Toolkits**

输入聚合物、反应环境和想解释的现象，或画出起始结构。一个模型提出候选机理，十条拓扑基元检查原子、电子、成断键和连接关系。打开起始物料、逐步查看真实变化，或检查计算方法和能量参照。

[工作台](workbench/README.md) · [系统架构](docs/architecture.md) · [计算资料](evidence/README.md) · [独立 DFT](dft/README.md) · [89 题与复核](cases/README.md)

```mermaid
flowchart LR
  A["原题或手绘结构"] --> B["Flash low"]
  B <-->|"提议与回执"| C["物料池 · 图核验"]
  D["专家笔记 · 计算证据"] --> B
  B <-->|"按需提交或查回"| E["独立 DFT 队列"]
  B --> F["首答"]
  C --> G["实际反应图"]
  F --> H["工作台与只读报告"]
  G --> H
```

**核验范围**　程序能检查每次编辑和声明的结构条件。材料转录是否准确、目标是否读对、路线在指定条件下是否占优，仍要分别判断。模型可以保留有疑点的假说。计算结果只适用于记录中的原型、电子态、介质和参照。

## 89 题首答

[全部原题、首答和路径图](cases/first-pass/README.md) · [逐题复核](cases/review.csv) · [结果与示例范围](cases/review.md)

Flash low 单次串行作答，使用带固定通用示例的基元说明，未提供历史答案或评分目标。84 道正题中，76 道经事后复核材料相符且达到题意，其中 71 道还在原会话中通过了声明的结构核验。5 道阴性对照中，3 道拒绝，另 2 道提出了明确存疑的路线。全批未触发新增 DFT。以上是[冻结版](https://github.com/Meng-Xiangze/PAGenT/tree/bfcaec56fa04db65149f79acb87bf977e61716a5)的观察，后续修订仅做了离线回放和独立测试。

## 启动

使用 Python 3.13 或 3.14、Node.js 24，首次运行先构建前端。以下命令从仓库根目录执行。

```sh
python -m pip install -r requirements.txt
npm --prefix workbench/frontend ci
npm --prefix workbench/frontend run build
python PAGenT.py
```

Windows 便携包的文件名为 `PAGenT-0.7.1-Windows-x64.zip`，构建与使用见[打包说明](packaging/windows/README.md)。只读查看资料、公开研究和已有任务无需模型密钥。发送研究问题或调用绘图助手将使用设置中的模型服务。

## 仓库导览

| 位置 | 负责什么 |
| --- | --- |
| [mechanism](mechanism/README.md) | 分子图、十条基元、物料池与续链端口 |
| [mechanism_agent](mechanism_agent/README.md) | 会话、条件、材料抽样、终点核验和计算请求 |
| [dft](dft/README.md) | 小模型计算、轨迹与数值证据检查 |
| [evidence](evidence/README.md) | 文献计算摘录和经整理的自算记录 |
| [workbench](workbench/README.md) | 本地 Web 服务与交互界面 |
| [scripts](scripts) | 计算调度、盲测、归档和复核入口 |
| [cases](cases/README.md) | 原题、正式批次、解读与复核数据 |
| [test](test/README.md) | 离线回归、独立数值验收与事后检查 |
| [packaging](packaging) | Windows 构建、启动和验收 |

用户数据保存在本机。源码树不包含构建后的前端、密钥、个人数据库或原始会话。[整理前的版本](https://github.com/Meng-Xiangze/PAGenT/tree/8ba6558df14bf38eaad39a83e1ad9ba012e77b02)保留旧报告、历史比较与旧架构图。

## English

PAGenT proposes candidate polymer ageing and degradation mechanisms. One model works with an atom-level material pool, ten graph primitives and optional local quantum calculations. Reports separate observed bond changes, the declared endpoint and the model's interpretation. Use the commands above to build and start the local workbench. Switch languages in the sidebar. See [cases](cases/README.md) for the first-answer protocol and offline verification.

[Apache License 2.0](LICENSE) · [Citation](CITATION.cff)
