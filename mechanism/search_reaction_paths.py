"""Unified polymer mechanism entry point; memory is the default CLI storage.

``run_job`` and ``resume_job`` retain the in-memory dictionary interface using
the current rules. ``--legacy`` retains the archived neutral CLI; the explicit
``--legacy-engine`` prefix accesses the archived unified CLI and checkpoints.
Old checkpoints are never silently migrated into the current engine.
"""
import os
from pathlib import Path
import sys

from mechanism_api import (run_task, resume_task, inspect_checkpoint, open_result,
                           verify_result, verify_event, query_capabilities,
                           export_result)


def run_job(job, **options):
    from disk_backend.src.mechanism_search import run_job as run
    return run(job, **options)


def resume_job(checkpoint, **options):
    from disk_backend.src.mechanism_search import resume_job as resume
    return resume(checkpoint, **options)


def legacy_search(*args, **kwargs):
    """The parallel neutral enumerator was removed. Use --legacy for legacy_engine_661c."""
    raise RuntimeError('The parallel neutral enumerator was removed. Use --legacy for legacy_engine_661c.')


search = legacy_search


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ('--legacy', '--legacy-engine'):
        entry = Path(__file__).resolve().parent / 'legacy_engine_661c' / 'search_reaction_paths.py'
        if not entry.is_file():
            raise RuntimeError('The explicit archived legacy engine is not installed')
        # A separate interpreter prevents current/archived module-name mixing.
        archived_args = argv if argv[0] == '--legacy' else argv[1:]
        os.execv(sys.executable, [sys.executable, str(entry), *archived_args])
    from mechanism_cli import main as run_cli
    return run_cli(argv)


if __name__ == '__main__':
    raise SystemExit(main())
