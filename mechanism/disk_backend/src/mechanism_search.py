"""Unified bounded target/network exploration with replayable checkpoints.

Only supplied material is searched. Targets and required intermediates never
seed species. Context expansion is an explicitly logged representation event.
Every chemical transition retains its complete coexisting mixture.
"""
import ast
from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
import gzip
import hashlib
import itertools
import io
import json
import os
from pathlib import Path
import platform
import re
import signal
import threading
import time
from search_observer import notify as _notify_observer, reported_expanded as _reported_expanded

from rdkit import Chem, rdBase

from .chemical_state import (assign_global_maps, atom_inventory, canonical_key,
    ion_pair_metadata, parse_molecule, validate_molecule)
from .reaction_engine import UnifiedReactionNetwork
from .mechanism_dependency import (analyze_target_dependencies, matched_atom_sets,
                                  query_pending_reasons, same_molecule, in_polymer_fragment)
from .mechanism_storage import ContentPool, intern_content, pack_checkpoint, unpack_checkpoint
from .mechanism_query_history import evaluate_constraint_history
from .mechanism_conditions import summarize_participation
from .acid_base_reference import pending_acid_base_pairs
from .activation_reference import annotate_activation, node_activation_rank
from .oxygen_reservoir import (KIND as OXYGEN_SUPPLY, MAP_FLOOR as OXYGEN_MAP_FLOOR,
    grow_provenance as _grow_oxygen_provenance, supply_edge as _oxygen_supply, validate_config as _validate_oxygen_config)

HERE = Path(__file__).resolve().parent
VERSION = 'mechanism-search-v3'
RESULT_VERSION = 'mechanism-result-v2'
DEFAULTS = {'beam': 24, 'family_cap': 96, 'depth': 10, 'budget': 200,
            'local': 96, 'atom_limit': 192, 'max_paths': 16,
            'max_context_expansions': 4, 'checkpoint_every': 10, 'stop_after_paths': 3, 'min_photons': 0}


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def _digest(value):
    return hashlib.sha256(_json(value).encode()).hexdigest()


def source_manifest():
    """Hash actual local transitive imports, including lazy rule backends."""
    pending = [Path(__file__), HERE/'reaction_engine.py', HERE/'context_event_bridge.py']
    found = {}
    while pending:
        path = pending.pop()
        if not path.is_file() or path.name in found:
            continue
        data = path.read_bytes()
        found[path.name] = hashlib.sha256(data).hexdigest()
        tree = ast.parse(data.decode('utf-8-sig'))
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                     [node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
            for name in names:
                local = HERE/(name.split('.')[0]+'.py')
                if local.is_file():
                    pending.append(local)
    return dict(sorted(found.items()))


def _target_spec(spec):
    if isinstance(spec, str):
        spec = {'smiles': spec}
    if not isinstance(spec, dict) or bool(spec.get('smiles')) == bool(spec.get('smarts')):
        raise ValueError('A species selector needs exactly one smiles or smarts')
    value = deepcopy(spec)
    value.setdefault('scope', 'fragment' if 'smarts' in value else 'molecule')
    if value['scope'] not in ('fragment', 'polymer_fragment', 'molecule'):
        raise ValueError('Target scope must be molecule, fragment or polymer_fragment')
    if 'smiles' in value:
        validate_molecule(value['smiles'])
    elif Chem.MolFromSmarts(value['smarts']) is None:
        raise ValueError('Invalid target SMARTS')
    return value


def _clean_targets(raw):
    """A list of products, each formed along the path or still present at the end."""
    if not raw:
        return None
    if not isinstance(raw, list):
        raise ValueError('targets must be a list')
    cleaned = []
    for spec in raw:
        if not isinstance(spec, dict):
            raise ValueError('Each target needs a structure and a mode')
        mode = spec.get('mode')
        if mode not in ('formed', 'final'):
            raise ValueError("Each target mode is formed or final")
        payload = {key: value for key, value in spec.items() if key != 'mode' and value is not None}
        parsed = _target_spec(payload)
        parsed['mode'] = mode
        cleaned.append(parsed)
    return cleaned


def _merge_goal_dependencies(analyses, steps):
    """Dependency slice for the union of targets: an event stays if it serves any of them."""
    chosen = set()
    maps = []
    event_maps = defaultdict(set)
    pending = []
    for analysis in analyses:
        chosen.update(analysis.get('event_indices') or [])
        maps.extend(analysis.get('target_atom_maps') or [])
        for key, value in (analysis.get('event_atom_maps') or {}).items():
            event_maps[key].update(value)
        pending.extend(analysis.get('pending_reasons') or [])
    selected = sorted(chosen)
    if analyses and all(item.get('oxygen_involved') is None for item in analyses):
        oxygen = None
    else:
        oxygen = any(item.get('oxygen_involved') for item in analyses)
    return {'target_atom_maps': sorted(set(maps)), 'event_indices': selected,
        'side_branch_event_indices': [index for index in range(len(steps)) if index not in chosen],
        'event_atom_maps': {key: sorted(value) for key, value in event_maps.items()},
        'photons': sum(steps[index].get('photons', 0) for index in selected),
        'oxygen_involved': oxygen,
        'status': 'pending' if pending else 'complete', 'pending_reasons': pending,
        'scope': 'union of mapped target slices, not PES causality',
        'full_steps_preserved': True,
        'note': 'Side-branch classification does not imply exact whole-polymer tokens can be replayed after deleting it.'}


def normalize_job(job):
    result = deepcopy(job)
    if result.get('custom_rules'):
        from .user_rule_specs import validate_rule
        for rule in result['custom_rules']:validate_rule(rule)
    result.setdefault('schema_version', 'mechanism-job-v1')
    if result['schema_version'] != 'mechanism-job-v1':
        raise ValueError('Unsupported mechanism job schema')
    cleaned_targets = _clean_targets(result.get('targets'))
    if cleaned_targets:
        result['targets'] = cleaned_targets
    else:
        result.pop('targets', None)
    result.setdefault('mode', 'paths' if result.get('target') or result.get('targets') else 'network')
    if result['mode'] not in ('paths', 'network'):
        raise ValueError('Mode must be paths or network')
    if result['mode'] == 'network' and result.get('targets'):
        raise ValueError('Network mode does not take a target list')
    if result.get('target'):
        result['target'] = _target_spec(result['target'])
    elif result.get('targets'):
        result['target'] = {key: value for key, value in result['targets'][0].items() if key != 'mode'}
    if result['mode'] == 'paths' and not result.get('target'):
        raise ValueError('Path mode requires a target')
    limits = {**DEFAULTS, **result.get('search', {})}
    for key in DEFAULTS:
        if key == 'min_photons':
            continue
        minimum = 0 if key in ('depth', 'max_context_expansions') else 1
        if isinstance(limits[key], bool) or not isinstance(limits[key], int) or limits[key] < minimum:
            raise ValueError('Invalid search limit: '+key)
    result['search'] = limits
    limits.setdefault('time_budget_seconds', 120)
    limits.setdefault('strategy', 'adaptive')
    if limits['strategy'] not in ('adaptive', 'layered', 'goal_directed'):
        raise ValueError('Search strategy must be adaptive, layered or goal_directed')
    if limits['strategy'] == 'goal_directed' and (result['mode'] != 'paths' or not (result.get('target') or result.get('targets'))):
        raise ValueError('Goal-directed search requires a target in path mode')
    if limits.get('time_budget_seconds') is not None and limits['time_budget_seconds'] <= 0:
        raise ValueError('time_budget_seconds must be positive when supplied')
    conditions = {'policy': 'restricted_ions', 'max_photons': 0,
                  'allow_thermal': True, 'enable_ionic': True,
                  'allow_atomic_radical_dissociation': False, 'acid_base_reference': 'none',
                  **result.get('conditions', {})}
    if conditions['policy'] not in ('restricted_ions', 'neutral_only'):
        raise ValueError('Invalid chemical-state policy')
    photon_limit = conditions['max_photons']
    if photon_limit is not None and (type(photon_limit) is not int or photon_limit < 0):
        raise ValueError('Photon limit must be null (open light supply) or a nonnegative integer')
    for name in ('allow_thermal', 'enable_ionic', 'allow_atomic_radical_dissociation'):
        if not isinstance(conditions[name], bool):
            raise ValueError(name+' must be a boolean')
    # Omission and explicit false have identical semantics and job identity.
    extended_oxygen = conditions.get('allow_extended_oxygen', False)
    if not isinstance(extended_oxygen, bool):
        raise ValueError('allow_extended_oxygen must be a boolean')
    if not extended_oxygen:
        conditions.pop('allow_extended_oxygen', None)
    gas_phase = conditions.get('gas_phase_pyrolysis', False)
    if not isinstance(gas_phase, bool):
        raise ValueError('gas_phase_pyrolysis must be a boolean')
    if not gas_phase:
        conditions.pop('gas_phase_pyrolysis', None)
    if conditions.get('include_nonbonded_solvation') or result.get('run_dft') or conditions.get('run_dft'):
        raise ValueError('This module does not execute quantum calculations or nonbonded solvation')
    if (type(limits['min_photons']) is not int or limits['min_photons'] < 0
            or (photon_limit is not None and limits['min_photons'] > photon_limit)):
        raise ValueError('min_photons must be an integer within the photon budget')
    # A parsed light budget means the question is about a light-driven process.
    # Dark routes may still be generated, but they are not accepted hits.
    if photon_limit != 0 and limits['min_photons'] < 1:
        limits['min_photons'] = 1
    if conditions['acid_base_reference'] not in ('none', 'aqueous_qualitative'):
        raise ValueError('acid_base_reference must be none or aqueous_qualitative')
    _validate_oxygen_config(conditions)
    result['conditions'] = conditions
    constraints = {'via': [], 'ordered': [], 'scope': 'target_dependency',
                   **result.get('constraints', {})}
    if constraints['scope'] not in ('appearance', 'target_dependency'):
        raise ValueError('Constraint scope must be appearance or target_dependency')
    for key in ('via', 'ordered'):
        parsed = []
        for item in constraints[key]:
            try:
                parsed.append(_target_spec(item))
            except ValueError as exc:
                message = str(exc)
                if ('Invalid SMILES' in message or message.startswith('Invalid target SMARTS')
                        or message.startswith('A species selector')):
                    raise ValueError(key + ' takes species SMILES/SMARTS, not rule or family names') from exc
                raise
        constraints[key] = parsed
    if result['mode'] == 'network' and (constraints['via'] or constraints['ordered']):
        raise ValueError('Intermediate constraints require a target/path query')
    result['constraints'] = constraints
    endpoint = {'level': 'local', 'product_states': [], 'forbidden_product_states': [],
                'catalysts': [], **result.get('endpoint', {})}
    if endpoint['level'] not in ('local', 'products', 'cycle'):
        raise ValueError('endpoint level must be local, products or cycle')
    for key in ('product_states', 'forbidden_product_states', 'catalysts'):
        endpoint[key] = [_target_spec(x) for x in endpoint[key]]
        for spec in endpoint[key]:
            count = spec.get('count', 1)
            if isinstance(count, bool) or not isinstance(count, int) or count < 1:
                raise ValueError('endpoint selector count must be a positive integer')
    if endpoint['level'] == 'products' and not endpoint['product_states']:
        raise ValueError('products endpoint needs explicit product_states')
    if endpoint['level'] == 'cycle' and not endpoint['catalysts']:
        raise ValueError('cycle endpoint needs explicit catalysts')
    result['endpoint'] = endpoint
    result.setdefault('reactants', [])
    result.setdefault('contexts', [])
    if result.get('polymer'):
        from .polymer_context import context_from_repeat_smiles, serialize_provider
        definition = result.pop('polymer')
        models = definition if isinstance(definition, list) else [definition]
        reserved = {x['map'] for c in result['contexts'] for x in c['snapshot']['nodes']}
        reserved.update(a.GetAtomMapNum() for raw in result['reactants']
                        for a in parse_molecule(raw if isinstance(raw, str) else raw['smiles']).GetAtoms()
                        if a.GetAtomMapNum())
        for i, model in enumerate(models):
            template = model.get('templates', model.get('repeat_smiles'))
            if not template:
                raise ValueError('A periodic polymer needs repeat_smiles or templates')
            active_policy = model.setdefault('initial_active', 'materialized')
            if not isinstance(active_policy, str) or active_policy not in ('materialized', 'local'):
                raise ValueError('initial_active must be materialized or local')
            context = context_from_repeat_smiles(template, sequence=model.get('sequence'),
                minimum_repeats=model.get('minimum_repeats', 3),
                atom_budget=model.get('atom_budget', limits['atom_limit']), reserved_maps=reserved)
            # A linear repeat is an infinite chain. Both outer cuts stay open
            # continuations. A finite end is an end group present in the
            # supplied structure.
            from .chemical_state import validate_context_molecule
            from .polymer_context import graph_to_mol
            validate_context_molecule(
                graph_to_mol(context, include_boundary_stubs=True),
                list(context.open_ports.values()), state_scope='representation')
            # A high-level repeat input supplies an already known real window.
            # Treat that window as one reactive region, avoiding combinatorial
            # choices of activation subsets. Its exterior stays in the true
            # provider, and explicit advanced snapshots retain their own A/F.
            if active_policy == 'materialized':
                context.active = set(context.graph)
            context.metadata['initial_active_policy'] = active_policy
            result['contexts'].append({'id': model.get('id', 'polymer_'+str(i)),
                'snapshot': context.snapshot(), 'provider': serialize_provider(context.provider)})
            reserved.update(context.graph)
        result['polymer_definition'] = definition
    if not result['reactants'] and not result['contexts']:
        raise ValueError('No initial material supplied')
    if result.get('seed_intermediates') or result.get('mandatory_intermediates'):
        raise ValueError('Use explicit constraints, never intermediate seeds')
    focus = result.get('focus', None)
    if focus in (None, []):
        result.pop('focus', None)
    else:
        result['focus'] = _normalize_focus(focus)
    return result


def _set_polar_or_protic_medium(network, job, state):
    """Record whether this mixture declares a polar or protic medium.

    Heterolysis reads the flag from the network. The candidate cache key
    includes it, so a dry call and a later wet call do not share a result.
    """
    core = getattr(network, 'network', network)
    if not hasattr(core, 'polar_or_protic_medium'):
        return
    from .halogen_rules import mixture_is_polar_or_protic
    tokens, graphs = [], []
    for token in state:
        try:
            graphs.append(network.graph(token))
        except (KeyError, ValueError, TypeError):
            continue
        tokens.append(token)
    core.polar_or_protic_medium = mixture_is_polar_or_protic(
        tokens, graphs, job.get('conditions'))


def _make_network(job):
    limits, c = job['search'], job['conditions']
    network = UnifiedReactionNetwork(limits['local'], limits['atom_limit'],
        policy=c['policy'], allow_thermal=c['allow_thermal'], enable_ionic=c['enable_ionic'],
        allow_atomic_radical_dissociation=c['allow_atomic_radical_dissociation'],
        allow_extended_oxygen=c.get('allow_extended_oxygen', False),
        gas_phase_pyrolysis=c.get('gas_phase_pyrolysis', False))
    network.custom_rules = job.get('custom_rules', [])
    if job.get('contexts'):
        from .context_event_bridge import ContextEventBridge
        bridge = ContextEventBridge(network, oxygen_reservoir=bool(c.get('oxygen_reservoir')))
        if job.get('display_cutoffs'):
            bridge.set_finite_cutoffs(job['contexts'], job['display_cutoffs'])
        return bridge
    return network


def _mol(network, token):
    graph = network.graph(token)
    return Chem.Mol(graph) if isinstance(graph, Chem.Mol) else parse_molecule(graph)


def _inventory(network, state):
    if hasattr(network, 'inventory'):
        return network.inventory(state)
    return atom_inventory([network.graph(t) for t in state])


def _fingerprint(network, token):
    if hasattr(network, 'fingerprint'):
        return network.fingerprint(token)
    return network.state_fingerprint(token)


def _ordinary(network, token):
    kind = network.descriptor(token).get('kind')
    return kind in ('ordinary_graph', 'ordinary_polymer', 'oxygen_electronic_state')


class Selector:
    def __init__(self, network):
        self.network = network
        self.cache = (network._disk_store.map('selector_cache')
                      if hasattr(network, '_disk_store') else {})

    def matches(self, token, spec):
        key = (token, _json(spec))
        if key in self.cache:
            return self.cache[key]
        descriptor = self.network.descriptor(token)
        if not _ordinary(self.network, token):
            return False
        if spec.get('term') and descriptor.get('term') != spec['term']:
            return False
        mol = _mol(self.network, token)
        real = [a for a in mol.GetAtoms() if a.GetSymbol() != '*']
        if 'charge' in spec and sum(a.GetFormalCharge() for a in real) != spec['charge']:
            return False
        ports = descriptor.get('context', descriptor.get('snapshot', {})).get('open_ports', [])
        if spec['scope'] == 'polymer_fragment' and not in_polymer_fragment(self.network, token, mol, ports):
            return False
        if spec['scope'] == 'molecule' and (ports or any(a.GetSymbol() == '*' for a in mol.GetAtoms())):
            self.cache[key] = False
            return False
        if 'smiles' in spec and spec['scope'] == 'molecule':
            result = same_molecule(mol, spec['smiles'])
        else:
            query = (Chem.MolFromSmarts(spec['smarts']) if 'smarts' in spec else
                     Chem.RemoveHs(parse_molecule(spec['smiles'])))
            result = False
            for match in mol.GetSubstructMatches(query, useChirality=True):
                if any(mol.GetAtomWithIdx(i).GetSymbol() == '*' for i in match):
                    continue
                if spec['scope'] == 'molecule' and any(a.GetSymbol() != 'H'
                        and a.GetIdx() not in match for a in real):
                    continue
                result = True
                break
        self.cache[key] = result
        return result

    def new_match_sets(self, token, spec, edge):
        """New mapped motifs, rather than an unrelated changed C| handle."""
        if not self.matches(token, spec):
            return []
        before = {frozenset(maps) for reactant in edge['reactant_tokens']
                  for maps in matched_atom_sets(self.network, reactant, spec)}
        return [maps for maps in matched_atom_sets(self.network, token, spec)
                if frozenset(maps) not in before]

    def matches_new(self, token, spec, edge):
        return bool(self.new_match_sets(token, spec, edge))


def _new_products(edge):
    if edge.get('physical_event') is False or edge.get('event_kind') == 'context_expansion':
        return []
    if (edge.get('event_kind') in ('photon_absorption', 'electronic_transition', 'energy_transfer')
            and edge.get('family') != 'product electronic relaxation'):
        return []
    return list((Counter(edge['product_tokens']) - Counter(edge['reactant_tokens'])).elements())


def _advance(progress, edge, constraints, selector):
    mask, order = progress
    products = _new_products(edge)
    def matches(token, spec):
        return (selector.matches_new(token, spec, edge) if hasattr(selector, 'matches_new')
                else selector.matches(token, spec))
    for i, spec in enumerate(constraints['via']):
        if any(matches(t, spec) for t in products):
            mask |= 1 << i
    if order < len(constraints['ordered']) and any(matches(t, constraints['ordered'][order]) for t in products):
        order += 1
    return [mask, order]


def _complete(progress, constraints):
    return progress == [(1 << len(constraints['via'])) - 1, len(constraints['ordered'])]


def _constraints_satisfied(steps, analysis, constraints, selector, network,
                           *, target_token=None, target_spec=None):
    if not constraints['via'] and not constraints['ordered']:
        return True
    return evaluate_constraint_history(network, steps, constraints, selector, analysis=analysis,
        target_token=target_token, target_spec=target_spec)['satisfied']


def _replay(start, edges, target, selector):
    state = Counter(start)
    for edge in edges:
        consumed = Counter(edge['reactant_tokens'])
        if consumed - state:
            return None
        state.subtract(consumed)
        state.update(edge['product_tokens'])
        state += Counter()
    if target is not None and not state[target]:
        return None
    return state


def _reduce(start, steps, target, constraints, selector):
    """Delete only subsequences replayable from the actual initial mixture."""
    selected = list(range(len(steps)))
    def acceptable(indices):
        edges = [steps[i] for i in indices]
        end = _replay(start, edges, target, selector)
        if end is None:
            return None
        # Requirements may inspect a target dependency; they must not force
        # an otherwise unrelated side branch to remain in that dependency.
        return end
    changed = True
    while changed:
        changed = False
        for width in range(len(selected), 0, -1):
            for begin in range(len(selected)-width+1):
                candidate = selected[:begin] + selected[begin+width:]
                if acceptable(candidate) is not None:
                    selected = candidate
                    changed = True
                    break
            if changed:
                break
    return [steps[i] for i in selected], selected, acceptable(selected)


def _source_roles(job, network):
    feeds, inputs = [], []
    for i, raw in enumerate(job['reactants']):
        item = {'smiles': raw} if isinstance(raw, str) else deepcopy(raw)
        count = item.get('count', 1)
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError('Reactant count must be a positive integer')
        mol = parse_molecule(item['smiles'])
        if count > 1 and any(a.GetAtomMapNum() for a in mol.GetAtoms()):
            raise ValueError('Repeated pre-mapped feed needs separate noncolliding instances')
        for occurrence in range(count):
            for fragment in Chem.GetMolFrags(mol, asMols=True):
                feeds.append(Chem.MolToSmiles(fragment))
                inputs.append({**item, 'source_id': item.get('id', 'feed_'+str(i)),
                               'occurrence': occurrence, 'role': item.get('role', 'reactant')})
    reserved = {x['map'] for c in job['contexts'] for x in c['snapshot']['nodes']}
    mapped = assign_global_maps(feeds, reserved_maps=reserved)
    state, ledger = [], []
    for graph, item in zip(mapped, inputs):
        token = network.initial(graph, oxygen_term=item.get('oxygen_term', 'X3Sigma_g-'))
        state.append(token)
        ledger.append({**item, 'token': token, 'mapped_smiles': graph,
                       'atom_maps': sorted(a.GetAtomMapNum() for a in parse_molecule(graph).GetAtoms())})
    if job['contexts']:
        from .polymer_context import PolymerContext
        from .context_event_bridge import provider_from_spec
        occupied = {a.GetAtomMapNum() for graph in mapped for a in parse_molecule(graph).GetAtoms()} | reserved
        for i, item in enumerate(job['contexts']):
            provider = provider_from_spec(item.get('provider'))
            snapshot = deepcopy(item['snapshot'])
            snapshot.setdefault('metadata', {}).setdefault('source_id', item.get('id', 'polymer_'+str(i)))
            own = {x['map'] for x in snapshot['nodes']}
            snapshot['reserved_maps'] = sorted(occupied - own)
            context = PolymerContext.from_snapshot(snapshot, provider=provider)
            token = network.initial(context)
            state.append(token)
            ledger.append({'source_id': item.get('id', 'polymer_'+str(i)), 'role': 'polymer',
                           'token': token, 'atom_maps': sorted(own)})
    if job['conditions'].get('oxygen_reservoir') and any(atom_map >= OXYGEN_MAP_FLOOR
            for item in ledger for atom_map in item['atom_maps']):
        raise ValueError('Initial atom maps overlap the reserved ambient dioxygen namespace')
    return tuple(sorted(state)), ledger


def _participation(edge, network, ledger):
    maps = edge.get('source_atom_maps', [])
    touched = {maps[i] for e in edge.get('physical_edits', edge.get('edits', [])) for i in e['atoms']}
    touched.update(x.get('map') for x in edge.get('charge_edits', []))
    if isinstance(ledger, dict) or getattr(ledger, '_disk_mapping', False):
        roles = sorted({ledger[str(m)]['role'] for m in touched if str(m) in ledger})
    else:
        roles = sorted({item['role'] for item in ledger if touched & set(item['atom_maps'])})
    oxygen = (edge.get('physical_event') is not False and
              any(network.descriptor(t).get('kind') == 'oxygen_electronic_state'
                  for t in edge['reactant_tokens']))
    ionic = False
    for token in edge['reactant_tokens']+edge['product_tokens']:
        mol = _mol(network, token)
        if any(sum(mol.GetAtomWithIdx(i).GetFormalCharge() for i in group
                   if mol.GetAtomWithIdx(i).GetAtomicNum())
               for group in Chem.GetMolFrags(mol, asMols=False)):
            ionic = True
            break
    return {'roles': roles, 'oxygen': oxygen,
            'ionic': ionic,
            'touched_atom_maps': sorted(x for x in touched if x)}


def _node_key(network, record):
    # A transition endpoint must retain exactly the produced state tokens.
    # Chemical-equivalent drawings get a separate group, never silently swap
    # an edge's endpoint for a different mapped representation/context token.
    identity = {'instances': sorted(record['tokens']),
        'state': sorted((_fingerprint(network, t) for t in record['tokens']), key=str),
        'photons': record['photons'], 'progress': record['progress'],
        'participation': record['participation'], 'root': record['root'],
        'photo_family': record['photo_family'], 'expansions': record['expansions'],
        'unknown_energy': record['unknown_energy']}
    if 'query_history' in record:
        identity['query_history'] = record['query_history']
    if 'focus_windows' in record:
        identity['focus_windows'] = record['focus_windows']
    return _digest(identity)


def _path(session, node_id):
    result = []
    while session['nodes'][node_id]['parent'] is not None:
        node = session['nodes'][node_id]
        result.append(session['events'][node['event']])
        node_id = node['parent']
    return list(reversed(result))


def _scheduling_signature(network, record):
    """Prioritize structural diversity without merging any mapped states.

    Ordinary-H map variants with the same source, isotope and surroundings
    share an approximate scheduling bucket. Heavy maps, isotope identity,
    stereochemistry, electronic state and external topology remain visible.
    This is a queue heuristic, not an assertion of chemical equivalence.
    """
    graphs, hydrogens, contexts = [], [], []
    for token in record['tokens']:
        mol = _mol(network, token)
        for atom in mol.GetAtoms():
            if atom.GetSymbol() == 'H' and atom.GetIsotope() == 0:
                origin = record['provenance'].get(str(atom.GetAtomMapNum()), {})
                hydrogens.append((origin.get('source_id'), tuple(origin.get('source_ids', ())),
                    origin.get('role'), atom.GetFormalCharge(), atom.GetNumRadicalElectrons(),
                    tuple(sorted(n.GetAtomMapNum() for n in atom.GetNeighbors()))))
                atom.SetAtomMapNum(0)
        descriptor = network.descriptor(token)
        electronic = descriptor.get('electronic', descriptor)
        graphs.append((Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True),
                       descriptor.get('kind'), electronic.get('kind'),
                       electronic.get('spin'), electronic.get('manifold'),
                       descriptor.get('term')))
        snapshot = descriptor.get('snapshot', descriptor.get('context'))
        if snapshot:
            contexts.append({k: snapshot.get(k) for k in
                ('active', 'open_ports', 'provider_sha256', 'provider_id', 'instances', 'metadata')})
    return _digest({'graphs': sorted(graphs, key=str), 'contexts': sorted(contexts, key=_json),
                    'hydrogen_sources': sorted(hydrogens, key=str)})


