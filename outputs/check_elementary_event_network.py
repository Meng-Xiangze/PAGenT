"""End-to-end checks of explicit states and elementary event bookkeeping.

This validates graph/event semantics, not the existence of reaction minima,
transition states, spectroscopic assignments, rates, or a PBAT mechanism.
"""
from collections import Counter

import networkx as nx

from elementary_event_network import ElementaryBondNetwork
from reaction_rules_v3 import molecule


def attributed_graph(smiles):
    mol = molecule(smiles)
    graph = nx.Graph()
    for atom in mol.GetAtoms():
        graph.add_node(atom.GetIdx(), element=atom.GetSymbol(),
                       atom_map=atom.GetAtomMapNum(), isotope=atom.GetIsotope(),
                       charge=atom.GetFormalCharge())
    for bond in mol.GetBonds():
        graph.add_edge(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(),
                       order=int(bond.GetBondTypeAsDouble()))
    return graph


def check_event_graph(event):
    """Check atom maps and that recorded net edits reconstruct the product.

    Bond orders may change in an electronic representation without being a
    physical cleavage. Radical labels are intentionally not compared here.
    """
    before = attributed_graph('.'.join(event['reactants']))
    after = attributed_graph('.'.join(event['products']))
    attributes = lambda graph: Counter(tuple(sorted(a.items())) for _, a in graph.nodes(data=True))
    assert attributes(before) == attributes(after), event['family']
    reconstructed = before.copy()
    for edit in event['edits']:
        a, b = edit['atoms']
        old = reconstructed.get_edge_data(a, b, {}).get('order', 0)
        assert old == edit['before'], (event['family'], edit, old)
        if reconstructed.has_edge(a, b):
            reconstructed.remove_edge(a, b)
        if edit['after']:
            reconstructed.add_edge(a, b, order=edit['after'])
    matcher = nx.algorithms.isomorphism.GraphMatcher(
        reconstructed, after, node_match=lambda a, b: a == b,
        edge_match=lambda a, b: a == b)
    assert matcher.is_isomorphic(), (event['family'], event['edits'])


def one_family(events, family):
    matches = [event for event in events if event['family'] == family]
    assert len(matches) == 1, (family, [event['family'] for event in events])
    return matches[0]


network = ElementaryBondNetwork(limit=100, atom_limit=28)
carbonyl = network.initial('[CH2:1]=[O:2]')
absorption = one_family(network.excitation(carbonyl), 'carbonyl diradical excitation')
singlet_sn = absorption['product_tokens'][0]
assert absorption['event_kind'] == 'photon_absorption' and absorption['photons'] == 1
assert not absorption['physical_edits'] and absorption['electronic_representation_edits']
assert network.descriptor(singlet_sn)['spin'] == 'singlet'
assert network.descriptor(singlet_sn)['manifold'] == 'Sn_unresolved'
assert not network.excitation(singlet_sn)

ic = one_family(network.state_channels((singlet_sn,)), 'conditional internal conversion')
singlet_s1 = ic['product_tokens'][0]
assert ic['event_kind'] == 'electronic_transition' and ic['photons'] == 0
assert network.descriptor(singlet_s1)['manifold'] == 'S1_model'
assert network.descriptor(singlet_s1)['spin'] == 'singlet'

isc = one_family(network.state_channels((singlet_s1,)), 'conditional intersystem crossing')
triplet = isc['product_tokens'][0]
assert isc['event_kind'] == 'electronic_transition' and isc['photons'] == 0
assert network.descriptor(triplet)['manifold'] == 'T1_model'
assert network.descriptor(triplet)['spin'] == 'triplet'
assert len({singlet_sn, singlet_s1, triplet}) == 3

oxygen_x = network.initial('[O:3]=[O:4]')
assert network.descriptor(oxygen_x)['term'] == 'X3Sigma_g-'
assert not network.excitation(oxygen_x)
assert not network.excitation(network.initial('[OH]'))
transfer = one_family(network.state_channels((triplet, oxygen_x)), 'conditional triplet energy transfer')
assert transfer['photons'] == 0
assert transfer['energetic_feasibility'] == 'pending donor triplet excitation energy'
oxygen_a = next(t for t in transfer['product_tokens'] if t.startswith('O|'))
assert network.descriptor(oxygen_a)['term'] == 'a1Delta_g'
assert network.descriptor(oxygen_a)['spin'] == 'singlet'
assert not transfer['physical_edits']
for event in (absorption, ic, isc, transfer):
    check_event_graph(event)
    assert event['energy']['dH_state_aware_kJ_mol'] is None
    assert event['energy']['state_energy_status'] == 'pending'
assert sum(event['photons'] for event in (absorption, ic, isc, transfer)) == 1

# The alternative neutral diradical O2 drawing denotes the same selected
# electronic term. Its explicit normalization is notation only, not a real
# process; following it enables the same term-specific events.
oxygen_single = network.initial('[O:3][O:4]')
assert network.descriptor(oxygen_single)['term'] == 'X3Sigma_g-'
assert network.potential_model(oxygen_single)['state_offset_kJ_mol'] == 0
normalization = one_family(network.state_channels((oxygen_single,)), 'O2 electronic representation normalization')
assert normalization['physical_event'] is False and normalization['photons'] == 0
assert not normalization['physical_edits'] and normalization['electronic_representation_edits']
oxygen_normalized = normalization['product_tokens'][0]
assert network.descriptor(oxygen_normalized)['term'] == 'X3Sigma_g-'
check_event_graph(normalization)
single_transfer = one_family(network.state_channels((triplet, oxygen_normalized)), 'conditional triplet energy transfer')
assert any(x.get('term') == 'a1Delta_g' for x in single_transfer['product_states'])
check_event_graph(single_transfer)
atomic_h = network.initial('[H]')
assert any(e['family'] == 'radical addition to pi bond' for e in network.candidates((atomic_h, oxygen_x)))
assert not network.candidates((atomic_h, oxygen_single))
assert any(e['family'] == 'radical addition to pi bond' for e in network.candidates((atomic_h, oxygen_normalized)))

