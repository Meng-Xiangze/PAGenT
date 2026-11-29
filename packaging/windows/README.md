# Windows x64 portable packaging

The files that go into the zip are chosen by `packaging/runtime_manifest.py`.
That list includes the mechanism engine, the `mechanism_agent` and
`workbench` packages, bundled examples, and `PAGenT.py`. It leaves out
research reports, the removed legacy engine, frontend sources, and credential
files.

The package version is 0.7.1, the same string as `release/v0.7.1` and the
workflow artifact name. After this tree is on `main`, publish that package by
pushing the same commit to `release/v0.7.1`, or by running the **Release
packages** workflow by hand on that commit (`workflow_dispatch`). The Windows
job uploads the artifact `PAGenT-0.7.1-Windows-x64` (the zip and its
`.sha256`). The workflow does not open a GitHub Release. Double-clicking `PAGenT.cmd` serves the workbench on
`127.0.0.1:8765`. The Python.org 3.13.17 x64 embeddable ZIP and the Windows
wheels in `requirements-win-x64.lock` are SHA-256 checked. Exact pins match
the root `requirements.txt`. matplotlib is not imported by this runtime and
is not bundled.

```powershell
python packaging/windows/build.py --source . --out dist --source-ref "$(git rev-parse HEAD)"
python packaging/windows/smoke.py dist/PAGenT-0.7.1-Windows-x64.zip
```

The build script may assemble the zip on Linux. The smoke test is the
release gate and runs on Windows. CI launches the extracted package in a
path with Chinese characters and spaces, without ambient Python on its
launch PATH, and passes `--port 0` so the test does not depend on 8765 being
free. It checks startup, assets, duplicate launch, offline search and replay,
bilingual export, and restart persistence. A failed smoke never publishes an
artifact. The build environment passed to pip has provider API keys removed,
and the payload is scanned for key material before it is zipped.

For an offline rebuild, provide `--embed-zip` and `--wheelhouse` with the
official, pinned files. Do not package personal research or credentials.