def _node_provenance(session, record=None):
    # Atom identities/sources are immutable across branches; presence is
    # determined only by a node's tokens, never by this shared source table.
    return session.get('atom_provenance', (record or {}).get('provenance', {}))


def _content_pool(network):
    if not hasattr(network, '_mechanism_content_pool'):
        network._mechanism_content_pool = ContentPool()
    return network._mechanism_content_pool


def _intern_edge(network, edge):
    edge=annotate_activation(edge)
    if hasattr(network, '_disk_store'):
        # SQL content references are immutable FrozenDict/FrozenList objects;
        # they are verified and content-addressed when rows are written.
        return network._disk_store.freeze_content_fields(edge)
    pool = _content_pool(network)
    for token in tuple(edge['reactant_tokens'])+tuple(edge['product_tokens']):
        intern_content(network.descriptor(token), pool)
    return intern_content(edge, pool)


def _focus_maps(edge):
    maps = edge.get('source_atom_maps', [])
    touched = {maps[i] for edit in edge.get('physical_edits', ()) for i in edit['atoms'] if maps[i]}
    touched.update(e.get('map') for name in ('radical_edits', 'charge_edits') for e in edge.get(name, ()))
    touched.update(edge.get('site_maps', ()))
    return sorted(m for m in touched if isinstance(m, int) and m > 0)


def _normalize_focus(focus):
    """Sites the search may react at. Families, when named, limit that site only."""
    if not isinstance(focus, list):
        raise ValueError('focus must be a list of reaction sites')
    cleaned = []
    for entry in focus:
        if not isinstance(entry, dict) or set(entry)-{'atom_maps', 'families'}:
            raise ValueError('A focus entry needs atom_maps and may name families')
        maps = entry.get('atom_maps')
        if (not isinstance(maps, list) or not maps or len(set(maps)) != len(maps)
                or any(type(number) is not int or number < 1 for number in maps)):
            raise ValueError('focus atom_maps must be unique positive integers')
        item = {'atom_maps': sorted(maps)}
        if 'families' in entry:
            families = entry['families']
            if (not isinstance(families, list) or not families or len(set(families)) != len(families)
                    or any(not isinstance(name, str) or not name.strip() for name in families)):
                raise ValueError('focus families must be reaction family names or rule ids')
            item['families'] = sorted(name.strip() for name in families)
        cleaned.append(item)
    return cleaned


def _opening_focus(job, inventory):
    """Copy the requested sites onto the root, or leave an unfocused search unmarked."""
    focus = job.get('focus')
    if not focus:
        return None
    known = {key[2] for key in inventory}
    missing = sorted({number for entry in focus for number in entry['atom_maps'] if number not in known})
    if missing:
        raise ValueError('focus atom maps are not in the starting mixture: '+', '.join(map(str, missing)))
    return [{'atom_maps': list(entry['atom_maps']),
             'families': list(entry['families']) if entry.get('families') else None}
            for entry in focus]


def _reaction_centre(edge):
    """Atoms a rule event changes, plus the atoms a continuation is opened for."""
    centre = set(_focus_maps(edge))
    maps = list(edge.get('source_atom_maps') or ())
    for edit in edge.get('electronic_representation_edits') or ():
        for index in edit.get('atoms') or ():
            if isinstance(index, int) and 0 <= index < len(maps):
                centre.add(maps[index])
    for number in edge.get('required_maps') or ():
        centre.add(number)
    return {number for number in centre if isinstance(number, int) and number > 0}


def _event_names(edge):
    return {name for name in (edge.get('family'), edge.get('rule_id')) if isinstance(name, str) and name}


def _window_allows(window, edge, centre):
    if not centre.intersection(window['atom_maps']):
        return False
    allowed = window.get('families')
    return not allowed or bool(_event_names(edge).intersection(allowed))


def _focus_admits(edge, windows):
    """True when this already-generated rule event may enter a focused search."""
    centre = _reaction_centre(edge)
    return any(_window_allows(window, edge, centre) for window in windows)


def _maps_in_tokens(network, tokens):
    found = set()
    for token in tokens or ():
        try:
            molecule = _mol(network, token)
        except (AttributeError, KeyError, TypeError, ValueError):
            continue
        found.update(atom.GetAtomMapNum() for atom in molecule.GetAtoms() if atom.GetAtomMapNum() > 0)
    return found


def _created_maps(edge, network):
    """Atom maps that this event introduces. Ordinary bond edits keep the old maps."""
    created = _maps_in_tokens(network, edge.get('product_tokens'))-_maps_in_tokens(network, edge.get('reactant_tokens'))
    for item in edge.get('expansion_delta') or ():
        if isinstance(item, dict) and isinstance(item.get('map'), int) and item['map'] > 0:
            created.add(item['map'])
    for number in (edge.get('reservoir') or {}).get('atom_maps') or ():
        if isinstance(number, int) and number > 0:
            created.add(number)
    return created


def _next_focus_windows(windows, edge, network):
    """Keep each site's family limit and add atoms that site just changed or created."""
    centre = _reaction_centre(edge)
    extra = centre | _created_maps(edge, network)
    updated = []
    for window in windows:
        maps = set(window['atom_maps'])
        if _window_allows(window, edge, centre):
            maps |= extra
        families = window.get('families')
        updated.append({'atom_maps': sorted(maps), 'families': list(families) if families else None})
    return updated


def _carry_focus(record, node, edge, network):
    windows = node.get('focus_windows')
    if windows:
        record['focus_windows'] = _next_focus_windows(windows, edge, network)


def _electronic_phase(network, tokens):
    phases = set()
    for token in tokens:
        descriptor = network.descriptor(token)
        if descriptor.get('kind') not in ('ordinary_graph', 'ordinary_polymer', 'oxygen_electronic_state'):
            electronic = descriptor.get('electronic', descriptor)
            phases.add(str(descriptor.get('kind'))+':'+str(electronic.get('manifold', 'pending')))
    return '|'.join(sorted(phases)) or 'ground'


