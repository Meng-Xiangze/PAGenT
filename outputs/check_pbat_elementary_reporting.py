"""Check state-aware report auditing and persistent active/frozen replay."""
from bond_energy_model import BondEnergy
from electronic_states import oxygen_state
from normalize_pbat_elementary import replay_stateful, state_labels, render_stateful_fragments, normalize_candidate
from region_graph import RegionGraph
from pbat_models import build_model
from photo_rules import PhotoRules
from report_pbat_elementary import special_membership, audit, oxygen_count, oxygen_in_ensemble, all_allowed
from elementary_event_network import ElementaryBondNetwork

ground = oxygen_state(term='X3Sigma_g-')
singlet = oxygen_state(term='a1Delta_g')
pending = oxygen_state(term='unknown')
tokens = ['O|' + s['state_key'] for s in (ground, singlet, pending)]
states = dict(zip(tokens, (ground, singlet, pending)))
edge = {'reactant_tokens': [tokens[0]], 'product_tokens': [tokens[1]],
        'reactants': [ground['graph']], 'products': [singlet['graph']], 'edits': []}
initial, records = replay_stateful([tokens[0]], [edge], states)
assert not records[0]['edits']
assert state_labels(records[0]['before_components'], initial, states)[0]['oxygen_term'] == 'X3Sigma_g-'
assert state_labels(records[0]['after_components'], records[0]['after_core'], states)[0]['oxygen_term'] == 'a1Delta_g'
energy = BondEnergy()
def delta(a, b):
    return energy.reaction([a['graph']], [b['graph']], 0,
                           [energy.electronic_species(a)], [energy.electronic_species(b)])
known = delta(ground, singlet)
unknown = delta(ground, pending)
assert known['dH_bond_kJ_mol'] == 0
assert 90 < known['dH_state_aware_kJ_mol'] < 100
assert unknown['dH_state_aware_kJ_mol'] is None
assert not all_allowed(['G|[CH2][CH][CH2]'], [], {})
assert all_allowed(['G|[CH3].[CH3].[CH3]'], [], {})

# One electronically correlated token may contain multiple disconnected graph
# fragments; keep them bracketed until a no-photon cage-separation event.
pair = {'kind': 'correlated_fragment_ensemble', 'spin': 'unknown', 'graph': '[CH3].[OH]'}
pair_token = 'E|["correlated_fragment_ensemble","unknown","[CH3].[OH]","pending"]'
fragment_a = 'E|["separated_fragment_pending","unknown","[CH3]","pending"]'
fragment_b = 'E|["separated_fragment_pending","unknown","[OH]","pending"]'
pair_states = {pair_token: pair,
               fragment_a: {'kind': 'separated_fragment_pending', 'spin': 'unknown', 'graph': '[CH3]'},
               fragment_b: {'kind': 'separated_fragment_pending', 'spin': 'unknown', 'graph': '[OH]'}}
separation = {'reactant_tokens': [pair_token], 'product_tokens': [fragment_a, fragment_b],
              'reactants': ['[CH3].[OH]'], 'products': ['[CH3]', '[OH]'], 'edits': []}
initial, records = replay_stateful([pair_token], [separation], pair_states)
labels = state_labels(records[0]['before_components'], initial, pair_states)
region = RegionGraph(initial, set(initial))
drawings = render_stateful_fragments(initial, set(initial), region.view(), set(initial), labels)
assert len(drawings) == 1 and 'pair' in drawings[0]
assert len(records[0]['after_components']) == 2
after = state_labels(records[0]['after_components'], records[0]['after_core'], pair_states)
assert len(after) == 2 and all(s['kind'] == 'separated_fragment_pending' for s in after)
oxygen_pair = {'kind': 'correlated_fragment_ensemble', 'spin': 'unknown', 'graph': 'O=O.[CH3]'}
oxygen_pair_token = 'E|["correlated_fragment_ensemble","unknown","O=O.[CH3]"]'
assert oxygen_in_ensemble(oxygen_pair_token, {oxygen_pair_token: oxygen_pair}) == 1
assert oxygen_count([oxygen_pair_token], {oxygen_pair_token: oxygen_pair}) == 1

# Replay an actual PBAT-model single excitation through the A/F partitioner.
# This is a representation test only; no CO2 route or search goal is seeded.
model = build_model('AA')
photo = PhotoRules(model['smiles'])
info = photo.info(photo.initial)
excited, physical = next((s, e) for s, e in photo.elementary_absorptions(photo.initial, info)
                         if not (set(e['excitation_bond_maps']) & set(model['guard_maps'])))
ordinary = 'G|' + model['smiles']
excited_token = 'E|' + excited['state_key']
edge = {**physical, 'reactant_tokens': [ordinary], 'product_tokens': [excited_token],
        'reactants': [model['smiles']], 'products': [excited['graph']],
        'energy': energy.reaction([model['smiles']], [excited['graph']], 1,
                                  [energy.species(model['smiles'])], [energy.electronic_species(excited)])}
path = {'case': 'AA', 'start': [ordinary], 'steps': [edge], 'states': {excited_token: excited},
        'ph': 1, 'title': 'test', 'goal': 'test', 'file': 'test', 'index': 0,
        'original_step_numbers': [1], 'O2_net': 0, 'origins': [], 'flags': [], 'endpoint_energy': {}}
