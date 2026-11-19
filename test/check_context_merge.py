"""Two real polymer chains and a shared external fragment remain identifiable."""
from copy import deepcopy
import json

import networkx as nx
from rdkit import Chem

from acceptance import setup
setup()

from chemical_state import validate_context_molecule
from context_merge import CompositeProvider, merge_contexts
from polymer_context import (PolymerContext, PolymerContextError, StaticBlockProvider,
                             context_from_repeat_smiles, graph_to_mol,
                             serialize_provider, deserialize_provider)


def radical_chain(reserved=()):
    # Unit-level rule fixture: a real chain carbon already has one radical.
    # The caller does not add this intermediate to a free mechanism search.
    chain = context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=3,
                                       atom_budget=120, reserved_maps=reserved)
    anchors = {p['anchor_map'] for p in chain.open_ports.values()}
    carbon = next(m for m, a in chain.graph.nodes(data=True)
                  if a['element'] == 'C' and m not in anchors and
                  any(chain.graph.nodes[x]['element'] == 'H' for x in chain.graph.neighbors(m)))
    hydrogen = next(x for x in chain.graph.neighbors(carbon)
                    if chain.graph.nodes[x]['element'] == 'H')
    graph = deepcopy(chain.graph)
    graph.remove_node(hydrogen)
    graph.nodes[carbon]['radical_electrons'] = 1
    instances = {external: {local: m for local, m in mapping.items() if m != hydrogen}
                 for external, mapping in chain.instances.items()}
    state = PolymerContext(graph, set(graph), open_ports=list(chain.open_ports.values()),
        provider=chain.provider, atom_budget=120, reserved_maps=set(reserved) | {hydrogen},
        metadata=deepcopy(chain.metadata), instances=instances, ledger=chain.ledger)
    validate_context_molecule(graph_to_mol(state, include_boundary_stubs=True),
                              list(state.open_ports.values()))
    return state, carbon


def shared_fragment():
    hidden = nx.Graph()
    hidden.add_node('o0', element='O', formal_charge=0, radical_electrons=0)
    hidden.add_node('o1', element='O', formal_charge=0, radical_electrons=0)
    hidden.add_edge('o0', 'o1', order=1)
    provider = StaticBlockProvider({'shared-peroxide-fragment':
        {'graph': hidden, 'connections': {'left-port': 'o0', 'right-port': 'o1'}}})
    states = []
    for i, name in enumerate(('left-port', 'right-port')):
        graph = nx.Graph()
        carbon = 1 + 4 * i
        graph.add_node(carbon, element='C', formal_charge=0, radical_electrons=0)
        for h in range(carbon + 1, carbon + 4):
            graph.add_node(h, element='H', formal_charge=0, radical_electrons=0)
            graph.add_edge(carbon, h, order=1)
        port = {'id': name, 'anchor_map': carbon,
                'external_id': 'shared-peroxide-fragment', 'bond_order': 1}
        states.append(PolymerContext(graph, set(graph), open_ports=[port], provider=provider,
                                     atom_budget=20, metadata={'map_namespace': 'shared-source'}))
    return states


def main():
    left, c1 = radical_chain()
    right, c2 = radical_chain(set(left.graph) | left.reserved_maps)
    before = [left.snapshot(), right.snapshot()]
    merged, aliases = merge_contexts([left, right])
    assert [left.snapshot(), right.snapshot()] == before
    assert len({a['namespace'] for a in aliases}) == 2
    assert set(merged.graph) == set(left.graph) | set(right.graph)
    assert not merged.graph.has_edge(c1, c2)
    for alias in aliases:
        for old, new in alias['external_ids'].items():
            assert merged.provider.instance_identity(new) == (alias['namespace'], old)
    bonded = merged.apply([{'a': c1, 'b': c2, 'before': 0, 'after': 1}],
                          attrs={c1: {'radical_electrons': 0}, c2: {'radical_electrons': 0}})
    assert bonded['status'] == 'ready', bonded
    joined = bonded['context']
    assert joined.graph.has_edge(c1, c2)
    validate_context_molecule(graph_to_mol(joined, include_boundary_stubs=True),
                              list(joined.open_ports.values()))
    for alias in aliases:
        port = next(p for p in joined.open_ports.values()
                    if p['id'].startswith(alias['namespace'] + '::'))
        grown = joined.materialize({port['anchor_map']})
        assert grown['status'] == 'ready' and grown['added_atoms'], grown
        joined = grown['context']
        assert joined.graph.has_edge(c1, c2)
    restored_provider = deserialize_provider(json.loads(json.dumps(serialize_provider(joined.provider))))
    restored = PolymerContext.from_snapshot(joined.snapshot(), provider=restored_provider)
    assert restored.snapshot() == joined.snapshot()
    assert any(p['id'].startswith(aliases[0]['namespace'] + '::') for p in restored.open_ports.values())

    # A later joining can wrap an existing composite. Its leaf identities
    # must survive nesting, both in memory and across a checkpoint.
    third, _ = radical_chain(set(joined.graph) | joined.reserved_maps)
    nested, nested_alias = merge_contexts([joined, third])
    for old, new in nested_alias[0]['external_ids'].items():
        assert nested.provider.instance_identity(new) == joined.provider.instance_identity(old)
    nested_provider = deserialize_provider(json.loads(json.dumps(serialize_provider(nested.provider))))
    recovered = PolymerContext.from_snapshot(nested.snapshot(), provider=nested_provider)
    assert recovered.snapshot() == nested.snapshot()
    target = next(p for p in recovered.open_ports.values()
                  if p['id'].startswith(nested_alias[0]['namespace'] + '::'))
    grown = recovered.materialize({target['anchor_map']})
    assert grown['status'] == 'ready' and grown['added_atoms']

    shared = shared_fragment()
    combined, names = merge_contexts(shared)
    assert names[0]['namespace'] == names[1]['namespace'] == 'shared-source'
    before_count = len(combined.graph)
    result = combined.materialize({next(iter(combined.open_ports.values()))['anchor_map']})
    assert result['status'] == 'ready', result
    assert len(result['added_atoms']) == 2 and len(result['context'].graph) == before_count + 2
    assert len(result['expansion_ledger']) == 1
    assert len(result['expansion_ledger'][0]['attachments']) == 2
    assert nx.is_connected(result['context'].graph)
    Chem.SanitizeMol(graph_to_mol(result['context']))

    # Same declared external identity cannot mean different provider contents.
    try:
        merge_contexts([left, shared[0]], namespaces=['same', 'same'])
        raise AssertionError('Ambiguous shared namespace was accepted')
    except PolymerContextError:
        pass
    print('PASS two independent chain radicals crosslink with identities retained,')
    print('both continuations extend, composite provider round-trips, shared blocks are not copied')


if __name__ == '__main__':
    main()