def _reaction_family_scope(node):
    """The same chemical/event-family partition used at admission and service."""
    return (node['root'], node['photo_family'], node['last_family'], node['last_kind'])


def _adaptive_channel(node):
    # Root and electronic-state counters intentionally aggregate related
    # families. The final service counter must preserve the entire family
    # partition used by _select, plus the already-distinct electronic phase.
    root, photo_family, last_family, last_kind = _reaction_family_scope(node)
    return _json([root, node['photons'], node['participation']['oxygen'],
        node['participation']['ionic'], node['unknown_energy'],
        node.get('electronic_phase', 'ground'), photo_family, last_family, last_kind])


def _adaptive_keys(node):
    root = _json([node['root'], node['photons']])
    state = _json([root, node['participation']['oxygen'], node['participation']['ionic'],
                   node['unknown_energy'], node.get('electronic_phase', 'ground')])
    return root, state, _adaptive_channel(node)


def _job_supplies_dioxygen(reactants):
    """Triplet or singlet O2 in the initial inventory, not water or superoxide."""
    for item in reactants:
        if isinstance(item, str):
            smiles, term = item, None
        elif isinstance(item, dict):
            smiles, term = item.get('smiles'), item.get('oxygen_term')
        else:
            continue
        if term in ('X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+'):
            return True
        if smiles in ('O=O', '[O][O]') and term is None:
            return True
    return False


def _light_required(job):
    """The parsed task allows photons, so an accepted path must absorb one."""
    return job.get('conditions', {}).get('max_photons', 0) != 0


def _photo_oxidation(job):
    """Light together with supplied O2, derived from the parsed task.

    The task builder sets this by putting photons and a dioxygen reactant on
    the job. Photodegradation without O2 stays photon-only. The flag is not
    stored, so previously saved jobs stay normalized.
    """
    return _light_required(job) and (bool(job.get('conditions', {}).get('oxygen_reservoir'))
                                     or _job_supplies_dioxygen(job.get('reactants') or []))


def _has_photon_absorption(steps):
    return any(step.get('event_kind') == 'photon_absorption' and step.get('photons', 0) > 0
               for step in steps)


def _step_consumes_dioxygen(step, network):
    """O2 is a reactant and one of its atoms is in the recorded edit."""
    if step.get('physical_event') is False or step.get('event_kind') == 'context_expansion':
        return False
    tokens = [token for token in step.get('reactant_tokens', [])
              if network.descriptor(token).get('kind') == 'oxygen_electronic_state'
              or network.descriptor(token).get('term') in ('X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+')]
    if not tokens:
        return False
    maps = step.get('source_atom_maps') or []
    touched = set()
    for edit in step.get('physical_edits', []) + step.get('resonance_edits', []):
        for index in edit.get('atoms', []):
            if isinstance(index, int) and 0 <= index < len(maps):
                touched.add(maps[index])
    for edit in step.get('charge_edits', []) + step.get('radical_edits', []):
        if edit.get('map'):
            touched.add(edit['map'])
        elif isinstance(edit.get('atom'), int) and edit['atom'] < len(maps):
            touched.add(maps[edit['atom']])
    for token in tokens:
        molecule = _mol(network, token)
        oxygen_maps = {atom.GetAtomMapNum() for atom in molecule.GetAtoms() if atom.GetAtomicNum()}
        if oxygen_maps & touched:
            return True
    return False


def _constraint_deficit(node, limits, job):
    """How many required events are still missing.

    A photon and, when the task supplies dioxygen, one O2-consuming step each
    need at least one event. Steps already taken are not charged: the photon
    may be the event that cleaves a bond those steps prepared. The two
    deficits are added so neither one hides the other.
    """
    photon = max(0, limits['min_photons'] - node['photons'])
    oxygen = 0 if not _photo_oxidation(job) or node['participation']['oxygen'] else 1
    return photon + oxygen


def _progress_score(node):
    """Target-substructure penalty plus the existing endpoint and run terms."""
    return (node['target_distance'] + 2 * node.get('endpoint_distance', 0)
            + (node.get('expansions', 0) if node['participation']['ionic'] else 0)
            + 0.25 * node.get('charge_separation', 0)
            + 0.05 * max(0, node.get('same_family_run', 0) - 1))


def _bookkeeping_penalty(node, job):
    """On a light task, a window move is not a chemical continuation.

    Thermal searches keep the historical order: the penalty is zero there.
    """
    if not _light_required(job):
        return 0
    return 1 if node.get('last_kind') == 'context_expansion' else 0


def _cached_value(session, slot, node_id, compute):
    """Reuse one rank for every comparison inside a single reselection."""
    cache = session.get(slot)
    if not isinstance(cache, dict):
        return compute()
    if node_id not in cache:
        cache[node_id] = compute()
    return cache[node_id]


def _candidate_rank(session, node_id):
    """Best-candidate order.

    The leading key is an admissible sum of missing constraints and the
    target penalty. A state that already absorbed and consumed O2 therefore
    outranks a shallower state that still lacks one of them.
    """
    def compute():
        limits = session['job']['search']
        node = session['nodes'][node_id]
        return (_constraint_deficit(node, limits, session['job']) + _progress_score(node),
                -node.get('endpoint_closure_ready', False),
                _bookkeeping_penalty(node, session['job']),
                -node.get('continuity', 0),
                -min(limits['min_photons'], node.get('photo_reactions', 0)),
                node_activation_rank(node), node['depth'],
                node.get('prephoto_steps', 0) if limits['min_photons'] else 0,
                _adaptive_priority(session, node_id), node_id)
    return _cached_value(session, '_rank_cache', node_id, compute)


def _adaptive_priority(session, node_id):
    cached = session.get('_priority_cache')
    if isinstance(cached, dict) and node_id in cached:
        return cached[node_id]
    node = session['nodes'][node_id]
    keys = _adaptive_keys(node)
    discovery = session.setdefault('adaptive_discovery', {})
    result = []
    for prefix, key, counts in zip(('root:', 'state:', 'family:'), keys,
            (session.setdefault('adaptive_root_counts', {}),
             session.setdefault('adaptive_state_counts', {}), session.setdefault('adaptive_counts', {}))):
        identity = prefix+key
        if identity not in discovery:
            discovery[identity] = len(discovery)
        result.extend((counts.get(key, 0), discovery[identity]))
    # Serve unvisited reaction channels before discovery-order tie breakers.
    # Prefer continuing the current mapped site within equal service counts.
    priority = (result[4], result[0], result[2], -node.get('continuity', 0),
                result[1], result[3], result[5])
    if isinstance(cached, dict):
        cached[node_id] = priority
    return priority


def _select(session, candidates, network, limits):
    owned_cache = '_priority_cache' not in session
    if owned_cache:
        session['_priority_cache'] = {}
        session['_rank_cache'] = {}
    try:
        return _select_ranked(session, candidates, network, limits)
    finally:
        if owned_cache:
            session.pop('_priority_cache', None)
            session.pop('_rank_cache', None)


def _select_ranked(session, candidates, network, limits):
    strata = defaultdict(lambda: defaultdict(list))
    for node_id in candidates:
        n = session['nodes'][node_id]
        key = (n['photons'], n['participation']['oxygen'], n['participation']['ionic'], n['unknown_energy'], n.get('activation_pending',True))
        family = _reaction_family_scope(n)
        strata[key][family].append(node_id)
    def rank(node_id):
        n = session['nodes'][node_id]
        return (-n['progress'][1], -n['progress'][0].bit_count(),
                _constraint_deficit(n, limits, session['job']) + _progress_score(n),
                -n.get('endpoint_closure_ready', False),
                _bookkeeping_penalty(n, session['job']),
                -n.get('continuity', 0) if limits.get('strategy') in ('adaptive', 'goal_directed') else 0,
                -min(limits['min_photons'], n.get('photo_reactions', 0)),
                node_activation_rank(n), n['uphill'], n['depth'],
                n.get('prephoto_steps', 0) if limits['min_photons'] else 0, node_id)
    def fair_rank(node_id):
        hierarchy = (_adaptive_priority(session, node_id) if limits.get('strategy') in ('adaptive', 'goal_directed') else ())
        node = session['nodes'][node_id]
        distance = node['target_distance']
        # Do not let root/family fairness evict a nearly completed chemical
        # state before the goal-serving turn can see it. A spectator-only
        # exact local hit (distance zero) gets no such priority.
        completion_distance = distance if 0 < distance <= 0.25 else 1.0
        return (-node.get('endpoint_closure_ready', False), completion_distance,
                hierarchy[:3], rank(node_id), hierarchy[3:])
    selected_by_stratum, deferred, trace = [], [], []
    for stratum in sorted(strata):
        groups = strata[stratum]
        diversity_groups = 0
        for family, values in groups.items():
            buckets = defaultdict(list)
            for node_id in sorted(values, key=fair_rank):
                record = session['nodes'][node_id]
                if 'scheduling_signature' not in record:
                    if hasattr(session, 'disk_checkpoint'):
                        record = deepcopy(record)
                    record['scheduling_signature'] = _scheduling_signature(network,
                        {**record, 'provenance': _node_provenance(session, record)})
                    if hasattr(session, 'disk_checkpoint'):
                        session['nodes'][node_id] = record
                buckets[record['scheduling_signature']].append(node_id)
            diversity_groups += len(buckets)
            # All mapped variants remain stored and may fill later slots.
            groups[family] = [node_id for row in itertools.zip_longest(*buckets.values())
                              for node_id in row if node_id is not None]
        keys = sorted(groups, key=lambda f: (fair_rank(groups[f][0]), str(f)))
        # Beam and family width order the frontier; they do not drop a legal state.
        width = sum(len(values) for values in groups.values())
        local = []
        for row in itertools.zip_longest(*(groups[k] for k in keys)):
            for node_id in row:
                if node_id is None:
                    continue
                (local if len(local) < width else deferred).append(node_id)
        selected_by_stratum.append(local)
        kept = {session['nodes'][x]['last_family'] for x in local}
        trace.append({'stratum': list(stratum), 'families': len(keys), 'soft_beam': limits['beam'],
                      'actual_width': len(local), 'hard_cap': None,
                      'scheduling_groups': diversity_groups,
                      'mapped_candidate_states': sum(len(v) for v in groups.values()),
                      'queue_policy': 'round-robin order only; every legal candidate stays in the frontier',
                      'unrepresented_families': sorted({f[2] for f in keys}-kept)})
    # Giving each stratum slots is insufficient if its entire block queues
    # behind every dark/known-energy state. Interleave actual expansion too.
    selected = [node_id for row in itertools.zip_longest(*selected_by_stratum)
                for node_id in row if node_id is not None]
    return selected, deferred, trace


def _goal_event(edge):
    maps = edge.get('source_atom_maps', [])
    edits = [{'atoms': [maps[i] for i in edit['atoms']],
              'before': edit['before'], 'after': edit['after']}
             for edit in edge.get('physical_edits', [])]
    def atom_edits(name):
        return [{'map': edit['map'] if 'map' in edit else maps[edit['atom']],
                 'before': edit['before'], 'after': edit['after']}
                for edit in edge.get(name, [])]
    return {'rule': edge.get('rule_id'), 'kind': edge.get('event_kind'),
            'photons': edge.get('photons', 0), 'edits': edits,
            'charge_edits': atom_edits('charge_edits'),
            'radical_edits': atom_edits('radical_edits')}


def _goal_species(network, token):
    cache = getattr(network, '_goal_species_cache', None)
    if cache is None:
        cache = network._goal_species_cache = {}
    if token in cache:
        return cache[token]
    mol = _mol(network, token)
    descriptor = network.descriptor(token)
    with rdBase.BlockLogs():
        smiles = Chem.MolToSmiles(Chem.RemoveHs(mol), isomericSmiles=True)
    state = {'smiles': smiles, 'kind': descriptor.get('kind'),
             'term': descriptor.get('term'), 'spin': descriptor.get('spin'),
             'manifold': descriptor.get('manifold'),
             'site_maps': descriptor.get('site_maps', [])}
    if token.startswith('C|'):
        snapshot = descriptor['snapshot']
        state['open_ports'] = [
            {'anchor_map': port['anchor_map'], 'bond_order': port.get('bond_order'),
             'external_id': port.get('external_id')}
            for port in snapshot.get('open_ports', []) if port.get('status') == 'open']
        state['active_atom_maps'] = snapshot.get('active', [])
    cache[token] = state
    return state


def _goal_candidate(session, network, node_id):
    node = session['nodes'][node_id]
    events = [_goal_event(edge) for edge in _path(session, node_id)]
    last = events[-1] if events else {}
    return {'id': node_id, 'depth': node['depth'], 'photons': node['photons'],
            'oxygen_involved': node['participation']['oxygen'],
            'target_distance': node['target_distance'], 'last_rule': last.get('rule'),
            'last_kind': last.get('kind'), 'edits': last.get('edits', []),
            'last_charge_edits': last.get('charge_edits', []),
            'last_radical_edits': last.get('radical_edits', []),
            'events': events[:-1], 'species': [_goal_species(network, token) for token in node['tokens']]}


def _select_goal_branch(session, network, selected, deferred):
    ranked = selected+deferred
    pending = [x for x in session.get('goal_pending', ()) if x in ranked]
    if pending:
        session['goal_pending'] = pending[1:]
        return pending[0]
    if len(ranked) == 1:
        return ranked[0]

    last = session['expanded_ids'][-1] if session['expanded_ids'] else None
    fresh = [x for x in ranked if last is not None and session['nodes'][x]['parent'] == last]
    offered = fresh[:8]
    for node_id in ranked:
        if len(offered) == 16:
            break
        if node_id not in offered:
            offered.append(node_id)
    goal = {'target': session['job'].get('target'), 'conditions': session['job']['conditions'],
            **({'targets': session['job']['targets']} if session['job'].get('targets') else {}),
            'constraints': session['job']['constraints'], 'endpoint': session['job']['endpoint'],
            'min_photons': session['job']['search']['min_photons'],
            'feed': [{k: item[k] for k in ('role', 'smiles', 'oxygen_term', 'mapped_smiles')
                      if k in item} for item in session['ledger']]}
    candidates = [_goal_candidate(session, network, node_id) for node_id in offered]
    chosen = network._branch_selector(goal, candidates)
    if (not isinstance(chosen, list) or not chosen or len(chosen) > 4
            or any(not isinstance(x, str) or x not in offered for x in chosen)
            or len(set(chosen)) != len(chosen)):
        raise ValueError('Branch selector must return one to four distinct offered candidate IDs')
    session['goal_pending'] = chosen[1:]
    decision = {'goal_selection': True, 'expanded': session['expanded'],
                'offered': offered, 'chosen': chosen}
    details = getattr(network._branch_selector, 'selections', [])
    if details and isinstance(details[-1], dict):
        reasons = [{'id': item['id'], 'reason': item['reason'][:320]}
                   for item in details[-1].get('selected', [])
                   if isinstance(item, dict) and item.get('id') in chosen
                   and isinstance(item.get('reason'), str)]
        if reasons:
            decision['reasons'] = reasons
    session['history'].append(decision)
    return chosen[0]


def _reselect_saved(session, network, *, resumed=True):
    """An increased width reuses actual saved candidates, including old layers."""
    limits = session['job']['search']
    pool = list(dict.fromkeys(session['frontier'][session['cursor']:]
                              +session['next_candidates']+session['backlog']))
    expanded = set(session['expanded_ids'])
    eligible = [x for x in pool if x not in expanded
                and session['nodes'][x]['depth'] < limits['depth']]
    depth_deferred = [x for x in pool if x not in expanded
                      and session['nodes'][x]['depth'] >= limits['depth']]
    session['_priority_cache'] = {}
    session['_rank_cache'] = {}
    try:
        _reselect_ranked(session, network, limits, eligible, depth_deferred, resumed=resumed)
    finally:
        session.pop('_priority_cache', None)
        session.pop('_rank_cache', None)