view = normalize_candidate(path)
assert len(view['steps']) == 1 and view['steps'][0]['photons'] == 1
assert view['steps'][0]['after_states'][0]['token'] == excited_token
net = ElementaryBondNetwork(limit=32, atom_limit=30)
peroxide = net.initial('COO')
co2 = net.initial('O=[C:7]=O')
photon = next(e for e in net.excitation(peroxide) if e['family'] == 'peroxide electronic excitation')
cleavage = next(e for e in net.candidates(tuple(photon['product_tokens'])) if e['family'] == 'excited peroxide O-O cleavage')
assert special_membership(cleavage, net.descriptors)
release = net.state_channels(tuple(cleavage['product_tokens']))[0]
assert release['event_kind'] == 'fragment_separation'
relaxations = [net.state_channels((t,))[0] for t in release['product_tokens'] if t.startswith('E|')]
fixture = {'states': net.descriptors, 'start': [peroxide, co2],
           'steps': [photon, cleavage, release] + relaxations, 'model': {'guard_maps': []},
           'ph': 1, 'origins': [{'C_map': 7}]}
assert audit(fixture)
_, replayed = replay_stateful([peroxide], [photon, cleavage, release] + relaxations, net.descriptors)
assert len(replayed[-1]['after_components']) == len(release['product_tokens'])

# Carbonyl alpha cleavage is one physical sigma scission with concurrent
# C=O depiction restoration, rather than a second photon or a tri-radical.
net = ElementaryBondNetwork(limit=64, atom_limit=30)
aldehyde = net.initial('CC=O')
co2 = net.initial('O=[C:7]=O')
photon = net.excitation(aldehyde)[0]
alpha = next(e for e in net.candidates(tuple(photon['product_tokens']))
             if e['family'] == 'excited carbonyl alpha cleavage')
assert alpha['photons'] == 0 and len(alpha['physical_edits']) == 1
assert alpha['physical_edits'][0]['before'] == 1 and alpha['physical_edits'][0]['after'] == 0
assert any(e['before'] == 1 and e['after'] == 2 for e in alpha['electronic_representation_edits'])
assert special_membership(alpha, net.descriptors)
fixture = {'states': net.descriptors, 'start': [aldehyde, co2], 'steps': [photon, alpha],
           'model': {'guard_maps': []}, 'ph': 1, 'origins': [{'C_map': 7}]}
assert all_allowed(fixture['start'], fixture['steps'], net.descriptors)
assert audit(fixture)
_, replayed = replay_stateful([aldehyde], [photon, alpha], net.descriptors)
assert len(replayed) == 2

# End-to-end audit of actual event emissions, including a state-only IC/ISC
# and an O2 energy transfer with electronic representation edits. The CO2 is
# just a spectator target in this unit fixture, never a generated PBAT route.
net = ElementaryBondNetwork(limit=32, atom_limit=30)
formaldehyde = net.initial('C=O')
oxygen = net.initial('O=O')
co2 = net.initial('O=[C:7]=O')
absorption = net.excitation(formaldehyde)[0]
excited_s = absorption['product_tokens'][0]
ic = net.state_channels((excited_s,))[0]
s1 = ic['product_tokens'][0]
isc = next(e for e in net.state_channels((s1,)) if 'crossing' in e['family'])
triplet = isc['product_tokens'][0]
transfer = net.state_channels(tuple(sorted((triplet, oxygen))))[0]
fixture = {'states': net.descriptors, 'start': [formaldehyde, oxygen, co2],
           'steps': [absorption, ic, isc, transfer], 'model': {'guard_maps': []},
           'ph': 1, 'origins': [{'C_map': 7}]}
assert audit(fixture)
assert fixture['endpoint_energy']['dH_state_aware_kJ_mol'] is not None

net = ElementaryBondNetwork(limit=32, atom_limit=80, guard_maps=model['guard_maps'])
polymer = net.initial(model['smiles'])
oxygen = net.initial('O=O')
absorption = net.excitation(polymer)[0]
ic = net.state_channels(tuple(absorption['product_tokens']))[0]
isc = net.state_channels(tuple(ic['product_tokens']))[0]
transfer = net.state_channels(tuple(sorted((isc['product_tokens'][0], oxygen))))[0]
path = {'case': 'AA', 'start': [polymer, oxygen], 'steps': [absorption, ic, isc, transfer],
        'states': net.descriptors, 'ph': 1, 'title': 'test', 'goal': 'test', 'file': 'test', 'index': 0,
        'original_step_numbers': [1, 2, 3, 4], 'O2_net': 0, 'origins': [], 'flags': [], 'endpoint_energy': {}}
view = normalize_candidate(path)
last = view['steps'][-1]
assert any(s['oxygen_term'] == 'X3Sigma_g-' for s in last['before_states'])
assert any(s['oxygen_term'] == 'a1Delta_g' for s in last['after_states'])
print('PASS O2 state, pending energies, fragment correlation, carbonyl alpha/peroxide rules and PBAT A/F replay')
