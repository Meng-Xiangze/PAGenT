"""Oxygen state identity/energy and separated peroxide absorption events."""
from math import isclose
from rdkit import Chem
from electronic_states import oxygen_state,clone_electronic_state,CM_INVERSE_TO_KJ_MOL
from photo_rules import PhotoRules
from bond_energy_model import BondEnergy
from ester_rules import mapped_species

terms=('X3Sigma_g-','a1Delta_g','b1Sigma_g+','unknown')
states=[oxygen_state('O=O',t) for t in terms]
assert len({s['state_key'] for s in states})==4
assert {s['graph'] for s in states}=={'O=O'}
assert [s['multiplicity'] for s in states]==[3,1,1,None]
assert isclose(states[1]['state_offset_kJ_mol'],7918.1*CM_INVERSE_TO_KJ_MOL,abs_tol=1e-10)
assert isclose(states[2]['state_offset_kJ_mol'],13195.1*CM_INVERSE_TO_KJ_MOL,abs_tol=1e-10)
assert states[3]['state_offset_kJ_mol'] is None
try:oxygen_state('O=O','singlet')
except ValueError:pass
else:raise AssertionError('A multiplicity alone cannot identify an O2 term')
for invalid in ('OO','[OH][OH]','O=O.O=O','CO','[O]'):
    try:oxygen_state(invalid,'X3Sigma_g-')
    except ValueError:pass
    else:raise AssertionError(('Not an isolated O2 graph',invalid))

energy=BondEnergy();models=[energy.electronic_species(s) for s in states]
for model in models:assert model['potential']==-498
formal=energy.reaction(['[CH3]','O=O'],['CO[O]'])['dH_bond_kJ_mol']
bare=energy.reaction(['[CH3]','O=O'],['CO[O]'])
assert bare['dH_bond_kJ_mol']==formal and bare['dH_state_aware_kJ_mol'] is None
assert bare['state_energy_pending'][0]['reason']=='O2 electronic state was not specified'
for model in models[:3]:
    result=energy.reaction(['[CH3]','O=O'],['CO[O]'],reactant_models=[energy.species('[CH3]'),model])
    assert isclose(result['dH_state_aware_kJ_mol'],formal-model['state_offset_kJ_mol'],abs_tol=1e-8)
unknown=energy.reaction(['[CH3]','O=O'],['CO[O]'],reactant_models=[energy.species('[CH3]'),models[3]])
assert unknown['dH_bond_kJ_mol']==formal
assert unknown['dH_state_aware_kJ_mol'] is None and unknown['state_energy_status']=='pending'
assert unknown['state_energy_pending'][0]['state_key']==states[3]['state_key']
# Isolated [O][O] is also an O2 representation; spin term remains independent
# of that drawing, and the cohesive baseline must match O=O.
for representation in ('O=O','[O][O]'):
    untyped=energy.species(representation)
    assert untyped['potential']==-498 and untyped['state_offset_kJ_mol'] is None
    for term,expected in (('X3Sigma_g-',0.0),('a1Delta_g',states[1]['state_offset_kJ_mol']),
                          ('b1Sigma_g+',states[2]['state_offset_kJ_mol']),('unknown',None)):
        model=energy.electronic_species(oxygen_state(representation,term))
        assert model['potential']==-498 and model['state_offset_kJ_mol']==expected
        estimate=energy.reaction([representation],['[O]','[O]'],reactant_models=[model])
        assert (estimate['dH_state_aware_kJ_mol'] is None)==(expected is None)