def _reselect_ranked(session, network, limits, eligible, depth_deferred, *, resumed):
    selected, deferred, trace = _select(session, eligible, network, limits)
    if limits['strategy'] in ('adaptive', 'goal_directed') and selected:
        # Fair turns go to root/family/electronic channels, rather than
        # enumerating every shallow sibling before a local continuation.
        groups = defaultdict(list)
        for node_id in selected:
            groups[_adaptive_channel(session['nodes'][node_id])].append(node_id)
        channel = min(groups, key=lambda k: (_adaptive_priority(session, groups[k][0]),
            -session['nodes'][groups[k][0]].get('continuity', 0),
            session['nodes'][groups[k][0]]['target_distance'], k))
        chosen = groups[channel][0]
        # Light-driven questions expand the best saved candidate first, so an
        # absorbed state is not left behind a queue of dark branches.
        if _light_required(session['job']) and selected:
            chosen = min(selected, key=lambda node_id: _candidate_rank(session, node_id))
        elif session['job'].get('target') and session['expanded'] % 4:
            chosen = min(selected, key=lambda node_id: _candidate_rank(session, node_id))
        if limits['strategy'] == 'goal_directed' and session['expanded'] % 4:
            chosen = _select_goal_branch(session, network, selected, deferred)
        if limits['strategy'] == 'goal_directed':
            session['goal_pending'] = [x for x in session.get('goal_pending', ()) if x != chosen]
        deferred = [node_id for node_id in selected+deferred if node_id != chosen]
        selected = [chosen]
        session['adaptive_next_channel'] = channel
    session['frontier'], session['cursor'], session['next_candidates'] = selected, 0, []
    session['backlog'] = deferred+depth_deferred
    session['history'].append({'resume_reselection': resumed,
        'adaptive_reselection': limits['strategy'] in ('adaptive', 'goal_directed'),
        'strata': trace, 'saved_eligible_states': len(eligible), 'kept': len(selected)})


def _charge_separation(network, tokens):
    from .chemical_state import _co_encoding
    cache = getattr(network, '_charge_score_cache', None)
    if cache is None:
        cache = network._charge_score_cache = {}
    absolute, total = 0, 0
    for token in tokens:
        if token not in cache:
            mol = _mol(network, token)
            charge = sum(a.GetFormalCharge() for a in mol.GetAtoms() if a.GetAtomicNum())
            magnitude = sum(abs(a.GetFormalCharge()) for a in mol.GetAtoms() if a.GetAtomicNum())
            real = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum()]
            if _co_encoding(mol, real):
                magnitude = 0
            cache[token] = magnitude, charge
        magnitude, charge = cache[token]
        absolute += magnitude
        total += charge
    return max(0, absolute - abs(total))


def _target_distance(network, state, target):
    if not target:
        return 0.0
    complete = 'smiles' in target
    raw = target.get('smiles', target.get('smarts'))
    key = (complete, raw)
    cache = getattr(network, '_target_pattern_cache', None)
    if cache is None:
        cache = network._target_pattern_cache = {}
    if key not in cache:
        query = Chem.RemoveHs(parse_molecule(raw)) if complete else Chem.MolFromSmarts(raw)
        variants = [(tuple(range(query.GetNumAtoms())), 0)]
        # Missing terminal atoms are a ranking penalty, never a generated intermediate.
        if query.GetNumAtoms() <= 16:
            from itertools import combinations
            terminals = [a.GetIdx() for a in query.GetAtoms() if a.GetDegree() == 1]
            for count in (1, 2):
                for removed in combinations(terminals, count):
                    kept = tuple(i for i in range(query.GetNumAtoms()) if i not in removed)
                    if kept:
                        variants.append((kept, 4 * count))
        patterns = []
        for kept, penalty in variants:
            relaxed = Chem.RWMol()
            positions = {old: new for new, old in enumerate(kept)}
            for i in kept:
                atom = query.GetAtomWithIdx(i)
                relaxed.AddAtom(Chem.AtomFromSmarts('[#%d]' % atom.GetAtomicNum())
                                if atom.GetAtomicNum() else Chem.AtomFromSmarts('*'))
            for bond in query.GetBonds():
                x, y = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                if x in positions and y in positions:
                    relaxed.AddBond(positions[x], positions[y], Chem.BondType.UNSPECIFIED)
            patterns.append((kept, positions, penalty, relaxed.GetMol()))
        cache[key] = query, patterns
    query, patterns = cache[key]
    if query.GetNumAtoms() > 16:
        return 0.0
    best = float(query.GetNumAtoms() + query.GetNumBonds() + 8)
    molecules = []
    for token in state:
        if target.get('scope') == 'polymer_fragment':
            descriptor = network.descriptor(token)
            if not token.startswith('C|') or not descriptor.get('snapshot', descriptor.get('context', {})).get('open_ports'):
                continue
        molecules.append((Chem.RemoveHs(_mol(network, token), sanitize=False), 0 if _ordinary(network, token) else 1))
    for kept, positions, penalty, relaxed in patterns:
        if penalty - 5 >= best:
            continue
        for mol, electronic_penalty in molecules:
            for match in mol.GetSubstructMatches(relaxed, uniquify=False, maxMatches=128):
                score = float(penalty + electronic_penalty)
                protonation_only = penalty == 0 and electronic_penalty == 0
                hetero_charge_differences = 0
                charged_oxo_completion = False
                for bond in query.GetBonds():
                    x, y = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                    if x not in positions or y not in positions:
                        continue
                    actual = mol.GetBondBetweenAtoms(match[positions[x]], match[positions[y]])
                    desired = bond.GetBondTypeAsDouble()
                    if desired:
                        protonation_only &= actual.GetBondTypeAsDouble() == desired
                        score += 2 * abs(actual.GetBondTypeAsDouble() - desired)
                for i in kept:
                    atom = query.GetAtomWithIdx(i)
                    actual = mol.GetAtomWithIdx(match[positions[i]])
                    charge_difference = abs(actual.GetFormalCharge() - atom.GetFormalCharge())
                    score += charge_difference
                    if complete:
                        score += abs(actual.GetNumRadicalElectrons() - atom.GetNumRadicalElectrons())
                    if charge_difference:
                        protonation_only &= actual.GetSymbol() in ('N', 'O', 'S') and charge_difference == 1
                        hetero_charge_differences += 1
                        charged_oxo_completion |= (actual.GetSymbol() == 'O' and
                            actual.GetFormalCharge() == 1 and atom.GetFormalCharge() == 0 and
                            actual.GetTotalNumHs() > 0 and
                            any(b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(actual).GetSymbol() == 'C' for b in actual.GetBonds()) and
                            any(b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(atom).GetSymbol() == 'C' for b in atom.GetBonds()))
                    elif not complete and not atom.Match(actual):
                        protonation_only = False
                    if not complete:
                        score += not atom.Match(actual) and actual.GetFormalCharge() == atom.GetFormalCharge()
                    allowed = atom.GetDegree()
                    if not complete:
                        valence = {6: 4, 7: 3 + atom.GetFormalCharge(), 8: 2 + atom.GetFormalCharge(), 14: 4, 16: 6}.get(atom.GetAtomicNum())
                        if valence is not None:
                            used = sum(b.GetBondTypeAsDouble() for b in atom.GetBonds())
                            allowed += max(0, valence - used - atom.GetNumExplicitHs())
                    excess_neighbors = max(0, actual.GetDegree() - allowed)
                    protonation_only &= excess_neighbors == 0
                    score += excess_neighbors
                # One-step radical release: use the existing beta topology as
                # a goal-distance hint, including when its support needs a real
                # window expansion. This does not emit a reaction or seed any
                # intermediate. All events still pass normal rule validation.
                if complete and penalty == 0 and electronic_penalty == 0:
                    missing_pi = []
                    compatible = True
                    for qb in query.GetBonds():
                        qa, qz = qb.GetBeginAtomIdx(), qb.GetEndAtomIdx()
                        ab = mol.GetBondBetweenAtoms(match[qa], match[qz])
                        if ab.GetBondTypeAsDouble() != qb.GetBondTypeAsDouble():
                            if ab.GetBondTypeAsDouble() == 1 and qb.GetBondTypeAsDouble() == 2:
                                missing_pi.append((qa, qz))
                            else:
                                compatible = False
                    if compatible and len(missing_pi) == 1:
                        for r, b in (missing_pi[0], missing_pi[0][::-1]):
                            external = [a for a in mol.GetAtomWithIdx(match[b]).GetNeighbors()
                                        if a.GetIdx() not in match]
                            if (len(external) != 1 or not external[0].GetAtomicNum() or
                                mol.GetBondBetweenAtoms(match[b], external[0].GetIdx()).GetBondTypeAsDouble() != 1):
                                continue
                            if all(
                                mol.GetAtomWithIdx(match[i]).GetFormalCharge() == qa.GetFormalCharge() and
                                mol.GetAtomWithIdx(match[i]).GetNumRadicalElectrons() == qa.GetNumRadicalElectrons() + (i == r) and
                                mol.GetAtomWithIdx(match[i]).GetDegree() == qa.GetDegree() + (i == b) and
                                mol.GetAtomWithIdx(match[i]).GetTotalNumHs() == qa.GetTotalNumHs()
                                for i, qa in enumerate(query.GetAtoms())):
                                score = min(score, 0.25)
                # Carbonyl heavy topology already correct, with only its oxo
                # protonation mismatch: finish that state assignment
                # before generating more activated precursors. Not a pKa.
                if protonation_only and hetero_charge_differences == 1 and charged_oxo_completion:
                    score = min(score, 0.125)
                nearby = set(match)
                nearby.update(n.GetIdx() for i in match for n in mol.GetAtomWithIdx(i).GetNeighbors())
                activated = False
                activated_tetra = False
                activated_leaving = False
                for i in nearby:
                    atom = mol.GetAtomWithIdx(i)
                    if atom.GetSymbol() == 'O' and atom.GetFormalCharge() == 1:
                        activated |= any(b.GetBondTypeAsDouble() == 2 and b.GetOtherAtom(atom).GetSymbol() == 'C'
                                         for b in atom.GetBonds())
                    if atom.GetSymbol() == 'C' and all(b.GetBondTypeAsDouble() == 1 for b in atom.GetBonds()):
                        hetero = [n for n in atom.GetNeighbors() if n.GetSymbol() in ('O', 'N', 'S')]
                        activated_tetra |= len(hetero) >= 3 and any(n.GetFormalCharge() == 1 for n in hetero)
                        activated |= activated_tetra
                        # A departing heteroatom may be absent from a carbonyl
                        # product query: its matched acyl center is still relevant.
                        carbonyl_goal = any(b.GetBondTypeAsDouble() == 2 and
                            {b.GetBeginAtom().GetSymbol(), b.GetEndAtom().GetSymbol()} == {'C', 'O'}
                            for b in query.GetBonds())
                        activated_leaving |= len(hetero) >= 3 and any(
                            (n.GetIdx() in match or carbonyl_goal and atom.GetIdx() in match) and
                            n.GetFormalCharge() == 1 and (n.GetSymbol() == 'N' or n.GetDegree() >= 2)
                            for n in hetero)
                # Soft local activation preference, not energy or a required intermediate.
                if score >= 0.25 and (activated or activated_leaving):
                    score = max(0.25 if activated_leaving else 0.5,
                                score - (3.0 if activated_tetra else 2.0 if activated else 0.0) - (3.0 if activated_leaving else 0.0))
                best = min(best, score)
    return best


def _note_goal(seen, edge, specs, selector):
    """Remember formed products. A later step may use one up and it still counts."""
    if not specs:
        return seen
    products = _new_products(edge)
    for index, spec in enumerate(specs):
        if spec.get('mode') == 'formed' and any(
                selector.matches(token, spec) and selector.matches_new(token, spec, edge)
                for token in products):
            seen |= 1 << index
    return seen


def _state_target_distance(network, state, job, seen=0):
    """Distance to the goal. One target is unchanged. Several targets all count.

    A formed product that has already appeared adds nothing more, so using it
    up does not push the search away from the products that must remain.
    """
    specs = job.get('targets')
    if not specs:
        return _target_distance(network, state, job.get('target'))
    total = 0.0
    for index, spec in enumerate(specs):
        if spec.get('mode') == 'formed' and seen & (1 << index):
            continue
        total += _target_distance(network, state, spec)
    return total


def _goal_present(network, tokens, job, selector):
    """Whether the current mixture holds the products the endpoint is waiting on."""
    if job.get('targets'):
        finals = [spec for spec in job['targets'] if spec.get('mode') != 'formed']
        goals = finals or job['targets']
        return all(any(selector.matches(token, spec) for token in tokens) for spec in goals)
    if job.get('target'):
        return any(selector.matches(token, job['target']) for token in tokens)
    return True


def _initial_session(job, network):
    start, ledger = _source_roles(job, network)
    inventory = _inventory(network, start)
    if any(count != 1 or not key[2] for key, count in inventory.items()):
        raise ValueError('Initial atoms must have globally unique positive identities')
    provenance = {str(m): {'source_id': item['source_id'], 'role': item['role']}
                  for item in ledger for m in item['atom_maps']}
    provenance = _grow_provenance(network, start, provenance)
    root = {'tokens': list(start), 'parent': None, 'event': None, 'depth': 0,
            'photons': 0, 'progress': [0, 0], 'expansions': 0,
            'participation': {'oxygen': False, 'ionic': False},
            'root': 'start', 'photo_family': 'none', 'last_family': 'start', 'last_kind': 'start',
            'unknown_energy': False, 'uphill': 0.0,
            'target_distance': _state_target_distance(network, start, job),
            'endpoint_distance': _endpoint_distance(network, start, job),
            'endpoint_local_hit': _endpoint_local_hit(network, start, job),
            'focus_maps': [], 'continuity': 0, 'electronic_phase': _electronic_phase(network, start)}
    windows = _opening_focus(job, inventory)
    if windows:
        root['focus_windows'] = windows
    root_id = _node_key(network, root)
    root['chemical_state_id'] = _digest(sorted((_fingerprint(network, t) for t in start), key=str))
    pairs = job.get('ion_pairs', [])
    pair_state = _pair_annotations(network, start, pairs, strict=True)
    return {'version': VERSION, 'job': job, 'root_id': root_id,
        'start': list(start), 'ledger': ledger, 'initial_ion_pairs': pair_state,
        'atom_provenance': provenance, 'adaptive_counts': {},
        'adaptive_root_counts': {}, 'adaptive_state_counts': {},
        'adaptive_discovery': {prefix+key: i for i, (prefix, key) in enumerate(
            zip(('root:', 'state:', 'family:'), _adaptive_keys(root)))},
        'nodes': {root_id: root}, 'state_groups': {root['chemical_state_id']: [root_id]},
        'events': {}, 'transitions': [],
        'frontier': [root_id], 'cursor': 0, 'next_candidates': [], 'backlog': [],
        'expanded_ids': [], 'expanded': 0, 'history': [], 'paths': [], 'path_keys': [],
        'path_storage_trace': [],
        'stop_reason': 'running', 'source_sha256': source_manifest(),
        'input_sha256': _digest({k: v for k, v in job.items() if k != 'search'}),
        'search_sha256': _digest(job['search']),
        'runtime': {'python': platform.python_version(), 'rdkit': rdBase.rdkitVersion},
        'descriptors': deepcopy(network.descriptors), 'work': None}


def _grow_provenance(network, state, previous):
    result = previous if getattr(previous, '_disk_mapping', False) else dict(previous)
    for token in state:
        if not token.startswith('C|'):
            continue
        descriptor = network.descriptor(token)
        snapshot = descriptor.get('snapshot', descriptor.get('context', {}))
        metadata = snapshot.get('metadata', {})
        namespace_sources = defaultdict(set)
        def collect_sources(meta, namespace=None):
            namespace = meta.get('map_namespace', namespace)
            if namespace and meta.get('source_id'):
                namespace_sources[namespace].add(meta['source_id'])
            for entry in meta.get('merged_sources', ()):
                collect_sources(entry['metadata'], entry['namespace'])
        collect_sources(metadata)
        for node in snapshot.get('nodes', []):
            key, attrs = str(node['map']), node['attrs']
            origin = attrs.get('polymer_origin')
            if origin is not None:
                if key not in result:
                    sources = sorted(namespace_sources.get(origin.get('namespace'), ()))
                    if not sources and metadata.get('source_id'):
                        sources = [metadata['source_id']]
                    if not sources:
                        raise ValueError('New polymer atom has no resolvable original material source')
                    result[key] = {'role': 'polymer', 'source_id': sources[0] if len(sources) == 1
                                   else origin['namespace']}
                    if len(sources) > 1:
                        result[key]['source_ids'] = sources
                old = result[key].get('polymer_origin')
                if old is not None and old != origin:
                    raise ValueError('One global atom mapping aliases different polymer instances')
                if old is None:
                    result[key] = {**result[key], 'polymer_origin': deepcopy(origin)}
            elif key not in result:
                raise ValueError('New materialized atom lacks a supplied-material provenance')
    return result


