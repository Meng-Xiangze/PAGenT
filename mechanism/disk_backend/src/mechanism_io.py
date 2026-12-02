"""Versioned mechanism interfaces: validation, visualization and future QM.

QM exports are data requests only. No PySCF import, geometry optimization,
electronic-structure calculation, kinetics or lifetime interface is present.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

from rdkit import Chem

from .chemical_state import atom_inventory, parse_molecule
from .mechanism_search import (_make_network, _inventory, _json, _digest,
                              goal_constraints_met, goal_dependencies_match, goal_still_met,
                              Selector, _source_roles,
                              _fingerprint, normalize_job, _grow_provenance, _endpoint_status,
                              RESULT_VERSION, _pair_annotations, _intern_edge, _verify_inventory_transition)
from .oxygen_reservoir import KIND as OXYGEN_SUPPLY, grow_provenance as _grow_oxygen_provenance, supply_edge as _oxygen_supply
from .reaction_engine import UnifiedReactionNetwork
from .mechanism_conditions import summarize_participation


def slim_stored_result(result):
    """Drop the embedded checkpoint and, for a path result, the unexplored graph.

    Resume keeps using the checkpoint. The result view only needs the path
    chain, its species, and the task. A network-mode result keeps its graph.
    """
    stored = {key: value for key, value in result.items()
              if key not in ('checkpoint', 'generation_trace', 'deferred')}
    network = stored.get('network') or {}
    mixtures = network.get('mixtures') or {}
    events = network.get('events') or {}
    if stored.get('job', {}).get('mode') == 'network' or not stored.get('paths') or not mixtures:
        return stored
    keep_nodes = set()
    for path in stored['paths']:
        cursor = path.get('node_id')
        while cursor and cursor in mixtures and cursor not in keep_nodes:
            keep_nodes.add(cursor)
            cursor = mixtures[cursor].get('parent')
    keep_events = set()
    for node_id in keep_nodes:
        event_id = mixtures[node_id].get('event')
        if event_id:
            keep_events.add(event_id)
    transitions = [item for item in network.get('transitions') or []
                   if item.get('source') in keep_nodes and item.get('target') in keep_nodes]
    for item in transitions:
        if item.get('event'):
            keep_events.add(item['event'])
    tokens = {token for node_id in keep_nodes for token in mixtures[node_id]['tokens']}
    for event_id in keep_events:
        edge = events.get(event_id) or {}
        tokens.update(edge.get('reactant_tokens') or [])
        tokens.update(edge.get('product_tokens') or [])
    groups = {}
    for key, values in (network.get('chemical_state_groups') or {}).items():
        kept = [item for item in values if item in keep_nodes]
        if kept:
            groups[key] = kept
    stored['network'] = {
        'species': {token: network['species'][token] for token in tokens if token in network.get('species', {})},
        'events': {event_id: events[event_id] for event_id in keep_events if event_id in events},
        'mixtures': {node_id: mixtures[node_id] for node_id in keep_nodes},
        'transitions': transitions,
        'chemical_state_groups': groups}
    if 'electronic_states' in stored:
        stored['electronic_states'] = {token: stored['electronic_states'][token]
                                       for token in tokens if token in stored['electronic_states']}
    stored['atom_provenance'] = recorded_provenance(stored)
    return stored


def recorded_provenance(result, network=None):
    """Atom origins implied by the mixtures actually stored in a result."""
    network = network or _network(result)
    for node in result['network']['mixtures'].values():
        for token in node['tokens']:
            _fingerprint(network, token)
    job = normalize_job(result['job'])
    supplied, ledger = _source_roles(job, _make_network(job))
    provenance = {str(atom_map): {'source_id': item['source_id'], 'role': item['role']}
                  for item in ledger for atom_map in item['atom_maps']}
    provenance = _grow_provenance(network, supplied, provenance)
    for edge in result['network']['events'].values():
        provenance = _grow_oxygen_provenance(edge, provenance)
    for node in result['network']['mixtures'].values():
        provenance = _grow_provenance(network, node['tokens'], provenance)
    return provenance


def capabilities():
    return UnifiedReactionNetwork().capability_report()


def _network(result):
    network = _make_network(result['job'])
    # Snapshot/template values are immutable by contract; copy mutable
    # descriptor headers without duplicating the entire content-addressed pool.
    # Ordinary G| metadata is a performance cache, not independent evidence:
    # rebuild it from the mapped graph encoded by the token when needed.
    network.descriptors.update({token: dict(value) for token, value in
                                result.get('electronic_states', {}).items()
                                if not token.startswith('G|')})
    if hasattr(network, 'restore_runtime_state'):
        network.restore_runtime_state(result.get('network_runtime_state', {}))
    return network


def verify_result(result):
    """Independently replay every stored edge and full-mixture transition."""
    if result.get('schema_version') != RESULT_VERSION:
        raise ValueError('Unsupported mechanism result schema; regenerate with the current engine')
    if result.get('input_sha256') != _digest({k: v for k, v in result['job'].items() if k != 'search'}):
        raise ValueError('Saved result query/material input digest differs')
    job = normalize_job(result['job'])
    if _json(job) != _json(result['job']):
        raise ValueError('Saved result job is not normalized')
    network = _network(result)
    for token, saved in result.get('electronic_states', {}).items():
        if token.startswith('G|') and _json(saved) != _json(network.descriptor(token)):
            raise ValueError('Saved ordinary-molecule metadata differs from its mapped token')
    supplied_network = _make_network(job)
    supplied, ledger = _source_roles(job, supplied_network)
    from collections import Counter, defaultdict, deque
    if Counter(result['initial_tokens']) != Counter(supplied):
        raise ValueError('Initial material does not match the supplied task inventory')
    if _json(result.get('input_ledger')) != _json(ledger):
        raise ValueError('Initial material source ledger differs from the supplied task')
    pairs = _pair_annotations(network, supplied, job.get('ion_pairs', []), strict=True)
    if result.get('initial_ion_pairs', []) != pairs:
        raise ValueError('Initial ion-pair annotations differ from the supplied material')
    if any(_fingerprint(network, token) != _fingerprint(supplied_network, token) for token in supplied):
        raise ValueError('Initial structure/electronic descriptor differs from the supplied task')
    if any(_json(network.descriptor(token)) != _json(supplied_network.descriptor(token))
           for token in supplied):
        raise ValueError('Initial context/provider/source descriptor differs from the supplied task')
    selector = Selector(network)
    events = result['network']['events']
    checked = []
    for event_id, edge in events.items():
        if edge.get('event_kind') == OXYGEN_SUPPLY:
            if event_id != _digest(edge):
                raise ValueError('Stored ambient supply identifier differs from event digest')
            continue  # independently regenerated from every referenced source mixture below
        try:
            if hasattr(network, 'validate_event'):
                network.validate_event(edge)
            else:
                from .reaction_engine import validate_event
                validate_event(edge)
        except Exception as error:
            from search_observer import EnumerationBudgetReached, truncation_note
            if not isinstance(error, EnumerationBudgetReached):
                raise
            return {'schema_version': 'mechanism-verification-v1', 'status': 'truncated',
                    'events_verified': len(checked),
                    'transitions_verified': 0, 'paths_replayed': 0, 'no_DFT': True,
                    'truncation_note': truncation_note(),
                    'scope': 'graph/state/inventory replay stopped at the enumeration time budget'}
        checked.append(event_id)
    verified_event_digests = {_digest(edge) for edge in events.values()}
    mixtures = result['network']['mixtures']
    initial_id = result.get('initial_mixture_id')
    if initial_id not in mixtures or Counter(mixtures[initial_id]['tokens']) != Counter(supplied):
        raise ValueError('Missing or inconsistent initial mixture identity')
    if mixtures[initial_id].get('photons') != 0:
        raise ValueError('Initial mixture cannot contain unrecorded absorbed photons')
    photon_limit = job['conditions']['max_photons']
    if any(isinstance(node.get('photons'), bool) or not isinstance(node.get('photons'), int) or node['photons'] < 0
           or (type(photon_limit) is int and photon_limit > 0 and node['photons'] > photon_limit) for node in mixtures.values()):
        raise ValueError('Mixture photon history is missing or outside the supplied budget')
    used_tokens = {token for node in mixtures.values() for token in node['tokens']}
    # Derive cached resonance diagnostics independently, including states that
    # were not part of the initial inventory. They are not chemistry edits.
    for token in used_tokens:
        _fingerprint(network, token)
    def same_public_descriptor(token):
        public = result['network']['species'][token]
        actual = network.descriptor(token)
        # fingerprint() can lazily add this derived diagnostic after export.
        # Absence is allowed; a supplied value must still be truthful.
        diagnostic = 'resonance_truncated'
        if diagnostic in public and public[diagnostic] != actual.get(diagnostic):
            return False
        return _json({k: v for k, v in public.items() if k != diagnostic}) == _json(
            {k: v for k, v in actual.items() if k != diagnostic})
    if set(result['network']['species']) != used_tokens or any(
            not same_public_descriptor(token) for token in used_tokens):
        raise ValueError('Public species table differs from the executable mixture descriptors')
    provenance = recorded_provenance(result, network)
    if _json(result.get('atom_provenance')) != _json(provenance):
        raise ValueError('Saved atom origins differ from supplied material and context expansions')
    outgoing, referenced_events = defaultdict(list), set()
    for transition in result['network']['transitions']:
        if (transition.get('source') not in mixtures or transition.get('target') not in mixtures
                or transition.get('event') not in events):
            raise ValueError('Stored transition references an unknown mixture or event')
        before = mixtures[transition['source']]['tokens']
        after = mixtures[transition['target']]['tokens']
        edge = events[transition['event']]
        referenced_events.add(transition['event'])
        outgoing[transition['source']].append(transition['target'])
        if mixtures[transition['target']]['photons'] != (mixtures[transition['source']]['photons']
                                                       + edge.get('photons', 0)):
            raise ValueError('Stored transition photon history differs from the actual event')
        from collections import Counter
        consumed = Counter(edge['reactant_tokens'])
        if consumed-Counter(before):
            raise ValueError('Stored transition consumes noncoexisting reactants')
        expected = Counter(before)-consumed
        expected.update(edge['product_tokens'])
        if expected != Counter(after):
            raise ValueError('Stored mixture transition differs from event products')
        if edge.get('event_kind') == OXYGEN_SUPPLY:
            candidate = _oxygen_supply(job, network, before)
            if candidate is None or _json(_intern_edge(network, candidate)) != _json(edge):
                raise ValueError('Stored ambient supply differs from the declared reservoir')
            if transition['event'] not in checked:
                checked.append(transition['event'])
        _verify_inventory_transition(network, before, after, edge)
    if referenced_events != set(events):
        raise ValueError('Stored event has no executable mixture transition')
    reachable, todo = {initial_id}, deque([initial_id])
    while todo:
        for target in outgoing[todo.popleft()]:
            if target not in reachable:
                reachable.add(target); todo.append(target)
    if reachable != set(mixtures):
        raise ValueError('Stored mixture is not reachable from the supplied initial material')
    if pairs:
        for node_id, node in mixtures.items():
            expected_pairs = _pair_annotations(network, node['tokens'], pairs)
            recorded_pairs = pairs if node_id == initial_id else node.get('ion_pairs')
            if recorded_pairs != expected_pairs:
                raise ValueError('Mixture ion-pair annotations were not revalidated after the event')
    for path in result['paths']:
        from collections import Counter
        state = Counter(result['initial_tokens'])
        for edge in path['steps']:
            if _digest(edge) not in verified_event_digests:
                raise ValueError('Selected path step differs from independently verified network events')
            if Counter(edge['reactant_tokens'])-state:
                raise ValueError('Selected path cannot replay from initial material')
            state.subtract(edge['reactant_tokens'])
            state.update(edge['product_tokens'])
            state += Counter()
        if state != Counter(path['final_tokens']) or not goal_still_met(network, path, job, state):
            raise ValueError('Selected path endpoint differs')
        endpoint = mixtures.get(path.get('node_id'))
        if (endpoint is None or Counter(endpoint['tokens']) != state
                or endpoint['photons'] != path['photons']):
            raise ValueError('Selected path is not attached to its actual mixture endpoint')
        if pairs and path.get('final_ion_pair_annotations') != _pair_annotations(
                network, path['final_tokens'], pairs):
            raise ValueError('Selected path ion-pair endpoint differs from actual material')
        expected_origins = {str(k[2]): provenance[str(k[2])]
                            for k in _inventory(network, path['final_tokens'])}
        if _json(path.get('atom_provenance')) != _json(expected_origins):
            raise ValueError('Selected path atom origins differ from actual final material')
        if sum(e.get('photons', 0) for e in path['steps']) != path['photons']:
            raise ValueError('Selected path photon count differs')
        if type(photon_limit) is int and photon_limit > 0 and path['photons'] > photon_limit:
            raise ValueError('Selected path exceeds the supplied photon budget')
        if not goal_dependencies_match(network, path, job):
            raise ValueError('Selected path target dependency cannot be independently reconstructed')
        if not goal_constraints_met(network, path, job, selector):
            raise ValueError('Selected path does not satisfy its saved intermediate constraints')
        endpoint_check = _endpoint_status(network, path['final_tokens'], job,
            steps=path['steps'], initial=result['initial_tokens'],
            dependency_indices=path['target_dependency']['event_indices'])
        saved_endpoint = dict(path.get('endpoint', {}))
        if saved_endpoint:
            # Older results without this opt-in prior retain their original
            # semantics; new aqueous-reference results must record it.
            saved_endpoint.setdefault('product_skeletons_complete', endpoint_check['product_skeletons_complete'])
            if job.get('conditions', {}).get('acid_base_reference', 'none') == 'none':
                saved_endpoint.setdefault('acid_base_reference', 'none')
                saved_endpoint.setdefault('acid_base_relaxation_pending', [])
        if (not endpoint_check['complete'] or
                ('endpoint' in path and _json(saved_endpoint) != _json(endpoint_check)) or
                (job.get('endpoint', {}).get('level', 'local') != 'local' and 'endpoint' not in path)):
            raise ValueError('Selected path endpoint predicates or catalyst cycle do not verify')
        participation = {
            'full': summarize_participation(network, path['steps'], ledger, path['final_tokens']),
            'target_dependency': summarize_participation(network, path['steps'], ledger,
                path['final_tokens'], event_indices=path['target_dependency']['event_indices'])}
        if _json(path.get('condition_participation')) != _json(participation):
            raise ValueError('Selected path condition participation differs from recorded atom/state edits')
    return {'schema_version': 'mechanism-verification-v1', 'status': 'passed',
            'events_verified': len(checked), 'transitions_verified': len(result['network']['transitions']),
            'paths_replayed': len(result['paths']), 'no_DFT': True,
            'scope': 'graph/state/inventory replay; not a proof of a PES or reaction rate'}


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


def attach_calculation_result(result, event_id, calculation):
    """Append an external computational assessment without replacing history."""
    if event_id not in result['network']['events']:
        raise ValueError('Unknown source event ID')
    if calculation.get('verdict') not in ('confirmed', 'rejected', 'revised', 'inconclusive'):
        raise ValueError('External verdict must be confirmed/rejected/revised/inconclusive')
    if not calculation.get('provenance'):
        raise ValueError('An external calculation assessment needs provenance')
    amended = deepcopy(result)
    record = deepcopy(calculation)
    record['source_event_id'] = event_id
    record['assessment_id'] = hashlib.sha256(_json(record).encode()).hexdigest()
    if record['verdict'] == 'revised' and not record.get('proposed_event'):
        raise ValueError('A revised assessment must provide the proposed event')
    if record.get('proposed_event'):
        network = _network(result)
        if hasattr(network, 'validate_event'):
            network.validate_event(record['proposed_event'])
        else:
            from .reaction_engine import validate_event
            validate_event(record['proposed_event'])
    amended.setdefault('external_assessments', []).append(record)
    original_event_digest = _digest(amended['network']['events'][event_id])
    amended['network']['events'][event_id].setdefault('external_assessment_ids', []).append(record['assessment_id'])
    # JSON round trips remove Python object aliases between network events
    # and copied path steps. Keep the version relation identical in both.
    for path in amended['paths']:
        for step in path['steps']:
            if _digest(step) == original_event_digest:
                step.setdefault('external_assessment_ids', []).append(record['assessment_id'])
    return amended


def export_visualization_data(result):
    return {'schema_version': 'mechanism-visualization-v1',
            'job': deepcopy(result['job']), 'network': deepcopy(result['network']),
            'paths': deepcopy(result['paths']), 'input_ledger': deepcopy(result['input_ledger']),
            'source_sha256': deepcopy(result['source_sha256']),
            'display_policy': {'keep_original_continuation_ports': True,
                               'preserve_coexisting_reactant_product_hyperedges': True,
                               'unknown_energy_label': 'pending', 'no_invented_caps': True}}


def cli_operation(command, argv):
    parser = argparse.ArgumentParser(description='Mechanism '+command+' interface')
    if command != 'capabilities':
        parser.add_argument('input', type=Path)
    if command == 'export':
        parser.add_argument('--kind', choices=('qm', 'visualization'), required=True)
        parser.add_argument('--event', action='append')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args(argv)
    if command == 'capabilities':
        value = capabilities()
    else:
        # json.load reads from a file stream without holding a separate
        # Path.read_text result; the stdlib decoder can still allocate the
        # complete decoded object/text internally.
        with args.input.open('r', encoding='utf-8') as stream:
            result = json.load(stream)
        if command == 'verify':
            value = verify_result(result)
        elif args.kind == 'qm':
            value = export_qm_requests(result, args.event)
        else:
            value = export_visualization_data(result)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('w', encoding='utf-8') as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
        print(json.dumps({'operation': command, 'output': str(args.out)}, ensure_ascii=True))
    else:
        json.dump(value, sys.stdout, ensure_ascii=True, indent=2)
        print()
