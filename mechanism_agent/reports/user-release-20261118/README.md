# Live agent interaction checks / 真实模型交互检查

## After-save contract and subsequent software checks

The visible-drawing tool now distinguishes saving alone, preparing a task, and continuing the requested research. The original explicit-reactant request was run once on this revision and passed with two model requests, a prepared task and no search. Its [live receipt](prepare-contract-live.json), [input and source manifest](prepare-contract-manifest.json), [task](prepare-contract-job.json), and [original-criteria offline assessment](prepare-contract-frozen-assessment.json) are retained.

The other 21 frozen scenarios were independently run once on the same agent and kernel source, with 21/21 passing in 44 model requests. A drawing-edit call in one scenario was rejected for invalid oxygen valence and the model corrected it. The [21-case result](after-save-other21-summary.json), [input manifest](after-save-other21-manifest.json), [observations](after-save-other21-observations.json), and [same-version review](after-save-same-version-review.json) are separate from the one-case record. The review compares 59 shared source digests and the original inputs. The [retained evaluator](frozen-after-save-other21.py) and [live-tested session code](frozen-after-save-session.py) identify the tested version.

After these live calls, two narrowly scoped software corrections were made. A completed older confirmation receipt without `after_save` is restored without a model call or a second save. If a user saves a new drawing after obtaining a result, the model's research-structure context continues to use the saved task structure. The [version record](post-batch-version.json) and [exact patch](post-batch-session.patch) distinguish the current source from the live-tested source. A [before](cross-structure-before.json) and [after](cross-structure-after.json) replay of PMMA result A followed by an ethanol drawing B records the actual correction. The current source passed 21 agent tests, 15 workbench harness tests and three result-resume tests. The full live batch was not rerun after these two changes.

## Clarification prompt revision

An English and Chinese prompt revision made the model's clarification tool choice explicit for incomplete research requests. Ordinary questions retain their direct-answer path. The [new frozen batch](clarification-fix-batch-summary.json) used the same 22 inputs and limits once, with the [recorded source manifest](clarification-fix-batch-manifest.json) and [frozen evaluator](frozen-clarification-fix-live-acceptance.py). It scored **21/22 in 46 requests**, taking 450.3 seconds across all scenarios. The three ordinary questions each used one request, with no tool calls.

The earlier incomplete PMMA request now invoked `request_user_decision` and entered `waiting_user`. Its user-facing question and follow-up are in the [observations](clarification-fix-observations.json). The follow-up retained PMMA, dark oxygen-free conditions and the MMA target; one search found a path and replay passed. A controlled software test independently checks that a model-selected question produces this waiting state in one request, with no search.

The explicit-reactant prepare-only case failed in this batch. The model called the older `use_drawn_structure` tool with `continue_research=false` and ended without preparing a task. No search was started. A drawing-edit tool also rejected an invalid oxygen valence in a separate scenario; the model corrected the structure and completed that scenario. Both events remain in the batch result. The preceding version's same explicit-reactant case had passed, so the two records show the observed variation rather than a uniformly passing result.

## Previous port-fix batch

The 22 independent synthetic sessions used the saved `deepseek-flash` chat configuration with thinking enabled and `max` reasoning. Each had a six-request limit. The [frozen source and input manifest](port-fix-batch-manifest.json) and [unaltered automated result](port-fix-batch-summary.json) record **21/22 passing in 44 requests**. The agent and kernel source hashes in the manifest stayed unchanged throughout the batch.

| Frozen scenario group | Independent sessions | Requests per session | Automated outcome |
|---|---:|---|---|
| Ordinary questions | 3 | 1, 1, 1 | 3 passed |
| Alternating copolymer from a methyl radical | 3 | 1, 1, 1 | 3 passed |
| Two successive drawing edits | 3 | 2, 2, 2 | 3 passed |
| Resume after interruption in model, drawing tool, and search | 3 | 2, 1, 3 | 3 passed |
| Blank canvas, PMMA search, singlet oxygen, explicit reactants, custom structure and prepare-only | 8 | See result file | 8 passed |
| Unfinished sketch followed by PE search | 1 | 4 | Passed |
| Missing research details followed by an answer | 1 | 1 initially | Original automated check failed |