def _pair_annotations(network, state, pairs, strict=False):
    if not pairs:
        return []
    components, owners = [], {}
    for token in state:
        mol = _mol(network, token)
        for fragment in Chem.GetMolFrags(mol, asMols=False):
            atoms = [mol.GetAtomWithIdx(i) for i in fragment
                     if mol.GetAtomWithIdx(i).GetSymbol() != '*']
            maps = sorted(a.GetAtomMapNum() for a in atoms)
            component = {'atom_maps': maps,
                         'net_charge': sum(a.GetFormalCharge() for a in atoms)}
            index = len(components)
            components.append(component)
            for mapping in maps:
                if mapping in owners:
                    raise ValueError('Ion-pair material contains duplicate atom identities')
                owners[mapping] = index
    results = []
    for raw in pairs:
        pair = raw.get('anchors') if isinstance(raw, dict) else raw
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ValueError('An ion-pair annotation needs two mapped anchors')
        reason = None
        if any(a not in owners for a in pair):
            reason = 'anchor absent from the current material'
        elif owners[pair[0]] == owners[pair[1]]:
            reason = 'anchors now belong to one connected component'
        elif components[owners[pair[0]]]['net_charge'] * components[owners[pair[1]]]['net_charge'] >= 0:
            reason = 'current components do not have opposite nonzero charges'
        if reason:
            if strict:
                raise ValueError('Invalid initial ion pair: '+reason)
            results.append({'anchors': list(pair), 'status': 'released_or_changed', 'reason': reason})
        else:
            results.append({'anchors': list(pair), 'status': 'associated_annotation',
                'components': [components[owners[a]] for a in pair],
                'binding_energy': None, 'covalent_bond_created': False,
                'scope': 'current real materialized components; no association energy inferred'})
    return results


def _defer_sigint():
    """Hold SIGINT until the caller finishes a checkpoint replace."""
    if threading.current_thread() is not threading.main_thread():
        return None
    state = {'hit': False}
    try:
        state['previous'] = signal.getsignal(signal.SIGINT)
        def handler(signum, frame):
            state['hit'] = True
        signal.signal(signal.SIGINT, handler)
    except (ValueError, OSError):
        return None
    return state


def _restore_sigint(state):
    if not state:
        return
    try:
        signal.signal(signal.SIGINT, state['previous'])
    except (ValueError, OSError):
        state = None
    if state and state.get('hit'):
        raise KeyboardInterrupt


def _atomic_write(output, write):
    """Replace output only after write() finishes. A SIGINT during the write is deferred."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_suffix(output.suffix+'.tmp')
    state = _defer_sigint()
    committed = False
    try:
        with temp.open('wb') as raw:
            write(raw)
            raw.flush()
            os.fsync(raw.fileno())
        deadline = time.monotonic()+2
        while True:
            try:
                os.replace(temp, output)
                committed = True
                break
            except PermissionError as error:
                if getattr(error, 'winerror', None) not in (5, 32, 33) or time.monotonic() >= deadline:
                    raise
                time.sleep(0.05)
    except BaseException:
        if not committed:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass
        raise
    finally:
        _restore_sigint(state)


def _checkpoint_if_due(session, network, path, due, interval=60):
    """Full checkpoints are for crash and stop recovery, not every reactant batch."""
    if path is None:
        return
    now = time.monotonic()
    if now - due['at'] < interval:
        return
    _write_checkpoint(session, network, path)
    due['at'] = now


def _write_checkpoint(session, network, path):
    if hasattr(session, 'disk_checkpoint'):
        session.disk_checkpoint('explicit_checkpoint')
        return
    if session['source_sha256'] != source_manifest():
        raise ValueError('Code/rule sources changed during execution; refusing a mixed-version checkpoint')
    needed = {t for n in session['nodes'].values() for t in n['tokens']}
    needed.update(t for e in session['events'].values()
                  for t in e['reactant_tokens']+e['product_tokens'])
    todo = list(needed)
    while todo:
        token = todo.pop()
        descriptor = network.descriptors.get(token, {})
        parents = [descriptor.get('parent_token'),
                   descriptor.get('electronic', {}).get('parent_token')]
        for parent in parents:
            if parent in network.descriptors and parent not in needed:
                needed.add(parent)
                todo.append(parent)
    # Descriptors are immutable registered snapshots. Do not duplicate every
    # rejected proposal or retain three complete copies of the same registry.
    session['descriptors'] = {t: network.descriptors[t] for t in sorted(needed)
                              if t in network.descriptors}
    backend = getattr(network, 'network', network)
    session['generation_trace'] = list(getattr(backend, 'generation_trace', []))
    session['deferred'] = list(getattr(backend, 'deferred', []))
    if getattr(network, 'deferred', None) is not getattr(backend, 'deferred', None):
        session['context_deferred'] = list(getattr(network, 'deferred', []))
    if hasattr(network, 'export_runtime_state'):
        session['network_runtime_state'] = network.export_runtime_state()
    if path is None:
        return
    output = Path(path)
    payload = pack_checkpoint(session, pool=_content_pool(network))
    # Stream the large state table instead of materializing JSON str, UTF-8
    # bytes and compressed bytes concurrently (three large temporary copies).
    def dump(raw):
        class _LeaveOpen:
            """File object whose close does not close the caller's buffer."""
            def __init__(self, binary):
                self.binary = binary
            def write(self, data):
                return self.binary.write(data)
            def flush(self):
                return self.binary.flush()
            def close(self):
                return None

        binary = gzip.GzipFile(filename='', fileobj=_LeaveOpen(raw), mode='wb', mtime=0) if output.suffix == '.gz' else raw
        stream = io.TextIOWrapper(binary, encoding='utf-8', write_through=True)
        try:
            json.dump(payload, stream, ensure_ascii=False, separators=(',', ':'))
            stream.flush()
        finally:
            # The caller still owns and flushes the binary file.
            stream.detach()
            if binary is not raw:
                binary.close()
    _atomic_write(output, dump)


def _restore(checkpoint):
    if isinstance(checkpoint, dict):
        return unpack_checkpoint(deepcopy(checkpoint))
    path = Path(checkpoint)
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as stream:
        return unpack_checkpoint(json.load(stream))


def _path_count(session, network):
    acceptor = getattr(network, '_path_acceptor', None)
    minimum = session['job']['search'].get('min_photons', 0)
    eligible = [p for p in session['paths'] if p['target_dependency']['photons'] >= minimum]
    if acceptor is None:
        return len(eligible)
    cache = getattr(network, '_path_stop_cache', None)
    if cache is None:
        cache = network._path_stop_cache = {}
    count = 0
    for path in eligible:
        key = (path['node_id'], path['target_token'],
               tuple(path['target_dependency']['target_atom_maps']),
               tuple(path['target_dependency']['event_indices']))
        if key not in cache:
            cache[key] = bool(acceptor(path, network, session))
        count += cache[key]
    return count


def _protonation_compatible(network, token, spec):
    """Same heavy structure, with only N/O/S protonation left to assign.

    A bound ether is not an alcohol awaiting deprotonation. Respect explicit
    SMARTS H counts when checking heavy degree; GetNumExplicitHs alone does
    not expose SMARTS AtomHCount predicates. This is queue eligibility only.
    """
    cache = getattr(network, '_endpoint_protonation_cache', None)
    if cache is None:
        cache = network._endpoint_protonation_cache = {}
    key = (token, _json(spec))
    if key in cache:
        return cache[key]
    selector = getattr(network, '_endpoint_selector', None)
    if selector is None:
        selector = network._endpoint_selector = Selector(network)
    if selector.matches(token, spec):
        cache[key] = True
        return True
    result = False
    mol = Chem.RemoveHs(_mol(network, token), sanitize=False)
    descriptor = network.descriptor(token)
    ports = descriptor.get('context', descriptor.get('snapshot', {})).get('open_ports', [])
    if (not _ordinary(network, token) or
            spec['scope'] == 'molecule' and (ports or any(a.GetAtomicNum() == 0 for a in mol.GetAtoms())) or
            spec['scope'] == 'polymer_fragment' and not in_polymer_fragment(network, token, mol, ports)):
        cache[key] = False
        return False
    query = Chem.MolFromSmarts(spec['smarts']) if 'smarts' in spec else Chem.RemoveHs(parse_molecule(spec['smiles']))
    relaxed = Chem.RWMol()
    for atom in query.GetAtoms():
        relaxed.AddAtom(Chem.AtomFromSmarts('[#%d]' % atom.GetAtomicNum()))
    for b in query.GetBonds():
        relaxed.AddBond(b.GetBeginAtomIdx(), b.GetEndAtomIdx(), b.GetBondType())
    for match in mol.GetSubstructMatches(relaxed.GetMol(), uniquify=False, maxMatches=128):
        if any(mol.GetAtomWithIdx(i).GetAtomicNum() == 0 for i in match):
            continue
        if spec['scope'] == 'molecule' and len(match) != mol.GetNumAtoms():
            continue
        valid = True
        for q, i in zip(query.GetAtoms(), match):
            a = mol.GetAtomWithIdx(i)
            if q.GetAtomicNum() not in (7, 8, 16):
                valid &= q.Match(a)
                continue
            if 'AtomOr' in q.DescribeQuery() or '$(' in q.GetSmarts():
                valid = False
                break
            hcounts = re.findall(r'AtomHCount (\d+) = val', q.DescribeQuery())
            h = int(hcounts[0]) if hcounts else q.GetNumExplicitHs()
            valence = {7: 3, 8: 2, 16: 2}[q.GetAtomicNum()] + q.GetFormalCharge()
            used = sum(b.GetBondTypeAsDouble() for b in q.GetBonds())
            allowed = q.GetDegree() + max(0, valence - used - h)
            valid &= (a.GetDegree() <= allowed and
                      a.GetIsAromatic() == q.GetIsAromatic() and
                      abs(a.GetFormalCharge() - q.GetFormalCharge()) <= 1)
        if valid:
            result = True
            break
    cache[key] = bool(result)
    return bool(result)


def _endpoint_status(network, state, job, *, steps=(), initial=(), dependency_indices=None):
    """Explicit endpoint predicates, separate from a local target occurrence.

    Product selectors apply to changed mapped motifs, not spectator products.
    Catalysts can exchange protons/solvent identity; participation and final
    species count are reported separately. No neutrality or H3O+ assumption.
    """
    ep = job.get('endpoint', {'level': 'local'})
    selector = getattr(network, '_endpoint_selector', None)
    if selector is None:
        selector = network._endpoint_selector = Selector(network)
    counts = Counter(state)
    touched = set()
    for edge in steps:
        if edge.get('physical_event') is False or edge.get('event_kind') in (
                'context_expansion', 'photon_absorption', 'electronic_transition',
                'fragment_separation', 'energy_transfer'):
            continue
        maps = edge.get('source_atom_maps', [])
        touched.update(maps[i] for edit in edge.get('physical_edits', []) for i in edit['atoms'])
    def amount(spec, *, changed=False):
        result = 0
        for token, count in counts.items():
            if not selector.matches(token, spec):
                continue
            if changed and not any(set(m) & touched for m in matched_atom_sets(network, token, spec)):
                continue
            result += count
        return result
    products = [{'selector': spec, 'count': amount(spec, changed=bool(steps)),
                 'required': spec.get('count', 1)} for spec in ep.get('product_states', [])]
    forbidden = [{'selector': spec, 'count': amount(spec, changed=bool(steps))}
                 for spec in ep.get('forbidden_product_states', [])]
    catalysts = []
    for spec in ep.get('catalysts', []):
        active = False
        relevant_active = False
        for index, edge in enumerate(steps):
            if edge.get('physical_event') is False or edge.get('event_kind') in (
                    'context_expansion', 'photon_absorption', 'electronic_transition',
                    'fragment_separation', 'energy_transfer'):
                continue
            maps = edge.get('source_atom_maps', [])
            edits = {maps[i] for edit in edge.get('physical_edits', []) for i in edit['atoms']}
            for token in edge['reactant_tokens']:
                if selector.matches(token, spec) and any(set(m) & edits for m in matched_atom_sets(network, token, spec)):
                    active = True
                    if dependency_indices is None or index in dependency_indices:
                        relevant_active = True
        present = amount(spec)
        supplied = sum(v for t, v in Counter(initial).items() if selector.matches(t, spec))
        needed = max(spec.get('count', 1), supplied)
        status = ('spectator' if not active else 'off_target_dependency' if not relevant_active else
                  'regenerated' if present >= needed else 'not_regenerated')
        catalysts.append({'selector': spec, 'participated': active, 'on_target_dependency': relevant_active, 'present_count': present,
                          'required_count': needed, 'supplied_count': supplied, 'status': status})
    deficit = sum(max(0, x['required'] - x['count']) for x in products) + sum(x['count'] for x in forbidden)
    product_complete = deficit == 0
    product_skeletons_complete = all(
        sum(count for token, count in counts.items() if _protonation_compatible(network, token, x['selector'])
            and (not steps or any(set(m) & touched for m in matched_atom_sets(network, token,
                 {'smarts': '[#7,#8,#16]', 'scope': 'fragment'})))) >= x['required']
        for x in products)
    cycle_complete = bool(catalysts) and all(x['status'] == 'regenerated' and x['supplied_count'] for x in catalysts)
    settling = (pending_acid_base_pairs(_mol(network,t) for t in counts if _ordinary(network,t))
                if job.get('conditions',{}).get('acid_base_reference') == 'aqueous_qualitative' else [])
    complete = (ep['level'] == 'local' or
                product_complete and not settling and (ep['level'] != 'cycle' or cycle_complete))
    return {'requested_level': ep['level'], 'product_states_complete': product_complete,
            'product_skeletons_complete': product_skeletons_complete,
            'acid_base_reference': job.get('conditions',{}).get('acid_base_reference','none'),
            'acid_base_relaxation_pending': settling,
            'cycle_complete': cycle_complete, 'complete': bool(complete),
            'product_states': products, 'forbidden_product_states': forbidden,
            'catalysts': catalysts, 'scope': 'explicit mapped product predicates and catalyst species balance; not PES validation'}


def _endpoint_local_hit(network, state, job):
    if job.get('endpoint', {}).get('level', 'local') == 'local' or not (job.get('target') or job.get('targets')):
        return False
    selector = getattr(network, '_endpoint_selector', None)
    if selector is None:
        selector = network._endpoint_selector = Selector(network)
    if not job.get('targets'):
        return any(selector.matches(t, job['target']) for t in state)
    finals = [spec for spec in job['targets'] if spec.get('mode') != 'formed']
    return bool(finals) and all(any(selector.matches(token, spec) for token in state) for spec in finals)


def _endpoint_distance(network, state, job):
    ep = job.get('endpoint', {})
    if ep.get('level', 'local') == 'local':
        return 0
    selector = getattr(network, '_endpoint_selector', None)
    if selector is None:
        selector = network._endpoint_selector = Selector(network)
    counts = Counter(state)
    # Do not penalize necessary protonated precursors before a local hit.
    if (job.get('target') or job.get('targets')) and not _goal_present(network, counts, job, selector):
        return 0
    def count(spec):
        return sum(v for t, v in counts.items() if selector.matches(t, spec))
    # Endpoint distance guides search only; no inferred pKa, energy or rate.
    return (sum(max(0, spec.get('count', 1) - count(spec)) for spec in ep.get('product_states', [])) +
            sum(count(spec) for spec in ep.get('forbidden_product_states', [])) +
            (sum(max(0, spec.get('count', 1) - count(spec)) for spec in ep.get('catalysts', []))
             if ep.get('level') == 'cycle' else 0))


def _trace(session, **info):
    session['path_storage_trace'].append(info)


def _resolve_dependency(dependency, steps, target):
    """A motif already present before every recorded event is not a new product.

    An empty feature slice means no event wrote the matched atoms. A later
    reaction can still mint a new polymer token that carries the old end
    group; that carry-over is not a hit.
    """
    if not steps or dependency.get('event_indices'):
        return dependency, None
    return None, 'carried from initial state'


