"""Bounded CHOCl reaction-path search with optional species-history constraints.

Targets are ordinary G graph products or O2 O| products; selecting a particular
O2 electronic term is not yet supported. Via/ordered mean the named *species* were
generated, not that atoms in the eventual target flowed through them.
Nothing is seeded from the target or constraints; no DFT is performed.
"""
import argparse
import hashlib
import itertools
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from rdkit import Chem

from .aromatic_rules import AromaticRules
from .bond_energy_model import DESCRIPTION, TABLE
from .elementary_event_network import EVENT_POLICY, ElementaryBondNetwork, is_oxygen
from .reaction_rules_v3 import STATE_POLICY, molecule


HERE = Path(__file__).resolve().parent
SOURCE_FILES = ('search_reaction_paths.py', 'elementary_event_network.py',
    'explicit_bond_network.py', 'reaction_rules_v3.py', 'ethylene_search.py',
    'aromatic_rules.py', 'ester_rules.py', 'quantum_elementary_rules.py',
    'carbonyl_excited_rules.py', 'photo_rules.py', 'electronic_states.py',
    'bond_energy_model.py', 'ethylene_repair_v5.py')


@lru_cache(maxsize=128)
def normalized_forms(graph):
    """Unmapped, explicit-H, resonance-aware ordinary-molecule drawings."""
    mol = molecule(graph)
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    unmapped = Chem.MolToSmiles(mol)
    if is_oxygen(unmapped):
        # Single/double bond depictions are notation, not a spin assignment.
        return ('O=O',)
    rules = AromaticRules(unmapped)
    info = rules.info(rules.initial)
    if info is None:
        raise ValueError('Unsupported graph for species matching: ' + graph)
    return tuple(sorted({Chem.MolToSmiles(rules.graph_mol(form, rules.raw(form)))
                         for form in info['resonance_forms']}))


class SpeciesMatcher:
    def __init__(self, network):
        self.network = network
        self.smarts_cache = {}

    def __call__(self, token, spec):
        # Pending E states are not assigned species. O2 token matching is by
        # graph only, without inferring or filtering its electronic term.
        if not token.startswith(('G|', 'O|')):
            return False
        forms = normalized_forms(self.network.graph(token))
        kind, value = spec
        if kind == 'smiles':
            return bool(set(forms).intersection(normalized_forms(value)))
        if value not in self.smarts_cache:
            query = Chem.MolFromSmarts(value)
            if query is None:
                raise ValueError('Invalid SMARTS: ' + value)
            for atom in query.GetAtoms():
                atom.SetAtomMapNum(0)
            self.smarts_cache[value] = query
        query = self.smarts_cache[value]
        params = Chem.SmilesParserParams()
        params.removeHs = False
        return any(Chem.MolFromSmiles(form, params).HasSubstructMatch(query) for form in forms)


class PathConstraints:
    """Event-product history, independent of the chemistry graph generator."""
    def __init__(self, target, via=(), ordered=(), matcher=None):
        self.target = target
        self.via = tuple(via)
        self.ordered = tuple(ordered)
        self.matcher = matcher
        self.full_mask = (1 << len(self.via)) - 1

    def initial(self):
        # Initial inventory does not satisfy any intermediate constraint.
        return (0, 0)

    def complete(self, progress):
        return progress[0] == self.full_mask and progress[1] == len(self.ordered)

    def is_target(self, token):
        return token.startswith(('G|', 'O|')) and self.matcher(token, self.target)

    def newly_produced(self, edge):
        if edge.get('physical_event') is False:
            return ()
        # Photophysical state changes do not create a new chemical species:
        # neither a carbonyl returning to its parent nor O2(X)->O2(a) can
        # satisfy a graph-level requirement. The distinct product-relaxation
        # event is allowed: it assigns a previously *chemically formed*,
        # pending product to its ordinary G representation.
        photophysical = {'photon_absorption', 'electronic_transition', 'energy_transfer'}
        if (edge.get('event_kind') in photophysical and
                edge.get('family') != 'product electronic relaxation'):
            return ()
        # Do not count same-token spectators / unchanged quantities as new
        # products. A same-token, same-count turnover is conservatively not
        # claimed unless a future atom-flow representation can distinguish it.
        counts = Counter(edge['product_tokens']) - Counter(edge.get('reactant_tokens', ()))
        return tuple(token for token in edge['product_tokens']
                     for _ in range(counts.pop(token, 0)))

    def advance(self, progress, edge):
        products = self.newly_produced(edge)
        mask, order = progress
        for i, spec in enumerate(self.via):
            if not mask & (1 << i) and any(self.matcher(t, spec) for t in products):
                mask |= 1 << i
        # One event may co-produce multiple species, but establishes no order
        # among them. Advance at most one required ordered intermediate.
        if order < len(self.ordered) and any(self.matcher(t, self.ordered[order]) for t in products):
            order += 1
        return (mask, order)

    def goal_on(self, prior_progress, edge):
        # Target and a still-missing intermediate produced together cannot be
        # called 'after' it. An old target spectator also cannot count.
        return (self.complete(prior_progress)
                and any(self.is_target(t) for t in self.newly_produced(edge)))

    def describe(self, progress):
        mask, order = progress
        return {'via_mask':mask, 'via_satisfied_indices':[i for i in range(len(self.via)) if mask & (1 << i)],
                'ordered_completed':order, 'ordered_total':len(self.ordered),
                'all_intermediates_satisfied':self.complete(progress)}


