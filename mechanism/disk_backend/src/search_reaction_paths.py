"""Job entry for the unified mechanism search.

``run_job`` and ``resume_job`` call ``mechanism_search`` directly.
The parallel ``enumerate_paths`` enumerator has been removed.
``--legacy`` on the top-level launcher still runs ``legacy_engine_661c``.
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_job(job, **options):
    """Run a job with the current mechanism_search engine."""
    from .mechanism_search import run_job as run
    return run(job, **options)


def resume_job(checkpoint, **options):
    from .mechanism_search import resume_job as resume
    return resume(checkpoint, **options)


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv.pop(0) if argv and argv[0] in ('run', 'resume', 'capabilities', 'verify', 'export') else 'run'
    if command in ('capabilities', 'verify', 'export'):
        from .mechanism_io import cli_operation
        return cli_operation(command, argv)
    parser = argparse.ArgumentParser(description='Unified polymer mechanism generation; no DFT')
    parser.add_argument('--config', type=Path)
    parser.add_argument('--resume', type=Path)
    parser.add_argument('--reactant', action='append', default=[])
    parser.add_argument('--reactants', nargs='+', default=[])
    target = parser.add_mutually_exclusive_group()
    target.add_argument('--target-smiles')
    target.add_argument('--target-smarts')
    parser.add_argument('--target-scope', choices=('molecule', 'fragment', 'polymer_fragment'))
    parser.add_argument('--via-smiles', action='append', default=[])
    parser.add_argument('--ordered-smiles', action='append', default=[])
    parser.add_argument('--constraint-scope', choices=('appearance', 'target_dependency'))
    parser.add_argument('--network', action='store_true')
    parser.add_argument('--oxygen-molecules', type=int)
    parser.add_argument('--max-photons', type=int)
    parser.add_argument('--neutral-only', action='store_true')
    parser.add_argument('--no-ionic', action='store_true')
    parser.add_argument('--no-thermal', action='store_true')
    parser.add_argument('--allow-atomic-radical-dissociation', action='store_true')
    for name in ('beam', 'depth', 'budget', 'local', 'atom-limit', 'family-cap', 'max-paths', 'max-context-expansions'):
        parser.add_argument('--'+name, type=int)
    parser.add_argument('--checkpoint', type=Path)
    parser.add_argument('--stop-after', type=int)
    parser.add_argument('--stop-after-combinations', type=int,
                        help='Yield/checkpoint even partway through a large mixture state')
    parser.add_argument('--out', type=Path, default=HERE/'mechanism_result.json')
    args = parser.parse_args(argv)
    checkpoint = args.checkpoint or args.out.with_name(args.out.stem+'.checkpoint.json.gz')
    try:
        if args.resume or command == 'resume':
            if not args.resume:
                parser.error('resume requires --resume CHECKPOINT')
            forbidden = (args.config or args.reactant or args.reactants or args.target_smiles or
                         args.target_smarts or args.via_smiles or args.ordered_smiles or
                         args.max_photons is not None or args.oxygen_molecules is not None or
                         args.neutral_only or args.no_ionic or args.no_thermal or args.network or
                         args.local is not None or args.atom_limit is not None or
                         args.target_scope or args.constraint_scope or
                         args.allow_atomic_radical_dissociation or args.max_paths is not None or
                         args.max_context_expansions is not None)
            if forbidden:
                parser.error('Resume cannot change chemistry, material, query or local rule limits')
            result = resume_job(args.resume, budget=args.budget, depth=args.depth,
                beam=args.beam, family_cap=args.family_cap,
                checkpoint_path=checkpoint, stop_after=args.stop_after,
                stop_after_combinations=args.stop_after_combinations)
        else:
            if args.config:
                if args.config.suffix.lower() in ('.yml', '.yaml'):
                    import yaml
                    with args.config.open('r', encoding='utf-8') as stream:
                        job = yaml.safe_load(stream)
                else:
                    with args.config.open('r', encoding='utf-8') as stream:
                        job = json.load(stream)
            else:
                job = {}
            job = dict(job)
            job.setdefault('reactants', [])
            job['reactants'] += args.reactant+args.reactants
            if args.oxygen_molecules is not None:
                if args.oxygen_molecules < 0:
                    parser.error('oxygen-molecules must be nonnegative')
                if args.oxygen_molecules:
                    job['reactants'].append({'smiles': 'O=O', 'count': args.oxygen_molecules,
                                             'role': 'oxygen', 'oxygen_term': 'X3Sigma_g-'})
            if args.target_smiles or args.target_smarts:
                job['target'] = {'smiles': args.target_smiles} if args.target_smiles else {'smarts': args.target_smarts}
            if args.target_scope:
                job.setdefault('target', {})['scope'] = args.target_scope
            if args.network:
                job['mode'] = 'network'
            job.setdefault('conditions', {})
            for name in ('max_photons',):
                if getattr(args, name) is not None:
                    job['conditions'][name] = getattr(args, name)
            if args.neutral_only:
                job['conditions']['policy'] = 'neutral_only'
            if args.no_ionic:
                job['conditions']['enable_ionic'] = False
            if args.no_thermal:
                job['conditions']['allow_thermal'] = False
            if args.allow_atomic_radical_dissociation:
                job['conditions']['allow_atomic_radical_dissociation'] = True
            job.setdefault('constraints', {})
            if args.via_smiles:
                job['constraints']['via'] = args.via_smiles
            if args.ordered_smiles:
                job['constraints']['ordered'] = args.ordered_smiles
            if args.constraint_scope:
                job['constraints']['scope'] = args.constraint_scope
            job.setdefault('search', {})
            for name in ('beam', 'depth', 'budget', 'local', 'atom_limit', 'family_cap', 'max_paths', 'max_context_expansions'):
                if getattr(args, name) is not None:
                    job['search'][name] = getattr(args, name)
            result = run_job(job, checkpoint_path=checkpoint, stop_after=args.stop_after,
                             stop_after_combinations=args.stop_after_combinations)
        result.pop('checkpoint', None)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('w', encoding='utf-8') as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
        print(json.dumps({'paths': len(result['paths']), 'expanded': result['expanded'],
                          'stop_reason': result['stop_reason'], 'output': str(args.out),
                          'checkpoint': str(checkpoint)}, ensure_ascii=True))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
