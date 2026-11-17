# PAGenT release results / 验收结果

2026-11-17. Results below use the recorded current sources and separate four kinds of evidence. [Methods](METHODS.en.md) · [Test design](TEST_DESIGN.md) · [Reproduction](REPRODUCE.md). A fresh checkout and installation remain pending.

## Software / 软件

The final discovery runs passed **148/148 tests**: **140/140 workbench** in 116.560 s and **8/8 agent** in 0.224 s. The 22 runtime Python files were individually compared with their pre-run manifest and matched afterward. Tests, examples, the rule library and package metadata were captured after the runs. [Software receipt and log hashes](SOFTWARE_RECEIPT.md).

The chemical kernel separately passed **22 maintenance script entries** and **4 driver-integrity tests**. Maintenance entries overlap, so they remain script-entry counts and are not added to the 148 discovered software tests.

## Live model / 真实模型

| Execution | Cases passed | Model requests | Scope |
|---|---:|---:|---|
| Direct drawing and structure | 12/12 | 16 | One duplicate atom-map tool call failed and was corrected on retry; the error is included. |
| Direct concept question | 1/1 | 1 | One answer; no tool call or search. |
| Direct research | 7/7 | 20 | Includes task preparation, three search/replay scenarios, and interruption/resumption; no tool errors. Inventory and constraints were preparation-only. |
| Real browser PMMA | 1/1 | 4 | Real task construction, search and inspection; one replayed path, two physical steps, zero photon absorptions, about 39 s. |
| Total | **21/21** | **41** | 20 direct `session.ask` cases and one separate browser end-to-end case. |

These are individually selected scenarios. Their automated checks and case-by-case reviews, including earlier diagnostic failures, are recorded in [drawing](../../../mechanism_agent/reports/agent_release_20261117/drawing_acceptance.md), [concept](../../../mechanism_agent/reports/agent_release_20261117/drawing_concept_acceptance.md), [research](../../../mechanism_agent/reports/agent_release_20261117/research_live_report.md) and [browser](ui/README.md) receipts.

## Browser and exports / 浏览器与导出

The isolated-data browser checks covered desktop 1280 × 720 and mobile 390 × 844. Draft/proposal, incomplete continuation, error and busy states used synthetic UI fixtures. A frozen PMMA result and a no-allylic-H negative control supplied separate result-display fixtures. The PMMA row above is a newly submitted live-model and real-search browser case.

The 600-dpi export was the current **network** image at 4252 × 4209 pixels; the separate 300-dpi export was a **fixture path** image at 2126 × 3917 pixels. The bilingual real-PMMA handoff contains 34 files. The print page was opened by its recorded URL after the browser did not surface the popup. [UI receipt, screenshots and ZIP](ui/README.md).

## Frozen chemistry / 冻结化学案例

On core SHA-256 `77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`, **24/24 baseline**, **19/19 deeper/control/holdout**, and **6/6 intermediate-constraint/resume** cases met their frozen checks: **49/49**. All 49 compact projections passed replay; 44 cases contain paths and five have their expected no-path outcome. The baseline complete networks include 1,468 replayed events and 1,583 transitions.

The nonconjugated-diene control reached its original 120-second search limit. An earlier 160-second wrapper interrupted subsequent processing; the completed checkpoint was exported and replayed without restarting search. Its saved bounded network contains zero prohibited events. The historical 18/19 suite is retained separately. [Full case results and recovery](../../../mechanism/reports/agent_release_20261117/README.zh.md) · [Coverage](../../../mechanism/reports/agent_release_20261117/COVERAGE.zh.md) · [paths](../../../mechanism/reports/agent_release_20261117/PATHS.en.md).

The tested rules, search budgets and recorded material/electronic inventories define each chemistry case. No DFT, potential-energy surface, kinetics or yield was calculated in these runs.
