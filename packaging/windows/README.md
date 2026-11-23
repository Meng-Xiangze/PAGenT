# Windows x64 portable packaging

Build from a clean source checkout with the frozen, tracked Workbench frontend.
The package version is 0.7.1, the same string as `release/v0.7.1` and the workflow artifact name.
The Python.org 3.13.17 x64 embeddable ZIP and Windows wheels are SHA-256 checked.

```powershell
python packaging/windows/build.py --source . --out dist --source-ref "$(git rev-parse HEAD)"
python packaging/windows/smoke.py dist/PAGenT-0.7.1-Windows-x64.zip
```

The build script may assemble ZIPs on Linux, but native Windows is the release
gate. CI launches the extracted package in a path with Chinese characters and
spaces, without ambient Python in its launch PATH. It checks startup, assets,
duplicate launch, offline search and replay, bilingual export and restart
persistence. A failed smoke never publishes an artifact.

For an offline rebuild, provide `--embed-zip` and `--wheelhouse` with the
official, pinned files. Do not package personal research or credentials.