r=PhotoRules('C=O');inf=r.info(r.initial)
carbonyl,edge=next(r.elementary_absorptions(r.initial,inf))
assert edge['event_kind']=='photon_absorption' and edge['photons']==1
assert carbonyl['spin']=='singlet' and carbonyl['manifold']=='Sn_unresolved'
assert carbonyl['unpaired_electrons']==2 and carbonyl['excitation_energy'] is None
assert edge['sigma_connection_retained'] and len(edge['electronic_representation_edits'])==1
s1=clone_electronic_state(carbonyl,spin='singlet',manifold='S1_model')
t1=clone_electronic_state(s1,spin='triplet',manifold='T1_model')
assert len({carbonyl['state_key'],s1['state_key'],t1['state_key']})==3
assert s1['graph']==t1['graph']==carbonyl['graph'] and t1['photon_event'] is None
e=energy.reaction(['C=O'],[carbonyl['graph']],1,
                  reactant_models=[energy.species('C=O')],product_models=[energy.electronic_species(carbonyl)])
assert e['dH_bond_kJ_mol']==387 and e['dH_state_aware_kJ_mol'] is None

r=PhotoRules('[CH3:1][O:2][O:3][H]');inf=r.info(r.initial)
peroxide,edge=next(r.elementary_absorptions(r.initial,inf))
assert peroxide['kind']=='peroxide_excited' and peroxide['graph']==inf['key']
assert edge['event_kind']=='photon_absorption' and edge['photons']==1 and edge['edits']==[]
assert peroxide['unpaired_electrons'] is None and peroxide['graph_unpaired_electrons']==0
assert set(edge['excitation_bond_maps'])=={2,3}
pmol=Chem.MolFromSmiles(peroxide['graph'])
assert any(b.GetBeginAtom().GetSymbol()==b.GetEndAtom().GetSymbol()=='O' and b.GetBondTypeAsDouble()==1 for b in pmol.GetBonds())
assert energy.electronic_species(peroxide)['state_offset_kJ_mol'] is None
# Correlated fragment ensembles keep unresolved state corrections, but their
# formal bond potential must equal the sum for the separated fragments. This
# exercises all special cohesive-potential fragments in one combined graph.
fragments=['[C-]#[O+]','O=C=O','O=O','[H]O[O]','C[O]']
ensemble_graph='.'.join(fragments)
ensemble={'kind':'correlated_fragment_ensemble','state_key':'test-ensemble',
          'graph':ensemble_graph,'resonance_forms':[{'graph':ensemble_graph}]}
combined=energy.electronic_species(ensemble)
separate=[energy.drawing(fragment) for fragment in fragments]
assert isclose(combined['potential'],sum(h for h,_ in separate),abs_tol=1e-10)
from collections import Counter
terms=Counter()
for _,t in separate:terms.update(t)
assert combined['terms']==dict(terms) and combined['state_offset_kJ_mol'] is None
result=energy.reaction([ensemble_graph],fragments,
                       reactant_models=[combined],
                       product_models=[energy.species(f) for f in fragments])
assert result['dH_bond_kJ_mol']==0 and result['dH_state_aware_kJ_mol'] is None
# A noncanonical input can have multiple map-0 O-O bonds. The saved site must
# identify the correct bond after canonical serialization, not the old order.
r=PhotoRules('OOC(C)CCOO');inf=r.info(r.initial)
branches=list(r.elementary_absorptions(r.initial,inf))
assert len(branches)==2 and len({s['state_key'] for s,_ in branches})==2
for state,_ in branches:
    replay=PhotoRules(state['graph']);i,j=state['excitation_site']['atom_indices']
    assert replay.elements[i]==replay.elements[j]=='O'
    assert replay.initial[replay.ix(i,j)]==1
for s in ('[H]','[OH]','[CH3]','C[O]','O=O','C=O.O=O'):
    r=PhotoRules(s);i=r.info(r.initial)
    assert not list(r.elementary_absorptions(r.initial,i)),s
print('PASS O2 X/a/b/unknown identities, NIST offsets, and unknown-state propagation')
print('PASS separated photon absorption, peroxide O-O retention, no radical/O2 absorption')
print('PASS carbonyl diradical, distinct manifold/spin identities, pending excited-state energy')
