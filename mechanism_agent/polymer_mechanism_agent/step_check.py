"""Check one proposed step against the engine's own event list.

The model names the bonds or the product. This module does not invent a
second rule set: a step is legal only when the search enumeration returns it.
"""
from collections import Counter
import sys
from pathlib import Path

from rdkit import Chem

_kernel = Path(__file__).resolve().parents[2] / 'mechanism'
if (_kernel / 'disk_backend').is_dir() and str(_kernel) not in sys.path:
    sys.path.insert(0, str(_kernel))

from disk_backend.src.mechanism_search import (
    Selector, _initial_session, _make_network, _mol, _step_consumes_dioxygen,
    enumerate_legal_events, event_signature, follow_edge, normalize_job, publish_chain)


def _bond_key(edge):
    maps = edge.get('source_atom_maps') or []
    bonds = []
    for edit in edge.get('physical_edits') or []:
        pair = tuple(sorted(maps[index] for index in edit.get('atoms') or [] if isinstance(index, int) and index < len(maps)))
        bonds.append((pair, edit.get('before'), edit.get('after')))
    return tuple(sorted(bonds, key=str))


def _proposal_key(changes):
    bonds = []
    for edit in changes or []:
        pair = tuple(sorted(int(number) for number in edit['atom_maps']))
        bonds.append((pair, edit['before'], edit['after']))
    return tuple(sorted(bonds, key=str))


def _plain_smiles(mol):
    copy = Chem.Mol(mol)
    for atom in copy.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(copy))


def _product_key(network, edge):
    return tuple(sorted(_plain_smiles(_mol(network, token)) for token in edge.get('product_tokens') or []))


def describe_event(network, edge):
    """Readable bond and site record for one legal event."""
    maps = edge.get('source_atom_maps') or []
    changes = []
    for edit in edge.get('physical_edits') or []:
        pair = [maps[index] for index in edit.get('atoms') or [] if isinstance(index, int) and index < len(maps)]
        changes.append({'atom_maps': pair, 'before': edit.get('before'), 'after': edit.get('after')})
    return {'family': edge.get('family'), 'rule_id': edge.get('rule_id'), 'event_kind': edge.get('event_kind'),
            'photons': int(edge.get('photons') or 0),
            'consumes_oxygen': bool(_step_consumes_dioxygen(edge, network)),
            'bond_changes': changes,
            'products': list(_product_key(network, edge))}


def _overlap(proposal, edge):
    if not proposal:
        return 0
    wanted = {bond[0] for bond in proposal}
    seen = {bond[0] for bond in _bond_key(edge)}
    return len(wanted & seen)


_LEDGERS = {}


def ledger_for(directory, job, signatures):
    """Reuse the in-process chain, or rebuild it from the saved signatures."""
    from disk_backend.src.mechanism_search import _digest
    prepared = normalize_job(job)
    stamp = _digest({key: value for key, value in prepared.items() if key != 'search'})
    live = _LEDGERS.get(directory)
    if live and live['stamp'] == stamp:
        return live['ledger']
    ledger = open_ledger(prepared)
    replay(ledger, signatures or [])
    _LEDGERS[directory] = {'stamp': stamp, 'ledger': ledger}
    return ledger


def open_ledger(job):
    """Start a chain at the task's initial mixture."""
    job = normalize_job(job)
    network = _make_network(job)
    session = _initial_session(job, network)
    return {'job': job, 'network': network, 'session': session,
            'selector': Selector(network), 'node_id': session['root_id'], 'edges': []}


def species_view(network, tokens):
    rows = []
    for token in tokens:
        mol = _mol(network, token)
        mapped = Chem.MolToSmiles(mol)
        rows.append({'token_kind': token.split('|', 1)[0], 'smiles': _plain_smiles(mol), 'mapped_smiles': mapped})
    return rows


def signature_text(edge):
    import json
    return json.dumps(event_signature(edge))


def _find_signature(ledger, signature):
    network, session, node_id = ledger['network'], ledger['session'], ledger['node_id']
    node = session['nodes'][node_id]
    for edge in enumerate_legal_events(network, ledger['job'], node['tokens'], node['photons']):
        if signature_text(edge) == signature:
            return edge
    return None


def replay(ledger, signatures):
    for signature in signatures:
        edge = _find_signature(ledger, signature)
        if edge is None:
            raise ValueError('A saved step is no longer a legal event of its state')
        ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'], ledger['node_id'], edge)
        ledger['edges'].append(edge)


def mixture_job(base, network, tokens, target_smiles, depth, budget):
    """A small search whose starting mixture is this state, not the original polymer."""
    from copy import deepcopy
    job = {'schema_version': 'mechanism-job-v1', 'mode': 'paths', 'reactants': [], 'contexts': [],
           'target': {'smiles': target_smiles, 'scope': (base.get('target') or {}).get('scope', 'molecule')},
           'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
           'conditions': deepcopy(base['conditions']),
           'search': {**base['search'], 'depth': depth, 'budget': budget, 'stop_after_paths': 1,
                      'time_budget_seconds': None, 'strategy': 'adaptive'}}
    for token in tokens:
        descriptor = network.descriptor(token)
        if token.startswith('C|'):
            job['contexts'].append({'id': 'window', 'snapshot': descriptor['snapshot'],
                                    'provider': descriptor.get('provider')})
            continue
        item = {'smiles': Chem.MolToSmiles(_mol(network, token)), 'count': 1, 'role': 'reactant'}
        if descriptor.get('term'):
            item['oxygen_term'] = descriptor['term']
            item['role'] = 'oxygen'
        job['reactants'].append(item)
    return job


