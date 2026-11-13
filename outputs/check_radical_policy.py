"""Regression checks for the per-connected-species radical model policy."""
from ester_rules import EsterRules
from electronic_states import clone_electronic_state, oxygen_state, state_from_graph
from elementary_event_network import ElementaryBondNetwork
from photo_rules import PhotoRules
from reaction_rules_v3 import Rules, STATE_POLICY


def component_counts(info):
    return [sum(info['r'][i] for i in component) for component in info['components']]


assert STATE_POLICY['max_formal_unpaired_electrons_per_connected_species'] == 2
assert 'no total-system radical cap' in STATE_POLICY['radical_count_scope']

# Same connected molecule: three and four graph unpaired electrons excluded.
# Check both the shared core and the rule class used by the event network.
for rules_type in (Rules, EsterRules):
    for graph in ('[CH2][CH][CH2]', '[CH]C[CH]'):
        rules = rules_type(graph)
        assert rules.info(rules.initial) is None, (rules_type.__name__, graph)
    rules = rules_type('[CH2][CH2]')
    info = rules.info(rules.initial)
    assert info is not None and component_counts(info) == [2]

# Specifically test a proposed edit that increases one still-connected
# diradical to three; checking inputs alone would miss generated products.
rules = Rules('[CH2][CH2]')
info = rules.info(rules.initial)
carbon = next(i for i, element in enumerate(rules.elements) if element == 'C')
hydrogen = next(i for i in info['neighbors'][carbon] if rules.elements[i] == 'H')
edited = list(rules.initial)
edited[rules.ix(carbon, hydrogen)] = 0
assert rules.info(tuple(edited)) is None
for _, product, _ in rules.generate(rules.initial, info):
    assert all(count <= 2 for count in component_counts(product))

# Separate radicals are separate species, even when the total exceeds 4.
for radicals in (3, 5):
    rules = EsterRules('.'.join(['[CH3]'] * radicals))
    info = rules.info(rules.initial)
    assert info is not None and component_counts(info) == [1] * radicals
    assert sum(info['r']) == radicals

# The public search entry must reject a connected-species violation before
# it can become a G token, instead of failing later on a missing info record.
network = ElementaryBondNetwork()
for graph in ('[CH2][CH][CH2]', '[CH]C[CH]'):
    try:
        network.initial(graph)
    except ValueError as exc:
        assert 'at most two' in str(exc)
    else:
        raise AssertionError(('Invalid connected starting species was accepted', graph))
assert network.initial('[CH3].[CH3].[CH3]').startswith('G|')

# Isolated CO's formal Lewis charges remain allowed alongside radical species.
rules = EsterRules('[C-]#[O+].[CH3].[CH3].[CH3]')
info = rules.info(rules.initial)
assert info is not None and sorted(component_counts(info)) == [0, 1, 1, 1]

# Explicit multi-fragment state bookkeeping may sum to 3 without implying a
# triradical molecular species. Reject a genuinely connected triradical E.
rules = EsterRules('[CH3].[CH3].[CH3]')
ensemble = state_from_graph(rules, rules.initial, kind='correlated_fragment_ensemble',
                            parent=None, spin='unknown')
assert ensemble['unpaired_electrons'] == 3
assert ensemble['formal_graph_unpaired_by_component'] == [1, 1, 1]
rules = EsterRules('[CH2][CH][CH2]')
try:
    state_from_graph(rules, rules.initial, kind='reactive_diradical', parent=None)
except ValueError:
    pass
else:
    raise AssertionError('Connected triradical electronic graph must be rejected')

# Spin multiplicity is independent of the formal graph count: the same O2
# drawing represents X triplet or a singlet only when an explicit term is
# supplied; a carbonyl formal diradical can likewise model either S or T.
oxygen_graph_rules = Rules('O=O')
oxygen_graph = oxygen_graph_rules.info(oxygen_graph_rules.initial)
assert component_counts(oxygen_graph) == [0] and oxygen_graph['triplet_O2'] == 1
oxygen_x = oxygen_state('O=O', 'X3Sigma_g-')
oxygen_a = oxygen_state('O=O', 'a1Delta_g')
assert oxygen_x['spin'] == 'triplet' and oxygen_a['spin'] == 'singlet'
assert oxygen_x['graph'] == oxygen_a['graph'] and oxygen_x['state_key'] != oxygen_a['state_key']
rules = PhotoRules('C=O')
excited, _ = next(rules.elementary_absorptions(rules.initial, rules.info(rules.initial)))
triplet = clone_electronic_state(excited, spin='triplet', manifold='T1_model')
assert excited['formal_graph_unpaired_by_component'] == [2]
assert triplet['formal_graph_unpaired_by_component'] == [2]
assert excited['spin'] == 'singlet' and triplet['spin'] == 'triplet'

print('PASS per-species triradical exclusion; disconnected radical components remain allowed')
print('PASS generated products, neutral CO exception, explicit states, and independent O2 spin terms')