def history_key(state, photons, progress):
    # The same mixture with different visited intermediates is not equivalent.
    return (tuple(state), photons, progress[0], progress[1])


def _groups_round_robin(values, beam):
    groups = defaultdict(list)
    for value in values:
        state, path, photons, progress = value
        last = path[-1]['family'] if path else 'start'
        groups[(photons, progress, last)].append(value)
    def score(value):
        state, path, photons, progress = value
        formal_uphill = sum(max(0.0, e.get('energy', {}).get('dH_bond_kJ_mol', 0.0)) for e in path)
        return (-progress[1], -progress[0].bit_count(), formal_uphill, photons, state)
    for values in groups.values():
        values.sort(key=score)
    keys = sorted(groups, key=lambda key: (score(groups[key][0]), str(key)))
    out = []
    for row in itertools.zip_longest(*(groups[key] for key in keys)):
        for value in row:
            if value is not None:
                out.append(value)
                if len(out) == beam:
                    return out
    return out


def enumerate_paths(network, start, constraints, *, max_photons=0, beam=24,
                    depth=10, budget=200, max_paths=10, check_state=None):
    """Return bounded event paths; never seeds from requested target/via."""
    start = tuple(sorted(start))
    initial_progress = constraints.initial()
    front = [(start, [], 0, initial_progress)]
    visited = set()
    results, history = [], []
    expanded = 0
    started = time.monotonic()
    reason = 'depth_limit'
    if constraints.complete(initial_progress) and any(constraints.is_target(t) for t in start):
        results.append({'steps':[], 'photons':0, 'final_tokens':start,
                        'constraint_progress':constraints.describe(initial_progress),
                        'target_match':'initial inventory; zero-step result'})
    if len(results) >= max_paths:
        return {'paths':results, 'history':history, 'expanded':0, 'stop_reason':'max_paths'}
    for level in range(depth):
        next_states = {}
        stopped = False
        for state, path, photons, progress in front:
            if expanded >= budget:
                reason = 'expansion_budget';stopped = True;break
            expanded += 1
            visited.add(history_key(state, photons, progress))
            unique = sorted(set(state))
            combinations = [(token,) for token in unique]
            combinations += list(itertools.combinations_with_replacement(unique, 2))
            for reactants in combinations:
                if any(state.count(t) < reactants.count(t) for t in reactants):
                    continue
                edges = network.candidates(reactants) + network.state_channels(reactants)
                if len(reactants) == 1 and photons < max_photons:
                    edges += network.excitation(reactants[0])
                for original in edges:
                    next_photons = photons + original.get('photons', 0)
                    if next_photons > max_photons:
                        continue
                    remaining = list(state)
                    for token in reactants:
                        remaining.remove(token)
                    next_state = tuple(sorted(remaining + list(original['product_tokens'])))
                    if check_state:
                        check_state(next_state)
                    next_progress = constraints.advance(progress, original)
                    edge = dict(original)
                    edge['constraint_progress_before'] = constraints.describe(progress)
                    edge['constraint_progress_after'] = constraints.describe(next_progress)
                    next_path = path + [edge]
                    if constraints.goal_on(progress, original):
                        results.append({'steps':next_path, 'photons':next_photons,
                                        'final_tokens':next_state,
                                        'constraint_progress':constraints.describe(next_progress),
                                        'target_match':'new product of final event'})
                        if len(results) >= max_paths:
                            reason = 'max_paths';stopped = True;break
                        continue
                    key = history_key(next_state, next_photons, next_progress)
                    if key in visited:
                        continue
                    record = (next_state, next_path, next_photons, next_progress)
                    if key not in next_states:
                        next_states[key] = record
                if stopped:
                    break
            if stopped:
                break
        front = _groups_round_robin(list(next_states.values()), beam)
        history.append({'depth':level+1, 'expanded':expanded,
                        'candidate_states':len(next_states), 'kept':len(front),
                        'paths':len(results), 'elapsed_s':round(time.monotonic()-started, 3)})
        if stopped:
            break
        if not front:
            reason = 'frontier_exhausted';break
    return {'paths':results, 'history':history, 'expanded':expanded, 'stop_reason':reason}


