# Clean GitHub checkout

On 18 November 2026, the candidate commit `0744580976fc8965a19202523c04c9e872819555` was cloned into a new directory on Windows. A new Python 3.14.6 virtual environment was created and the installation command on the repository home page was run from the clone. `python -m pip check` returned `No broken requirements found.` The [installed package versions](clone-packages.json) and [installation log](clean-install.log) are retained; local paths in the installation log are replaced with placeholders.

| Check | Result |
|---|---|
| Workbench test discovery | 171 passed in 207.450 s. [Log](clone-workbench-tests.log) |
| Agent test discovery | 14 passed in 13.639 s. [Log](clone-agent-tests.log) |
| Kernel maintenance helper | Passed, including 18 context checks and the condition, ranking and checkpoint checks. [Log](clone-kernel-tests.log) · [record](kernel-checks.json) |
| Real local service and export | Passed from the clone. A PMMA search was stopped after one expansion, the service was restarted, and the checkpoint was resumed. The first MMA path and event IDs agreed across JSON, CSV, SVG and handoff. [Record](clone-real-service.log) |

The service check used a bounded network job with the MMA target retained and made zero model requests. Its search stopped at the configured four-expansion budget. Browser and live-model checks are reported separately.

[Browser walkthrough](browser-walkthrough.json) · [Chinese export](browser-export.zh.json) · [English export](browser-export.en.json) · [24 kernel maintenance checks and rechecks](KERNEL_SWEEP.zh.md)

Reproduce from a freshly cloned repository with an installed Python environment:

```sh
python -m pip install -r mechanism/requirements.txt -e ./mechanism_agent -e ./workbench
python -m pip check
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
python -B mechanism/validation/check_kernel.py
python workbench/validation/verify_real_service.py --python /path/to/python --data /new/empty/test-directory
```

`check_kernel.py` writes its output to `mechanism/reports/kernel_checks.json` in the checkout. The real-service script writes its logs, result package and receipt only inside the supplied test directory.
