"""Unified polymer mechanism entry point; memory is the default CLI storage.

``run_job`` and ``resume_job`` retain the in-memory dictionary interface.
Checkpoints written by a previous engine are not supported.
"""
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


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    from mechanism_cli import main as run_cli
    return run_cli(argv)


if __name__ == '__main__':
    raise SystemExit(main())
