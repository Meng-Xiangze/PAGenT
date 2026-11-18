# PAGenT · 研究工作台验收与案例索引

第一次使用请从[安装与启动](../../../README.md)开始。此处记录研究者的实际操作、屏幕上看到的结果，以及保存在磁盘上的研究数据。测试均使用独立数据目录。[验收设计](TEST_DESIGN.md)

## 从首页到导出

| 操作 | 页面结果 | 可核对的记录 |
|---|---|---|
| 用中文输入「研究 PMMA 无光无氧热解生成游离 MMA 的机理，找一条路径」 | 得到链内 C—C 均裂、随后 β 裂解释放 MMA 的候选。逐步图显示续链和游离分子 | 零吸光，两个化学事件和一次续链展开。ZIP 有 34 个文件，中英文图、CSV 和交接包对应同一条路径。[中文导出核对](clean-install/browser-export.zh.json) |
| 从英文首页独立提出同一要求 | 返回相同的游离 MMA 路径 | 三次模型请求。回放覆盖 66 个化学或表示事件、82 次状态转换，下载的 25 个文件通过清单校验。[英文导出核对](browser-export.en.json) |
| 用空画布建立 MMA／苯乙烯交替共聚物，然后回主对话询问两个星号 | 画布显示交替结构，返回后可继续询问端口连接 | 早期候选版拒绝查询星号。修正后用原图与原句复测，模型在一次请求中查到两个端口分别连到 a17、a10，并给出配对关系，图形摘要保持一致。[初次失败](browser-drawing.original.json) · [原句复测](../../../mechanism_agent/reports/user-release-20261118/port-inquiry-live.json) |
| 阅读、归档、恢复已完成的研究；在服务退出时保持原页面打开 | 已有结果仍可阅读，页面提示运行 `python PAGenT.py`；用同一数据目录启动后原页自动接回 | 在真实搜索中另测 Ctrl+C、服务意外终止和重复点击继续；用受控注入在真实工作进程登记前中断服务。核对检查点、端口和实际执行次数。[启动与恢复](launcher/README.md) |

![实际克隆版中的 PMMA 路径与游离 MMA](clone-pmma-review.jpg)

[手机宽度结果](clone-pmma-mobile.jpg) · [交替共聚物画布](clone-alternating-copolymer.jpg) · [修复后同一研究的端口问答](clone-port-followup.jpg) · [服务退出后的原页面](service-disconnected.jpg)

第二次独立安装还复现了模型连接缺失时的恢复。测试服务第一次未载入隔离测试使用的模型配置，页面显示原因，画布和问题都已保存。用已保存的配置重开后，点击「继续处理」，模型从原图读出两个端口及其锚原子；期间没有创建第二张图。[浏览器回执](browser-port-recovery.json)

## 研究者实际得到哪些路径？

[本次不限时的 24 项代表路径与逐步方程式](../../../mechanism/reports/unlimited-study-20261118/BASELINE_REPRESENTATIVES.zh.md)逐项列出目标是否游离、实际断键与需审阅的步骤。以下数字来自较早的 120 秒批次。

| 数据集 | 冻结评价与观察 |
|---|---|
| 24 项基础、19 项深入与对照、6 项中间体约束 | 49/49 满足各自的图结构和回放判据。负对照按禁用反应是否出现计分，PBAT 的 AA、AT、TT 独立列出。[逐项结果](../../../mechanism/reports/user_release_20261118/retest/RESULTS.zh.md) |
| 同一组 24 个基础输入的普通搜索 | 候选保留用户看到的排序。21/24 首条符合冻结判据，24/24 在返回的前三条中至少一条符合。二硫链首条断 C—S，第二条断 S—S；PE 首条与另一条候选的净改键相同，但族名不同。[逐步审阅](../../../mechanism/reports/user_release_20261118/REVIEW.zh.md) |
| 六个新结构配对 | ¹O₂ 与 ³O₂ 给出不同事件；未标记案例中，初始中性水只转移质子；标记水例未命中。共享外部片段在一条路径中连接两端，分拆外部结构的两端分别出现在不同分支。[配对方程式](../../../mechanism/reports/user_release_20261118/retest/ADDITIONAL_READING.zh.md) |

另有两条硫醚路径虽含水或甲醇库存，选中步骤均未消耗它们。PDMS、混合硅氧烷及 PPS 的多键步骤仍需核实基元性。两轮化学运行及中间修复共用时 45 分 50 秒。修订版 79 份记录中有 8 份的驱动计时超过 120 秒，计时包含初始化、导出或回放；这些记录无法拆出精确搜索秒数。[时间预算逐案审计](../../../mechanism/reports/user_release_20261118/TIME_BUDGET.zh.md)