def _admit_target(session, node_id, selector, network, target, steps, record):
    """Gates for one newly proposed target. Rejections are traced. Passing slices are returned."""
    job = session['job']
    final = _replay(session['start'], steps, target, selector)
    if final is None:
        _trace(session, reason='replay failed', node_id=node_id, target_token=target)
        return []
    analyses = analyze_target_dependencies(network, steps, target, job['target'])
    if not analyses:
        _trace(session, reason='target has no mapped atoms', node_id=node_id, target_token=target)
        return []
    if job['constraints']['scope'] == 'target_dependency':
        pending_queries = [{'selector': spec, 'pending_reasons': query_pending_reasons(spec)}
            for spec in job['constraints']['via']+job['constraints']['ordered']
            if query_pending_reasons(spec)]
        if pending_queries:
            _trace(session, reason='intermediate dependency query pending',
                   queries=pending_queries, target=target)
            return []
    accepted = []
    for dependency in analyses:
        if (dependency.get('status') == 'pending' and
                job['constraints']['scope'] == 'target_dependency' and
                (job['constraints']['via'] or job['constraints']['ordered'])):
            _trace(session, reason='target dependency analysis pending',
                   target=target, pending=dependency.get('pending_reasons', []))
            continue
        dependency, reason = _resolve_dependency(dependency, steps, target)
        if reason:
            _trace(session, reason=reason, node_id=node_id, target_token=target)
            continue
        if not _constraints_satisfied(steps, dependency, job['constraints'], selector, network,
                                      target_token=target, target_spec=job['target']):
            _trace(session, reason='constraints not satisfied', node_id=node_id, target_token=target)
            continue
        endpoint = _endpoint_status(network, final.elements(), job, steps=steps, initial=session['start'],
                                    dependency_indices=dependency['event_indices'])
        if job.get('endpoint', {}).get('level') == 'cycle':
            missing_activity = sum(not x['on_target_dependency'] for x in endpoint['catalysts'])
            if not missing_activity and endpoint['product_skeletons_complete']:
                record['endpoint_closure_ready'] = True
            record['endpoint_distance'] = min(record.get('endpoint_distance', _endpoint_distance(network, record['tokens'], job)),
                _endpoint_distance(network, record['tokens'], job) + 2*missing_activity)
        if not endpoint['complete']:
            _trace(session, reason='local hit; endpoint incomplete',
                   node_id=node_id, target_token=target, endpoint=endpoint)
            continue
        accepted.append((dependency, final, endpoint))
    return accepted


def _union_constraints_satisfied(steps, matches, constraints, selector, network):
    """Via and ordered checks against the union of the target dependency slices."""
    if not constraints['via'] and not constraints['ordered']:
        return True
    if constraints.get('scope') != 'target_dependency':
        return evaluate_constraint_history(network, steps, constraints, selector)['satisfied']
    reports = [evaluate_constraint_history(network, steps, constraints, selector,
                    analysis=match['dependency'], target_token=match['token'], target_spec=match['spec'])
               for match in matches]
    if any(report['satisfied'] and not report['pending_reasons'] for report in reports):
        return True
    if any(report['pending_reasons'] for report in reports):
        return False
    mask = 0
    ordered = 0
    for report in reports:
        mask |= report['progress'][0]
        ordered = max(ordered, report['progress'][1])
    return mask == (1 << len(constraints['via'])) - 1 and ordered >= len(constraints['ordered'])


def _store_admitted_path(session, node_id, network, target, steps, indices, dependency, final, endpoint,
                         target_matches=None):
    job = session['job']
    record = session['nodes'][node_id]
    provenance = _node_provenance(session, record)
    participations = [_participation(e, network, provenance) for e in steps]
    photons = sum(e.get('photons', 0) for e in steps)
    oxygen = any(p['oxygen'] for p in participations)
    ionic = any(p['ionic'] for p in participations)
    dependent_steps = [steps[i] for i in dependency['event_indices']]
    dependent_participation = [participations[i] for i in dependency['event_indices']]
    dependency_oxygen = any(p['oxygen'] for p in dependent_participation)
    dependency_ionic = any(p['ionic'] for p in dependent_participation)
    category = [dependency['photons'], dependency_oxygen, dependency_ionic]
    # Keep one fully mapped representative of equivalent ordinary-H
    # choices; isotope/source differences and all actual maps remain in
    # that representative. Do not let such copies fill a mechanism quota.
    def center(edge):
        maps = edge.get('source_atom_maps', [])
        real = {a.GetAtomMapNum(): a for t in edge['reactant_tokens']
                for a in _mol(network, t).GetAtoms() if a.GetAtomicNum()}
        touched = {maps[i] for edit in edge.get('physical_edits', []) for i in edit['atoms'] if maps[i]}
        return sorted((m if real[m].GetSymbol() != 'H' else
                       ('H', real[m].GetIsotope(), provenance.get(str(m), {}).get('source_id'))
                       for m in touched), key=str)
    target_heavy = dependency['target_atom_maps']
    mechanism = [(e['family'], e.get('rule_id')) for e in dependent_steps
                 if e.get('event_kind') not in ('context_expansion', OXYGEN_SUPPLY)]
    signature = _digest([category, target_heavy, mechanism, [center(e) for e in dependent_steps]])
    def route_mechanism(path):
        return [(path['steps'][i]['family'], path['steps'][i].get('rule_id'))
                for i in path['target_dependency']['event_indices']
                if path['steps'][i].get('event_kind') not in ('context_expansion', OXYGEN_SUPPLY)]
    # Search keeps the first copy of a route. A submitted chain keeps the latest
    # mixture that still meets the goal, including a step after the product appeared.
    extending = bool(session.get('keep_goal_extension'))
    if extending and len(session['paths']) == len(session['path_keys']):
        kept = [(path, key) for path, key in zip(session['paths'], session['path_keys'])
                if key != signature and route_mechanism(path) != mechanism]
        session['paths'] = [path for path, _ in kept]
        session['path_keys'] = [key for _, key in kept]
    elif signature in session['path_keys']:
        _trace(session, reason='duplicate mechanism signature', node_id=node_id, target_token=target)
        return
    if _light_required(job) and not _has_photon_absorption(steps):
        _trace(session, reason='light-driven question requires a photon absorption step',
               node_id=node_id, target_token=target)
        return
    if _photo_oxidation(job) and not any(_step_consumes_dioxygen(step, network) for step in steps):
        _trace(session, reason='photo-oxidation requires a step that consumes O2',
               node_id=node_id, target_token=target)
        return
    if job['mode'] == 'paths' and not extending:
        if any(route_mechanism(path) == mechanism for path in session['paths']):
            _trace(session, reason='duplicate route', node_id=node_id, target_token=target, mechanism=mechanism)
            return
        if _path_count(session, network) >= job['search']['stop_after_paths']:
            _trace(session, reason='path quota already reached', node_id=node_id, target_token=target)
            return
    same_category = [p for p in session['paths'] if p['category'] == category]
    if not extending and len(same_category) >= job['search']['max_paths']:
        def mechanism_of(path):
            return [(path['steps'][i]['family'], path['steps'][i].get('rule_id'))
                    for i in path['target_dependency']['event_indices']
                    if path['steps'][i].get('event_kind') not in ('context_expansion', OXYGEN_SUPPLY)]
        counts = Counter(_json(mechanism_of(p)) for p in same_category)
        if _json(mechanism) not in counts and max(counts.values()) > 1:
            most = max(counts, key=lambda k: (counts[k], k))
            victim = max((p for p in same_category if _json(mechanism_of(p)) == most),
                         key=lambda p: len(p['steps']))
            session['paths'].remove(victim)
            session['path_storage_trace'].append({'category': category,
                'reason': 'reserve storage for a newly discovered mechanism family sequence',
                'evicted_node': victim['node_id']})
        else:
            session['path_storage_trace'].append({'category': category,
                'reason': 'output path quota', 'mechanism': mechanism})
            return
    energies = [e.get('energy', {}).get('dH_bond_kJ_mol') for e in steps
                if e.get('event_kind') not in ('context_expansion', OXYGEN_SUPPLY)]
    state_energies = [e.get('energy', {}).get('dH_state_aware_kJ_mol') for e in steps
                      if e.get('event_kind') not in ('context_expansion', OXYGEN_SUPPLY)]
    condition_participation = {
        'full': summarize_participation(network, steps, session['ledger'], sorted(final.elements())),
        'target_dependency': summarize_participation(network, steps, session['ledger'],
            sorted(final.elements()), event_indices=dependency['event_indices'])}
    candidate_path = {'node_id': node_id, 'target_token': target, 'endpoint': endpoint,
        'steps': steps, 'original_event_indices': indices,
        'photons': photons, 'oxygen_involved': oxygen, 'ionic_events': ionic,
        'target_dependency': dependency,
        'condition_participation': condition_participation,
        'dependency_oxygen_involved': dependency_oxygen, 'dependency_ionic_events': dependency_ionic,
        'category': category, 'category_scope': 'target_dependency', 'final_tokens': sorted(final.elements()),
        'atom_provenance': {str(k[2]): provenance[str(k[2])]
                            for k in _inventory(network, list(final.elements()))},
        'net_dH_bond_kJ_mol': None if any(v is None for v in energies) else sum(energies),
        'net_dH_state_aware_kJ_mol': None if any(v is None for v in state_energies) else sum(state_energies),
        'dependency_scope': 'mapped local feature/state backward slice within fully replayable steps; PES causality not asserted',
        'constraint_scope': job['constraints']['scope'], 'no_DFT': True}
    if target_matches is not None:
        candidate_path['target_matches'] = target_matches
    acceptor = getattr(network, '_path_acceptor', None)
    if acceptor is not None and not acceptor(candidate_path, network, session):
        session['path_storage_trace'].append({'reason': 'external path predicate rejected candidate',
            'node_id': node_id, 'target_token': target, 'mechanism': mechanism})
        return
    session['paths'].append(candidate_path)
    session['path_keys'].append(signature)


def _goal_matches(session, node_id, selector, network):
    """One match per target, or None until every target is satisfied on this path."""
    specs = session['job']['targets']
    steps = _path(session, node_id)
    tokens = session['nodes'][node_id]['tokens']
    matches = []
    for spec in specs:
        plain = {key: value for key, value in spec.items() if key != 'mode'}
        if spec['mode'] == 'final':
            hits = [token for token in tokens if selector.matches(token, plain)]
            if not hits:
                return None
            analyses = analyze_target_dependencies(network, steps, hits[0], plain)
            if not analyses:
                return None
            matches.append({'mode': 'final', 'token': hits[0], 'spec': plain, 'dependency': analyses[0]})
            continue
        found = None
        for edge in steps:
            for token in _new_products(edge):
                if not (selector.matches(token, plain) and selector.matches_new(token, plain, edge)):
                    continue
                analyses = analyze_target_dependencies(network, steps, token, plain)
                usable = [item for item in analyses if item.get('event_indices')]
                if usable:
                    found = {'mode': 'formed', 'token': token, 'spec': plain, 'dependency': usable[0]}
                    break
            if found:
                break
        if not found:
            return None
        matches.append(found)
    return matches


def _register_goal_list(session, node_id, selector, network):
    """Record a path only when every listed product is satisfied in its own mode."""
    job = session['job']
    record = session['nodes'][node_id]
    record['endpoint_closure_ready'] = False
    matches = _goal_matches(session, node_id, selector, network)
    if not matches:
        return False
    steps = _path(session, node_id)
    dependency = _merge_goal_dependencies([item['dependency'] for item in matches], steps)
    if (dependency.get('status') == 'pending' and job['constraints']['scope'] == 'target_dependency'
            and (job['constraints']['via'] or job['constraints']['ordered'])):
        _trace(session, reason='target dependency analysis pending', node_id=node_id)
        return False
    if not _union_constraints_satisfied(steps, matches, job['constraints'], selector, network):
        _trace(session, reason='constraints not satisfied', node_id=node_id)
        return False
    final = _replay(session['start'], steps, None, selector)
    if final is None or Counter(final.elements()) != Counter(record['tokens']):
        _trace(session, reason='replay failed', node_id=node_id)
        return False
    present = next((item['token'] for item in matches if item['mode'] == 'final' and final[item['token']]), None)
    representative = present or matches[0]['token']
    endpoint = _endpoint_status(network, final.elements(), job, steps=steps, initial=session['start'],
                                dependency_indices=dependency['event_indices'])
    if job.get('endpoint', {}).get('level') == 'cycle':
        missing_activity = sum(not item['on_target_dependency'] for item in endpoint['catalysts'])
        if not missing_activity and endpoint['product_skeletons_complete']:
            record['endpoint_closure_ready'] = True
        record['endpoint_distance'] = min(
            record.get('endpoint_distance', _endpoint_distance(network, record['tokens'], job)),
            _endpoint_distance(network, record['tokens'], job) + 2 * missing_activity)
    if not endpoint['complete']:
        _trace(session, reason='local hit; endpoint incomplete', node_id=node_id, endpoint=endpoint)
        return False
    _store_admitted_path(session, node_id, network, representative, steps, list(range(len(steps))),
                         dependency, final, endpoint, matches)
    return True


def goal_still_met(network, path, job, tokens):
    """Replay check: one target must remain, or every listed target must meet its mode."""
    counts = tokens if isinstance(tokens, Counter) else Counter(tokens)
    matches = path.get('target_matches')
    specs = job.get('targets')
    if not specs:
        return bool(counts[path['target_token']])
    if not matches or len(matches) != len(specs):
        return False
    selector = Selector(network)
    present = list(counts.elements())
    for spec, match in zip(specs, matches):
        plain = {key: value for key, value in spec.items() if key != 'mode'}
        if match.get('mode') != spec.get('mode') or _json(match.get('spec')) != _json(plain):
            return False
        if spec['mode'] == 'final':
            if not any(selector.matches(token, plain) for token in present):
                return False
        elif not any(match['token'] in _new_products(edge) and selector.matches_new(match['token'], plain, edge)
                     for edge in path['steps']):
            return False
    return True


def goal_dependencies_match(network, path, job):
    """The saved slice must rebuild. For several targets it is their union."""
    matches = path.get('target_matches')
    if not job.get('targets'):
        analyses = analyze_target_dependencies(network, path['steps'], path['target_token'], job['target'])
        return _json(path.get('target_dependency')) in {_json(item) for item in analyses}
    if not matches:
        return False
    parts = []
    for match in matches:
        analyses = analyze_target_dependencies(network, path['steps'], match['token'], match['spec'])
        if _json(match.get('dependency')) not in {_json(item) for item in analyses}:
            return False
        parts.append(match['dependency'])
    return _json(_merge_goal_dependencies(parts, path['steps'])) == _json(path.get('target_dependency'))


def goal_constraints_met(network, path, job, selector):
    matches = path.get('target_matches')
    if not job.get('targets'):
        return _constraints_satisfied(path['steps'], path['target_dependency'], job['constraints'], selector, network,
                                      target_token=path['target_token'], target_spec=job['target'])
    if not matches:
        return False
    return _union_constraints_satisfied(path['steps'], matches, job['constraints'], selector, network)


def _register_path(session, node_id, selector, network):
    job = session['job']
    if job.get('targets'):
        return _register_goal_list(session, node_id, selector, network)
    record = session['nodes'][node_id]
    if not job.get('target'):
        return False
    last = session['events'][record['event']] if record['event'] else None
    candidates = ((list((Counter(last['product_tokens'])-Counter(last['reactant_tokens'])).elements())
                   if job.get('target', {}).get('term') else _new_products(last)) if last else
                  [])
    # A submitted chain is judged on its final mixture. The target may already
    # have been formed by an earlier step; the last step need not create it again.
    if (job.get('endpoint', {}).get('level', 'local') != 'local'
            or session.get('keep_goal_extension')):
        candidates = list(dict.fromkeys(record['tokens']))
    targets = [t for t in candidates if selector.matches(t, job['target'])]
    record['endpoint_closure_ready'] = False
    endpoint_base_distance = _endpoint_distance(network, record['tokens'], job)
    if targets and job.get('endpoint', {}).get('level') == 'cycle':
        record['endpoint_distance'] = endpoint_base_distance + 2*len(job['endpoint']['catalysts'])
    found = False
    for target in targets:
        original = _path(session, node_id)
        # Keep the actual executable history and its real endpoint. A target-
        # only reduction can erase an explicitly requested regeneration or
        # attach a shortened history to a different mixture node. Dependency
        # analysis classifies relevant events without rewriting this history.
        steps, indices = original, list(range(len(original)))
        admitted = _admit_target(session, node_id, selector, network, target, steps, record)
        if not admitted:
            continue
        found = True
        for dependency, final, endpoint in admitted:
            _store_admitted_path(session, node_id, network, target, steps, indices, dependency, final, endpoint)
    return found


