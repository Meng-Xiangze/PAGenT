"""Run, resume, verify and export polymer mechanism tasks; no DFT execution."""
import argparse
import json
from pathlib import Path

import mechanism_api as api


def _read_job(path):
    path = Path(path)
    with path.open('r', encoding='utf-8') as stream:
        if path.suffix.lower() in ('.yaml', '.yml'):
            import yaml
            job = yaml.safe_load(stream)
        else:
            job = json.load(stream)
    if not isinstance(job, dict):
        raise ValueError('Task configuration must be an object')
    return job


def _emit(value, output=None):
    if output:
        api._write_atomic_json(output, value, indent=2)
    else:
        print(json.dumps(value, ensure_ascii=False))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    run = commands.add_parser('run')
    run.add_argument('--config', required=True)
    run.add_argument('--strategy', choices=('adaptive', 'layered', 'goal_directed'),
                     help='Override the search strategy in the task configuration')
    run.add_argument('--storage', choices=('sqlite', 'memory'), default='memory')
    run.add_argument('--db')
    run.add_argument('--cache-mib', type=int, default=8)
    resume = commands.add_parser('resume')
    resume.add_argument('checkpoint')
    resume.add_argument('--storage', choices=('auto', 'sqlite', 'memory'), default='auto')
    resume.add_argument('--expected-config')
    resume.add_argument('--stop-after-paths', type=int)
    resume.add_argument('--cache-mib', type=int)
    for key in ('budget', 'depth', 'beam', 'family-cap'):
        resume.add_argument('--' + key, type=int)
    for sub in (run, resume):
        sub.add_argument('--stop-after', type=int)
        sub.add_argument('--stop-after-combinations', type=int)
        sub.add_argument('--out')
    for name in ('inspect', 'verify'):
        sub = commands.add_parser(name)
        sub.add_argument('source')
        sub.add_argument('--storage', choices=('auto', 'sqlite', 'memory'), default='auto')
        sub.add_argument('--out')
    capabilities = commands.add_parser('capabilities')
    capabilities.add_argument('--out')
    export = commands.add_parser('export')
    export.add_argument('source')
    export.add_argument('--storage', choices=('auto', 'sqlite', 'memory'), default='auto')
    export.add_argument('--kind', choices=('result', 'qm', 'visualization'), default='result')
    export.add_argument('--event', action='append')
    export.add_argument('--out', required=True)
    batch = commands.add_parser('batch')
    batch.add_argument('--tasks', required=True, help='JSON list of id/job_file/db_path task objects')
    batch.add_argument('--receipt-dir', required=True)
    batch.add_argument('--engine-dir')
    batch.add_argument('--workers', type=int, default=2)
    batch.add_argument('--memory-budget-mib', type=int, default=4096)
    batch.add_argument('--worker-private-mib', type=int, default=1536)
    batch.add_argument('--min-free-mib', type=int, default=2048)
    batch.add_argument('--min-commit-mib', type=int, default=1024)
    batch.add_argument('--out')
    args = parser.parse_args(argv)
    protected = [getattr(args, key, None) for key in (
        'config', 'db', 'checkpoint', 'expected_config', 'source', 'tasks')]
    api.guard_output_path(getattr(args, 'out', None), protected)
    if args.command == 'batch':
        from mechanism_batch import run_tasks, Limits
        with Path(args.tasks).open('r', encoding='utf-8') as stream:
            tasks = json.load(stream)
        if not isinstance(tasks, list):
            raise ValueError('Batch tasks must be a list')
        api.guard_output_path(args.out, [task.get(key) for task in tasks
                                       for key in ('job_file', 'db_path')])
        result = run_tasks(tasks, receipt_dir=args.receipt_dir, engine_dir=args.engine_dir,
            limits=Limits(workers=args.workers, memory_budget_mib=args.memory_budget_mib,
                worker_private_mib=args.worker_private_mib,
                physical_reserve_mib=args.min_free_mib, commit_reserve_mib=args.min_commit_mib))
        _emit(result, args.out)
        return 0 if result['all_workers_completed_execution'] else 2
    elif args.command == 'run':
        job = _read_job(args.config)
        if args.strategy:
            job.setdefault('search', {})['strategy'] = args.strategy
        result = api.run_task(job, storage=args.storage, db_path=args.db,
            cache_bytes=args.cache_mib * 1024**2, stop_after=args.stop_after,
            stop_after_combinations=args.stop_after_combinations)
    elif args.command == 'resume':
        result = api.resume_task(args.checkpoint, storage=args.storage,
            expected_job=_read_job(args.expected_config) if args.expected_config else None,
            budget=args.budget, depth=args.depth, beam=args.beam, family_cap=args.family_cap,
            stop_after_paths=args.stop_after_paths,
            cache_bytes=args.cache_mib*1024**2 if args.cache_mib is not None else None,
            stop_after=args.stop_after, stop_after_combinations=args.stop_after_combinations)
    elif args.command == 'inspect':
        result = api.inspect_checkpoint(args.source, storage=args.storage)
    elif args.command == 'verify':
        result = api.verify_result(args.source, storage=args.storage)
    elif args.command == 'capabilities':
        result = api.query_capabilities()
    else:
        print(json.dumps(api.export_result(args.source, args.out, storage=args.storage,
                         kind=args.kind, event_ids=args.event),
                         ensure_ascii=False))
        return 0
    _emit(result, args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
