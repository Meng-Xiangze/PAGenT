# PAGenT release results / 验收结果

2026-11-17. The current software, live-model and frozen chemistry results are separately recorded below. [Methods](METHODS.en.md) · [Test design](TEST_DESIGN.md) · [Reproduction](REPRODUCE.md). [Fresh GitHub installation and GUI recovery](CLEAN_INSTALL.md) passed on code commit `ce08f0ea3a559328a6b6651a6f8f57ae9ef0cad9`.

## Software / 软件

The delivery discovery runs passed **162/162 tests**: **154/154 workbench** in 141.249 s and **8/8 agent** in 0.284 s. The 22 runtime Python files match their pre-run manifest. Tests, examples, the rule library and package metadata were captured after the runs. [Software receipt and log hashes](SOFTWARE_RECEIPT.md). The same 154/8 tests passed again in a fresh isolated virtual environment (131.237 s and 0.200 s); `pip check` passed and all 22 runtime hashes matched. The previous 151/8, 140/8 and 136/8 receipts remain historical.

The chemical kernel separately passed **22 maintenance script entries** and **4 driver-integrity tests**. Maintenance entries overlap and are not added to the 162 discovered software tests.

## Live model / 真实模型

| Execution | Cases passed | Model requests | Scope |
|---|---:|---:|---|
| Drawing and structure | 12/12 | 17 | No tool errors; six cases used ordered unit assembly. |
| Concept question | 1/1 | 1 | One answer; no tool call or search. |
| Research | 7/7 | 19 | No tool errors; preparation, search/replay and interruption/resumption are recorded. |
| Fresh-clone GUI recovery | 1/1 | 3 | The original request resumed after an initial unconfigured 0-request attempt; one replayed path, two physical steps and zero photons. |
| Total | **21/21** | **40** | 20 direct `session.ask` cases and one separate browser case. |

Inventory and constraint cases were preparation-only. These individually selected scenarios and prior diagnostic failures are described in [drawing](../../../mechanism_agent/reports/agent_release_20261117/drawing_acceptance.md), [concept](../../../mechanism_agent/reports/agent_release_20261117/drawing_concept_acceptance.md) and [research](../../../mechanism_agent/reports/agent_release_20261117/research_live_report.md).

## Browser / 浏览器

The fresh GitHub checkout passed [installation, desktop UI and same-conversation recovery](CLEAN_INSTALL.md). Its first attempt had no configured connection and made zero API calls; after using the existing encrypted connection, the same original request resumed without retyping or duplication. The live browser run used three requests, no tool errors and 27.811 s; one path with two physical steps and zero photons replayed, with 66 events and 82 transitions checked. A 34-member bilingual ZIP and SVG were exported.

The [previous-runtime browser receipt](ui/README.md) separately preserves desktop/mobile synthetic state fixtures and a historical PMMA search; its four requests are not included in the current 40-request count.

## Frozen chemistry / 冻结化学案例

On core SHA-256 `77ecb2bba4ed91ba835e1fe8409f4e1ad647f8aa41bf4f8853b6c0888c7413b0`, **24/24 baseline**, **19/19 deeper/control/holdout**, and **6/6 intermediate-constraint/resume** cases met their frozen checks: **49/49**. All 49 compact projections passed replay; 44 cases contain paths and five have their expected no-path outcome. The baseline complete networks include 1,468 replayed events and 1,583 transitions.

The nonconjugated-diene control reached its original 120-second search limit. An earlier 160-second wrapper interrupted subsequent processing; the completed checkpoint was exported and replayed without restarting search. Its saved bounded network contains zero prohibited events. The historical 18/19 suite is retained separately. [Full case results and recovery](../../../mechanism/reports/agent_release_20261117/README.zh.md) · [Coverage](../../../mechanism/reports/agent_release_20261117/COVERAGE.zh.md) · [paths](../../../mechanism/reports/agent_release_20261117/PATHS.zh.md).

The tested rules, search budgets and recorded material/electronic inventories define each chemistry case. No DFT, potential-energy surface, kinetics or yield was calculated in these runs.