def _export(session, network, *, include_checkpoint=True, checkpoint_path=None):
    if hasattr(session, 'disk_receipt'):
        return session.disk_receipt()
    species = {}
    for node in session['nodes'].values():
        for token in node['tokens']:
            if token not in species:
                species[token] = network.descriptor(token)
    for path in session['paths']:
        if not session['initial_ion_pairs']:
            break
        path['final_ion_pair_annotations'] = _pair_annotations(network,
            path['final_tokens'], session['initial_ion_pairs'])
    result = {'schema_version': RESULT_VERSION, 'job': session['job'],
        'input_sha256': session['input_sha256'],
        'initial_mixture_id': session['root_id'],
        'initial_tokens': session['start'], 'input_ledger': session['ledger'],
        'atom_provenance': session.get('atom_provenance', {}),
        'initial_ion_pairs': session['initial_ion_pairs'],
        'paths': session['paths'], 'expanded': _reported_expanded(session),
        'stop_reason': session['stop_reason'], 'history': session['history'],
        'network': {'species': species, 'events': session['events'],
                    'mixtures': session['nodes'], 'transitions': session['transitions'],
                    'chemical_state_groups': session['state_groups']},
        'pending': {'frontier_remaining': len(session['frontier'])-session['cursor'],
                    'next_layer': len(session['next_candidates']), 'backlog': len(session['backlog'])},
        'path_storage_trace': session['path_storage_trace'],
        'truncation_diagnostics': deepcopy(session.get('truncation_diagnostics', {})),
        'electronic_states': session['descriptors'],
        'network_runtime_state': deepcopy(session.get('network_runtime_state', {})),
        'generation_trace': session.get('generation_trace', []),
        'deferred': session.get('deferred', [])+session.get('context_deferred', []),
        'capabilities': network.capability_report(),
        'source_sha256': session['source_sha256'], 'runtime': session['runtime'],
        'checkpoint_version': VERSION, 'no_DFT': True,
        'limitations': ['Finite supported rules and budgets; absence is not exclusion.',
                       'Unknown energies remain unknown; no activation rates or yields are predicted.',
                       'Reference evidence, species-state dependence and a verified PES are distinct.']}
    if include_checkpoint:
        result['checkpoint'] = deepcopy(session)
    if checkpoint_path is not None:
        result['checkpoint_reference'] = str(checkpoint_path)
    if session.get('stop_reason') == 'wall_time_budget':
        from search_observer import TOOL_TIME_BUDGET_SECONDS, active_time_budget, truncation_note
        seconds = active_time_budget()
        if seconds is None:
            job_limit = (session.get('job') or {}).get('search', {}).get('time_budget_seconds')
            seconds = job_limit if isinstance(job_limit, (int, float)) and not isinstance(job_limit, bool) else TOOL_TIME_BUDGET_SECONDS
        result['truncation_note'] = truncation_note(seconds)
        result['truncated'] = True
    return result


def _wall_clock_reached(limits, begun):
    """Explicit search budget, or the tool observer budget when the job left it unset."""
    from search_observer import enumeration_expired
    if enumeration_expired():
        return True
    limit = limits.get('time_budget_seconds')
    return limit is not None and time.monotonic() - begun >= limit


def _record_truncation(session, reason, node_id, **details):
    diagnostics = session.setdefault('truncation_diagnostics', {'counts': {}, 'examples': {}})
    diagnostics['counts'][reason] = diagnostics['counts'].get(reason, 0) + 1
    examples = diagnostics['examples'].setdefault(reason, [])
    if len(examples) < 8:
        examples.append({'source_node': node_id, **details})


def _ancestor_state(session, record, parent_id):
    """Reuse a reversible ancestor only when query/resource history agrees."""
    current = parent_id
    while current is not None:
        old = session['nodes'][current]
        if (record['tokens'] == old['tokens'] and record['photons'] == old['photons']
                and record['progress'] == old['progress']
                and record.get('query_history') == old.get('query_history')
                and record['participation'] == old['participation']
                and record['unknown_energy'] == old['unknown_energy']
                and record.get('focus_windows') == old.get('focus_windows')):
            return current
        current = old['parent']
    return None


def _execute(session, network, *, checkpoint_path=None, stop_after=None,
             stop_after_combinations=None, include_checkpoint=None):
    job, limits = session['job'], session['job']['search']
    selector = Selector(network)
    completed_here = 0
    combinations_here = 0
    begun = time.monotonic()
    due = {'at': begun}
    from search_observer import arm_time_budget
    arm_time_budget(limits.get('time_budget_seconds'))
    if include_checkpoint is None:
        include_checkpoint = checkpoint_path is None
    if len(session['nodes']) == 1:
        _register_path(session, session['root_id'], selector, network)
    expanded_now = set(session['expanded_ids'])
    while True:
        if _notify_observer(session):
            session['stop_reason'] = 'user_stopped'
            break
        if _wall_clock_reached(limits, begun):
            session['stop_reason'] = 'wall_time_budget'
            break
        if job['mode'] == 'paths' and _path_count(session, network) >= limits['stop_after_paths']:
            session['stop_reason'] = 'path_limit'
            break
        if session['expanded'] >= limits['budget']:
            session['stop_reason'] = 'expansion_budget'
            break
        if stop_after is not None and completed_here >= stop_after:
            session['stop_reason'] = 'execution_slice'
            break
        if session['cursor'] >= len(session['frontier']):
            candidates = [x for x in dict.fromkeys(session['next_candidates'])
                          if x not in expanded_now]
            session['next_candidates'] = []
            if not candidates:
                session['stop_reason'] = ('depth_limit' if any(session['nodes'][x]['depth'] >= limits['depth']
                    for x in session['backlog']) else
                    'frontier_exhausted' if not session['backlog'] else 'bounded_frontier_exhausted')
                break
            selected, deferred, trace = _select(session, candidates, network, limits)
            session['backlog'] += [x for x in deferred if x not in session['backlog']]
            session['frontier'], session['cursor'] = selected, 0
            session['history'].append({'layer': len(session['history'])+1,
                'expanded': session['expanded'], 'candidate_states': len(candidates),
                'kept': len(selected), 'deferred_states': len(deferred), 'strata': trace})
        node_id = session['frontier'][session['cursor']]
        node = session['nodes'][node_id]
        if node_id in expanded_now:
            session['cursor'] += 1
            continue
        if node['depth'] >= limits['depth']:
            _record_truncation(session, 'depth_deferred', node_id, limit=limits['depth'],
                               depth=node['depth'], saved_for_deeper_resume=True)
            if node_id not in session['backlog']:
                session['backlog'].append(node_id)
            session['cursor'] += 1
            continue
        state = tuple(node['tokens'])
        _set_polar_or_protic_medium(network, job, state)
        unique = sorted(set(state))
        if hasattr(network, 'candidate_combinations'):
            combinations = [list(rs) for rs in network.candidate_combinations(state)]
        else:
            orders = getattr(network, 'reaction_orders', (1, 2))
            combinations = [list(rs) for size in orders
                            for rs in itertools.combinations_with_replacement(unique, size)
                            if not (Counter(rs)-Counter(state))]
        if _oxygen_supply(job, network, state) is not None:
            combinations.insert(0, [])  # An explicit boundary addition, not a chemical reactant tuple.
        if session['work'] is None:
            session['work'] = {'node_id': node_id, 'combinations': combinations, 'cursor': 0}
        elif session['work']['node_id'] != node_id:
            raise ValueError('Checkpoint combination cursor does not match its frontier state')
        combinations = session['work']['combinations']
        start_index = session['work']['cursor']
        for combo_index in range(start_index, len(combinations)):
            if _notify_observer(session):
                session['stop_reason'] = 'user_stopped'
                _write_checkpoint(session, network, checkpoint_path)
                return _export(session, network, include_checkpoint=include_checkpoint, checkpoint_path=checkpoint_path)
            if _wall_clock_reached(limits, begun):
                session['stop_reason'] = 'wall_time_budget'
                _write_checkpoint(session, network, checkpoint_path)
                return _export(session, network, include_checkpoint=include_checkpoint, checkpoint_path=checkpoint_path)
            reactants = combinations[combo_index]
            with rdBase.BlockLogs():
                if reactants:
                    edges = network.candidates(tuple(reactants)) + network.state_channels(tuple(reactants))
                else:
                    supply = _oxygen_supply(job, network, state)
                    edges = [supply] if supply else []
                if len(reactants) == 1 and (job['conditions']['max_photons'] is None or node['photons'] < job['conditions']['max_photons']):
                    edges += network.excitation(reactants[0])
                elif len(reactants) == 1:
                    _record_truncation(session, 'absorption_not_enumerated_at_photon_limit', node_id,
                        token=reactants[0], limit=job['conditions']['max_photons'],
                        meaning='Unary absorption request gated; number of eligible channels was not enumerated')
            if node.get('focus_windows'):
                edges = [edge for edge in edges if _focus_admits(edge, node['focus_windows'])]
            if hasattr(session, 'disk_fault'):
                session.disk_fault('after_descriptors')
            for edge in edges:
                if _notify_observer(session):
                    session['stop_reason'] = 'user_stopped'
                    _write_checkpoint(session, network, checkpoint_path)
                    return _export(session, network, include_checkpoint=include_checkpoint, checkpoint_path=checkpoint_path)
                reached = job['mode'] == 'paths' and _path_count(session, network) >= limits['stop_after_paths']
                expired = _wall_clock_reached(limits, begun)
                if reached or expired:
                    session['stop_reason'] = 'path_limit' if reached else 'wall_time_budget'
                    _write_checkpoint(session, network, checkpoint_path)
                    return _export(session, network, include_checkpoint=include_checkpoint, checkpoint_path=checkpoint_path)
                reference = edge.get('proton_transfer_assessment') or {}
                if (job['conditions'].get('acid_base_reference') == 'aqueous_qualitative' and
                        reference.get('direction') == 'disfavored' and
                        all(_ordinary(network,t) for t in edge['reactant_tokens'])):
                    _record_truncation(session, 'proton_transfer_reference_screened', node_id,
                        rule_id=edge.get('rule_id'), reference=reference, proposal_saved=False)
                    continue
                edge = _intern_edge(network, edge)
                expansion = edge.get('event_kind') == 'context_expansion'
                supply = edge.get('event_kind') == OXYGEN_SUPPLY
                boundary = expansion or supply
                if expansion and node['expansions'] >= limits['max_context_expansions']:
                    _record_truncation(session, 'context_expansion_limit', node_id,
                        limit=limits['max_context_expansions'], rule_id=edge.get('rule_id'),
                        required_maps=edge.get('required_maps', []), proposal_saved=False)
                    continue
                photons = node['photons']+edge.get('photons', 0)
                if job['conditions']['max_photons'] is not None and photons > job['conditions']['max_photons']:
                    _record_truncation(session, 'photon_limit', node_id,
                        limit=job['conditions']['max_photons'], rule_id=edge.get('rule_id'),
                        proposed_total_photons=photons, proposal_saved=False)
                    continue
                consumed = Counter(edge['reactant_tokens'])
                if consumed-Counter(state):
                    raise AssertionError('Event consumes noncoexisting material')
                after = Counter(state)-consumed
                after.update(edge['product_tokens'])
                after_tokens = sorted(after.elements())
                _verify_inventory_transition(network, state, after_tokens, edge)
                p = _participation(edge, network, _node_provenance(session, node))
                h = edge.get('energy', {}).get('dH_bond_kJ_mol')
                unknown = edge.get('energy', {}).get('dH_state_aware_kJ_mol') is None and not boundary
                physical = edge.get('physical_event') is not False and edge.get('event_kind') not in (
                    'photon_absorption', 'electronic_transition', 'fragment_separation', 'energy_transfer')
                record = {'tokens': after_tokens, 'parent': node_id, 'event': None,
                    'depth': node['depth']+(not boundary), 'photons': photons,
                    'expansions': node['expansions']+expansion,
                    'progress': _advance(node['progress'], edge, job['constraints'], selector),
                    'participation': {'oxygen': node['participation']['oxygen'] or p['oxygen'],
                                      'ionic': node['participation']['ionic'] or p['ionic']},
                    'root': edge['family'] if node['root'] == 'start' and not boundary else node['root'],
                    'photo_family': edge['family'] if physical and node['photons'] and node['photo_family'] == 'none' else node['photo_family'],
                    'last_family': edge['family'], 'last_kind': edge.get('event_kind'),
                    'same_family_run': (node.get('same_family_run', 0)+1 if edge['family'] == node['last_family'] else 1),
                    'photo_reactions': node.get('photo_reactions', 0) + bool(physical and edge.get('source_excitation_consumed')),
                    'prephoto_steps': node.get('prephoto_steps', 0) + bool(physical and not node['photons'] and not expansion), 
                    'unknown_energy': node['unknown_energy'] or unknown,
                    'uphill': node['uphill']+(max(0, h) if h is not None and not expansion else 0),
                    'target_distance': _state_target_distance(network, after_tokens, job,
                        _note_goal(node.get('goal_seen', 0), edge, job.get('targets'), selector)),
                    'endpoint_distance': _endpoint_distance(network, after_tokens, job),
                    'endpoint_local_hit': _endpoint_local_hit(network, after_tokens, job),
                    'charge_separation': _charge_separation(network, after_tokens)}
                if job.get('targets'):
                    record['goal_seen'] = _note_goal(node.get('goal_seen', 0), edge, job['targets'], selector)
                if physical and not expansion:
                    activation=edge['activation']
                    record.update(activation_pending=activation.get('value_kJ_mol') is None,
                        activation_screening_class=activation.get('screening_class'),
                        activation_quantity=activation.get('quantity'),
                        activation_reference_state=activation.get('reference_state'),
                        activation_value_kJ_mol=activation.get('value_kJ_mol'))
                else:
                    for key,default in [('activation_pending',True),('activation_screening_class',None),('activation_quantity',None),
                        ('activation_reference_state',None),('activation_value_kJ_mol',None)]:
                        record[key]=node.get(key,default)
                focus = _focus_maps(edge)
                previous_focus = set(node.get('focus_maps', ()))
                record['focus_maps'] = focus or sorted(previous_focus)
                record['continuity'] = (len(previous_focus & set(focus))/len(focus) if focus else
                                        1.0 if previous_focus else 0.0)
                record['electronic_phase'] = _electronic_phase(network, after_tokens)
                session['atom_provenance'] = _grow_provenance(network, after_tokens,
                    _grow_oxygen_provenance(edge, _node_provenance(session, node)))
                if job['constraints']['via'] or job['constraints']['ordered']:
                    query = evaluate_constraint_history(network, _path(session, node_id)+[edge],
                                                        job['constraints'], selector)
                    record['progress'] = query['progress']
                    record['query_history'] = query['history']
                record['ion_pairs'] = _pair_annotations(network, after_tokens, session['initial_ion_pairs'])
                record['chemical_state_id'] = _digest(sorted((_fingerprint(network, t)
                                                    for t in after_tokens), key=str))
                event_id = _digest(edge)
                session['events'].setdefault(event_id, edge)
                if hasattr(session, 'disk_fault'):
                    session.disk_fault('after_event')
                record['event'] = event_id
                _carry_focus(record, node, edge, network)
                child_id = _node_key(network, record)
                if limits['strategy'] in ('adaptive', 'goal_directed'):
                    reused = _ancestor_state(session, record, node_id)
                    if reused is not None:
                        child_id = reused
                        _record_truncation(session, 'reversible_ancestor_state_reused', node_id,
                            reused_node=reused, rule_id=edge.get('rule_id'), chemical_event_saved=True)
                transition = {'source': node_id, 'event': event_id, 'target': child_id}
                if transition not in session['transitions']:
                    session['transitions'].append(transition)
                if hasattr(session, 'disk_fault'):
                    session.disk_fault('after_transition')
                if child_id in session['nodes']:
                    if record['depth'] < session['nodes'][child_id]['depth']:
                        # Adaptive traversal can discover a shorter prefix
                        # later. Reopen it so the remaining depth is usable.
                        session['nodes'][child_id] = record
                        if limits['strategy'] in ('adaptive', 'goal_directed'):
                            _adaptive_priority(session, child_id)
                        if child_id in expanded_now:
                            session['expanded_ids'].remove(child_id)
                            expanded_now.discard(child_id)
                        _record_truncation(session, 'shorter_prefix_reopened', node_id,
                                           reopened_node=child_id, new_depth=record['depth'])
                        hit = _register_path(session, child_id, selector, network)
                        if job['mode'] == 'network' or not hit:
                            session['next_candidates'].append(child_id)
                    continue
                session['nodes'][child_id] = record
                if limits['strategy'] in ('adaptive', 'goal_directed'):
                    _adaptive_priority(session, child_id)
                if hasattr(session, 'disk_checkpoint'):
                    group = list(session['state_groups'].get(record['chemical_state_id'], []))
                    group.append(child_id)
                    session['state_groups'][record['chemical_state_id']] = group
                else:
                    session['state_groups'].setdefault(record['chemical_state_id'], []).append(child_id)
                hit = _register_path(session, child_id, selector, network)
                if job['mode'] == 'network' or not hit:
                    session['next_candidates'].append(child_id)
            if hasattr(session, 'disk_fault'):
                session.disk_fault('before_cursor')
            session['work']['cursor'] = combo_index+1
            combinations_here += 1
            timed_out = _wall_clock_reached(limits, begun)
            if timed_out or (stop_after_combinations is not None
                             and combinations_here >= stop_after_combinations):
                session['stop_reason'] = 'wall_time_budget' if timed_out else 'combination_slice'
                _write_checkpoint(session, network, checkpoint_path)
                return _export(session, network, include_checkpoint=include_checkpoint,
                               checkpoint_path=checkpoint_path)
            _checkpoint_if_due(session, network, checkpoint_path, due)
        session['work'] = None
        session['expanded_ids'].append(node_id)
        expanded_now.add(node_id)
        session['expanded'] += 1
        completed_here += 1
        session['cursor'] += 1
        requested_reselection = session.pop('reselect_after_work', False)
        if limits['strategy'] in ('adaptive', 'goal_directed'):
            for key, field in zip(_adaptive_keys(node),
                    ('adaptive_root_counts', 'adaptive_state_counts', 'adaptive_counts')):
                counts = session.setdefault(field, {})
                counts[key] = counts.get(key, 0)+1
            if (limits['strategy'] == 'goal_directed' and
                    (_notify_observer(session) or session['expanded'] >= limits['budget']
                     or (stop_after is not None and completed_here >= stop_after)
                     or (job['mode'] == 'paths' and
                         _path_count(session, network) >= limits['stop_after_paths'])
                     or _wall_clock_reached(limits, begun))):
                session['goal_reselection_pending'] = True
                continue
            try:
                _reselect_saved(session, network, resumed=requested_reselection)
            except Exception:
                if limits['strategy'] == 'goal_directed':
                    session['goal_reselection_pending'] = True
                    if _notify_observer(session):
                        session['stop_reason'] = 'user_stopped'
                        break
                    session['stop_reason'] = 'branch_selector_error'
                    _write_checkpoint(session, network, checkpoint_path)
                raise
        elif requested_reselection:
            _reselect_saved(session, network)
        _checkpoint_if_due(session, network, checkpoint_path, due)
    _write_checkpoint(session, network, checkpoint_path)
    _notify_observer(session, force=True)
    return _export(session, network, include_checkpoint=include_checkpoint,
                   checkpoint_path=checkpoint_path)


