"""Assemble an x64 portable bundle from a clean, version-matched PAGenT tree."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlretrieve
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runtime_manifest import (VERSION, WINDOWS_NAME, assert_imports_are_locked,
                              assert_lock_matches_requirements, payload_sha256,
                              scrubbed_env, stage_runtime)
CPYTHON = "3.13.17"
CPYTHON_SHA = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"
PYTHON_URL = f"https://www.python.org/ftp/python/{CPYTHON}/python-{CPYTHON}-embed-amd64.zip"
HERE = Path(__file__).resolve().parent
NAME = WINDOWS_NAME

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def zip_tree(root, output):
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
            if path.is_file():
                member = ZipInfo(f"{NAME}/{path.relative_to(root).as_posix()}", (2026, 1, 1, 0, 0, 0))
                member.compress_type = ZIP_DEFLATED
                member.external_attr = 0o644 << 16
                with archive.open(member, "w") as out, path.open("rb") as inp:
                    shutil.copyfileobj(inp, out)

def copy_source(source, out):
    copied = stage_runtime(source, out)
    assert_imports_are_locked(out, HERE / "requirements-win-x64.lock")
    return copied

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--embed-zip", type=Path)
    parser.add_argument("--wheelhouse", type=Path)
    parser.add_argument("--source-ref", default="local-frozen-tree")
    args = parser.parse_args()
    source, output = args.source.resolve(), args.out.resolve()
    assert_lock_matches_requirements(source, HERE / "requirements-win-x64.lock")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pagent-win-", dir=output) as tmp:
        tmp = Path(tmp)
        root = tmp / NAME
        runtime = root / "python"
        runtime.mkdir(parents=True)
        embed = args.embed_zip
        if embed is None:
            embed = tmp / "cpython.zip"
            urlretrieve(PYTHON_URL, embed)
        if sha(embed) != CPYTHON_SHA:
            raise ValueError("CPython embed ZIP differs from the python.org release SHA-256")
        with ZipFile(embed) as archive:
            archive.extractall(runtime)
        (runtime/"python313._pth").write_text(
            "python313.zip\n.\n..\\app\\workbench\n..\\app\\mechanism_agent\n"
            "..\\app\\mechanism\n..\\app\npackages\n", encoding="ascii", newline="\n")
        packages = runtime / "packages"
        command = [sys.executable,"-m","pip","--isolated","--disable-pip-version-check","install",
                   "--no-compile","--require-hashes","--no-deps","--only-binary=:all:",
                   "--platform","win_amd64","--python-version","3.13","--implementation","cp",
                   "--abi","cp313","--target",str(packages),"-r",str(HERE/"requirements-win-x64.lock")]
        if args.wheelhouse:
            command += ["--no-index","--find-links",str(args.wheelhouse.resolve())]
        else:
            command += ["--index-url","https://pypi.org/simple"]
        subprocess.run(command, check=True, env=scrubbed_env())
        for directory in ("bin", "Scripts"):
            if (packages/directory).is_dir():
                shutil.rmtree(packages/directory)
        copied = copy_source(source, root / "app")
        for name in ('PAGenT.cmd','Install-DFT.cmd'):
            (root/name).write_bytes((HERE/name).read_bytes().replace(b"\r\n",b"\n").replace(b"\n",b"\r\n"))
        shutil.copy2(HERE/"START-HERE.txt", root/"START-HERE.txt")
        (root/"BUILD.json").write_text(json.dumps({
            "version":VERSION,"platform":"win_amd64","cpython":CPYTHON,
            "source":args.source_ref, "runtime_sha256":CPYTHON_SHA,
            "requirements_sha256":sha(HERE/"requirements-win-x64.lock"),
            "payload_files":len(copied), "payload_sha256":payload_sha256(copied),
        }, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        path = output / f"{NAME}.zip"
        zip_tree(root,path)
    (output/f"{NAME}.sha256").write_text(f"{sha(path)}  {path.name}\n", encoding="ascii")
    print(path)

if __name__ == "__main__":
    main()
