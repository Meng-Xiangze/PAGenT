"""Stage the shared release payload and fail if it drifted from the current tree.

This does not download CPython or wheels. The Windows job runs the same
staging code before it builds the zip.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runtime_manifest import (RELEASE_BRANCH, VERSION, WINDOWS_NAME,
                              assert_imports_are_locked, assert_lock_matches_requirements,
                              payload_sha256, stage_runtime)

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "packaging/windows/requirements-win-x64.lock"


def main():
    assert_lock_matches_requirements(ROOT, LOCK)
    with tempfile.TemporaryDirectory(prefix="pagent-payload-") as tmp:
        app = Path(tmp) / "app"
        copied = stage_runtime(ROOT, app)
        assert_imports_are_locked(app, LOCK)
        # The agent and workbench must run with the entire optional solver removed.
        (app / "dft").rename(Path(tmp) / "dft")
        subprocess.run([sys.executable, '-I', '-B', str(ROOT / 'packaging/check_workbench.py')],
                       cwd=app, check=True, timeout=90)
        (Path(tmp) / "dft").rename(app / "dft")
    texts = {
        "README.md": (ROOT / "README.md").read_text(encoding="utf-8"),
        "packaging/windows/README.md": (ROOT / "packaging/windows/README.md").read_text(encoding="utf-8"),
        "packaging/windows/START-HERE.txt": (ROOT / "packaging/windows/START-HERE.txt").read_text(encoding="utf-8"),
        ".github/workflows/release-packages.yml": (ROOT / ".github/workflows/release-packages.yml").read_text(encoding="utf-8"),
    }
    expected = {
        "README.md": WINDOWS_NAME,
        "packaging/windows/README.md": VERSION,
        "packaging/windows/START-HERE.txt": f"PAGenT {VERSION} |",
        ".github/workflows/release-packages.yml": RELEASE_BRANCH,
    }
    for name, needle in expected.items():
        if needle not in texts[name]:
            raise SystemExit(f"{name} does not mention {needle}")
    stale = ROOT / ".github/workflows/windows-portable.yml"
    if stale.exists():
        raise SystemExit("Replace .github/workflows/windows-portable.yml with release-packages.yml")
    print(f"payload files: {len(copied)}")
    print(f"payload sha256: {payload_sha256(copied)}")
    print(f"version: {VERSION}")


if __name__ == "__main__":
    main()
