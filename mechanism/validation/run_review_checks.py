"""Run the current software checks once; no mechanism-rule changes."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    'check_kernel.py',
    'check_substitution_readiness.py',
    'check_ordinary_state_pairing.py',
    'check_acid_base_endpoint_policy.py',
]
failed = False
for name in CHECKS:
    completed = subprocess.run([sys.executable, str(ROOT / 'tests' / name)], cwd=ROOT)
    print(name, completed.returncode, flush=True)
    failed = failed or completed.returncode != 0
raise SystemExit(1 if failed else 0)