## 软件和真实对话

独立克隆实测通过 172 项工作台测试、14 项 agent 测试及 24 项内核维护检查。下载的 79 份路径结果共回放 113 条候选，出版清单中的 423 个文件摘要匹配。[克隆复验](clean-install/final/README.md)

提交 `496564d` 记录的真实模型批次使用保存的 DeepSeek 配置，共 22 个独立场景、44 次请求，冻结评分 **21/22**。「I want to study PMMA.」得到了具体追问，但页面状态为普通回复，未进入预期的「等待回答」。在原会话补上产物与条件后，模型只执行了一次搜索，找到了可回放的游离 MMA 路径。甲基自由基起点绘图、连续改图、普通问答和中断恢复各做了三次。[原批次与补答](../../../mechanism_agent/reports/user-release-20261118/README.md#previous-port-fix-batch)

此后的一次提示词修订仍为 **21/22**：缺要素时的等待状态通过，含显式试剂的「只准备」请求没有建立任务。[该批结果](../../../mechanism_agent/reports/user-release-20261118/clarification-fix-batch-summary.json)

再修改结构保存工具后，在同一源码版本上分别运行显式试剂原案一次和其余 21 个冻结场景各一次，结果分别为 **1/1**（2 次请求）和 **21/21**（44 次请求）。其中一次绘图调用因氧价态不合理被拒绝，模型自行修正。两份记录的输入与 59 项共同源码摘要见[同版复核](../../../mechanism_agent/reports/user-release-20261118/after-save-same-version-review.json)；[单案回执](../../../mechanism_agent/reports/user-release-20261118/prepare-contract-frozen-assessment.json)与[其余 21 项结果](../../../mechanism_agent/reports/user-release-20261118/after-save-other21-summary.json)分别保存。

随后只修正旧确认回执的恢复，以及保存新画图后已有研究仍指向原结构这两处问题；这两处通过专项软件测试和跨结构回放。上述完整实模批次在这两处修正前完成。[修正前后版本与补丁](../../../mechanism_agent/reports/user-release-20261118/post-batch-version.json) · [跨结构回放](../../../mechanism_agent/reports/user-release-20261118/cross-structure-after.json) · [全部实测说明](../../../mechanism_agent/reports/user-release-20261118/README.md)

## Verification and reproduction

The [research dataset](../../../mechanism/reports/user_release_20261118/README.md) links to frozen inputs, literature, graph edits, bilingual equations, and per-case outcomes. Ordinary search retained the generator's order. Two out of the three first-place disagreements involved the reference family; the disulfide case missed the required bond. The six paired cases include a time-limited miss and a path that expanded only one of the two external components. [English results](../../../mechanism/reports/user_release_20261118/retest/RESULTS.en.md) · [Time accounting](../../../mechanism/reports/user_release_20261118/TIME_BUDGET.en.md)

- [Final GitHub installation, 172 workbench tests, 14 agent tests and a real restart, search and export](clean-install/final/README.md) · [Earlier candidate and historical fixture failures](clean-install/README.md)
- [Real model sessions, repeated interactions, tool use, and original failures](../../../mechanism_agent/reports/user-release-20261118/README.md)
- [Same-version 21 plus 1 live cases](../../../mechanism_agent/reports/user-release-20261118/after-save-same-version-review.json) · [Two subsequent software fixes and tested-source digests](../../../mechanism_agent/reports/user-release-20261118/post-batch-version.json)
- [Frontend build and fixture-based browser tests](frontend-checks.txt)
- [Chemical data, selected SVGs, complete inventories, replayable results and handoff](../../../mechanism/reports/user_release_20261118/retest/regression/) · [Ordinary ranked candidates and paired cases](../../../mechanism/reports/user_release_20261118/retest/additional_publication/)

Run the software checks with the interpreter used to install PAGenT:

```sh
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
python workbench/reports/user-release/check_kernel_suite.py work/kernel-checks
python workbench/reports/user-release/verify_publication.py
python workbench/validation/verify_real_service.py --python /path/to/python --data /new/empty/test-directory
```

Developers can reproduce TypeScript, build and browser checks in `workbench/frontend` with `npm ci`, `npx playwright-core install chromium`, `npm run build -- --manifest` and `npm test`. These browser tests use a fixture API. The screenshots and ZIP checks above came from a real local service, the saved model configuration and real reaction searches.
