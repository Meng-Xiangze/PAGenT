"""Check generalized neutral families, reaction centers and network integration."""
from collections import Counter
from rdkit import Chem,RDLogger
from ester_rules import EsterRules,mapped_species
from explicit_bond_network import ExplicitBondNetwork
from reaction_rules_v3 import molecule,charge_state_allowed

RDLogger.DisableLog('rdApp.warning')
Q='QOOH cyclic ether / OH concerted'
K1='Korcek gamma-ketohydroperoxide cyclization'
K2='Korcek cyclic peroxide concerted fragmentation'


def generate(smiles):
    rule=EsterRules(smiles)
    info=rule.info(rule.initial)
    assert info is not None,smiles
    return rule,[(t,n,e) for t,n,e in rule.generate(rule.initial,info) if e['family'] in (Q,K1,K2)]


def inventory(smiles):
    m=molecule(smiles)
    return Counter(a.GetSymbol() for a in m.GetAtoms()),Counter(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetAtomMapNum())


def check_replay(rule,event):
    state=list(rule.initial); resonant=state.copy()
    for e in event['resonance_edits']:
        k=rule.ix(*e['atoms']);assert resonant[k]==e['before'];resonant[k]=e['after']
        assert bool(e['before'])==bool(e['after'])
    assert rule.raw(tuple(resonant))['key']==event['reactant_resonance_graph']
    product=resonant.copy()
    for e in event['physical_edits']:
        k=rule.ix(*e['atoms']);assert product[k]==e['before'];product[k]=e['after']
    net=state.copy()
    for e in event['edits']:
        k=rule.ix(*e['atoms']);assert net[k]==e['before'];net[k]=e['after']
    assert product==net
    assert event['photons']==0 and event['event_kind']=='chemical'
    assert {'bond_cleavage','bond_formation'}<=set(event['event_operations'])
    if event['family'] in (K1,K2):assert 'hydrogen_transfer' in event['event_operations']
    assert event['elementary_status']=='literature_supported_family'
    assert event['substrate_validation']=='pending' and event['spin_validated'] is False
    assert event['geometry_unverified'] is True and event['evidence']['doi']
    assert inventory(rule.raw(tuple(state))['key'])==inventory(rule.raw(tuple(product))['key'])
    assert charge_state_allowed(rule.raw(tuple(product))['key'])


def matches(start,end,family,edits):
    rule,events=generate(start);target=mapped_species(end)
    selected=[(t,n,e) for t,n,e in events if e['family']==family and n['key']==target]
    assert selected,(start,end,family,[(e['family'],n['key']) for _,n,e in events])
    for _,_,event in selected:
        assert len(event['physical_edits'])==edits
        check_replay(rule,event)
    return selected


# Same Korcek functional pattern with an aldehyde and a substituted ketone.
matches('O=CCCOO','OC1CCOO1',K1,4)
matches('CC(=O)CC(C)OO','CC1(O)CC(C)OO1',K1,4)
matches('O=CCC(C)(C)OO','OC1CC(C)(C)OO1',K1,4)
f=matches('OC1CCOO1','O=CO.CC=O',K2,6)
a=matches('OC1CCOO1','CC(=O)O.C=O',K2,6)
assert all(e['fragmentation_variant']=='F' for _,_,e in f)
assert all(e['fragmentation_variant']=='A' for _,_,e in a)
matches('CC1(O)CC(C)OO1','CC(=O)O.CC(C)=O',K2,6)
only_a=matches('OC1CC(C)(C)OO1','CC(=O)O.CC(C)=O',K2,6)
assert all(e['fragmentation_variant']=='A' for _,_,e in only_a)
_,events=generate('OC1CC(C)(C)OO1')
assert not any(e.get('fragmentation_variant')=='F' for _,_,e in events)

# Two distinct ring sizes and substitution patterns, with intact OH.
five=matches('OOCCC[CH2]','C1CCOC1.[OH]',Q,2)
four=matches('OOCC[CH]C','CC1CCO1.[OH]',Q,2)
assert all(e['new_ring_size']==5 for _,_,e in five)
assert all(e['new_ring_size']==4 for _,_,e in four)

# Two reactive sites joined by the complete molecular graph remain one
# intramolecular candidate even if a cyclic polymer segment joins them.
_,crosslinked=generate('OOC1CC([CH2])CC1')
assert any(e['family']==Q for _,_,e in crosslinked)

for start,family in (
    ('OOCC.[CH3]',Q),       # Separate molecules do not form an intramolecular ring.
    ('COOCC[CH2]',Q),       # ROOR cannot release bonded OH.
    ('OOCCCC',Q),           # No carbon radical.
    ('C[CH]OO',Q),          # Radical already on the attached peroxide carbon.
    ('O=CCOO',K1),          # Wrong carbonyl/OOH spacing.
    ('O=CCC.OO',K1),        # Motif split across components.
    ('OC1CCCO1',K2),        # No peroxide bond in the ring.
    ('CC(=O)CC(C)(C)OO',K1), # No H for either modeled fragmentation branch.
    ('CC1(O)CC(C)(C)OO1',K2), # Neither donor carbon has H.
):
    _,events=generate(start)
    assert not any(e['family']==family for _,_,e in events),(start,family)

try:EsterRules('C[O+]=[CH-]')
except ValueError:pass
else:raise AssertionError('Charge-separated substrate accepted')

# Actual network limiting, atom maps, and data needed by path replay.
net=ExplicitBondNetwork(limit=32,atom_limit=40)
mapped='[O:1]=[CH:2][CH2:3][CH2:4][O:5][OH:6]'
events=net.candidates((net.ordinary(mapped_species(mapped)),))
ks=[e for e in events if e['family']==K1]
assert ks,'Korcek family was lost before reaching the explicit network'
for event in ks:
    assert event['photons']==0 and len(event['physical_edits'])==4
    assert all(charge_state_allowed(s) for s in event['products'])
    assert event['elementary_status']=='literature_supported_family'
    assert event['substrate_validation']=='pending'
for s,family in (('OC1CCOO1',K2),('OOCCC[CH2]',Q)):
    selected=net.candidates((net.ordinary(mapped_species(s)),))
    assert any(e['family']==family for e in selected),(s,family)
    if family==K2:
        assert {e.get('fragmentation_variant') for e in selected if e['family']==K2}=={'A','F'}

print('PASS QOOH ring formation and OH co-product across independent structures/ring sizes')
print('PASS Korcek 4-edit cyclization and 6-edit fragmentation across substituents')
print('PASS atom/maps, neutral-only state, provenance, connectivity and negative cases')
print('PASS network limit=32 emits all three evidence-tagged, 0-photon candidates')