def check_step(ledger, proposal):
    """Match one proposal to a legal event and advance the chain when it hits."""
    network, session, node_id = ledger['network'], ledger['session'], ledger['node_id']
    node = session['nodes'][node_id]
    changes = proposal.get('bond_changes')
    products = proposal.get('products')
    facts = {}
    if products:
        from polymer_mechanism_agent.session import target_element_problem
        feed = mixture_job(ledger['job'], network, node['tokens'], products[0], 1, 1)
        problem = target_element_problem(feed, '.'.join(products), facts=facts)
        if problem:
            return {**facts, 'status': 'rejected', 'validated': False, 'reason': problem}
    events = enumerate_legal_events(network, ledger['job'], node['tokens'], node['photons'])
    if not changes and not products:
        raise ValueError('Give bond_changes or products for the step you want checked')
    wanted_bonds = _proposal_key(changes) if changes else None
    def canon(text):
        parsed = Chem.MolFromSmiles(text)
        return _plain_smiles(parsed) if parsed is not None else text
    wanted_products = tuple(sorted(canon(item) for item in products)) if products else None
    family = proposal.get('family')
    photons = proposal.get('photons')
    oxygen = proposal.get('consumes_oxygen')
    matches = []
    for edge in events:
        if family and family not in (edge.get('family'),edge.get('rule_id')):
            continue
        if photons is not None and int(edge.get('photons') or 0) != int(photons):
            continue
        if oxygen is not None and bool(_step_consumes_dioxygen(edge, network)) != bool(oxygen):
            continue
        if wanted_bonds is not None and _bond_key(edge) != wanted_bonds:
            continue
        if wanted_products is not None:
            after = Counter(node['tokens']) - Counter(edge['reactant_tokens'])
            after.update(edge['product_tokens'])
            mixture = tuple(sorted(_plain_smiles(_mol(network, token)) for token in after.elements()))
            if wanted_products not in (_product_key(network, edge), mixture):
                continue
        matches.append(edge)
    if len(matches) != 1:
        ranked = sorted(events, key=lambda edge: (-_overlap(wanted_bonds, edge), edge.get('family') or ''))
        seen, nearby = set(), []
        for edge in ranked:
            key = event_signature(edge)
            if key in seen:
                continue
            seen.add(key)
            nearby.append(describe_event(network, edge))
            if len(nearby) >= 12:
                break
        families = Counter(edge.get('family') for edge in events)
        return {**facts, 'status': 'rejected' if not matches else 'ambiguous',
                'reason': ('No enumerated event has those bond changes or products'
                           if not matches else 'More than one legal event matches; name the family or the bonds'),
                'legal_event_count': len(events),
                'families': dict(families),
                'nearby_legal_events': nearby,
                'state_id': proposal.get('state_id') or 'current'}
    edge = matches[0]
    child = follow_edge(session, network, ledger['selector'], node_id, edge)
    ledger['node_id'] = child
    ledger['edges'].append(edge)
    reached = bool(session['paths'])
    result = publish_chain(ledger['job'], ledger['edges']) if reached else None
    return {**facts, 'status': 'accepted', 'event': describe_event(network, edge),
            'signature': signature_text(edge),
            'state': species_view(network, session['nodes'][child]['tokens']),
            'photons': session['nodes'][child]['photons'],
            'steps': len(ledger['edges']),
            'target_reached': reached,
            'result': result}


def run_gap(ledger, target_smiles, depth, budget):
    """Search only from the current mixture toward one target, then verify each step."""
    from disk_backend.src.mechanism_search import run_job
    node = ledger['session']['nodes'][ledger['node_id']]
    smiles = target_smiles or (ledger['job'].get('target') or {}).get('smiles')
    if not smiles:
        raise ValueError('A gap search needs target_smiles or a task target')
    depth = 4 if depth is None else int(depth)
    budget = 40 if budget is None else int(budget)
    if depth < 1 or budget < 1:
        raise ValueError('Gap depth and budget must be positive')
    gap = mixture_job(ledger['job'], ledger['network'], node['tokens'], smiles, depth, budget)
    from polymer_mechanism_agent.session import target_element_problem
    facts = {}
    problem = target_element_problem(gap, facts=facts)
    if problem:
        return {**facts, 'status': 'rejected', 'validated': False, 'reason': problem}
    found = run_job(gap)
    applied, pending = [], []
    path = (found.get('paths') or [None])[0]
    if path:
        for step in path['steps']:
            signature = signature_text(step)
            edge = _find_signature(ledger, signature)
            if edge is None:
                pending.append(step.get('family'))
                break
            ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'],
                                            ledger['node_id'], edge)
            ledger['edges'].append(edge)
            applied.append({'signature': signature, **describe_event(ledger['network'], edge)})
    reached = bool(ledger['session']['paths'])
    result = publish_chain(ledger['job'], ledger['edges']) if reached else None
    return {**facts, 'status': 'hit' if path else 'no_hit', 'stop_reason': found.get('stop_reason'),
            'expanded': found.get('expanded'), 'applied_steps': applied,
            'unapplied_families': pending, 'target_reached': reached, 'result': result,
            'signatures': [step['signature'] for step in applied]}
