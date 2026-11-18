# Final GitHub checkout

On 18 November 2026, commit `4d9fd6fa31e7850bf6e493cf51a6be70b375aefb` was cloned into a fresh directory on Windows. A new Python 3.14.6 virtual environment was created, and the installation command from the repository home page was run. The [installation log](installation.log) has local paths replaced with placeholders. The [package list](packages.json) retains names and versions.

| Check | Outcome |
|---|---|
| `python -m pip check` | Passed. [Log](pip-check.log) |
| Workbench unittest discovery | 172 passed in 156.800 s. [Log](workbench-tests.log) |
| Agent unittest discovery | 14 passed in 11.356 s. [Log](agent-tests.log) |
| Real service, restart, resume and export | Passed. [Receipt](real-service.log) |

The real-service check used a bounded PMMA network search with the MMA target retained. It saved after one expansion, restarted from the saved checkpoint and checked the selected path, event order, inventories and 35 exported files. It made zero model requests. Separate browser and live-model tests use their own records.

After the academic data commit `574304f` was pulled into the independent checkout, the 24 kernel checks ran together against the shipped fixtures and all 24 passed. The six new input graphs initialized against the frozen core. The 423 published asset hashes matched the manifest. All 79 saved result projections replayed, covering 113 candidate paths. [Kernel sweep](kernel-suite.json) · [Per-file replay record](academic-replay.json)

The browser was reconnected to this checkout using the existing isolated research data. Its first follow-up encountered a missing test model configuration. After the saved configuration was loaded, **Continue** completed the original request on the same graph. The two port anchors and their pairing were visible in the final reply. [Browser receipt](../../browser-port-recovery.json) · [Screenshot](../../clone-port-followup.jpg)

Reproduce from a fresh clone after installing dependencies:

```sh
python -m pip check
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
python workbench/validation/verify_real_service.py --python /path/to/python --data /new/empty/test-directory
```
