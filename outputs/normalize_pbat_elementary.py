"""Replay state-aware PBAT candidates into persistent active/frozen views.

Only display representation changes here: chemistry and selection are inputs.
Oxygen and other electronic states stay attached to their exact search token,
including when an event changes state without changing a molecular graph.
"""
import argparse
import itertools
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

import networkx as nx
from rdkit import Chem

from ester_rules import EsterRules
from normalize_pbat_paths import _align_aromatic, initial_active, marked_fragments
from normalize_region_paths import mol_graph, check_valence
from pbat_models import build_model
from reaction_rules_v3 import molecule
from region_graph import RegionGraph
from report_pbat_elementary import (descriptor, oxygen_term, oxygen_in_ensemble,
                                    component_signature, excitation_consumed)

B = Path(__file__).resolve().parent


def replay_stateful(start, steps, states):
    """Replay full graphs while preserving the exact state token of each component."""
    g = nx.Graph()
    components = []
    counter = itertools.count(1)
    for token in start:
        smiles = descriptor(token, states)['graph']
        mg = mol_graph(smiles)
        ids = ['a' + str(next(counter)).zfill(4) for _ in mg]
        g.update(nx.relabel_nodes(mg, dict(enumerate(ids))))
        components.append({'token': token, 'smiles': smiles, 'ids': ids})
    initial = deepcopy(g)
    records = []
    for edge in steps:
        before = deepcopy(g)
        before_components = deepcopy(components)
        ids, taken = [], []
        for token, smiles in zip(edge['reactant_tokens'], edge['reactants']):
            comp = next(c for c in components if c not in taken and c['token'] == token)
            ids += _align_aromatic(g.subgraph(comp['ids']), smiles)
            taken.append(comp)
        if edge.get('edits'):
            r = EsterRules('.'.join(edge['reactants']))
            assert r.n == len(ids)
            t = list(r.initial)
            for edit in edge['edits']:
                index = r.ix(*edit['atoms'])
                assert t[index] == edit['before'], ('edit precondition', edit)
                t[index] = edit['after']
            desired = Chem.MolToSmiles(molecule('.'.join(edge['products'])))
            info = r.info(tuple(t))
            if info is None:
                raise ValueError('Edited molecular graph is invalid')
            forms = [v for v in info['resonance_forms']
                     if Chem.MolToSmiles(molecule(r.raw(v)['key'])) == desired]
            if not forms:
                raise ValueError('Product resonance representation unavailable')
            v = min(forms)
            raw = r.raw(v)
            for k, (a, b) in enumerate(r.pairs):
                if r.initial[k] == v[k]:
                    continue
                u, w = ids[a], ids[b]
                if v[k]:
                    g.add_edge(u, w, order=v[k])
                else:
                    g.remove_edge(u, w)
            for j, u in enumerate(ids):
                g.nodes[u].update({'charge': raw['q'][j], 'radicals': raw['r'][j]})
        else:
            # A cage separation can split one correlated state token into
            # several graph components without a further chemical bond edit.
            assert component_signature(edge['reactants']) == component_signature(edge['products']), 'state-only graph changed'
        for comp in taken:
            components.remove(comp)
        parts = [set(c) for c in nx.connected_components(g.subgraph(ids))]
        for token, smiles in zip(edge['product_tokens'], edge['products']):
            component_count = nx.number_connected_components(mol_graph(smiles))
            for grouping in itertools.combinations(parts, component_count):
                part = set().union(*grouping)
                try:
                    order = _align_aromatic(g.subgraph(part), smiles)
                except (ValueError, RuntimeError):
                    continue
                components.append({'token': token, 'smiles': smiles, 'ids': order})
                for used in grouping:
                    parts.remove(used)
                break
            else:
                raise ValueError(('No mapped product component', smiles))
        assert not parts
        pair = lambda a, b: tuple(sorted((a, b)))
        old = {pair(a, b): d['order'] for a, b, d in before.edges(data=True)}
        new = {pair(a, b): d['order'] for a, b, d in g.edges(data=True)}
        edits = [{'a': a, 'b': b, 'before': old.get((a, b), 0), 'after': new.get((a, b), 0)}
                 for a, b in sorted(old.keys() | new.keys()) if old.get((a, b), 0) != new.get((a, b), 0)]
        attrs = {u: {k: g.nodes[u][k] for k in ('charge', 'radicals')}
                 for u in ids if any(before.nodes[u][k] != g.nodes[u][k] for k in ('charge', 'radicals'))}
        records.append({'edge': edge, 'before_core': before, 'after_core': deepcopy(g),
                        'edits': edits, 'attrs': attrs, 'reactant_ids': ids,
                        'before_components': before_components, 'after_components': deepcopy(components)})
    return initial, records


