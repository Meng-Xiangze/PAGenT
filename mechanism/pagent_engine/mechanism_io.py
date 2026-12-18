"""Read historical graph exports without loading a search engine or re-running chemistry."""
from copy import deepcopy

from rdkit import Chem

from .chemical_state import parse_molecule
from .polymer_context import PolymerContext, deserialize_provider, graph_to_mol


class StoredNetwork:
    def __init__(self, result):
        self.descriptors = {**result['network']['species'], **result.get('electronic_states', {})}

    def descriptor(self, token):
        return self.descriptors[token]

    def graph(self, token):
        if token.startswith('G|'):
            return token[2:]
        descriptor = self.descriptor(token)
        if token.startswith('C|'):
            context = PolymerContext.from_snapshot(descriptor['snapshot'],
                                                   provider=deserialize_provider(descriptor.get('provider')))
            return graph_to_mol(context, include_boundary_stubs=True)
        return descriptor['graph']


def _network(result):
    return StoredNetwork(result)


def historical_verification(result):
    """Validate archive references. Never re-certify an old model or import its runtime state."""
    if not isinstance(result, dict) or not isinstance(result.get('job'), dict):
        raise ValueError('Expected a saved result with a job')
    graph = result.get('network')
    if not isinstance(graph, dict) or not all(isinstance(graph.get(k), dict)
                                              for k in ('events', 'species', 'mixtures')):
        raise ValueError('Expected a saved network, not a runnable job')
    known = set(graph['species'])
    tokens = set(result['initial_tokens'])
    for mixture in graph['mixtures'].values():
        tokens.update(mixture['tokens'])
    for event in graph['events'].values():
        tokens.update(event.get('reactant_tokens', []))
        tokens.update(event.get('product_tokens', []))
    if not tokens <= known:
        raise ValueError('Missing referenced species')
    for path in result['paths']:
        if path['node_id'] not in graph['mixtures']:
            raise ValueError('Missing referenced mixture')
    return dict(status='historical_version', reason='Read-only archive. Chemistry not revalidated.',
                source_sha256=result.get('source_sha256'), paths_replayed=None)


def slim_stored_result(result):
    return {k: v for k, v in result.items() if k not in ('checkpoint', 'generation_trace', 'deferred')}


def _state_record(network, token):
    descriptor = deepcopy(network.descriptor(token))
    graph = network.graph(token)
    mol = Chem.Mol(graph) if isinstance(graph, Chem.Mol) else parse_molecule(graph)
    atoms = [{'map': a.GetAtomMapNum(), 'element': a.GetSymbol(), 'isotope': a.GetIsotope(),
              'formal_charge': a.GetFormalCharge(), 'formal_radicals': a.GetNumRadicalElectrons()}
             for a in mol.GetAtoms() if a.GetSymbol() != '*']
    bonds = [{'maps': [b.GetBeginAtom().GetAtomMapNum(), b.GetEndAtom().GetAtomMapNum()],
              'order': b.GetBondTypeAsDouble()}
             for b in mol.GetBonds() if b.GetBeginAtom().GetSymbol() != '*'
             and b.GetEndAtom().GetSymbol() != '*']
    return {'token': token, 'descriptor': descriptor, 'atoms': atoms, 'bonds': bonds,
            'total_charge': sum(a['formal_charge'] for a in atoms),
            'multiplicity': descriptor.get('multiplicity'),
            'electronic_state_assignment': descriptor.get('spin'),
            'geometry': None, 'geometry_status': 'not_generated',
            'boundary_context': descriptor.get('snapshot', descriptor.get('context'))}


def export_qm_requests(result, event_ids=None):
    network = _network(result)
    events = result['network']['events']
    selected = list(events) if event_ids is None else list(event_ids)
    requests = []
    for event_id in selected:
        if event_id not in events:
            raise ValueError('Unknown event ID: '+event_id)
        edge = events[event_id]
        if edge.get('event_kind') == 'context_expansion':
            continue
        requests.append({'request_id': 'qm_'+event_id,
            'source_event_id': event_id, 'rule_id': edge.get('rule_id'),
            'task': 'validate_candidate_event', 'execution_status': 'not_run',
            'reactants': [_state_record(network, t) for t in edge['reactant_tokens']],
            'products': [_state_record(network, t) for t in edge['product_tokens']],
            'physical_edits': deepcopy(edge.get('physical_edits', [])),
            'electronic_representation_edits': deepcopy(edge.get('electronic_representation_edits', [])),
            'charge_edits': deepcopy(edge.get('charge_edits', [])),
            'formal_energy': deepcopy(edge.get('energy')),
            'method': None, 'basis': None, 'coordinates': None,
            'pending': ['choose actual electronic surface/method', 'generate and validate geometry',
                        'define QM fragment and artificial QM cap provenance if applicable'],
            'note': 'Formal diradical drawing is not a specified quantum eigenstate; QM caps are not real reaction products.'})
    return {'schema_version': 'mechanism-qm-requests-v1', 'source_sha256': result['source_sha256'],
            'requests': requests, 'quantum_backend': 'unbound', 'no_calculation_performed': True}
