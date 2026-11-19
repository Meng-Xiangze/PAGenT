"""Where PAGenT keeps task data, outside the install folder.

``--data`` and ``POLYMER_UI_DATA`` still win. An existing
``<repo>/work/polymer_ui`` is kept so older tasks are not left behind.
"""
import os
import sys
from pathlib import Path


def user_data_dir():
    """Platform per-user data directory for this application."""
    if os.name == 'nt':
        base = Path(os.environ.get('LOCALAPPDATA') or (Path.home() / 'AppData' / 'Local'))
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support'
    else:
        base = Path(os.environ.get('XDG_DATA_HOME') or (Path.home() / '.local' / 'share'))
    return (base / 'PAGenT').resolve()


def default_data_dir(root):
    """Prefer an existing repository data folder, otherwise the per-user folder."""
    legacy = (Path(root) / 'work' / 'polymer_ui').resolve()
    if legacy.exists():
        return legacy
    return user_data_dir()