def atom_inventory(network, state):
    return Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum())
                   for token in state for a in molecule(network.graph(token)).GetAtoms())


def _validate_smiles(value, label):
    mol = molecule(value)
    if len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError(label + ' must describe one connected species')
    normalized_forms(value)


def search(reactants, *, target_smiles=None, target_smarts=None, via_smiles=(),
           ordered_smiles=(), oxygen_molecules=0, max_photons=0, beam=24,
           depth=10, budget=200, local=32, atom_limit=40, max_paths=10):
    if bool(target_smiles) == bool(target_smarts):
        raise ValueError('Exactly one target_smiles or target_smarts is required')
    if oxygen_molecules < 0 or max_photons < 0 or depth < 0:
        raise ValueError('Oxygen, photon and depth limits must be nonnegative')
    if min(beam, budget, local, atom_limit, max_paths) < 1:
        raise ValueError('beam, budget, local, atom_limit and max_paths must be positive')
    if not reactants and not oxygen_molecules:
        raise ValueError('Specify at least one reactant or an O2 molecule')
    for graph in reactants:
        _validate_smiles(graph, 'Reactant')
    for graph in via_smiles:
        _validate_smiles(graph, 'Via species')
    for graph in ordered_smiles:
        _validate_smiles(graph, 'Ordered intermediate')
    if target_smiles:
        _validate_smiles(target_smiles, 'Target')
    elif Chem.MolFromSmarts(target_smarts) is None:
        raise ValueError('Invalid SMARTS: ' + str(target_smarts))
    network = ElementaryBondNetwork(local, atom_limit=atom_limit)
    start = tuple(sorted(network.initial(s) for s in list(reactants) + ['O=O'] * oxygen_molecules))
    matcher = SpeciesMatcher(network)
    target = ('smiles', target_smiles) if target_smiles else ('smarts', target_smarts)
    via = tuple(('smiles', s) for s in via_smiles)
    ordered = tuple(('smiles', s) for s in ordered_smiles)
    constraints = PathConstraints(target, via, ordered, matcher)
    expected = atom_inventory(network, start)
    def check_state(state):
        actual = atom_inventory(network, state)
        if actual != expected:
            raise AssertionError(('Atom/map inventory changed', expected, actual))
    result = enumerate_paths(network, start, constraints, max_photons=max_photons,
                             beam=beam, depth=depth, budget=budget, max_paths=max_paths,
                             check_state=check_state)
    for path in result['paths']:
        final = path['final_tokens']
        endpoint = network.energy.reaction(tuple(network.graph(t) for t in start),
            tuple(network.graph(t) for t in final), path['photons'],
            [network.potential_model(t) for t in start],
            [network.potential_model(t) for t in final])
        path['endpoint_energy'] = endpoint
        path['net_dH_bond_kJ_mol'] = sum(edge['energy']['dH_bond_kJ_mol'] for edge in path['steps'])
        if abs(path['net_dH_bond_kJ_mol'] - endpoint['dH_bond_kJ_mol']) > 1e-7:
            raise AssertionError('Formal bond energy failed to telescope')
    result.update({'initial_tokens':start, 'electronic_states':network.descriptors,
        'reactants':list(reactants), 'target':target, 'via':via, 'ordered':ordered,
        'settings':{'oxygen_molecules':oxygen_molecules, 'max_photons':max_photons,
                    'beam':beam, 'depth':depth, 'budget':budget, 'local':local,
                    'atom_limit':atom_limit, 'max_paths':max_paths},
        'no_DFT':True, 'new_literature_lookup':False,
        'state_policy':STATE_POLICY, 'event_policy':EVENT_POLICY,
        'bond_table':TABLE, 'bond_energy_model':DESCRIPTION,
        'source_sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in SOURCE_FILES},
        'deferred':network.deferred,
        'limitations':[
            'Finite CHOCl rule families and beam/depth/budget/local limits; absence is not exclusion.',
            'Via and ordered constraints record actual species production, not atom mapping or target-atom lineage.',
            'Target must be a G species or O2 O| species newly produced after all intermediate constraints; an unconstrained starting target gives a zero-step result.',
            'Initial intermediates do not count. At most one ordered requirement advances per event.',
            'Same-token, same-count output is not claimed as a new product; atom-flow identity is not tracked.',
            'Absorption and photophysical state changes do not count as chemical-species generation; separate relaxation of a previously formed pending chemical product may count.',
            'No target or intermediate seeds, implicit oxygen, or implicit photons.',
            'SMARTS matches a substructure of a single G or O2 O| product; SMILES matches a whole G or O2 O| product, ignoring maps and considering represented resonance forms.',
            'O2 matching is by molecular identity only, without a term filter; inspect the recorded X/a/b/unknown term. E-state matching is not yet supported.',
            'Formal bond-energy estimates are not activation barriers; electronic-state corrections may be pending.',
        ]})
    return result


