"""Say whether this tree can produce an Android APK in CI.

The workbench is a local server on 127.0.0.1:8765. An APK would have to embed
that server. The locked compiled dependencies have no Android wheels on PyPI,
so Gradle/Chaquopy is not started. A debug signing key is not the missing
piece: the build stops before any Android project is compiled.
"""
import argparse
import json
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runtime_manifest import ANDROID_BINARY_DISTRIBUTIONS, VERSION, lock_distributions

LOCK = Path(__file__).resolve().parents[1] / "windows/requirements-win-x64.lock"


def android_files(distribution, version):
    url = f"https://pypi.org/pypi/{distribution}/{version}/json"
    with urlopen(url, timeout=60) as response:
        data = json.load(response)
    names = [item["filename"] for item in data["urls"]]
    return [name for name in names if "android" in name.lower()], len(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--status", type=Path, required=True)
    args = parser.parse_args()
    locked = lock_distributions(LOCK)
    lines = [
        f"PAGenT {VERSION} Android APK preflight",
        "PyPI filenames were checked for an 'android' platform tag.",
        "No API key is read or written by this check.",
        "",
    ]
    blocked = []
    try:
        for name in ANDROID_BINARY_DISTRIBUTIONS:
            version = locked.get(name)
            if not version:
                raise SystemExit(f"{name} is not in the Windows wheel lock")
            found, total = android_files(name, version)
            if found:
                lines.append(f"{name}=={version}: Android files published ({len(found)} of {total})")
            else:
                lines.append(f"{name}=={version}: no Android file among {total} PyPI files")
                blocked.append(f"{name}=={version}")
    except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Could not read PyPI package metadata: {exc.__class__.__name__}") from exc
    lines.append("")
    if blocked:
        lines.extend([
            "APK build: not started.",
            "Blocked wheels: " + ", ".join(blocked) + ".",
            "PyPI publishes those versions for desktop platforms only.",
            "Chaquopy's public package index has rebuilt some libraries such as numpy and pillow, and it does not publish rdkit.",
            "Compiling RDKit (and the Rust extensions pydantic-core, rpds-py, and jiter) for Android needs a wheelhouse this repository does not contain.",
            "That cross-compile is not run in GitHub-hosted CI.",
            "When a wheelhouse exists, packaging/android/README.md describes what else the owner must supply, including a release signing key.",
            "This run does not create an APK.",
        ])
    else:
        lines.append("Android wheels are published for every locked binary distribution. The repository still has no Gradle project, so no APK was built.")
    text = "\n".join(lines) + "\n"
    args.status.parent.mkdir(parents=True, exist_ok=True)
    args.status.write_text(text, encoding="utf-8")
    print(text, end="")
    if not blocked:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
