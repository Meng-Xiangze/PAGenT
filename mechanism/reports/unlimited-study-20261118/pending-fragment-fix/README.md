# PMMA 光反应的片段电子配对 · Electronic pairing on fragment release

旧版在把待定片段转为普通态时直接校验原结构。若片段内部有一对已经通过单键相连的自由基，搜索会因保留了普通态可配对的电子而中止。修复沿用现有配对约定，在已有的态转换记录内保存键级、自由基和电荷的表示调整。对仍连在高分子上的片段，同时保留调整后的续链上下文。不能进入普通态的候选保留拒绝原因，其他候选可以继续。

独立的早期 PMMA 光搜索保存了 53 个待定片段。固定这 53 张原始映射图，沿同一个公开入口逐一回放，旧版通过 49 项，修复后通过 53 项。原有 49 个成功事件的标识逐个相同。其余四项中，三项将 C38—C39、另一项将 C38—C40 从单键记为双键，两个相邻自由基均从 1 变为 0。四项均无额外吸光，物理改键列表为空。一个 C38—C39 配对的产物为游离 MMA。案例保存了原子映射、来源及旧检查点摘要。[原始结构](../../../validation/fixtures/historical_pmma_pending_53.json) · [修复前](before.json) · [修复后](after.json)

The unlimited ordinary PMMA search asked for three light-assisted pathways and previously stopped at state admission. Its error record contains the stack trace. The 53-species regression comes from a separate earlier network with a saved checkpoint. Replay used the kernel in commits `6bf9185` (before) and `9f8ea48` (after). [Original run error](../baseline-preview/pmma_light_ordinary.error.json)

在仓库根目录可直接复验两组检查：

```sh
python mechanism/validation/check_pending_fragment_release.py
python mechanism/validation/check_historical_pmma_pending.py
```
