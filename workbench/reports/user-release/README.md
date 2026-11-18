# PAGenT · User and research acceptance

[Acceptance criteria](TEST_DESIGN.md) · [Foreground startup and recovery](launcher/README.md)

The study uses isolated sessions and the saved model configuration. Reports identify the revision and actual test conditions for each track. The 49 historical regression cases, 24 tests of default ordering, and six paired inputs have separate denominators.

## Reproduction

From an installed checkout:

```sh
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
python workbench/reports/user-release/check_kernel_suite.py work/kernel-checks
```

Developers can reproduce frontend tests in `workbench/frontend` with `npm ci`, `npx playwright-core install chromium`, `npm run build -- --manifest` and `npm test`. The browser fixture uses a simulated API. The live browser records use a real process, model and reaction search.

![中文 PMMA 结果](pmma-desktop.jpg)

[手机宽度](pmma-mobile.jpg) · [断线后的恢复提示](service-disconnected.jpg)
