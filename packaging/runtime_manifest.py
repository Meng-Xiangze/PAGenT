"""Single description of the files a PAGenT Windows package may contain.

``stage_runtime`` copies the mechanism engine (top-level modules, the
``disk_backend`` package, and example data), the ``mechanism_agent`` and
``workbench`` packages, the bundled workbench examples, ``PAGenT.py``,
and a root ``LICENSE`` file when one is present.
Research reports, the removed legacy engine, frontend sources, and credential
files are never selected.
"""
import hashlib
import os
import re
from pathlib import Path
import shutil

VERSION = "0.7.1"
RELEASE_BRANCH = f"release/v{VERSION}"
WINDOWS_NAME = f"PAGenT-{VERSION}-Windows-x64"

# Distribution names pinned with ``==`` in the root requirements.txt must match
# the Windows wheel lock. matplotlib is a developer-environment range and is
# not imported by the packaged runtime, so it is not locked or bundled.
NOT_PACKAGED = ("matplotlib",)

# Import name -> wheel-lock distribution, for modules the staged tree imports.
LOCK_IMPORTS = {
    "rdkit": "rdkit",
    "networkx": "networkx",
    "numpy": "numpy",
    "psutil": "psutil",
    "yaml": "pyyaml",
    "PIL": "pillow",
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "openai": "openai",
    "jsonschema": "jsonschema",
}

SECRET_NAMES = {
    ".env", "connection.json", "credentials", "api_key.dpapi",
}
SECRET_SUFFIXES = (".pem", ".keystore", ".jks", ".p12")
SKIP_DIR_NAMES = {
    "__pycache__", ".git", "node_modules", "reports", "frontend", "work",
}
SKIP_DIR_PREFIXES = ("legacy_engine",)
TEXT_SUFFIXES = {".py", ".txt", ".md", ".json", ".toml", ".yml", ".yaml", ".cmd", ".html", ".css"}
SECRET_VALUE = re.compile(
    r"(?i)(?:DEEPSEEK_API_KEY|TAVILY_API_KEY|OPENAI_API_KEY|API_KEY)\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}"
    r"|sk-[A-Za-z0-9]{20,}"
)
ASSET_REF = re.compile(r"""(?:src|href)=["'](/assets/[^"']+)["']""")
ASSET_NAME = re.compile(r"assets/[A-Za-z0-9._-]+")


def _denied_dir(name):
    return name in SKIP_DIR_NAMES or name.startswith(SKIP_DIR_PREFIXES)


def _secret_file(path):
    name = path.name
    if name in SECRET_NAMES or name.startswith(".env"):
        return True
    return name.endswith(SECRET_SUFFIXES)


def _reject_link(path):
    if path.is_symlink() or (hasattr(os.path, "isjunction") and os.path.isjunction(path)):
        raise ValueError(f"Release payload refuses a symlink: {path}")


def iter_runtime_files(source):
    """Yield ``(relative posix path, source path)`` for the staged app tree."""
    source = Path(source)
    selected = []

    def add_tree(rel):
        root = source / rel
        if not root.is_dir():
            raise ValueError(f"Runtime path is missing: {rel}")
        _reject_link(root)
        for path in sorted(root.rglob("*")):
            _reject_link(path)
            if any(_denied_dir(part) for part in path.relative_to(root).parts):
                continue
            if not path.is_file():
                continue
            if path.suffix == ".pyc" or path.name in {".DS_Store", "Thumbs.db"}:
                continue
            if path.suffix in {".tmp", ".log"}:
                continue
            selected.append((f"{rel}/{path.relative_to(root).as_posix()}", path))

    mechanism = source / "mechanism"
    if not mechanism.is_dir():
        raise ValueError("mechanism/ is missing")
    for child in sorted(mechanism.iterdir(), key=lambda p: p.name):
        _reject_link(child)
        if _denied_dir(child.name):
            continue
        if child.is_file() and child.suffix == ".py":
            selected.append((f"mechanism/{child.name}", child))
        elif child.is_dir() and (child.name == "examples" or (child / "__init__.py").is_file()):
            add_tree(f"mechanism/{child.name}")

    agent = source / "mechanism_agent" / "polymer_mechanism_agent"
    if not (agent / "__init__.py").is_file():
        raise ValueError("mechanism_agent package is missing")
    add_tree("mechanism_agent/polymer_mechanism_agent")

    ui = source / "workbench" / "polymer_pathway_ui"
    if not (ui / "__init__.py").is_file():
        raise ValueError("workbench package is missing")
    add_tree("workbench/polymer_pathway_ui")
    add_tree("workbench/examples")
    # The workbench reads these same records from source and the portable app.
    # Only curated files are shipped. The local inbox belongs to the user.
    for rel in ("scripts/local_evidence.py", "dft/stationary.py", "dft/reaction.py", "dft/thermochemistry.py", "docs/rule-standard.md",
                "docs/barrier-db-notes/barrier_db_v8.json"):
        path = source / rel
        _reject_link(path)
        if not path.is_file():
            raise ValueError(f"Missing runtime resource: {rel}")
        selected.append((rel, path))
    add_tree("docs/barrier-db-notes/self-computed")

    entry = source / "PAGenT.py"
    if not entry.is_file():
        raise ValueError("PAGenT.py is missing")
    _reject_link(entry)
    selected.append(("PAGenT.py", entry))
    for license_file in sorted(source.glob("LICENSE*")):
        if license_file.is_file():
            _reject_link(license_file)
            selected.append((license_file.name, license_file))

    seen = set()
    for rel, path in selected:
        if rel in seen:
            raise ValueError(f"Runtime path listed twice: {rel}")
        seen.add(rel)
        if _secret_file(path):
            raise ValueError(f"Refusing to package a credential file: {rel}")
        yield rel, path