# Hydrogen placement in a SMILES is a representation choice: molecule
# ownership for an intermolecular event must not depend on implicit H order.
implicit_methyl = network.initial('[CH3]')
explicit_methyl = network.initial('[H][C]([H])[H]')
assert any(e['family'] == 'radical addition to pi bond' for e in network.candidates((explicit_methyl, oxygen_x)))
assert any(e['family'] == 'radical addition to pi bond' for e in network.candidates((implicit_methyl, oxygen_x)))

# An unspecified O2 term is neither silently X nor eligible for triplet-only
# chemical and energy-transfer rules.
unknown_oxygen = network.ordinary('[O:3]=[O:4]')
assert unknown_oxygen != oxygen_x
assert network.descriptor(unknown_oxygen)['term'] == 'unknown'
assert network.potential_model(unknown_oxygen)['state_offset_kJ_mol'] is None
assert not network.candidates((network.initial('[CH3:5]'), unknown_oxygen))
assert not network.state_channels((triplet, unknown_oxygen))
assert not network.candidates((network.initial('[CH3:5]'), oxygen_a))

# Generate O2 chemically to ensure the rule engine itself does not assign X.
ho2 = network.initial('[H]O[O]')
evolving_oxygen = [event for event in network.candidates((ho2, ho2))
                   if any(x.get('term') == 'unknown' for x in event['product_states'])]
assert evolving_oxygen
for event in evolving_oxygen:
    check_event_graph(event)
    assert event['energy']['dH_state_aware_kJ_mol'] is None
    unknown = next(t for t in event['product_tokens'] if t.startswith('O|'))
    assert network.descriptor(unknown)['term'] == 'unknown'

# Absorption only prepares the peroxide state: the O-O bond remains until a
# distinct zero-photon cleavage, followed by explicit correlation release.
peroxide = network.initial('[CH3:10][O:11][O:12][H]')
peroxide_absorption = one_family(network.excitation(peroxide), 'peroxide electronic excitation')
peroxide_excited = peroxide_absorption['product_tokens'][0]
precursor = network.descriptor(peroxide_excited)
assert precursor['kind'] == 'peroxide_excited'
assert peroxide_absorption['photons'] == 1
assert not peroxide_absorption['edits'] and not peroxide_absorption['physical_edits']
assert precursor['electronic_occupation'] == 'unknown'
peroxide_graph = attributed_graph(precursor['graph'])
i, j = precursor['excitation_site']['atom_indices']
assert peroxide_graph[i][j]['order'] == 1
assert peroxide_graph.nodes[i]['element'] == peroxide_graph.nodes[j]['element'] == 'O'

cleavage = one_family(network.candidates((peroxide_excited,)), 'excited peroxide O-O cleavage')
ensemble = cleavage['product_tokens'][0]
assert cleavage['photons'] == 0 and 'bond_cleavage' in cleavage['event_operations']
assert cleavage['physical_edits'] == [{'atoms': [i, j], 'before': 1, 'after': 0}]
assert ensemble.startswith('E|')
assert network.descriptor(ensemble)['kind'] == 'correlated_fragment_ensemble'
assert not network.candidates((ensemble,))
release = one_family(network.state_channels((ensemble,)), 'fragment correlation release')
assert release['event_kind'] == 'fragment_separation' and release['photons'] == 0
assert len(release['product_tokens']) == 2 and all(t.startswith('E|') for t in release['product_tokens'])
assert all(network.descriptor(t)['kind'] == 'separated_fragment_pending' for t in release['product_tokens'])
assert release['stable_cage_minimum_asserted'] is False
for event in (peroxide_absorption, cleavage, release):
    check_event_graph(event)
    assert event['energy']['dH_state_aware_kJ_mol'] is None
assert sum(event['photons'] for event in (peroxide_absorption, cleavage, release)) == 1
for fragment in release['product_tokens']:
    relaxation = one_family(network.state_channels((fragment,)), 'product electronic relaxation')
    assert relaxation['event_kind'] == 'electronic_transition' and relaxation['photons'] == 0
    assert all(t.startswith('G|') for t in relaxation['product_tokens'])
    check_event_graph(relaxation)

# Chemical products of an excited reactant retain an explicit state until a
# distinct release or relaxation event, including closed-shell products.
excited_chemistry = network.candidates((singlet_sn,))
assert excited_chemistry
assert not any(event['family'] == 'radical recombination' and
               network.graph(event['product_tokens'][0]) == network.graph(carbonyl)
               for event in excited_chemistry)
for event in excited_chemistry:
    assert all(t.startswith('E|') for t in event['product_tokens'])
    assert event['photons'] == 0
    check_event_graph(event)
deactivation = one_family(network.state_channels((singlet_sn,)), 'conditional electronic deactivation')
assert deactivation['event_kind'] == 'electronic_transition' and deactivation['photons'] == 0
assert not deactivation['physical_edits']
check_event_graph(deactivation)

print('PASS carbonyl absorption -> IC -> ISC -> conditional O2 energy transfer: 1 photon total')
print('PASS chemically generated O2 stays unknown; unknown/singlet excluded from triplet-only chemistry')
print('PASS peroxide absorption, O-O cleavage and fragment-correlation release are separate events')
print('PASS explicit excited chemical products, atom conservation and representation-aware graph edits')