The final case asked “I want to study PMMA.” The agent displayed a relevant question in an ordinary reply and remained ready for input; it did not create the structured `waiting_user` state required by the frozen test. The original score remains unchanged. In a [subsequent continuation of the same session](natural-followup.json), the answer specified dark oxygen-free pyrolysis to MMA. The agent retained PMMA, performed one search, and returned a replayed path. The whole session used four model requests.

A separate [live port inquiry](port-inquiry-live.json) used the exact [saved copolymer drawing](port-inspection-drawing.json) from the isolated browser test. In one request the model selected `inspect_structure` with the previously failing `a1` and `a2` identifiers. It returned their real anchors and pairing, left the canvas unchanged and started no search.

The [saved explicit-reactant task](port-fix-explicit-reactants-job.json) was independently checked with isotope-preserving SMILES. It contains one ethyl acetate, two singlet O₂ molecules, one superoxide radical anion, two oxygen-18 water molecules, one methanol and one methylamine. The latter three use the reactive-solvent role, and the prepare-only request started no search. See the [inventory review](port-fix-inventory-review.json) and [visible observations](port-fix-visible-observations.json). No tool errors occurred in the frozen 22-session batch.

## Earlier batches

An earlier [22-session batch](live-summary.json) scored 21/22 in 46 requests. Its sole failed check expected PE to be stored as `polymer_definition`; that example actually stores its chain in `contexts`. A separate [post-run structural review](sketch-switch-review.json) compares the saved PE task and result with the template and replays 39 events and one path. The original score, [frozen evaluator](frozen-live-acceptance.py), [review input](sketch-switch-audit-input.json), and [sanitized result](sketch-switch-result.json.gz) remain available.

Two development batches are also retained. [The first](development-summary.json) scored 14/18: its formula and alternating-period checks incorrectly rejected three representations, and checkpoint continuation failed. [The second](clarification-gate-summary.json) scored 17/18: a combined quotation of an original search request and the user's singlet-oxygen answer was rejected once, then corrected. These records led to the continuation and task-execution repairs. The [port-fix batch evaluator](frozen-port-fix-live-acceptance.py) is preserved with its original score.

## Reproduce / 复现

From an installed checkout at the repository root, review the retained scientific artifacts without a model call:

```sh
python mechanism_agent/validation/review_sketch_switch.py
python mechanism_agent/validation/review_live_inventory.py --job mechanism_agent/reports/user-release-20261118/port-fix-explicit-reactants-job.json --observations mechanism_agent/reports/user-release-20261118/port-fix-visible-observations.json
python mechanism_agent/validation/review_same_version_cases.py
python -m unittest discover -s mechanism_agent/tests -p test_draw_use_contract.py -v
```

To run new live tests with the saved DeepSeek connection and fresh private directories:

```sh
python mechanism_agent/validation/live_port_inquiry.py --output work/my-port-inquiry
python mechanism_agent/validation/live_acceptance.py --output work/my-live-acceptance
```

Live requests may incur provider charges. Raw sessions and provider context stay in the selected `work/` directories. The saved post-batch natural follow-up can be reproduced only by continuing a new unanswered session; the [continuation script](../../validation/live_natural_followup.py) records its receipt in that session.

## 中文说明

后续同一源码版分别完成显式试剂原案一次和其余 21 项各一次，分别为通过和 21/21。单案及 21 项的共同源码、输入和请求上限见同版复核；一次非法氧价态的绘图调用被拒绝后，模型自行修正。其后针对老回执恢复与保存新图后的旧结果关联补了两处软件修正，未在这两处修正后重跑完整实模批次，版本差异和跨图回放均有记录。

此前追问提示修订批次共 22 个独立合成场景，46 次模型请求，原自动评分为 **21/22**。三次普通问答均为一次模型请求且没有调用工具。原先的缺要素场景已通过，追问进入 `waiting_user`，补答后搜索到一条 MMA 路径并回放通过。该批未通过项是含显式试剂的“只准备”请求，模型调用旧结构确认工具后结束，没有建立任务，也没有启动搜索。连续绘图的一次氧价态错误被工具拒绝后由模型修正。以上均保留原始记录。
