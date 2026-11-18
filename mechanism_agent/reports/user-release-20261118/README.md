# Live agent interaction checks / 真实模型交互检查

## Current batch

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

The preceding [22-session batch](live-summary.json) scored 21/22 in 46 requests. Its sole failed check expected PE to be stored as `polymer_definition`; that example actually stores its chain in `contexts`. A separate [post-run structural review](sketch-switch-review.json) compares the saved PE task and result with the template and replays 39 events and one path. The original score, [frozen evaluator](frozen-live-acceptance.py), [review input](sketch-switch-audit-input.json), and [sanitized result](sketch-switch-result.json.gz) remain available.

Two development batches are also retained. [The first](development-summary.json) scored 14/18: its formula and alternating-period checks incorrectly rejected three representations, and checkpoint continuation failed. [The second](clarification-gate-summary.json) scored 17/18: a combined quotation of an original search request and the user's singlet-oxygen answer was rejected once, then corrected. These records led to the continuation and task-execution repairs. The [current batch's evaluator](frozen-port-fix-live-acceptance.py) is preserved with its original score.

## Reproduce / 复现

From an installed checkout at the repository root, review the retained scientific artifacts without a model call:

```sh
python mechanism_agent/validation/review_sketch_switch.py
python mechanism_agent/validation/review_live_inventory.py --job mechanism_agent/reports/user-release-20261118/port-fix-explicit-reactants-job.json --observations mechanism_agent/reports/user-release-20261118/port-fix-visible-observations.json
```

To run new live tests with the saved DeepSeek connection and fresh private directories:

```sh
python mechanism_agent/validation/live_port_inquiry.py --output work/my-port-inquiry
python mechanism_agent/validation/live_acceptance.py --output work/my-live-acceptance
```

Live requests may incur provider charges. Raw sessions and provider context stay in the selected `work/` directories. The saved post-batch natural follow-up can be reproduced only by continuing a new unanswered session; the [continuation script](../../validation/live_natural_followup.py) records its receipt in that session.

## 中文说明

端口修复后的冻结批次共 22 个独立合成场景，44 次模型请求，原自动评分为 **21/22**。四组各三次的普通问答、甲基起点绘图、连续修改和中断恢复均按冻结输入运行。单独复现原句时，模型一次调用查询了 `a1`、`a2`，正确给出各自锚点和配对，画布未改变。

唯一未通过项是缺要素场景的状态判据。模型直接以普通回复追问，状态为 `reported`，并未使用测试要求的 `waiting_user`。随后在同一会话补答，实际执行一次搜索并回放出一条路径。原判定和补答回执分别保留。
