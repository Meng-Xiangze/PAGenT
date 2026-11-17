# 真实模型会话与绘图验收

本批次：12 个独立场景，12 个通过、0 个失败；总计 16 次模型调用。
共 16 次工具调用，其中 1 次出错（6.2%）；后续恢复的错误也计入。
模型：deepseek-flash，Chat 接口，thinking 开启，reasoning effort 为 max。每个场景限制最多 6 次模型调用。
记录用量：输入 86215 token、输出 9109 token（其中推理 6256 token）；首场景开始至末场景结束 130.346 秒，含本地初始化与检查。
验证覆盖普通问答、空白画布、甲基自由基起点，以及未采用建议后的追问与拒绝。结构依据 RDKit 实际图、元素计数、价态、续链和原状态独立核验。
普通结构问题允许使用只读核对工具，但仍要求单次模型调用且不得改变研究结构或结果。
本批直接调用 session.ask；它验证模型与 agent，不是服务器或浏览器端到端测试。当前 server.py 与全部测试时快照一致。
当前运行文件与测试快照一致。

| 场景 | 综合结果 | 自动检查 | 人工语义 | 模型调用 | 工具错误 | 未通过检查或语义问题 |
|---|---|---|---|---:|---:|---|
| blank_en_1 | passed | passed | passed | 1 | 0 | 实际一周期含 MMA 与苯乙烯单元，两个主链端口配成一对，回执与草稿状态一致。 |
| blank_zh_1 | passed | passed | passed | 1 | 0 | 实际图的交替周期、元素数、闭壳层和续链配对正确。 |
| blank_zh_2 | passed | passed | passed | 1 | 0 | 实际图包含 MMA 的 α-甲基、苯乙烯单元和单对续链接口。 |
| follow_en_1 | passed | passed | passed | 2 | 0 | 建议为 CCO；可见答复的 C–C 和 C–O 单键与图一致，追问及拒绝后原图保留。 |
| follow_zh_1 | passed | passed | passed | 2 | 0 | 建议为 CCO；逐原子答复的邻接和氢数 3、2、1 与图一致，追问及拒绝后原图保留。 |
| follow_zh_2 | passed | passed | passed | 2 | 0 | 建议为 CCO；可见答复的 C–C 和 C–O 单键与图一致，追问及拒绝后原图保留。 |
| methyl_en_1 | passed | passed | passed | 1 | 0 | 实际图为闭壳层交替周期并有一对续链接口，原始自由基图未改变。; 技术记录（未显示）：未展示的模型解释把周期中的主链碳数含糊说成两个；实际图含四个，用户可见回执不包含该解释。 |
| methyl_zh_1 | passed | passed | passed | 2 | 1 | 恢复后实际图为闭壳层交替周期并有一对续链接口，原始自由基图未改变。; 技术记录（未显示）：首次工具调用使用重复原子映射被拒绝，第二次修正；计入一次工具错误。 |
| methyl_zh_2 | passed | passed | passed | 1 | 0 | 实际图为闭壳层交替周期并有一对续链接口，原始自由基图未改变。 |
| ordinary_en_1 | passed | passed | passed | 1 | 0 | 回复给出 CC、C2H6 和碳碳单键，足以识别所画分子。 |
| ordinary_zh_1 | passed | passed | passed | 1 | 0 | CC 显示两个碳和一条 C–C 单键，分子式及电荷正确。 |
| ordinary_zh_2 | passed | passed | passed | 1 | 0 | 乙烷两个碳各连三个氢，答复与原子图一致。 |

较早诊断批次保留：包括甲醇误称乙醇、续链未完成、确认状态冲突、甲基误称亚甲基、结构解释错误、内部字段和工具重试正文外露；逐项结果和错误见 `drawing_diagnostic_history.json`，原始记录保留于本地 `work/agent_release_live_20261117_frozen1/` 至 `frozen8/`，不计入本批通过数。
逐项合成输入、预期、检查结果和测试时源码摘要见 `drawing_acceptance.json`；[用户可见样例、实际规范结构与摘要](drawing_visible_samples.md)及其 JSON 仅摘录公开回复，不含原始 API 上下文。模型原始上下文、会话与完整源码快照仅保留在本地 work 目录。

此外，[一次独立的普通概念问答](drawing_concept_acceptance.md)使用 1 次模型调用、0 次工具及 0 次搜索；该例不计入上方 12 个场景。

## 复现

在工作区根目录，确保本地已有 DeepSeek 凭据，连接配置为报告中的模型设置。以下命令只在 work 下创建新的独立合成会话，不会读取生产会话。

```powershell
$cases = @('ordinary_zh_1','ordinary_zh_2','ordinary_en_1','blank_zh_1','blank_zh_2','blank_en_1','methyl_zh_1','methyl_zh_2','methyl_en_1','follow_zh_1','follow_zh_2','follow_en_1')
$testDir = Join-Path (Get-Location) ('work/agent_release_reproduction_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
foreach ($case in $cases) { python outputs/mechanism_agent/reports/agent_release_20261117/drawing_live_reproduce.py --case $case --output-dir $testDir }
python outputs/mechanism_agent/reports/agent_release_20261117/drawing_live_summarize.py --input-dir $testDir
```

复跑后的自动汇总会把尚未人工审阅的条目标为 unreviewed。逐例核对实际图和用户可见回答后，可在该 work 目录写入 `semantic_review.json`；单项格式为 `{"cases":{"场景名":{"status":"passed","reason":"复核说明"}}}`，未通过时将 status 写为 `failed`，再运行汇总。
