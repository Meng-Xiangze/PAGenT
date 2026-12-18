# 89 道原题与首答协议

[原题 JSONL](questions.jsonl) 只含编号和用户原文。按编号串行，每题从独立会话和独立 SQLite 库开始，使用同一份文献、已发布的小原型、笔记与规则。传入模型的是原文。对照标记、离线目标、历史回答与其余题目的增量均不可见。普通研究不等待人类确认。模型自主选择是否补算、等待，或在证据有限时给出首答。

## 怎么读

正式批次存入 `first-pass/`。批次首页列出全部题目和状态，每题目录保存首答、可复核的动作和实际发生的计算。未确认、拒答、可疑和未完成路径也保留。工作台的 **任务历史 → 公开盲测记录** 只读打开，不会写入个人资料库。

| 文件 | 记录 |
| --- | --- |
| `manifest.json` | 冻结代码提交、模型配置、时间、请求数、原题与资料摘要、各题附件 SHA-256 |
| `NN/README.md`、可选 `path.svg` | 原题、模型首答、从实际保留步骤生成的路径，含错误或限制 |
| `NN/record.json` | 调用时序、可见输入摘要、原始工具参数、回执摘要、撤回、起始与终池、核验、模型原文与用量 |
| `NN/dft/NN.json` | 一次真实尝试。含原型、计算协议、介质、阶段与资源、原始结果或失败诊断 |
| `NN/dft/NN.path.jsonl.gz` | 有轨迹时保存数值观测，包括坐标、SCF、振型、IRC 或扫描点。该数据只用于复核 |

`reported` 是模型提交了回答，`not_achievable` 是模型明确声明无法实现，`needs_attention` 是未完成或未确认。路径通过程序核验仅说明满足已声明约束。起点、题意与化学可信度需分别核实。时间均以秒计，题内时间相对该题启动。提交、完成、答前读回和首答引用分开审查。迟到的结果作为附件保留。

## 离线演练与复核

在仓库根目录运行。以下命令不调用外部模型或求解器。演练只用合成的资料缺口与文本响应，不参与科学结果。

```powershell
python scripts/benchmark.py rehearse ../rehearsal-private
python scripts/archive.py ../rehearsal-private ../rehearsal-public
python scripts/verify_archive.py ../rehearsal-public
```

复核真实批次时运行 `python scripts/verify_archive.py cases/first-pass`。程序校验清单、按原顺序重新执行工具、核对物料池、首答、报告和摘要，并从原始驻点独立相减。记录不含私有推理、原始会话、鉴权信息或本机路径。复核重建可见请求和化学结果，无需调用付费模型。

## 新开付费研究

工作区必须在 Git 目录外。使用干净检出、可用的[本机计算环境](../dft/README.md)和已配置的官方 DeepSeek Flash low 连接。`python scripts/benchmark.py balance` 只读余额。`run` 会产生实际费用，必须用 `--budget` 指定整批人民币上限。

```powershell
python scripts/benchmark.py run ../private-study --budget <批准额度>
python scripts/archive.py ../private-study ../new-export
python scripts/verify_archive.py ../new-export
```

同一命令会检查并恢复原目录。写入空文件 `../private-study/pause` 可在下次请求前暂停。确认恢复后移除该文件。已保存的答复不会重复购买。已发送但未留存结果的请求需先核账。代码、输入或经费上限变化时暂停。已完成批次不能用新答案覆盖。导出器只接受空目录，合成演练禁止导入仓库。
