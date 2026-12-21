# 89 题单次会话研究

**[First-pass grading](grading.md) · 68/89 (76.40%)** · [All 89 grades (CSV)](grades.csv)

[全部首答与反应图](first-pass/README.md) · [Agent 行为分析](agent.md) · [结构统计](results.md) · [逐题指标](metrics.csv) · [复核索引](review.csv) · [运行清单](first-pass/manifest.json)

## 研究设计

本研究观察同一个 Agent 如何从自然语言原题出发，建立起始结构、选择反应、使用工具并在得到反馈后调整候选机理。

- **输入**　[89 道原题](questions.jsonl)来自 PAGenT 项目题库。按 01–89 串行运行，每题使用全新会话和独立计算库。目标题 84 道，阴性对照 5 道。
- **模型**　DeepSeek Flash，推理强度 low。使用英文题目和工具说明。每题最多 64 次模型请求。模型自行决定如何建池、何时撤回、是否提交计算和是否等待。
- **可见信息**　共享十条拓扑基元及常规角色示例、[专家笔记](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json)与[计算对照](../evidence/README.md)。建池和反应搜索阶段实际可见的工具及提示随状态变化。历史答案、离线查询、对照标记及其他题新增的数据均不发送给模型。关闭联网检索、请求用户决定和添加规则。
- **取样**　每题保留第一次会话的全部尝试、撤回和最终输出，包括拒答、未完成和存在疑虑的路线。迟到的计算随原题归档，不续写首答。
- **版本**　执行代码为 [PAGenT 0.8.2](https://github.com/Meng-Xiangze/PAGenT/commit/d23297e882ee7659ee66056ebdea2f85fa7a7417)。[清单](first-pass/manifest.json)记录执行提交、模型配置、环境、输入和代码指纹。归档、结构指标和逐题索引在会话结束后整理。

### 请求与回执

北京时间 2026 年 12 月 21 日 12:00:17 至 13:31:48，按 01–89 串行完成本批。949 次请求均收到完整回执，无重发。整个批次用时约 91 分 31 秒，包含建库、工具执行和额度查询。运行时调用 [benchmark.py](../scripts/benchmark.py) 的逐题流程，外层按时段费率与账户余额限制请求，不改变模型输入、工具或采样。回放程序按高峰费率显示费用估值。实际扣费随请求时段变化。

逐题的 `turns` 按原顺序保存模型调用、工具参数、回执摘要和用量。`at_s` 与 `received_s` 从本题开始计秒，`offset_s` 从整批开始计秒。`input_hash` 覆盖公开消息与工具定义。回放时按原调用重建完整工具回执并比对摘要。隐藏推理、账户凭据和私人工作目录不随案例发布。

## 如何读结果

[程序统计](results.md)分别报告路径确认、模型声明终点的验证、[离线查询](../test/flash_targets.json)的命中。分母为全部 84 道目标题。**81/84** 题三项同时满足。另有 [05](first-pass/05/README.md) 和 [72](first-pass/72/README.md) 号命中了离线查询，但未通过声明的终点。[85](first-pass/85/README.md) 号撤回了唯一一步，未留下可查询的路径。离线查询与运行时检查使用同一个图匹配引擎，查询条件另行写定。它们能检查产物、断键等结构要求，无法单独检出原料抄错、条件不合理或动力学限制。

06、40、41、42、43 为阴性对照，单列模型明确判断目标不可达的次数。运行状态 `reported`、`not_achievable`、`needs_attention` 分别表示提交回答、明确判为不可达和需要进一步处理。

[行为分析](agent.md)按会话和操作分别计数。一次撤回可以移除一个待定提案或多个已提交步骤。计算预览、提交、实际执行与答复前查回分别计数，详见[程序统计](results.md#use-of-evidence)。

### 如何核对反应方向

同一组原子角色下，`forward` 按基元列出的改动执行，`reverse` 执行逆向改动。只有一个方向匹配时可省略 `direction`。两者都能执行而模型未指定时，工具返回 `ambiguous_direction`，物料池不变。指定的方向若不成立，该次提案不能自动改走另一方向。

对照 `check_steps` 的 `arguments` 和 `receipt.direction` 可以区分模型指定的方向与工具实际执行的方向。随后 `commit_step` 的 `check_id` 指回同一提案，提交回执再次记录方向。正逆方向以规则表的改动为基准，不能直接理解为反应的热力学倾向。

## 文件组织

| 路径 | 内容 |
| --- | --- |
| [questions.jsonl](questions.jsonl) | 编号与原题 |
| [first-pass/manifest.json](first-pass/manifest.json) | 版本、配置、请求数和每个文件的校验值 |
| [first-pass/NN/README.md](first-pass/16/README.md) | 原题、首答、保留的步骤及由实际变键生成的路径图（有步骤时） |
| [first-pass/NN/record.json](first-pass/16/record.json) | 工具参数、输入摘要、回执摘要、撤回、起终物料、核验及用量 |
| [metrics.csv](metrics.csv)、[results.md](results.md) | 重放后自动生成的逐题指标与汇总 |
| [review.csv](review.csv) | 与每份原记录的 SHA-256 对应的事实索引 |
| [decisions.py](decisions.py)、[agent.md](agent.md) | 用公开记录统计动作、重建步骤反馈并解读具体选择 |

工作台的 **任务历史 → 公开盲测记录** 可按题号、材料、原题和结构检查状态检索。若有新计算，归档程序在对应题的 `dft/` 子目录保存原型、条件、结果或失败诊断及可用轨迹。个人数据库和连接设置留在本机。

## 离线复核

从 [v0.8.2](https://github.com/Meng-Xiangze/PAGenT/tree/v0.8.2) 仓库根目录运行，按[启动说明](../README.md#启动)准备 Python 依赖即可。以下命令不构建前端，不调用模型或量子化学求解器。

```sh
python test/assess_cases.py
python cases/decisions.py
python cases/decisions.py --trace 01
python cases/decisions.py --geometry
```

第一条命令核对执行指纹、模型可见输入和回执，按原顺序重放操作，重建物料、路径图并逐字比较自动生成的统计。每题重放后才执行离线查询。遇到原会话中解析失败的结构，RDKit 可能重现相应诊断。核验失败会以非零状态退出。第二条命令统计 Agent 的选择。第三条按题重建反馈、提交理由、撤回历史和原始答复。第四条核验整批归档，统计候选步骤自动附带的构象测距与后续选择。

**化学式原文**　Markdown 阅读器可能将方括号后的分支解释为链接。工具输入和模型作答以各题的 `record.json` 为准。

### 逐题索引

[review.csv](review.csv) 供工作台按主题检索。每行对应一份原始记录的 SHA-256。材料栏只记录是否建立物料池，目标栏记录离线结构查询结果。筛选标签由三项结构检查、会话状态和对照身份得到。建池、扩链、撤回和计算按实际操作记录，末步变化取自提交后的原子图。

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

在私有目录创建空文件 `pause` 可于下次请求前暂停。移除它并用原命令恢复。执行程序核对已保存答复、输入指纹和预算，遇到已发送而无回执的请求会停下。新的导出使用空目录。`--write` 生成统计表，逐题索引必须与各题新记录的校验值一一对应。

## Study design

The [first-pass evaluation](grading.md) covers all 89 questions. The [grade table](grades.csv) links each judgement to its original record by SHA-256. Only full passes count toward the first-pass rate of **68/89 (76.40%)**.

PAGenT 0.8.2 ran all 89 questions serially with DeepSeek Flash at low reasoning effort. Each question received one session with its own database and a maximum of 64 model requests. The agent saw shared primitive examples, expert notes and comparison cards. It chose when to request or wait for calculations. Prior answers, control labels and evaluation queries were withheld.

The run took 5,491 seconds on 21 December 2026. All 949 requests returned complete responses, with no retransmissions. The agent confirmed paths that passed both structural checks on 81 of the 84 target questions. Two more matched the offline query only. One had no retained step.

The [execution commit](https://github.com/Meng-Xiangze/PAGenT/commit/d23297e882ee7659ee66056ebdea2f85fa7a7417) fixes the agent, interface, evaluation code, questions and initial evidence. The [v0.8.2 tag](https://github.com/Meng-Xiangze/PAGenT/tree/v0.8.2) adds the public records, tables and documentation. The verifier checks the local files against the digests captured at the start of the run.

The 84 target questions have three structural observations. The agent must confirm a path, satisfy its own endpoint and match a prewritten offline query to count toward the joint result. The five controls are reported separately. The offline queries reuse the runtime graph matcher. The [case index](review.csv) records observed actions and structural checks. The [mechanism grades](grading.md) are separate assessments of the first answers. The [decision analysis](agent.md) explains the distinctions and links the evidence to each claim.
