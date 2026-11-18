"""Open the foreground workbench from the legacy Windows shortcut."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
python = Path(sys.executable).with_name("python.exe")
subprocess.Popen([str(python), str(root / "PAGenT.py"), *sys.argv[1:]],
                 cwd=root, creationflags=subprocess.CREATE_NEW_CONSOLE)
