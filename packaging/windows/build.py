"""Assemble an x64 portable bundle from a clean, version-matched PAGenT tree."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlretrieve
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

VERSION = "0.7.0"
CPYTHON = "3.13.17"
CPYTHON_SHA = "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"
PYTHON_URL = f"https://www.python.org/ftp/python/{CPYTHON}/python-{CPYTHON}-embed-amd64.zip"
HERE = Path(__file__).resolve().parent
NAME = f"PAGenT-{VERSION}-Windows-x64"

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
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "Thumbs.db",
        "work", ".env", ".env.*", "*.tmp", "*.log", "node_modules", "connection.json", "credentials", "chat_history", ".git")
    # Package only the runtime and supported sample data, not the repo's reports.
    runtime_dirs = (
        "mechanism/disk_backend", "mechanism/examples", "mechanism/legacy_engine_661c",
        "mechanism_agent/polymer_mechanism_agent",
        "workbench/polymer_pathway_ui", "workbench/examples",
    )
    for rel in runtime_dirs:
        src = source / rel
        if src.is_symlink() or any(item.is_symlink() for item in src.rglob("*")):
            raise ValueError(f"Source must not contain symlinks: {rel}")
        shutil.copytree(src, out / rel, ignore=skip)
    for src in sorted((source / "mechanism").glob("*.py")):
        if src.is_symlink():
            raise ValueError(f"Source must not contain symlinks: {src}")
        shutil.copy2(src, out / "mechanism" / src.name)
    shutil.copy2(source/"PAGenT.py", out/"PAGenT.py")
    for p in source.glob("LICENSE*"):
        if p.is_file():
            shutil.copy2(p, out/p.name)
    static = out / "workbench/polymer_pathway_ui/static"
    html = (static/"index.html").read_text(encoding="utf-8")
    entries = re.findall(r'''(?:src|href)=["'](/assets/[^"']+)["']''', html)
    if not entries or any(not (static/e.lstrip("/")).is_file() for e in entries):
        raise ValueError("Workbench static entry assets are absent; supply the frozen release frontend")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--embed-zip", type=Path)
    parser.add_argument("--wheelhouse", type=Path)
    parser.add_argument("--source-ref", default="local-frozen-tree")
    args = parser.parse_args()
    source, output = args.source.resolve(), args.out.resolve()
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
            "..\\app\\mechanism\npackages\n", encoding="ascii", newline="\n")
        packages = runtime / "packages"
        command = [sys.executable,"-m","pip","--isolated","--disable-pip-version-check","install",
                   "--no-compile","--require-hashes","--no-deps","--only-binary=:all:",
                   "--platform","win_amd64","--python-version","3.13","--implementation","cp",
                   "--abi","cp313","--target",str(packages),"-r",str(HERE/"requirements-win-x64.lock")]
        if args.wheelhouse:
            command += ["--no-index","--find-links",str(args.wheelhouse.resolve())]
        else:
            command += ["--index-url","https://pypi.org/simple"]
        subprocess.run(command, check=True)
        for directory in ("bin", "Scripts"):
            if (packages/directory).is_dir():
                shutil.rmtree(packages/directory)
        copy_source(source, root / "app")
        (root/"PAGenT.cmd").write_bytes((HERE/"PAGenT.cmd").read_bytes().replace(b"\r\n",b"\n").replace(b"\n",b"\r\n"))
        shutil.copy2(HERE/"START-HERE.txt", root/"START-HERE.txt")
        (root/"BUILD.json").write_text(json.dumps({
            "version":VERSION,"platform":"win_amd64","cpython":CPYTHON,
            "source":args.source_ref, "runtime_sha256":CPYTHON_SHA,
            "requirements_sha256":sha(HERE/"requirements-win-x64.lock"),
        }, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        path = output / f"{NAME}.zip"
        zip_tree(root,path)
    (output/f"{NAME}.sha256").write_text(f"{sha(path)}  {path.name}\n", encoding="ascii")
    print(path)

if __name__ == "__main__":
    main()
