# Android APK

There is no Android application project in this repository. The workbench
already has a few Android hooks (the `PAGenT-Android` user agent, depiction
without RDKit's native drawing module, and a browser download helper), and
those hooks are not a package.

The shared file list is `packaging/runtime_manifest.py`. It is the same tree
the Windows zip stages under `app/`: the mechanism engine, the
`mechanism_agent` and `workbench` packages, bundled examples, and
`PAGenT.py`. Reports, the removed legacy engine, and credential files are
left out. Staging does not put `DEEPSEEK_API_KEY` or any other API key into
the tree or the log.

```sh
python packaging/check_payload.py
python packaging/android/preflight.py --status dist/android-apk-status.txt
```

`check_payload.py` only stages files. `preflight.py` asks PyPI whether the
locked compiled dependencies have Android wheels. They do not, so CI does
not run Gradle and does not upload an APK. The status file is the CI record
of that fact.

## Why an APK is not built here

The desktop app is the workbench served on `127.0.0.1:8765`. A device build
has to run that same server, which imports RDKit, NumPy, Pillow, psutil,
FastAPI (pydantic-core), jsonschema (rpds-py), and the OpenAI client (jiter).
The versions pinned for Windows have no `android` files on PyPI. RDKit's
wheel project builds Linux, macOS, and Windows only. Chaquopy's public index
does not publish RDKit either.

Building those native libraries for Android is a separate cross-compile
(NDK, and for RDKit its C++ dependencies). It is not part of this packaging
script, and it is not run in the GitHub-hosted workflow. A debug keystore
would be enough for a test APK; that key is not what blocks the build.

## What the owner would need to supply

- An Android wheelhouse for every compiled distribution above, built for the
  same versions as `packaging/windows/requirements-win-x64.lock`, tagged for
  the embedded CPython. Do not commit the wheels if they are private; point
  the build at a local directory.
- A decision to add a small Android shell that starts `PAGenT.py` and opens
  `http://127.0.0.1:8765` in a WebView with the `PAGenT-Android` user agent.
- For a store build, an upload key kept outside the repository. CI must not
  receive the key through the workflow file or the package.
- The workbench page posts exports to `/_mobile_download`, and the server
  does not implement that route. Exports from the WebView stay broken until
  that route exists. `server.py` also imports `rdkit.Chem.Draw` at startup,
  which is the module the Android depiction path is written to avoid.

Until those exist, `release-packages` records the preflight and still builds
the Windows zip.
