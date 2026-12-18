# 89 道原题与首答协议

[全部首答与路径](first-pass/README.md) · [逐题复核表](review.csv) · [结果与提示范围](review.md) · [复核清单](first-pass/manifest.json)

[原题 JSONL](questions.jsonl) 只含编号和用户原文。按编号串行，每题从独立会话和独立 SQLite 库开始，使用同一份文献、已发布的小原型、笔记与规则。传入模型的是原文。对照标记、离线目标、历史回答与其余题目的增量均不可见。本次基元说明含固定的常规反应示例，适用范围见[模型看到了什么](review.md#模型看到了什么)。普通研究不等待人类确认。模型自主选择是否补算、等待，或在证据有限时给出首答。

## 怎么读

冻结版首答单独存入 `first-pass/`。批次首页列出全部题目和状态，每题目录保存首答、可复核的动作和实际发生的计算。未确认、拒答、可疑和未完成路径也保留。`review.csv` 保存独立的事后复核，`review.md` 解释整体表现与后续改动，均位于原始批次目录之外。工作台的 **任务历史 → 公开盲测记录** 支持检索题号、材料、原题和事后意见。它以只读方式打开，不会写入个人资料库。

| 文件 | 记录 |
| --- | --- |
| `manifest.json` | 冻结代码提交、模型配置、时间、请求数、原题与资料摘要、各题附件 SHA-256 |
| `NN/README.md`、可选 `path.svg` | 原题、模型首答、从实际保留步骤生成的路径，含错误或限制 |
| `NN/record.json` | 调用时序、可见输入摘要、原始工具参数、回执摘要、撤回、起始与终池、核验、模型原文与用量 |
| `NN/dft/NN.json` | 一次真实尝试。含原型、计算协议、介质、阶段与资源、原始结果或失败诊断 |
| `NN/dft/NN.path.jsonl.gz` | 有轨迹时保存数值观测，包括坐标、SCF、振型、IRC 或扫描点。该数据只用于复核 |

`reported` 是模型提交了回答，`not_achievable` 是模型明确声明无法实现，`needs_attention` 是未完成或未确认。路径通过程序核验仅说明满足已声明约束。起点、题意与化学可信度需分别核实。时间均以秒计，题内时间相对该题启动。提交、完成、答前读回和首答引用分开审查。迟到的结果作为附件保留。

## 离线演练与复核

在仓库根目录运行。固定 Python 哈希种子，以便逐字复现同一步中多条键的回执顺序。以下命令不调用外部模型或求解器。演练只用合成的资料缺口与文本响应，不参与科学结果。

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py rehearse ../rehearsal-private
python scripts/archive.py ../rehearsal-private ../rehearsal-public
python scripts/verify_archive.py ../rehearsal-public
```

**复核公开的首答**　使用包含执行提交的完整 Git 克隆，按[启动说明](../README.md#启动)安装 Python 依赖。无需构建前端、安装 PySCF 或配置模型。运行以下任一命令。

```sh
python test/assess_cases.py
python test/assess_cases.py --details
```

程序从本地 Git 历史提取清单指定的执行版本到临时目录，按原顺序执行工具、比对输入摘要、回执、物料池、首答、报告与所有附件。有驻点数据时还会从原始能量独立相减。当前分支的后续修改不会改写历史结论。离线目标只在每题重放结束后使用。加上 `--details` 可查看逐题统计。未发布的新研究在原执行版本用 `scripts/verify_archive.py` 校验。

复核不会重建模型内部推理或证明真实动力学。记录不含鉴权信息、本机路径或私人会话。

## 新开付费研究

工作区必须在 Git 目录外。运行、续跑和导出使用同一解释器、依赖和哈希种子。清单保存导出环境，离线复核会自动采用所记录的哈希种子。使用干净检出、可用的[本机计算环境](../dft/README.md)和已配置的官方 DeepSeek Flash low 连接。`python scripts/benchmark.py balance` 只读余额。`run` 会产生实际费用，必须用 `--budget` 指定整批人民币上限。

```powershell
$env:PYTHONHASHSEED = '0'
python scripts/benchmark.py run ../private-study --budget <批准额度>
python scripts/archive.py ../private-study ../new-export
python scripts/verify_archive.py ../new-export
```

同一命令会检查并恢复原目录。写入空文件 `../private-study/pause` 可在下次请求前暂停。确认恢复后移除该文件。已保存的答复不会重复购买。已发送但未留存结果的请求需先核账。代码、输入或经费上限变化时暂停。已完成批次不能用新答案覆盖。导出器只接受空目录，合成演练禁止导入仓库。