def _token_atom_maps(network, token, cache):
    if token in cache:
        return cache[token]
    try:
        mol = _mol(network, token)
    except (KeyError, ValueError, TypeError):
        cache[token] = frozenset()
        return cache[token]
    cache[token] = frozenset(
        atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum())
    return cache[token]


def enumerate_legal_events(network, job, tokens, photons, *, focus_atom_maps=None, family=None):
    """Every legal event from this mixture, before a search focus is applied.

    Same candidate, state-channel and absorption calls as the search loop.
    Invalid engine results are already omitted. A task focus only drops
    events later, when the search decides what to admit.

    ``focus_atom_maps`` and ``family`` prune that work. The returned events are
    those this mixture would still produce if the full list were filtered to
    that site and family. A reactant tuple is tested only when it contains
    every requested map. Ambient oxygen supply is still considered, then kept
    only when that same filter retains it.
    """
    from .site_focus import event_retained, focus_scope, note_combination, normalize_family, normalize_maps
    focus = normalize_maps(focus_atom_maps)
    family = normalize_family(family)
    state = tuple(tokens)
    _set_polar_or_protic_medium(network, job, state)
    if hasattr(network, 'candidate_combinations'):
        combinations = [tuple(item) for item in network.candidate_combinations(state)]
    else:
        orders = getattr(network, 'reaction_orders', (1, 2))
        unique = sorted(set(state))
        combinations = [tuple(item) for size in orders
                        for item in itertools.combinations_with_replacement(unique, size)
                        if not (Counter(item) - Counter(state))]
    supply = _oxygen_supply(job, network, state)
    edges = [supply] if supply else []
    max_photons = job['conditions']['max_photons']
    from search_observer import enumeration_expired
    map_cache = {}
    with focus_scope(focus, family, stats=None) as scope:
        for reactants in combinations:
            if enumeration_expired():
                network.deferred.append({'reactants': reactants, 'status': 'enumeration_time_bound',
                    'reason': 'event enumeration reached the search time bound; later reactant pairs were not generated'})
                if hasattr(network, 'enumeration_truncated'):
                    network.enumeration_truncated = True
                break
            if focus and not focus <= set().union(
                    *( _token_atom_maps(network, token, map_cache) for token in reactants)):
                note_combination(kept=False)
                continue
            note_combination(kept=True)
            with rdBase.BlockLogs():
                found = (list(network.candidates(reactants, focus_atom_maps=focus, family=family))
                         + list(network.state_channels(reactants, focus_atom_maps=focus, family=family)))
                if len(reactants) == 1 and (max_photons is None or photons < max_photons):
                    found += list(network.excitation(reactants[0], focus_atom_maps=focus, family=family))
            for edge in found:
                if max_photons is not None and photons + edge.get('photons', 0) > max_photons:
                    continue
                edges.append(edge)
        if focus or family:
            edges = [edge for edge in edges if event_retained(edge, focus, family)]
        network._focus_enumeration = scope.stats.as_dict()
    return edges


def _verify_inventory_transition(network, before, after, edge):
    if edge.get('event_kind') == 'context_expansion':
        return
    initial, final = _inventory(network, before), _inventory(network, after)
    if edge.get('event_kind') == OXYGEN_SUPPLY:
        expected = Counter({('O', 0, m): 1 for m in edge['reservoir']['atom_maps']})
        if initial != final-expected or final != initial+expected:
            raise ValueError('Ambient supply did not add exactly the recorded two O atoms')
    elif initial != final:
        raise ValueError('Chemical/state event changes atom inventory')


def follow_edge(session, network, selector, node_id, edge):
    """Apply one already-enumerated event and register a path if the target appears."""
    job = session['job']
    node = session['nodes'][node_id]
    state = tuple(node['tokens'])
    edge = _intern_edge(network, edge)
    expansion = edge.get('event_kind') == 'context_expansion'
    supply = edge.get('event_kind') == OXYGEN_SUPPLY
    boundary = expansion or supply
    if supply:
        expected = _oxygen_supply(job, network, state)
        if expected is None or _json(_intern_edge(network, expected)) != _json(edge):
            raise ValueError('Ambient supply differs from the authorized reservoir transition')
    photons = node['photons'] + edge.get('photons', 0)
    consumed = Counter(edge['reactant_tokens'])
    if consumed - Counter(state):
        raise ValueError('Event consumes material that is not in this state')
    after = Counter(state) - consumed
    after.update(edge['product_tokens'])
    after_tokens = sorted(after.elements())
    if supply:
        _verify_inventory_transition(network, state, after_tokens, edge)
    participation = _participation(edge, network, _node_provenance(session, node))
    enthalpy = edge.get('energy', {}).get('dH_bond_kJ_mol')
    unknown = edge.get('energy', {}).get('dH_state_aware_kJ_mol') is None and not boundary
    physical = edge.get('physical_event') is not False and edge.get('event_kind') not in (
        'photon_absorption', 'electronic_transition', 'fragment_separation', 'energy_transfer')
    record = {'tokens': after_tokens, 'parent': node_id, 'event': None,
        'depth': node['depth'] + (not boundary), 'photons': photons,
        'expansions': node['expansions'] + expansion,
        'progress': _advance(node['progress'], edge, job['constraints'], selector),
        'participation': {'oxygen': node['participation']['oxygen'] or participation['oxygen'],
                          'ionic': node['participation']['ionic'] or participation['ionic']},
        'root': edge['family'] if node['root'] == 'start' and not boundary else node['root'],
        'photo_family': edge['family'] if physical and node['photons'] and node['photo_family'] == 'none' else node['photo_family'],
        'last_family': edge['family'], 'last_kind': edge.get('event_kind'),
        'same_family_run': (node.get('same_family_run', 0) + 1 if edge['family'] == node['last_family'] else 1),
        'photo_reactions': node.get('photo_reactions', 0) + bool(physical and edge.get('source_excitation_consumed')),
        'prephoto_steps': node.get('prephoto_steps', 0) + bool(physical and not node['photons'] and not expansion),
        'unknown_energy': node['unknown_energy'] or unknown,
        'uphill': node['uphill'] + (max(0, enthalpy) if enthalpy is not None and not expansion else 0),
        'target_distance': _state_target_distance(network, after_tokens, job,
            _note_goal(node.get('goal_seen', 0), edge, job.get('targets'), selector)),
        'endpoint_distance': _endpoint_distance(network, after_tokens, job),
        'endpoint_local_hit': _endpoint_local_hit(network, after_tokens, job),
        'charge_separation': _charge_separation(network, after_tokens)}
    if job.get('targets'):
        record['goal_seen'] = _note_goal(node.get('goal_seen', 0), edge, job['targets'], selector)
    if physical and not expansion and edge.get('activation'):
        activation = edge['activation']
        record.update(activation_pending=activation.get('value_kJ_mol') is None,
            activation_screening_class=activation.get('screening_class'),
            activation_quantity=activation.get('quantity'),
            activation_reference_state=activation.get('reference_state'),
            activation_value_kJ_mol=activation.get('value_kJ_mol'))
    else:
        for key, default in (('activation_pending', True), ('activation_screening_class', None),
                             ('activation_quantity', None), ('activation_reference_state', None),
                             ('activation_value_kJ_mol', None)):
            record[key] = node.get(key, default)
    focus = _focus_maps(edge)
    previous_focus = set(node.get('focus_maps', ()))
    record['focus_maps'] = focus or sorted(previous_focus)
    record['continuity'] = (len(previous_focus & set(focus)) / len(focus) if focus else
                            1.0 if previous_focus else 0.0)
    record['electronic_phase'] = _electronic_phase(network, after_tokens)
    session['atom_provenance'] = _grow_provenance(network, after_tokens,
        _grow_oxygen_provenance(edge, _node_provenance(session, node)))
    record['ion_pairs'] = _pair_annotations(network, after_tokens, session['initial_ion_pairs'])
    record['chemical_state_id'] = _digest(sorted((_fingerprint(network, token) for token in after_tokens), key=str))
    event_id = _digest(edge)
    session['events'].setdefault(event_id, edge)
    record['event'] = event_id
    _carry_focus(record, node, edge, network)
    child_id = _node_key(network, record)
    transition = {'source': node_id, 'event': event_id, 'target': child_id}
    if transition not in session['transitions']:
        session['transitions'].append(transition)
    if child_id not in session['nodes']:
        session['nodes'][child_id] = record
        session['state_groups'].setdefault(record['chemical_state_id'], []).append(child_id)
    _register_path(session, child_id, selector, network)
    return child_id


def event_signature(edge):
    """Identity of one enumerated event, stable across a rebuilt network."""
    maps = edge.get('source_atom_maps') or []
    bonds = []
    for edit in edge.get('physical_edits') or []:
        pair = tuple(sorted(maps[index] for index in edit.get('atoms') or [] if index < len(maps)))
        bonds.append((pair, edit.get('before'), edit.get('after')))
    radicals = tuple(sorted((edit.get('map'), edit.get('before'), edit.get('after'))
                            for edit in edge.get('radical_edits') or []))
    return (edge.get('family'), edge.get('event_kind'), int(edge.get('photons') or 0),
            tuple(sorted(bonds, key=str)), radicals)


def publish_chain(network, initial_session, edges):
    """Replay verified edges with their original descriptor registry and a clean ledger."""
    # Context/electronic tokens are opaque keys, unlike graph tokens. Their
    # descriptors exist only in the network that enumerated these edges.
    session = deepcopy(initial_session)
    # The submitted steps are one chain. Record the final mixture when it still
    # holds the target, instead of keeping only the first step that reached it.
    session['keep_goal_extension'] = True
    selector = Selector(network)
    node_id = session['root_id']
    for edge in edges:
        node_id = follow_edge(session, network, selector, node_id, edge)
    session['expanded'] = len(edges)
    session['stop_reason'] = 'verified_chain' if session['paths'] else 'chain_open'
    needed = {token for node in session['nodes'].values() for token in node['tokens']}
    needed.update(token for event in session['events'].values()
                  for token in event['reactant_tokens'] + event['product_tokens'])
    session['descriptors'] = {token: network.descriptors[token] for token in sorted(needed)
                              if token in network.descriptors}
    if hasattr(network, 'export_runtime_state'):
        session['network_runtime_state'] = network.export_runtime_state()
    return _export(session, network, include_checkpoint=False)


def run_job(job, *, checkpoint_path=None, stop_after=None, stop_after_combinations=None,
            include_checkpoint=None, path_acceptor=None, branch_selector=None):
    for name, limit in [('stop_after', stop_after), ('stop_after_combinations', stop_after_combinations)]:
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 1):
            raise ValueError(name+' must be positive')
    job = normalize_job(job)
    if job['search']['strategy'] == 'goal_directed' and not callable(branch_selector):
        raise ValueError('Goal-directed search requires a branch selector')
    network = _make_network(job)
    network._path_acceptor = path_acceptor
    network._branch_selector = branch_selector
    session = _initial_session(job, network)
    return _execute(session, network, checkpoint_path=checkpoint_path, stop_after=stop_after,
                    stop_after_combinations=stop_after_combinations, include_checkpoint=include_checkpoint)


def resume_job(checkpoint, *, budget=None, depth=None, beam=None, family_cap=None,
               checkpoint_path=None, stop_after=None, stop_after_combinations=None,
               include_checkpoint=None, path_acceptor=None, branch_selector=None):
    for name, limit in [('stop_after', stop_after), ('stop_after_combinations', stop_after_combinations)]:
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 1):
            raise ValueError(name+' must be positive')
    session = _restore(checkpoint)
    if session.get('version') != VERSION:
        raise ValueError('Unsupported checkpoint version')
    if session.get('input_sha256') != _digest({k: v for k, v in session['job'].items() if k != 'search'}):
        raise ValueError('Checkpoint material, query or condition input digest differs')
    if session.get('search_sha256') != _digest(session['job']['search']):
        raise ValueError('Checkpoint search settings digest differs; use the supported resume limits')
    actual = source_manifest()
    if session['source_sha256'] != actual:
        raise ValueError('Checkpoint source/rule versions differ; run a new job')
    if session['runtime']['rdkit'] != rdBase.rdkitVersion:
        raise ValueError('Checkpoint RDKit version differs')
    old = deepcopy(session['job']['search'])
    for key, value in [('budget', budget), ('depth', depth), ('beam', beam), ('family_cap', family_cap)]:
        if value is not None:
            if value < old[key]:
                raise ValueError('Resume limits may only increase: '+key)
            session['job']['search'][key] = value
    session['job'] = normalize_job(session['job'])
    if session['job']['search']['strategy'] == 'goal_directed' and not callable(branch_selector):
        raise ValueError('Goal-directed search requires a branch selector')
    session['search_sha256'] = _digest(session['job']['search'])
    network = _make_network(session['job'])
    network._path_acceptor = path_acceptor
    network._branch_selector = branch_selector
    # _restore already owns its data (or copied the caller's dict). Reusing
    # these immutable snapshots avoids a second full content pool on resume.
    network.descriptors.update(session['descriptors'])
    pool = _content_pool(network)
    for descriptor in network.descriptors.values():
        intern_content(descriptor, pool)
    for edge in session['events'].values():
        intern_content(edge, pool)
    if hasattr(network, 'restore_runtime_state'):
        network.restore_runtime_state(session.get('network_runtime_state', {}))
    backend = getattr(network, 'network', network)
    if hasattr(backend, 'generation_trace'):
        backend.generation_trace[:] = session.get('generation_trace', [])
    if hasattr(backend, 'deferred'):
        backend.deferred[:] = session.get('deferred', [])
    if getattr(network, 'deferred', None) is not getattr(backend, 'deferred', None):
        network.deferred[:] = session.get('context_deferred', [])
    if any(session['job']['search'][key] != old[key] for key in ('beam', 'family_cap', 'depth')):
        if session.get('work') is None:
            _reselect_saved(session, network)
        else:
            session['reselect_after_work'] = True
    elif session.pop('goal_reselection_pending', False):
        _reselect_saved(session, network)
    return _execute(session, network, checkpoint_path=checkpoint_path, stop_after=stop_after,
                    stop_after_combinations=stop_after_combinations, include_checkpoint=include_checkpoint)
