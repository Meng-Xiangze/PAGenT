# Live research acceptance / 实时研究验收

**Frozen run:** 2026-11-17, `final3`. Seven real-model cases called `session.ask` directly, with 20 API requests total; each case was limited to six calls and at most two cases ran concurrently. Automated assertions passed 7/7. A separate case-by-case review of the persisted **user-visible** messages against jobs, results and the drawing proposal found the seven targeted behaviors consistent with their recorded evidence. No tool errors occurred in this batch. The searches used a 120-second limit; inventory and constraints were prepare-only cases.

**冻结批次：** 2026-11-17 的 `final3`。七个真实模型案例直接调用 `session.ask`，共 20 次 API 调用，每例上限六次，最多同时运行两例。自动检查 7/7 通过；另逐案将持久化后**用户实际可见**的消息与任务、结果及绘图提案比较，七项目标行为与所记录证据一致。本批工具错误为零。搜索时间上限为 120 秒；物料和约束两例仅准备任务。

| Case / 案例 | Calls | Evidence and review / 证据与核查 |
|---|---:|---|
| Inventory / 物料与电子态 | 2 | Prepared only; singlet O₂ ×2 and superoxide `[O][O-]` ×1 remain distinct; two ¹⁸O waters, methanol and methylamine are recorded as reactive solvents. No search. / 仅准备；单线态氧 2 个与超氧 1 个保持区分；两份 ¹⁸O 水、甲醇及甲胺以参与反应的溶剂记录，未搜索。 |
| Constraints / 路径约束 | 2 | Prepared only, with ethanol unordered and formaldehyde → CO ordered; `reported` with no question or search. / 仅准备，无序乙醇、甲醛→CO 顺序正确，`reported` 且无追问、无搜索。 |
| Missing information / 信息不足 | 5 | A structured question was recorded before the answer; the eventual rank-1 path was replayed and its displayed physical steps match graph changes. / 先产生结构化追问，答复后第 1 条路径回放通过，展示的物理步骤与图变化一致。 |
| PMMA / 聚甲基丙烯酸甲酯 | 4 | Under dark, oxygen-free conditions the rank-1 path was replayed; the displayed two physical steps match recorded bond orders and radical counts. / 无光、无氧条件下第 1 条路径回放通过；显示的两个物理步骤与记录的键级及自由基数一致。 |
| Stop model / 中断模型 | 2 | Interrupted during model work, then resumed to a single ethanol (`CCO`) drawing proposal; no search. / 模型处理中断后恢复，得到一个乙醇绘图提案，未搜索。 |
| Stop search / 中断搜索 | 4 | Paused after one expansion and resumed from the saved checkpoint; rank-1 path replay passed. Checkpoint set comparison below. / 扩展一个状态后暂停，从保存的检查点恢复；第 1 条路径回放通过。检查点集合对比如下。 |
| Stop after tool / 工具后中断 | 1 | The durable drawing proposal was reused after interruption; total API count stayed at one and there was one successful proposal, with no search. / 中断后复用已持久化的绘图提案；API 总数保持一次，成功提案一次，未搜索。 |

For the three search cases, the verifier reports 66 events and 82 transitions checked, with one path replayed. The selected PMMA path has two **physical** events: break C₁₆–C₂₃ with one formal unpaired electron appearing at each atom, then C₁₆–C₃₈ changes from single to double while C₃₈–C₃₁ breaks and the unpaired electron moves from C₁₆ to C₃₁. The intervening materialization of the real polymer continuation is a representation expansion, not an additional chemical reaction.

三个搜索例的验证器各记录核对 66 个事件、82 个转移，并回放一条路径。PMMA 选中路径有两个**物理**事件：断开 C₁₆–C₂₃、两端各出现一个形式未配对电子；随后 C₁₆–C₃₈ 由单键变双键、C₃₈–C₃₁ 断裂，未配对电子由 C₁₆ 移至 C₃₁。其间真实续链的展开属于表示操作，不增加化学步骤。

The stop-search snapshot contained 18 nodes, 17 events, 17 unique transitions and one expanded state; all were retained after resumption. The final checkpoint contained 79 nodes, 66 events, 82 unique transitions and two expanded states. The resume receipt points to the original checkpoint path. The separately preserved pre-resume checkpoint SHA-256 is `2e18613ec22ae9f05bd089c6d34bb8ddf74ffc29dc1af129f2b738a29059d24c`; the final checkpoint SHA-256 is `66f43cc0ad48da15a88a53d36662187af4a5ae1cdbac06fb1573361ebbed4cca`. This demonstrates retention and transition uniqueness for this run only.

搜索中断快照包含 18 个节点、17 个事件、17 个互不重复的转移及一个已展开状态，恢复后全部保留；最终检查点包含 79 个节点、66 个事件、82 个互不重复的转移及两个已展开状态。恢复回执指向原检查点路径。上方分别列出了恢复前和最终检查点的 SHA-256；这些数据仅证明本例的保留与转移唯一性。

The preparation cases do not include a ROS search; offline ROS search cases are reported separately in the current 49-case kernel report, `mechanism/reports/agent_release_20261117/README.zh.md` (source layout: `outputs/mechanism_kernel/reports/agent_release_20261117/README.zh.md`). The earlier `reports/ros_academic/README.md` is historical. Graph/state/inventory replay does not calculate a potential-energy surface, kinetics, or product yield; the verifier used no DFT.