def state_labels(components, graph, states):
    """Link exact electronic identities to persistent whole-molecule atom IDs."""
    labels = []
    full_parts = list(nx.connected_components(graph))
    for c in components:
        token = c['token']
        if not token.startswith(('E|', 'O|')):
            continue
        d = descriptor(token, states)
        full = set().union(*(part for part in full_parts if part & set(c['ids'])))
        labels.append({'token': token, 'kind': d.get('kind'), 'spin': d.get('spin'),
                       'manifold': d.get('manifold'),
                       'source_excitation_consumed': d.get('source_excitation_consumed', False),
                       'oxygen_term': oxygen_term(token, states),
                       'oxygen_in_ensemble': oxygen_in_ensemble(token, states), 'atoms': sorted(full)})
    return labels


def relevant_labels(labels, atom_ids):
    return [label for label in labels if set(label['atoms']) & set(atom_ids)]


def render_stateful_fragments(g, active, view, scope, labels):
    """Keep caged disconnected fragments in one visually bracketed ensemble."""
    excite = {u for label in labels if label['token'].startswith('E|') for u in label['atoms']}
    expressions = marked_fragments(g, active, view, scope, excite)
    parts = [c for c in sorted(nx.connected_components(g), key=lambda c: sorted(c)) if c & set(scope)]
    for label in labels:
        if label.get('kind') != 'correlated_fragment_ensemble':
            continue
        indexes = [i for i, c in enumerate(parts) if c & set(label['atoms'])]
        if len(indexes) > 1:
            pieces = [expressions[i].removesuffix(r'\ [E]') for i in indexes]
            expressions[indexes[0]] = r'\langle ' + r'\ ;\ '.join(pieces) + r' \rangle_{pair}'
            for i in reversed(indexes[1:]):
                expressions.pop(i)
                parts.pop(i)
    return expressions


