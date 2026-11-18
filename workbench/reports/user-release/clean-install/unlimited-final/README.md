# Clean candidate checkout

On 18 November 2026, candidate commit `c342951bf8010c0709ce857f238e13085ec5ecbb` was cloned from GitHub into a new directory on Windows. A new Python 3.14.6 virtual environment was installed with the repository README command. The [installation log](installation.log) has local paths replaced with placeholders; [packages.json](packages.json) records installed versions.

| Check | Result |
|---|---|
| Dependency consistency | Passed. [pip check](pip-check.log) |
| Workbench Python tests | 173 passed in 235.088 s. [Log](workbench-tests.log) |
| Agent Python tests | 19 passed in 13.005 s. [Log](agent-tests.log) |
| Kernel maintenance | 24/24 passed. [Summary](kernel-checks.json) · [Log](kernel-checks.log) |
| Real local service | Search stopped after one expansion, restarted from its checkpoint, and exported the selected MMA path. All 35 exported files and cross-references passed. [Receipt](real-service.log) |
| Frontend development checks | `npm ci`, `npm test` and production build passed with Node 24.18.0 and npm 11.16.0. Rebuilding left the tracked static assets unchanged. [Install](frontend-install.log) · [Tests](frontend-test.log) · [Build summary](frontend-build-summary.log) |

The service check used a bounded network search with an MMA target and made zero model requests. The frontend browser checks used their fixture API. Neither the earlier bounded chemistry study nor the later 79-case study was rerun in this check.

The first attempted `npm ci` command could not open its redirected log because the local `work` directory did not yet exist; npm did not run. After creating the directory, the recorded installation completed. A separate optional attempt to run the earlier registration-crash script found that it was absent from this candidate checkout; no task started. The ordinary service recovery check above completed from the candidate itself.

## Compatibility update

The same independent checkout was fast-forwarded from `c342951` to `63420df85418512729f70ddfa1c9075b535e8fe2` and retested with its installed Python environment. The update uses the saved search structure when presenting the research context and interprets older drawing receipts that lack the newer `after_save` field. The original `c342951` results above remain unchanged.

| Check at `63420df` | Result |
|---|---|
| Workbench Python tests | 173 passed in 182.191 s. [Log](compat-workbench-tests.log) |
| Agent Python tests | 21 passed in 11.584 s. [Log](compat-agent-tests.log) |
| Kernel maintenance | 24/24 passed. [Summary](compat-kernel-checks.json) · [Log](compat-kernel-checks.log) |
| Dependency consistency | Passed. [pip check](compat-pip-check.log) |
| Real local service | Stop, restart, checkpoint resume and 35-file export passed with zero model requests. [Receipt](compat-real-service.log) |

The frontend source and prebuilt static assets are byte-identical between the two commits. The `c342951` frontend install, browser-fixture tests and build recorded above therefore apply to those unchanged files.

Reproduce from a fresh clone after installation:

```sh
python -m pip check
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
python workbench/reports/user-release/check_kernel_suite.py work/kernel-sweep
python workbench/validation/verify_real_service.py --python /path/to/python --data /new/empty/test-directory
cd workbench/frontend
npm ci
npm test
npm run build -- --manifest
```
