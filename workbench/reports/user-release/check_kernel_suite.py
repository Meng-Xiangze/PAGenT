"""Run the shipping kernel maintenance scripts in a fresh disposable input tree."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
KERNEL = ROOT / "mechanism"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fixtures", type=Path,
                        default=KERNEL / "reports" / "user_release_20261118" / "retest" / "regression" / "publication",
                        help="Directory of current-source result fixtures used in the temporary tree")
    parser.add_argument("--only", action="append", default=[],
                        help="Run a named check script; repeat to select multiple checks")
    args = parser.parse_args()
    if not args.fixtures.is_dir():
        parser.error("fixture directory does not exist; supply --fixtures with current results")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    summaries = []
    with tempfile.TemporaryDirectory(prefix="pagent-kernel-") as directory:
        base = Path(directory)
        sandbox = base / "mechanism"
        sandbox.mkdir()
        for source in KERNEL.glob("*.py"):
            shutil.copy2(source, sandbox)
        for name in ("disk_backend", "disk_benchmarks", "validation", "examples", "legacy_engine_661c"):
            shutil.copytree(KERNEL / name, sandbox / name, ignore=shutil.ignore_patterns("__pycache__"))
        if args.fixtures:
            destination = sandbox / "validation" / "fixtures" / "current"
            for old in destination.glob("*.result.json.gz"):
                current = args.fixtures / old.name
                if not current.is_file():
                    raise FileNotFoundError(f"Missing replacement fixture: {current.name}")
                shutil.copy2(current, old)
        for group in ("current_typical_sweep",):
            relative = Path("reports") / group / "representatives"
            shutil.copytree(KERNEL / relative, sandbox / relative)
        for group in ("pu_cycle_fix", "pc_acid_base_fix", "pla_sort_fix", "state_pairing_fix/tests"):
            (sandbox / "reports" / group).mkdir(parents=True, exist_ok=True)
        rules = Path("workbench/polymer_pathway_ui/rule_library.json")
        (base / rules).parent.mkdir(parents=True)
        shutil.copy2(ROOT / rules, base / rules)
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1",
                   PYTHONPATH=os.pathsep.join(map(str, (sandbox, sandbox / "validation"))),
                   MECHANISM_ACCEPTANCE_OUT=str(sandbox / "work"))
        bootstrap = ("from run_typical_acceptance import setup; setup(); "
                     "import runpy,sys; name=sys.argv[1]; sys.argv=[name]; "
                     "runpy.run_path(name,run_name='__main__')")
        for test in sorted((sandbox / "validation").glob("check_*.py")):
            if test.stem == "check_intermediate_constraints":
                continue  # executed as six separate cases in the chemistry study
            if args.only and test.stem not in args.only:
                continue
            start = time.monotonic()
            with (out / (test.stem + ".log")).open("wb") as log:
                try:
                    proc = subprocess.run([sys.executable, "-B", "-c", bootstrap, str(test)],
                                          cwd=sandbox, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=300)
                    status = "passed" if not proc.returncode else "failed"
                except subprocess.TimeoutExpired:
                    status = "timeout"
            row = dict(script=test.name, status=status, seconds=round(time.monotonic()-start, 3))
            summaries.append(row)
            (out / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
            print(test.name, status, flush=True)
    return 0 if summaries and all(row["status"] == "passed" for row in summaries) else 1


if __name__ == "__main__":
    raise SystemExit(main())