准备案例未执行 ROS 搜索；离线 ROS 搜索案例另见当前 49 案内核报告 `mechanism/reports/agent_release_20261117/README.zh.md`（源码布局为 `outputs/mechanism_kernel/reports/agent_release_20261117/README.zh.md`）；较早的 `reports/ros_academic/README.md` 属于历史报告。图、状态与物料回放不计算势能面、动力学或产率；本验证未使用 DFT。

## Source provenance / 源码来源

All seven recorded agent manifests were identical, each run recorded no change to those agent files, and the recorded hashes match the files at export. The three saved search results carry identical kernel manifests, which also match the kernel at export; that evidence does not claim a separately recorded before/after kernel comparison for the prepare-only cases. The canonical SHA-256 of the 45-entry kernel source manifest is `77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`.

七例记录的 agent 源码清单一致，且每例执行前后这组文件未变，与导出时文件一致；三个搜索结果内核清单一致，也与导出时一致。准备例没有单独记录内核执行前后对比。45 项内核源码清单的规范化 SHA-256 如上。

| Agent source | SHA-256 |
|---|---|
| `session.py` | `d14a7535907f23407b121dab6c2093c1854d557be008337862d793bd915a895c` |
| `prompts.py` | `e656e5b55cfd31a23189d87fb83600cc7ece99465248c85530dadd47176b8208` |
| `provider.py` | `351a4e9fbd6ee87080ffbf5fa74f083dfea4699af7b29e700eb68986c91c58d6` |
| `drawing.py` | `cb6bb34652c3004aca44d9066f6dfc0a4fff36f9cdcf04dad47f2a4a03b0e2e8` |
| `drawing_tools.py` | `3256d38b16e93670f0fcf6774b3d04ccc9a252ffef2276f612b39d86405f4715` |
| `store.py` | `f726025ad592c7fcb702457be5af3a5c15707a9fc484304b182a2844e5ef62f7` |
| `search_policy.py` | `017203d1b1b456914354da74227dfaa5b65a8651f83595b2ddb6c06c762a2caa` |
| `reporting.py` | `6c626cace4d1f509d6c9189567d9b78949c0d1bca5ecc872d5fd9ce8edec0b74` |

The current portable reproducer SHA-256 is `d4d341d19a8938cefa5893b931fcc4c073fe025f67922f61aa299399668c299d`. The user-visible projection used at export is `server.py`, SHA-256 `c6960091549b1011837342a3d0bbbcc65e76903aa34be31ee10aa6685f40b216`; a separate before/after hash was not recorded for that file. The full individual kernel source hashes, automatic outcomes, limited user-visible excerpts, tool statuses, path identifiers and checkpoint comparison are in [research_live_final3.json](research_live_final3.json). The automatic exporter intentionally does not claim an independent semantic review.

当前可移植复现脚本的 SHA-256 如上。导出时用于取得用户可见内容的 `server.py` 的 SHA-256 为 `c6960091549b1011837342a3d0bbbcc65e76903aa34be31ee10aa6685f40b216`；该文件未单独记录执行前后哈希。完整内核各文件哈希、自动结果、截短的用户可见内容、工具状态、路径标识与检查点对比见 [research_live_final3.json](research_live_final3.json)。自动导出器不声称已完成独立语义审阅。

## Reproduction and diagnostic history / 复现与历史诊断

Run [research_live_reproduce.py](research_live_final3_reproduce.py) with `--list` to locate the project without a model call. Run `--case all --run-id <fresh-id>` to repeat seven cases using the configured model; this incurs API usage and results may vary. Cases run serially, at most six calls each. Private sessions, checkpoints and errors are written under `work/agent_release_research_replay/<fresh-id>/`; add `--summary-file <path>` for the sanitized summary. `--summarize-existing <private-run-dir> --summary-file <path>` exports an existing seven-case run without invoking the model.

运行 [research_live_reproduce.py](research_live_final3_reproduce.py) 的 `--list` 可无模型调用地识别项目布局；使用 `--case all --run-id <新标识>` 可按配置模型重跑七例，会产生 API 费用，结果可能变化。案例串行执行、每例最多六次调用；私有会话、检查点与错误写入 `work/agent_release_research_replay/<新标识>/`。使用 `--summary-file <路径>` 保存脱敏摘要；`--summarize-existing <私有批次目录> --summary-file <路径>` 可无模型调用地导出已有七例记录。

Earlier attempts remain diagnostic rather than final. The earlier `release` batch passed its automatic checks but independent review found four semantic or interaction failures; its stop test paused before any state was expanded. The later `final2` batch rendered superoxide as neutral triplet oxygen in the public preparation report, and its stop-search case crossed a source change; both remain preserved in [historical diagnostics](research_live_diagnostics.json) and [final2 diagnostic summary](research_live_final2_diagnostic.json). They are not counted as successes of this frozen run. Raw provider records and sessions remain in private `work/`, outside these published summaries.

早期批次保留为诊断，不计入本次结果：`release` 虽通过自动检查，但独立复核发现四项语义或交互失败，搜索中断时尚无展开；`final2` 的公共准备回执将超氧误显示为中性三重态氧，且搜索中断例跨越源码变化。参见[历史诊断](research_live_diagnostics.json)及 [final2 诊断摘要](research_live_final2_diagnostic.json)。原始 provider 记录与会话保留在私有 `work/`，不包含于发布摘要。
