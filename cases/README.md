# 89 题单次会话研究

[原始问题](questions.jsonl) · [离线结构查询](../test/flash_targets.json) · [执行程序](../scripts/benchmark.py) · [复核程序](../test/assess_cases.py)

## 研究设计

按编号 01–89 串行。每题使用 DeepSeek Flash low、全新会话和独立计算库。起始时载入同一份基元、专家笔记、文献卡和[小原型计算](../evidence/self-computed)。模型看到原题和共用的基元说明及常规示例，拿不到历史答案、离线目标、对照标记或其他题的增量。联网检索、请求用户决定和添加规则均关闭。

每题记录首次会话的全部尝试。模型可以在会话内纠正结构、撤回步骤、查阅资料、提交计算、决定是否等待。最多 64 次模型请求。保留未确认、未完成、拒答和带有保留意见的原答。迟到的计算与原题一起归档，不续写回答。独立数值测试使用另一组空库。

## 如何读结果

84 道目标题以结构为观测单位。记录程序是否确认路径，声明终点是否通过，以及终池是否匹配预先写好的离线查询。**同时满足**要求路径已确认、声明终点通过且离线查询命中。分母包括没有可用步骤的题。命中仍可能伴随起始材料转录偏差或不利的反应步骤。

06、40、41、42、43 为阴性对照，单列模型明确判断目标不可达的次数。运行状态 `reported`、`not_achievable`、`needs_attention` 分别表示提交回答、明确判为不可达、需要进一步处理。记录中原答和实际图编辑分开保存。

逐题笔记按起始材料、题意和机理依据复核。它们不改变运行状态或结构统计。查看计算使用情况时，区分模型看到计算入口、提出请求、真正启动求解、首答前收到结果这四件事。

## 文件组织

| 路径 | 内容 |
| --- | --- |
| `questions.jsonl` | 唯一的编号与原题输入 |
| `first-pass/manifest.json` | 源码提交、环境、配置、输入摘要、请求数及每题文件校验值 |
| `first-pass/NN/README.md` | 原题、首答、保留的操作和由实际变键生成的路径图（如有） |
| `first-pass/NN/record.json` | 工具调用、可见输入与回执摘要、撤回、起终物料、核验和模型用量 |
| `first-pass/NN/dft/` | 仅在有新计算时出现，按尝试保留原型、条件、结果或失败诊断及已有轨迹 |
| `metrics.csv`、`results.md` | 从全批重放得到的逐题指标和统计 |
| `review.csv` | 与每份原记录的 SHA-256 对应的事后笔记 |
| `numerical/` | 单独的十项求解器测试、原始观测、压缩轨迹及校验值 |

工作台的 **任务历史 → 公开盲测记录** 可以按题号、材料、原题和复核意见检索。研究者的私人任务、连接信息和个人数据库留在本机。

## 离线复核

按[启动说明](../README.md#启动)准备 Python 依赖。以下命令不调用模型或求解器，无需构建前端。可直接在当前源码树运行。

```sh
python test/assess_cases.py
python test/validate_dft.py --verify
```

第一条命令核对源码与输入指纹，按顺序重放工具，检查可见请求、回执、物料池、输出、路径图和计算附件。逐题结束后才执行离线查询，重算汇总并逐字比较。加 `--details` 可输出逐题统计。第二条命令复建独立计算的输入，复核原始记录、轨迹及能量差。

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

Each question receives one serial session with a new database. The model can revise its proposals and request calculations. Evaluation queries run offline after replay. For the 84 target prompts, the joint endpoint measure requires a confirmed path, verification of the declared endpoint and a match to the offline structural query. Explicit declines are counted separately for the five controls. The two verification commands above work without model credentials or a quantum chemistry environment.
