"""Check atom-conserving local thermal pericyclic candidate families."""
from collections import Counter
from rdkit import Chem,RDLogger
from ester_rules import EsterRules,mapped_species
from reaction_rules_v3 import molecule,charge_state_allowed
from thermal_pi_rules import generate

RDLogger.DisableLog('rdApp.warning')
CLOSE='thermal 6pi electrocyclic closure'
OPEN='thermal 6pi electrocyclic ring opening'
SHIFT='thermal 1,5 hydrogen sigmatropic shift'
ELIM='thermal 1,4 molecular H2 elimination'


def candidates(smiles):
    r=EsterRules(smiles);inf=r.info(r.initial)
    assert inf is not None,smiles
    return r,list(generate(r,r.initial,inf))


def inventory(graph):
    mol=molecule(graph)
    return Counter(a.GetSymbol() for a in mol.GetAtoms()),Counter(a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomMapNum())


def replay(r,new,event):
    before=r.initial;res=list(before)
    for edit in event['resonance_edits']:
        k=r.ix(*edit['atoms']);assert res[k]==edit['before'];res[k]=edit['after']
        assert bool(edit['before'])==bool(edit['after'])
    assert r.raw(tuple(res))['key']==event['reactant_resonance_graph']
    after=res.copy();net=list(before)
    for edit in event['physical_edits']:
        k=r.ix(*edit['atoms']);assert after[k]==edit['before'];after[k]=edit['after']
    for edit in event['edits']:
        k=r.ix(*edit['atoms']);assert net[k]==edit['before'];net[k]=edit['after']
    assert tuple(after)==tuple(net)
    assert r.info(tuple(after))['key']==new['key']
    assert inventory(r.raw(before)['key'])==inventory(r.raw(tuple(after))['key'])
    assert charge_state_allowed(r.raw(tuple(after))['key'])
    assert event['photons']==0 and event['event_kind']=='chemical'
    assert event['geometry_unverified'] and event['substrate_validation']=='pending'
    assert event['evidence']['doi'] and not event['spin_validated']


def match(start,end,family):
    r,events=candidates(start);target=mapped_species(end)
    hits=[(n,e) for _,n,e in events if e['family']==family and n['key']==target]
    assert hits,(start,end,[(e['family'],n['key']) for _,n,e in events])
    for n,e in hits:
        assert len(e['physical_edits'])==6
        replay(r,n,e)
    return hits


# One thermal event maps six atoms; the resulting cyclohexadiene retains H2.
hits=match('C=CC=CC=C','C1C=CC=CC1',CLOSE)
assert all(e['new_ring_size']==6 for n,e in hits)
match('C1C=CC=CC1','C=CC=CC=C',OPEN)

# Substitution and isotope maps are preserved; this is not a hard-coded C6 molecule.
mapped='[CH2:1]=[CH:2][CH:3]=[CH:4][CH:5]=[CH:6][CH3:7]'
r,events=candidates(mapped)
mapped_hits=[(n,e) for _,n,e in events if e['family']==CLOSE]
assert mapped_hits
for n,e in mapped_hits:
    replay(r,n,e)
    mol=molecule(n['key']);atoms={a.GetAtomMapNum():a for a in mol.GetAtoms() if a.GetAtomMapNum()}
    assert set(atoms)==set(range(1,8))
    assert mol.GetBondBetweenAtoms(atoms[6].GetIdx(),atoms[7].GetIdx()) is not None

# Six electrons: a diene, separated double bonds and existing aromatic ring
# must not trigger a fictitious triene closure/opening.
for s in ('C=CC=C','C=CCCC=C','c1ccccc1','C1C=CC1','C1C=CC1C=C',
          'C=C1C=CC1=C'):  # Triene path has a four-member-ring chord.
    _,events=candidates(s)
    assert not any(e['family'] in (CLOSE,OPEN) for _,n,e in events),s

# Neutral 1,5 H transfer changes alternating bonds and preserves substituents.
hits=match('C=CC=CCCl','CC=CC=CCl',SHIFT)
assert all('hydrogen_transfer' in e['event_operations'] for n,e in hits)
_,events=candidates('C=CC=CC=C')
assert not any(e['family']==SHIFT for _,n,e in events) # no saturated donor

# One permitted local H-C-C=C-C-H elimination yields H2; this is not a
# generic unqualified CHD-to-benzene shortcut. 1,3-CHD is the negative control.
hits=match('C1C=CCC=C1','c1ccccc1.[H][H]',ELIM)
assert all({'bond_cleavage','bond_formation','bond_order_change'}<=set(e['event_operations']) for n,e in hits)
_,events=candidates('C1C=CC=CC1')
assert not any(e['family']==ELIM and n['key']==mapped_species('c1ccccc1.[H][H]') for _,n,e in events)

print('PASS 6pi closure/opening, mapped substituent retention and no direct benzene shortcut')
print('PASS generic 1,5-H shift and correct 1,4-H2 motif with distinct 1,3-diene control')
print('PASS ring topology, atom inventory, charge, replay and pending geometry/zero photons')