def normalize_candidate(path):
    model = build_model(path['case'])
    states = path['states']
    core, records = replay_stateful(path['start'], path['steps'], states)
    guard = {u for u, a in core.nodes(data=True) if a['source_map'] in model['guard_maps']}
    guard |= {v for u in list(guard) for v in core.neighbors(u) if core.nodes[v]['element'] == 'H'}
    active = initial_active(core, model)
    assert not active & guard
    region = RegionGraph(core, active, atom_budget=250)
    initial = region.snapshot()
    if records:
        initial['electronic_labels'] = state_labels(records[0]['before_components'], core, states)
    else:
        initial['electronic_labels'] = []
    inventory = Counter(a['element'] for _, a in core.nodes(data=True))
    nodes = set(core)
    normalized = []
    guard_pending = False
    for j, rec in enumerate(records, 1):
        edge, ids = rec['edge'], rec['reactant_ids']
        physical = edge.get('physical_edits')
        if physical is None:
            physical = edge.get('edits', [])
        physical_ids = {ids[i] for edit in physical for i in edit['atoms']}
        if physical_ids & guard:
            raise ValueError('physical reaction touches protected artificial cap')
        attrs = rec['attrs']
        required = {u for edit in rec['edits'] for u in (edit['a'], edit['b'])} | set(attrs) | physical_ids
        if required & guard:
            raise ValueError('window_insufficient: state or resonance touches protected cap')
        old_active = set(region.active)
        vicinity = required | {v for u in required for v in region.graph.neighbors(u)}
        need_guard = bool(vicinity & guard) or bool(edge.get('resonance_requires_boundary_expansion'))
        guard_pending |= need_guard
        expansion = region.ensure_support(vicinity - guard, context_radius=0)
        if expansion['status'] != 'ready':
            raise ValueError(expansion)
        if region.active & guard:
            raise ValueError('window_insufficient: protected cap entered active region')
        expansion['added_atoms'] = sorted(region.active - old_active)
        expansion['protected_boundary_pending'] = need_guard
        before = region.snapshot()
        before['electronic_labels'] = state_labels(rec['before_components'], region.graph, states)
        reactants = render_stateful_fragments(region.graph, region.active, before['partition'], ids, before['electronic_labels'])
        status = region.apply(rec['edits'], attrs, required=required, context_radius=0)
        if status['status'] != 'ready':
            raise ValueError(status)
        assert set(region.graph) == nodes and not region.active & guard
        assert all(all(region.graph.nodes[u][k] == rec['after_core'].nodes[u][k]
                       for k in ('element', 'charge', 'radicals', 'source_map')) for u in nodes)
        actual = {tuple(sorted((u, v))): a['order'] for u, v, a in region.graph.edges(data=True)}
        expected = {tuple(sorted((u, v))): a['order'] for u, v, a in rec['after_core'].edges(data=True)}
        assert actual == expected, ('full-graph replay mismatch', j)
        assert Counter(a['element'] for _, a in region.graph.nodes(data=True)) == inventory
        check_valence(region.graph)
        after = region.snapshot()
        after['electronic_labels'] = state_labels(rec['after_components'], region.graph, states)
        products = render_stateful_fragments(region.graph, region.active, after['partition'], ids, after['electronic_labels'])
        normalized.append({'step': j, 'family': edge['family'], 'event_kind': edge.get('event_kind'),
                           'event_operations': edge.get('event_operations', []),
                           'source_excitation_consumed': excitation_consumed(edge, states),
                           'photons': edge.get('photons', 0), 'energy': edge['energy'],
                           'reactants_latex': reactants, 'products_latex': products,
                           'before_states': relevant_labels(before['electronic_labels'], ids),
                           'after_states': relevant_labels(after['electronic_labels'], ids),
                           'before': before, 'after': after, 'edits': rec['edits'],
                           'source_order_atom_ids': ids, 'actual_attribute_changes': attrs,
                           'expanded': expansion, 'source_physical_edits': edge.get('physical_edits'),
                           'source_resonance_edits': edge.get('resonance_edits', []),
                           'source_electronic_representation_edits': edge.get('electronic_representation_edits', []),
                           'surface_assignment': edge.get('surface_assignment')})
    assert sum(s['photons'] for s in normalized) == path['ph']
    return {'name': path['title'], 'case': path['case'], 'goal': path['goal'],
            'source_file': path['file'], 'source_index': path['index'],
            'original_step_numbers': path['original_step_numbers'],
            'photons': path['ph'], 'O2_net_consumed': path['O2_net'],
            'CO2_origins': path['origins'], 'risks': path['flags'],
            'endpoint_energy': path['endpoint_energy'], 'protected_boundary_pending': guard_pending,
            'guard_atom_ids': sorted(guard), 'initial': initial, 'steps': normalized}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', type=Path, default=B / 'pbat_elementary_typical_paths.json')
    ap.add_argument('--out', type=Path, default=B / 'pbat_elementary_region_paths.json')
    args = ap.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8'))
    routes, deferred = [], []
    for path in data['selected']:
        try:
            route = normalize_candidate(path)
        except (ValueError, AssertionError, StopIteration, KeyError) as exc:
            deferred.append({'case': path['case'], 'index': path['index'], 'reason': str(exc)[:500]})
            continue
        routes.append(route)
        print('REPLAYED', route['name'], len(route['steps']), 'steps', flush=True)
    result = {'schema': 'active-frozen-ports/stateful-v1', 'no_DFT': True,
              'representation': 'A is the active atom set; F are retained frozen connected subgraphs; p are real boundary bonds. Electronic identities are separate exact tokens.',
              'scope': 'Recorded finite PBAT model candidates; protected caps remain frozen; no search goals or intermediates are inserted.',
              'identity_policy': 'Explicit atoms use persistent IDs; initially unlabelled equivalent atoms use a deterministic representative, not a measured isotope label.',
              'route_count': len(routes), 'checked_steps': sum(len(r['steps']) for r in routes),
              'deferred': deferred, 'routes': routes}
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('PASS', len(routes), 'routes;', result['checked_steps'], 'steps;', len(deferred), 'deferred')


if __name__ == '__main__':
    main()