def _scan_text(rel, path):
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return
    if "static/assets/" in rel.replace("\\", "/"):
        return
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeError:
        return
    if SECRET_VALUE.search(text):
        raise ValueError(f"Refusing to package a file that contains an API key: {rel}")


def unresolved_frontend_assets(static):
    """Entry assets must be a real file or a complete ``.partNN`` sequence."""
    static = Path(static)
    html_path = static / "index.html"
    if not html_path.is_file():
        return ["workbench/polymer_pathway_ui/static/index.html"]
    html = html_path.read_text(encoding="utf-8")
    refs = ASSET_REF.findall(html)
    if not refs:
        return ["index.html has no /assets/ entries"]
    extra = []
    for ref in refs:
        path = static / ref.lstrip("/")
        if path.suffix.lower() in {".js", ".css"} and path.is_file() and path.stat().st_size < 5_000_000:
            extra.extend(ASSET_NAME.findall(path.read_text(encoding="utf-8", errors="replace")))
    missing = []
    for ref in list(refs) + [f"/{name}" for name in extra]:
        rel = ref.lstrip("/")
        path = static / rel
        if path.is_file():
            continue
        parts = sorted(p for p in path.parent.glob(path.name + ".part*")
                       if re.fullmatch(re.escape(path.name) + r"\.part\d+", p.name))
        numbers = [int(re.search(r"\.part(\d+)$", p.name).group(1)) for p in parts]
        if not numbers or numbers != list(range(numbers[0], numbers[0] + len(numbers))) or numbers[0] != 0:
            missing.append(rel)
    return missing


def stage_runtime(source, dest):
    """Copy the runtime into ``dest`` and return the sorted relative paths."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for rel, path in iter_runtime_files(source):
        _scan_text(rel, path)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        copied.append(rel)
    missing = unresolved_frontend_assets(dest / "workbench/polymer_pathway_ui/static")
    if missing:
        raise ValueError("Workbench frontend assets are incomplete: " + ", ".join(missing))
    _assert_layout(dest, copied)
    return copied


def _assert_layout(dest, copied):
    for rel in copied:
        parts = rel.split("/")
        if any(part == "reports" or part == "frontend" or part == "node_modules" or part.startswith("legacy_engine")
               for part in parts):
            raise ValueError(f"Release payload contains a removed path: {rel}")
        if parts[-1] == "requirements.txt" or _secret_file(Path(rel)):
            raise ValueError(f"Release payload contains a file that must stay out of the package: {rel}")
    required = (
        "PAGenT.py",
        "mechanism/mechanism_api.py",
        "mechanism/search_reaction_paths.py",
        "mechanism/disk_backend/src/mechanism_search.py",
        "mechanism/examples/pmma_dark_mma_reviewed.json",
        "mechanism_agent/polymer_mechanism_agent/__init__.py",
        "workbench/polymer_pathway_ui/server.py",
        "workbench/polymer_pathway_ui/static/index.html",
        "workbench/examples/PMMA.json.gz",
    )
    have = set(copied)
    absent = [rel for rel in required if rel not in have]
    if absent:
        raise ValueError("Release payload is missing runtime files: " + ", ".join(absent))


def payload_sha256(relative_paths):
    digest = hashlib.sha256()
    for rel in relative_paths:
        digest.update(rel.encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def lock_distributions(lock_path):
    found = {}
    for line in Path(lock_path).read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or "==" not in line:
            continue
        name, rest = line.split("==", 1)
        found[name.strip().lower()] = rest.split()[0].strip()
    return found


def assert_lock_matches_requirements(source, lock_path):
    """Pinned root requirements must match the Windows lock.

    A range is bundled too, except names in ``NOT_PACKAGED`` (present for the
    developer environment and unused by the packaged process).
    """
    locked = lock_distributions(lock_path)
    for raw in (Path(source) / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        name = re.split(r"[<>=!~;\s\[]", line, maxsplit=1)[0].strip().lower()
        if not name:
            continue
        if name in NOT_PACKAGED:
            if name in locked:
                raise ValueError(f"{name} is excluded from the package but still listed in the Windows wheel lock")
            continue
        spec = line.split(";", 1)[0]
        if "==" in spec:
            version = spec.split("==", 1)[1].strip()
            if locked.get(name) != version:
                raise ValueError(f"Windows lock has {name}=={locked.get(name)}; requirements.txt pins {version}")
        elif name not in locked:
            raise ValueError(f"{name} is in requirements.txt but not in the Windows wheel lock")
    return locked


def assert_imports_are_locked(dest, lock_path):
    locked = lock_distributions(lock_path)
    imports = set()
    for path in Path(dest).rglob("*.py"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in re.finditer(r"(?m)^(?:import|from)\s+([A-Za-z0-9_]+)", text):
            imports.add(match.group(1))
    if "matplotlib" in imports:
        raise ValueError("Packaged code imports matplotlib, which is not in the Windows wheel lock")
    missing = sorted(dist for mod, dist in LOCK_IMPORTS.items() if mod in imports and dist not in locked)
    if missing:
        raise ValueError("Windows wheel lock is missing distributions imported by the payload: " + ", ".join(missing))


def scrubbed_env(base=None):
    """Environment for build tools, without provider credentials."""
    source = os.environ if base is None else base
    env = {}
    for key, value in source.items():
        upper = key.upper()
        if (upper.startswith(("DEEPSEEK_", "OPENAI_", "TAVILY_", "AWS_", "AZURE_", "GITHUB_"))
                or upper.endswith(("_API_KEY", "_TOKEN", "_SECRET", "_PASSWORD"))
                or "API_KEY" in upper):
            continue
        env[key] = value
    return env
