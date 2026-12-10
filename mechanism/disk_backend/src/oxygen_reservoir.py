"""Deterministic boundary exchange for an explicitly open dioxygen reservoir."""
from .chemical_state import atom_inventory

# Reserve a namespace, not a stock of atoms. Integers remain in RDKit's signed
# atom-map range, and the polymer allocator never draws from the upper range.
MAP_FLOOR = 1_000_000_000
MAP_MAX = 2_147_483_647
KIND = 'oxygen_reservoir_supply'
TERM_OPTIONS = frozenset(('X3Sigma_g-', 'a1Delta_g'))
SOURCE_ID = 'ambient_dioxygen'
ORIGIN_ROLE = 'oxidant'


def inventory(network, tokens):
    return network.inventory(tokens) if hasattr(network, 'inventory') else atom_inventory(
        [network.graph(token) for token in tokens])


def validate_config(conditions):
    if 'oxygen_reservoir' not in conditions:
        return
    config = conditions['oxygen_reservoir']
    if (not isinstance(config, dict) or set(config) != {'oxygen_term'} or
            not isinstance(config['oxygen_term'], str) or config['oxygen_term'] not in TERM_OPTIONS):
        raise ValueError('oxygen_reservoir needs an explicitly supported dioxygen term')


def supply_edge(job, network, tokens, *, only_if_none_free=True):
    """One fresh molecule of the recorded open oxygen supply.

    By default, only when no free molecule of that term remains. Search uses that
    default. A model supplement of another allowed molecule may pass
    only_if_none_free=False; map numbers still continue from the recorded supply.
    """
    config = job['conditions'].get('oxygen_reservoir')
    if not config or not tokens:
        return None
    term = config['oxygen_term']
    states = [network.descriptor(token) for token in tokens]
    if only_if_none_free and any(d.get('kind') == 'oxygen_electronic_state' and d.get('term') == term for d in states):
        return None
    if all(d.get('kind') == 'oxygen_electronic_state' for d in states):
        return None
    occupied = {key[2] for key in inventory(network, tokens)}
    prior = sorted(m for m in occupied if m >= MAP_FLOOR)
    if len(prior) % 2 or any(m != MAP_FLOOR+i for i, m in enumerate(prior)):
        raise ValueError('Current mixture has invalid ambient dioxygen map continuity')
    maps = [MAP_FLOOR+len(prior), MAP_FLOOR+len(prior)+1]
    if maps[1] > MAP_MAX:
        raise ValueError('Ambient dioxygen map namespace exhausted')
    mapped = f'[O:{maps[0]}]=[O:{maps[1]}]'
    token = network.ordinary(mapped, oxygen_term=term)
    return {'rule_id': 'environment.ambient_dioxygen_supply', 'rule_version': 1,
            'event_kind': KIND, 'family': 'ambient dioxygen supplied', 'physical_event': False,
            'photons': 0, 'reactant_tokens': [], 'product_tokens': [token],
            'reactants': [], 'products': [mapped], 'source_atom_maps': [],
            'physical_edits': [], 'radical_edits': [], 'charge_edits': [],
            'reservoir': {'source_id': SOURCE_ID, 'role': ORIGIN_ROLE, 'oxygen_term': term,
                          'occurrence': len(prior)//2+1, 'atom_maps': maps}}


def grow_provenance(edge, previous):
    """Record the boundary source before any reaction uses these atom maps."""
    if edge.get('event_kind') != KIND:
        return previous
    result = previous if getattr(previous, '_disk_mapping', False) else dict(previous)
    source = edge['reservoir']
    origin = {'source_id': SOURCE_ID, 'role': ORIGIN_ROLE, 'oxygen_term': source['oxygen_term'],
              'reservoir_occurrence': source['occurrence']}
    for atom_map in source['atom_maps']:
        key = str(atom_map)
        if key in result and result[key] != origin:
            raise ValueError('Ambient dioxygen map is already assigned to another atom source')
        result[key] = origin
    return result
