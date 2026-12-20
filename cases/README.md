# 89 题单次会话研究

[全部首答与反应图](first-pass/README.md) · [Agent 行为分析](agent.md) · [结构统计](results.md) · [逐题指标](metrics.csv) · [复核意见](review.csv) · [运行清单](first-pass/manifest.json)

## 研究设计

本研究观察同一个 Agent 如何从自然语言原题出发，建立起始结构、选择反应、使用工具并在得到反馈后调整候选机理。

- **输入**　[89 道原题](questions.jsonl)来自 PAGenT 项目题库。按 01–89 串行运行，每题使用全新会话和独立计算库。目标题 84 道，阴性对照 5 道。
- **模型**　DeepSeek Flash，推理强度 low。使用英文题目和工具说明。每题最多 64 次模型请求。模型自行决定如何建池、何时撤回、是否提交计算和是否等待。
- **可见信息**　共享十条拓扑基元及常规角色示例、[专家笔记](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json)与[计算对照](../evidence/README.md)。建池和反应搜索阶段实际可见的工具及提示随状态变化。历史答案、离线查询、对照标记及其他题新增的数据均不发送给模型。关闭联网检索、请求用户决定和添加规则。
- **取样**　每题保留第一次会话的全部尝试、撤回和最终输出，包括拒答、未完成和存在疑虑的路线。迟到的计算随原题归档，不续写首答。
- **版本**　执行代码为 [PAGenT 0.8.0](https://github.com/Meng-Xiangze/PAGenT/commit/cef6d2798b93690c6ea91fb4976d8fcb73050f68)。[清单](first-pass/manifest.json)记录执行提交、模型配置、环境、输入和代码指纹。归档、逐题笔记与行为分析在会话结束后整理。

## 如何读结果

[程序统计](results.md)分别报告路径确认、模型声明终点的验证、[离线查询](../test/flash_targets.json)的命中。分母为全部 84 道目标题。三项同时满足的有 **78 题**。离线查询与运行时检查使用同一个图匹配引擎，查询条件另行写定。它们能检查产物、断键等结构要求，无法单独检出原料抄错、条件不合理或动力学限制。

06、40、41、42、43 为阴性对照，单列模型明确判断目标不可达的次数。运行状态 `reported`、`not_achievable`、`needs_attention` 分别表示提交回答、明确判为不可达和需要进一步处理。

[行为分析](agent.md)按会话和操作分别计数。模型可以撤回一个待定候选，也可以一次性撤回多步。证据请求按回执归类，成功预览与被拒的预览分列。唯一一笔来自 69 号，封端会改变局部取代关系，求解器未启动。

## 文件组织

| 路径 | 内容 |
| --- | --- |
| [questions.jsonl](questions.jsonl) | 编号与原题 |
| [first-pass/manifest.json](first-pass/manifest.json) | 版本、配置、请求数和每个文件的校验值 |
| [first-pass/NN/README.md](first-pass/16/README.md) | 原题、首答、保留的步骤及由实际变键生成的路径图（有步骤时） |
| [first-pass/NN/record.json](first-pass/16/record.json) | 工具参数、输入摘要、回执摘要、撤回、起终物料、核验及用量 |
| [metrics.csv](metrics.csv)、[results.md](results.md) | 重放后自动生成的逐题指标与汇总 |
| [review.csv](review.csv) | 与每份原记录的 SHA-256 对应的事后笔记 |
| [decisions.py](decisions.py)、[agent.md](agent.md) | 用公开记录统计动作、重建步骤反馈并解读具体选择 |

工作台的 **任务历史 → 公开盲测记录** 可按题号、材料、原题和意见检索。若其他批次发生新计算，归档程序在对应题的 `dft/` 子目录保存原型、条件、结果或失败诊断及可用轨迹。个人数据库和连接设置留在本机。

## 离线复核

按[启动说明](../README.md#启动)准备 Python 依赖即可。以下命令不构建前端，不调用模型或量子化学求解器。

```sh
python test/assess_cases.py
python cases/decisions.py
python cases/decisions.py --trace 16
python cases/decisions.py --geometry
```

第一条命令核对执行指纹、模型可见输入和回执，按原顺序重放操作，重建物料、路径图并逐字比较自动生成的统计。每题重放后才执行离线查询。遇到原会话中解析失败的结构，RDKit 可能重现相应诊断。核验失败会以非零状态退出。第二条命令统计 Agent 的选择。第三条按题重建反馈、提交理由、撤回历史和原始答复。第四条核验整批归档，统计候选步骤自动附带的构象测距与后续选择。

**化学式原文**　GitHub 的 Markdown 阅读器可能把方括号后的分支显示成链接。可直接查看 [24 号原文](first-pass/24/README.md?plain=1#L59) 中的 `[CH](CO)` 和 [52 号原文](first-pass/52/README.md?plain=1#L75) 中的 `[C&H1](-O-O-[#1])-*`。工具输入和模型作答以 `record.json` 为准。

### 逐题笔记

每条笔记由 Codex 对照原题、实际建池、变键、终池和首答撰写。遇到撤回提案，以最终保留的步骤判断。程序统计可单独重算，文字意见不参与计分。

| 阅读角度 | 判断依据 |
| --- | --- |
| 起点 | 材料的重复单元、取代位置、端基及题设条件。保留反应位点的有限模型可标为近似 |
| 题意 | 目标是否真实出现，新生、净释放、指定位置和明确要求的过程是否满足。阴性对照另记模型的选择 |
| 路径相符 | 结构和主要解释与题意一致，未见影响结论的具体矛盾 |
| 条件存疑 | 结构达到，关键一步还依赖未说明的条件、几何、电子态或通道选择 |
| 起点偏差、未完成 | 分别标明材料转录有误、未得到完整回答 |
| 对照拒答、对照提案 | 分别记录模型判断不可达或尝试构造路线，保留原文里的限定和疑虑 |

反应环境允许按需引入已有物种。仅使用第二分子氧、在达到指定产物后保留其他活性物种，或在首答中注明尚未计算能垒，都不单独判为问题。首答的可信范围可结合具体反应条件复核。

### 复核糖单元的立体结构

读取每题 `record.json` 的 `start.written_smiles`，仅在副本上把连接糖环碳的续链端口补为羟基、连接氧的端口补为氢。第 36 题再把 C6 的乙酸酯还原成羟基。去掉原子映射号，保留手性，使用 RDKit 比较同一原子顺序的异构 SMILES。表中 C1 至 C5 均为糖编号，未使用模型生成的池编号。

| 案例 | 相对 β-D-葡萄糖反转的中心 | 复核用的游离糖异构 SMILES |
| --- | --- | --- |
| [15](first-pass/15/README.md)、[24](first-pass/24/README.md)、[68](first-pass/68/README.md) | 无 | `OC[C@H]1O[C@@H](O)[C@H](O)[C@@H](O)[C@@H]1O` |
| [36](first-pass/36/README.md) | C2 | `OC[C@H]1O[C@@H](O)[C@@H](O)[C@@H](O)[C@@H]1O` |
| [53](first-pass/53/README.md) | C1 | `OC[C@H]1O[C@H](O)[C@H](O)[C@@H](O)[C@@H]1O` |
| [79](first-pass/79/README.md) | C2、C3、C4、C5 | `OC[C@@H]1O[C@@H](O)[C@@H](O)[C@H](O)[C@H]1O` |

参考结构来自 ChEBI 的 [β-D-葡萄糖](https://www.ebi.ac.uk/chebi/CHEBI%3A15903)、[β-1,4-葡聚糖](https://www.ebi.ac.uk/chebi/CHEBI%3A18246)、[β-D-甘露糖](https://www.ebi.ac.uk/chebi/CHEBI%3A28563)和 [α-D-葡萄糖](https://www.ebi.ac.uk/chebi/CHEBI%3A17925)。这些结构仅供事后复核。

## 从空目录重做

下列 PowerShell 命令从根目录执行。先用模拟请求演练归档，不产生模型费用。

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py rehearse ../rehearsal-private
python scripts/archive.py ../rehearsal-private ../rehearsal-public
python scripts/verify_archive.py ../rehearsal-public
```

实际重做会消耗 API 额度，结果会随采样和服务端更新变化。使用干净 Git 检出、相同 Python 环境、[本机计算环境](../dft/README.md#保存与执行)和官方 DeepSeek Flash low 连接。将 `<CNY>` 替换为整批预算上限。使用仓库外的新目录。

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py balance
python scripts/benchmark.py run ../private-study --budget <CNY>
python scripts/archive.py ../private-study ../new-study/first-pass
python test/assess_cases.py ../new-study/first-pass --write
```

在私有目录创建空文件 `pause` 可于下次请求前暂停。移除它并用原命令恢复。执行程序核对已保存答复、输入指纹和预算，遇到已发送而无回执的请求会停下。新的导出使用空目录。`--write` 生成统计表，逐题笔记需按照新记录单独撰写。

## Study design

PAGenT 0.8.0 ran all 89 questions serially with DeepSeek Flash at low reasoning effort. Each question received one session with its own database and a maximum of 64 model requests. The agent saw shared primitive examples, expert notes and comparison cards. It chose when to request or wait for calculations. Prior answers, control labels and evaluation queries were withheld.

The 84 target questions have three structural observations. The agent must confirm a path, satisfy its own endpoint and match a prewritten offline query to count toward the joint result. The five controls are reported separately. The offline queries reuse the runtime graph matcher. Qualitative notes were written after the run by Codex. The [decision analysis](agent.md) explains the distinctions and links the evidence to each claim.
