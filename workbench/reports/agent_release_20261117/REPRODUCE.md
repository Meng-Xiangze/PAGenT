# 复现与交付 / Reproduction

记录本次实际环境：Python 3.14.6、RDKit 2026.09.2；内核依赖精确版本见 `mechanism/requirements.txt`。工作台和 agent 的包依赖为范围约束，实际复现时应另记录安装锁定结果、系统、Node 与浏览器版本。下述命令从仓库根目录执行；在当前工作区中，仓库的 `mechanism/` 对应 `outputs/mechanism_kernel/`，另外两目录对应 `outputs/mechanism_agent/`、`outputs/workbench/`。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r mechanism/requirements.txt
python -m pip install -e mechanism_agent -e workbench
python -m unittest discover -s workbench/tests -v
python -m unittest discover -s mechanism_agent/tests -v
python mechanism/validation/check_kernel.py
```

The delivery-source discovery runs recorded **154/154 workbench tests** and **8/8 agent tests** passing. The [software receipt](SOFTWARE_RECEIPT.md) records log hashes and identical pre/post hashes for 22 runtime Python files; tests and fixtures were sampled after the runs only. The [live-model receipts](../../../mechanism_agent/reports/agent_release_20261117/research_live_report.md) cover 20 direct scenarios with 37 requests. The separately recorded [fresh-clone GUI recovery](CLEAN_INSTALL.md) used three more requests, for 21 scenarios and 40 requests total. The [earlier browser receipt](ui/README.md) remains historical. Live model calls require the user's own configured service and may incur provider costs; do not paste or commit credentials, conversation transcripts or model reasoning. For the UI, run `polymer-pathway-ui` and open the local address shown by the application.

For a development rebuild, `cd workbench/frontend`, run `npm ci`, then `npm run build -- --manifest`; the manifest must be used to select the current static dependency closure. The bundled Ketcher editor has its own license/notice. Do not copy `node_modules`, old unreferenced hashed bundles or local task/session state into the release.

## New bounded chemistry run

The existing [frozen run and evidence](../../../mechanism/reports/agent_release_20261117/README.zh.md) remain intact. To start a *new* run, choose a fresh output directory rather than overwriting that report:

```powershell
cd mechanism
$env:MECHANISM_AGENT_RELEASE_OUT='reports/my_new_run'
python -B validation/run_agent_release.py freeze
python -B validation/run_agent_release.py run
$env:MECHANISM_ROS_RELEASE_OUT=$env:MECHANISM_AGENT_RELEASE_OUT
python -B validation/export_ros_academic.py
python -B validation/export_ros_reading_reports.py
```

The driver freezes inputs and source hashes, uses at most two concurrent cases, retains the original 120-second search limits and applies the 3600-second suite deadline. Inspect all 49 per-case statuses, stop reasons, full-network replay where recorded, projection replay, ordered-resume comparison and process exits; a no-hit or failed control must not be converted into success. It does not run DFT. The historical external wrapper timeout and checkpoint-only recovery remain separately recorded in the existing run.

## Incremental repository preparation

`prepare_incremental.py` creates an auditable copy plan and, only with `--apply`, copies selected current files. It never deletes remote-only history. It checks the Vite manifest and its dependency closure, blocks when frontend inputs are newer than the manifest, keeps required fonts and Ketcher notices, excludes caches, runtime/session data, redundant uncompressed QM/layout files and oversized checkpoints, and identifies destination conflicts or high-confidence secret-like strings without printing their contents. The generated manifest is a review aid, not a substitute for checking the final Git diff and an independent secret scan. A fresh scan and final software/model receipts are required after any subsequent source or frontend change.
