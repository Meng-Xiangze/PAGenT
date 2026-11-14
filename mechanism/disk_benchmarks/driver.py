"""Run, resume, inspect and reverify the frozen disk benchmark suite.

The input cases and chemical budgets are immutable. Each command preserves
execution receipts and never treats an interrupted slice as a negative result.
"""
import argparse
import json
from pathlib import Path
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from disk_benchmarks import coordinator
from disk_benchmarks.records import TERMINAL


def _compact(report):
    return {'run_id': report['run_id'], 'run_dir': report['run_dir'],
            'source_lock_sha256': report['source_lock_sha256'],
            'source_manifest_sha256': report['source_manifest_sha256'],
            'counts': report['counts'], 'all_passed': report['all_passed'],
            'execution_interrupted': report.get('execution_interrupted', False),
            'cases': {name: {'partition': item['partition'], 'status': item['status'],
                             'search_slices': item['search_slices'],
                             'expanded': (item.get('cursor') or {}).get('expanded'),
                             'stop_reason': (item.get('cursor') or {}).get('stop_reason'),
                             'accepted_count': (item.get('assessment') or {}).get('accepted_count')}
                      for name, item in report['cases'].items()},
            'scope': report['scope'], 'no_DFT': True}


def _drive(directory, max_turns):
    turns = 0
    while True:
        report = coordinator.advance(directory)
        turns += 1
        print(json.dumps({'turn': turns, **_compact(report)}, ensure_ascii=True), flush=True)
        active = any(item['status'] not in TERMINAL and item['status'] != 'error'
                     for item in report['cases'].values())
        if (not active or report.get('execution_interrupted') or report['counts']['error'] or
                (max_turns and turns >= max_turns)):
            return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for name in ('prepare', 'run'):
        command = commands.add_parser(name)
        command.add_argument('--directory', required=True)
        command.add_argument('--source-root', required=True,
                             help='workspace root or published repository root containing this package')
        command.add_argument('--software-summary', required=True)
        command.add_argument('--software-verification', required=True)
        if name == 'run':
            command.add_argument('--max-turns', type=int, default=0,
                                 help='zero continues until finished or interrupted')
    resume = commands.add_parser('resume')
    resume.add_argument('--directory', required=True)
    resume.add_argument('--max-turns', type=int, default=0,
                        help='zero continues until finished or interrupted')
    inspect = commands.add_parser('progress')
    inspect.add_argument('--directory', required=True)
    reverify = commands.add_parser('verify')
    reverify.add_argument('--directory', required=True)
    reverify.add_argument('--case', action='append', dest='cases')
    args = parser.parse_args(argv)
    if getattr(args, 'max_turns', 0) < 0:
        parser.error('--max-turns cannot be negative')
    if args.command in ('prepare', 'run'):
        result = coordinator.prepare(args.directory, args.software_summary,
                                     args.software_verification, source_root=args.source_root)
        print(json.dumps(result, ensure_ascii=True), flush=True)
        if args.command == 'run':
            _drive(args.directory, args.max_turns)
    elif args.command == 'resume':
        _drive(args.directory, args.max_turns)
    elif args.command == 'progress':
        print(json.dumps(_compact(coordinator.status(args.directory)), ensure_ascii=True))
    else:
        print(json.dumps(_compact(coordinator.verify(args.directory, args.cases)), ensure_ascii=True))


if __name__ == '__main__':
    main()
