"""Generic path-search and event-history semantics; no literature/DFT."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from elementary_event_network import ElementaryBondNetwork
from search_reaction_paths import (PathConstraints, SpeciesMatcher, enumerate_paths,
                                   history_key, normalized_forms, search)


def fake_match(token, spec):
    return token == 'G|' + spec


def edge(reactant, products, family='test event', photons=0, physical_event=True):
    return {'family':family, 'reactant_tokens':(reactant,),
            'product_tokens':tuple('G|' + x for x in products),
            'photons':photons, 'physical_event':physical_event,
            'energy':{'dH_bond_kJ_mol':0.0}}


class FixtureNetwork:
    def __init__(self, transitions, photon_transitions=None):
        self.transitions = transitions
        self.photon_transitions = photon_transitions or {}

    def candidates(self, reactants):
        if len(reactants) != 1:
            return []
        token = reactants[0]
        return [edge(token, products) for products in self.transitions.get(token[2:], ())]

    def state_channels(self, reactants):
        return []

    def excitation(self, token):
        return [edge(token, products, family='photon fixture', photons=1)
                for products in self.photon_transitions.get(token[2:], ())]


# Exact and resonance matching: maps, H-explicit style, and resonance forms
# cannot silently change which ordinary chemical species is requested.
net = ElementaryBondNetwork()
match = SpeciesMatcher(net)
assert match(net.initial('[CH3:7]'), ('smiles', '[H][C]([H])[H]'))
assert match(net.initial('[CH2:7][CH:8]=[O:9]'), ('smiles', 'C=C[O]'))
assert set(normalized_forms('[CH2]C=O')) == set(normalized_forms('C=C[O]'))
assert match(net.initial('C1=CC=CC=C1'), ('smiles', 'c1ccccc1'))
assert match(net.initial('[CH3:7]'), ('smarts', '[CH3]'))
assert not match(net.initial('[CH3]'), ('smiles', 'C'))
assert match(net.initial('O=O'), ('smiles', '[O][O]'))  # O2 intermediate, any term.
oxygen_tracker = PathConstraints(('smiles', 'O=O'), matcher=match)
assert oxygen_tracker.is_target(net.initial('O=O'))  # Term-independent O2 goal.
oxygen_via = PathConstraints(('smiles', 'C'), via=(('smiles', 'O=O'),), matcher=match)
ho2 = net.initial('[H]O[O]')
oxygen_events = [e for e in net.candidates((ho2, ho2)) if any(t.startswith('O|') for t in e['product_tokens'])]
assert oxygen_events and oxygen_via.complete(oxygen_via.advance(oxygen_via.initial(), oxygen_events[0]))
single_oxygen = net.initial('[O][O]')
normalization = net.state_channels((single_oxygen,))[0]
assert oxygen_via.advance(oxygen_via.initial(), normalization) == oxygen_via.initial()

# Absorption followed by deactivation is not chemical regeneration of the
# carbonyl; O2 sensitization changes the term but does not make an O2 molecule.
carbonyl = net.initial('CC=O')
absorption = next(e for e in net.excitation(carbonyl) if e['family']=='carbonyl diradical excitation')
sn = absorption['product_tokens'][0]
sn_events = net.state_channels((sn,))
deactivation = next(e for e in sn_events if e['family']=='conditional electronic deactivation')
carbonyl_tracker = PathConstraints(('smiles','CC=O'), via=(('smiles','CC=O'),), matcher=match)
assert carbonyl_tracker.advance(carbonyl_tracker.initial(), deactivation) == carbonyl_tracker.initial()
assert not carbonyl_tracker.goal_on(carbonyl_tracker.initial(), deactivation)
s1 = next(e for e in sn_events if e['family']=='conditional internal conversion')['product_tokens'][0]
isc = next(e for e in net.state_channels((s1,)) if e['family']=='conditional intersystem crossing')
triplet = isc['product_tokens'][0]
oxygen_transfer = next(e for e in net.state_channels((triplet, net.initial('O=O')))
                       if e['family']=='conditional triplet energy transfer')
assert oxygen_via.advance(oxygen_via.initial(), oxygen_transfer) == oxygen_via.initial()
assert not oxygen_tracker.goal_on(oxygen_tracker.initial(), oxygen_transfer)
assert carbonyl_tracker.advance(carbonyl_tracker.initial(), absorption) == carbonyl_tracker.initial()
assert carbonyl_tracker.advance(carbonyl_tracker.initial(), isc) == carbonyl_tracker.initial()

# Conversely, after a real chemical O-O cleavage, the pending fragment's
# separate electronic assignment is allowed to produce an ordinary species.
peroxide = net.initial('COO')
peroxide_excited = next(e for e in net.excitation(peroxide)
                         if e['family']=='peroxide electronic excitation')['product_tokens'][0]
cleaved = next(e for e in net.candidates((peroxide_excited,))
               if e['family']=='excited peroxide O-O cleavage')['product_tokens'][0]
release = next(e for e in net.state_channels((cleaved,)) if e['family']=='fragment correlation release')
fragment = next(t for t in release['product_tokens'] if t.startswith('E|'))
relaxation = next(e for e in net.state_channels((fragment,)) if e['family']=='product electronic relaxation')
product_graph = net.graph(relaxation['product_tokens'][0])
fragment_tracker = PathConstraints(('smiles',product_graph), via=(('smiles',product_graph),), matcher=match)
assert fragment_tracker.complete(fragment_tracker.advance(fragment_tracker.initial(), relaxation))
assert PathConstraints(('smiles',product_graph), matcher=match).goal_on((0,0), relaxation)

# No constraints are implicitly enabled. Initial target works only as a
# zero-step unconstrained match; an initial intermediate never counts.
unconstrained = PathConstraints('T', matcher=fake_match)
result = enumerate_paths(FixtureNetwork({}), ('G|T',), unconstrained, depth=1, max_paths=1)
assert len(result['paths']) == 1 and not result['paths'][0]['steps']
constrained = PathConstraints('T', via=('A',), ordered=('A', 'B'), matcher=fake_match)
assert constrained.initial() == (0, 0)
assert not constrained.complete(constrained.initial())
result = enumerate_paths(FixtureNetwork({}), ('G|A', 'G|T'), constrained, depth=1)
assert not result['paths']

# Unordered set can be satisfied simultaneously; order advances at most once
# per event and a product already present as a spectator does not count again.
coproduced = edge('G|S', ('A', 'B', 'T'))
progress = constrained.advance(constrained.initial(), coproduced)
assert progress == (1, 1)
assert not constrained.goal_on(constrained.initial(), coproduced)
assert constrained.advance(progress, edge('G|A', ('C',))) == progress
assert constrained.advance(progress, edge('G|A', ('B',))) == (1, 2)
assert constrained.advance(progress, edge('G|A', ('B',), physical_event=False)) == progress
assert constrained.goal_on((1, 2), edge('G|B', ('T',)))
assert not constrained.goal_on((1, 2), edge('G|B', ('C',)))
unordered = PathConstraints('T', via=('A', 'B'), matcher=fake_match)
assert unordered.complete(unordered.advance(unordered.initial(), edge('G|S', ('B', 'A'))))
# A same-token reactant/product is a spectator unless its product count grows.
one_a = PathConstraints('T', via=('A',), matcher=fake_match)
assert one_a.advance(one_a.initial(), edge('G|A', ('A',))) == one_a.initial()
assert one_a.complete(one_a.advance(one_a.initial(), edge('G|A', ('A', 'A'))))
old_target = edge('G|T', ('T',))
assert not unconstrained.goal_on(unconstrained.initial(), old_target)

# A shortest route reaches K without A; a longer route returns to identical K
# after producing A. Only the second history can then produce B and reach T.
assert history_key(('G|K',), 0, (0, 0)) != history_key(('G|K',), 0, (1, 1))
fixture = FixtureNetwork({'S':(('K',), ('A',)), 'A':(('K',),),
                          'K':(('B',),), 'B':(('T',),)})
result = enumerate_paths(fixture, ('G|S',), constrained, depth=5, beam=20, budget=30)
assert result['paths']
path = result['paths'][0]
assert [e['product_tokens'][0] for e in path['steps']] == ['G|A','G|K','G|B','G|T']
assert path['constraint_progress']['all_intermediates_satisfied']

# Do not claim a spectator target after same-event A+T: it must be generated
# in a later event when A was already produced.
fixture = FixtureNetwork({'S':(('A','T'),), 'A':(('B',),), 'B':(('T',),)})
tracker = PathConstraints('T', via=('A',), matcher=fake_match)
result = enumerate_paths(fixture, ('G|S',), tracker, depth=3, beam=10, budget=10)
assert len(result['paths']) == 1
assert len(result['paths'][0]['steps']) == 3

# Photon availability is independent of O2; no implicit photon is supplied.
light = FixtureNetwork({}, {'S':(('T',),)})
assert not enumerate_paths(light, ('G|S',), unconstrained, depth=1, max_photons=0)['paths']
lit = enumerate_paths(light, ('G|S',), unconstrained, depth=1, max_photons=1)['paths']
assert len(lit) == 1 and lit[0]['photons'] == 1

# Run the real rule engine against a non-CO2 target with both target syntaxes.
for target in ({'target_smiles':'[CH3]'}, {'target_smarts':'[CH3]'}):
    result = search(['C'], **target, depth=2, budget=20, beam=10, max_paths=2)
    assert result['paths'] and result['paths'][0]['photons'] == 0
    assert all(t.startswith('G|') for t in result['initial_tokens'])
    assert not result['via'] and not result['ordered']
    assert result['paths'][0]['steps'][-1]['family'] == 'sigma homolysis'
    assert result['paths'][0]['net_dH_bond_kJ_mol'] == result['paths'][0]['endpoint_energy']['dH_bond_kJ_mol']
    assert result['source_sha256']['search_reaction_paths.py']

oxygen = search(['C'], target_smiles='[CH3]', oxygen_molecules=1,
                max_photons=0, depth=1, budget=10, beam=10, max_paths=2)
assert sum(t.startswith('O|') for t in oxygen['initial_tokens']) == 1
assert oxygen['paths'] and all(p['photons'] == 0 for p in oxygen['paths'])
oxygen_goal = search(['[H]O[O]', '[H]O[O]'], target_smiles='O=O',
                     depth=1, budget=10, beam=10, max_paths=3)
assert oxygen_goal['paths']
oxygen_tokens = [t for t in oxygen_goal['paths'][0]['final_tokens'] if t.startswith('O|')]
assert oxygen_tokens and oxygen_goal['electronic_states'][oxygen_tokens[0]]['term'] == 'unknown'

# Exercise CLI argument parsing and JSON output as well as the Python API.
work = Path(__file__).resolve().parent.parent / 'work'
work.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=work) as temp:
    output = Path(temp) / 'result.json'
    script = Path(__file__).with_name('search_reaction_paths.py')
    run = subprocess.run([sys.executable, str(script), '--reactants', 'C',
                          '--target-smiles', '[CH3]', '--depth', '1',
                          '--budget', '5', '--out', str(output)],
                         text=True, capture_output=True, check=True)
    assert json.loads(run.stdout)['paths'] >= 1
    saved = json.loads(output.read_text(encoding='utf-8'))
    assert saved['settings']['oxygen_molecules'] == saved['settings']['max_photons'] == 0
    assert saved['paths'][0]['target_match'] == 'new product of final event'
print('PASS resonance/map/H normalization and non-CO2 SMILES/SMARTS targets')
print('PASS ordered/unordered progress, co-generation, initial/spectator exclusion and history-aware visited keys')
print('PASS independent photon/O2 budgets, atom inventory and real network bond-energy endpoint')
