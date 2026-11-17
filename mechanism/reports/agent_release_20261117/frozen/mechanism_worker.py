"""Minimal isolated worker bootstrap. No caller __main__ is re-imported."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import threading
import types

MAX_BOOTSTRAP = 256 * 1024


def main():
    if len(sys.argv) != 3:
        raise ValueError('Expected bootstrap file and its actual-byte SHA-256')
    with Path(sys.argv[1]).open('rb') as stream:
        data = stream.read(MAX_BOOTSTRAP + 1)
    if len(data) > MAX_BOOTSTRAP or hashlib.sha256(data).hexdigest() != sys.argv[2]:
        raise ValueError('Worker bootstrap bytes differ from the assigned input')
    bootstrap = json.loads(data)
    permitted = threading.Event()

    def deadline():
        if not permitted.wait(30):
            import os
            os._exit(72)

    threading.Thread(target=deadline, daemon=True).start()
    # Parent death before assignment closes the pipe. No engine or site
    # package has been imported at this point (-I -S interpreter startup).
    if sys.stdin.buffer.readline(16) != b'GO\n':
        return 72
    permitted.set()

    # Activate only the explicit runtime site directories after OS assignment.
    # This accommodates wheel .pth/DLL setup without running caller __main__.
    import site
    for directory in bootstrap['runtime_site_dirs']:
        site.addsitedir(directory)
    folder = Path(__file__).resolve().parent
    for name in ('mechanism_leases', 'source_snapshot', 'windows_job', 'mechanism_batch'):
        path = folder/(name + '.py')
        with path.open('rb') as stream:
            source = stream.read(8 * 1024**2 + 1)
        if len(source) > 8 * 1024**2 or hashlib.sha256(source).hexdigest() != bootstrap['launcher_sources'][name]:
            raise ValueError('Worker framework source bytes changed: ' + name)
        module = types.ModuleType(name)
        module.__file__, module.__package__ = str(path), ''
        module.__spec__ = importlib.util.spec_from_file_location(name, path)
        sys.modules[name] = module
        exec(compile(source, str(path), 'exec'), module.__dict__)

    class ReleasedGate:
        def wait(self, timeout):
            return True

    allowed = {name: digest for name, digest in bootstrap['launcher_sources'].items()
               if name in sys.modules}
    sys.modules['mechanism_batch']._worker(bootstrap['task'], bootstrap['receipt_path'],
        bootstrap['run_id'], bootstrap['snapshot'], bootstrap['engine_sha256'],
        ReleasedGate(), bootstrap['parent_identity'], allowed)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