def _legacy_main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reactant', action='append', default=[], help='Input SMILES; repeat for separate molecules')
    parser.add_argument('--reactants', nargs='+', default=[], help='Input SMILES list; combines with --reactant')
    targets = parser.add_mutually_exclusive_group(required=True)
    targets.add_argument('--target-smiles')
    targets.add_argument('--target-smarts')
    parser.add_argument('--via-smiles', action='append', default=[], help='Required produced species, unordered AND; repeat')
    parser.add_argument('--ordered-smiles', action='append', default=[], help='Required produced species, in given order; repeat')
    parser.add_argument('--oxygen-molecules', type=int, default=0, help='Additional initial ground-state O2 molecules; default 0')
    parser.add_argument('--max-photons', type=int, default=0, help='Maximum photon absorptions; default 0')
    parser.add_argument('--beam', type=int, default=24)
    parser.add_argument('--depth', type=int, default=10)
    parser.add_argument('--budget', type=int, default=200)
    parser.add_argument('--local', type=int, default=32)
    parser.add_argument('--atom-limit', type=int, default=40)
    parser.add_argument('--max-paths', type=int, default=10)
    parser.add_argument('--out', default='reaction_paths.json')
    args = parser.parse_args(argv)
    try:
        result = search(args.reactant + args.reactants, target_smiles=args.target_smiles,
            target_smarts=args.target_smarts, via_smiles=args.via_smiles,
            ordered_smiles=args.ordered_smiles, oxygen_molecules=args.oxygen_molecules,
            max_photons=args.max_photons, beam=args.beam, depth=args.depth,
            budget=args.budget, local=args.local, atom_limit=args.atom_limit,
            max_paths=args.max_paths)
    except ValueError as exc:
        parser.error(str(exc))
    output = Path(args.out)
    if not output.is_absolute():
        output = HERE / output
    with output.open('w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print(json.dumps({'paths':len(result['paths']), 'expanded':result['expanded'],
                      'stop_reason':result['stop_reason'], 'output':str(output)}, ensure_ascii=False))


legacy_search = search


def run_job(job, **options):
    """Recommended unified API; legacy ``search`` remains explicitly available."""
    from .mechanism_search import run_job as run
    return run(job, **options)


def resume_job(checkpoint, **options):
    from .mechanism_search import resume_job as resume
    return resume(checkpoint, **options)


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if '--legacy' in argv:
        argv.remove('--legacy')
        return _legacy_main(argv)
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
