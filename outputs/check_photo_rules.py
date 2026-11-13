"""Photon bookkeeping and functional-family regression, no quantum jobs."""
import json
from pathlib import Path
from photo_rules import PhotoRules
from ester_rules import mapped_species

def channels(s):
    r=PhotoRules(s);inf=r.info(r.initial)
    return list(r.light_channels(r.initial,inf))

for s in ('C[O]','[CH3]','O=O','C=O.O=O'):
    assert not channels(s)
print('PASS radical, triplet O2 and mixed-complex absorption excluded by scope')

for s in ('C=O','CC=O','CCOC(C)=O','OO'):
    cs=channels(s);assert cs
    assert all(e['photons']==1 and e['excited_state']['absorbed_photons']==1 for _,n,e in cs)
print('PASS absorption plus subsequent chemistry is counted once, not twice')

assert any(e['family'].startswith('carbonyl Norrish-II') and n['key']==mapped_species('C=C(C)O.C=CC')
           for _,n,e in channels('CC(=O)CCCC'))
assert not any(e['family'].startswith('carbonyl Norrish-II') for _,n,e in channels('CCOC(C)=O'))
print('PASS classical gamma-H Norrish-II structural matching; no silent ketone-to-ester transfer')

from ethyl_acetate_photo_analysis import Evidence,interpolate
ev=Evidence()
assert interpolate(ev.sigma['EA'],365) is None
assert ev.channel(mapped_species('CCOC(C)=O'),'carbonyl Norrish-I C-C alpha cleavage')['channel_quantum_yield'] is None
assert ev.channel(mapped_species('OO'),'peroxide O-O photohomolysis')['channel_quantum_yield']['value']==1
assert any(ev.sigma['EA'][:,1]<0)
print('PASS out-of-range data and missing channel yield remain unknown; raw negative baselines preserved')

p=Path(__file__).with_name('ethyl_acetate_photo_paths.json')
if p.exists():
    result=json.loads(p.read_text(encoding='utf-8'))
    counts=[r['minimum_productive_absorptions_this_sequence'] for r in result['paths']]
    assert counts==[0,0,0,1,1,1,1,2]
    for route in result['paths']:
        assert sum(s['photons'] for s in route['steps'])==route['minimum_productive_absorptions_this_sequence']
        for e in route['steps']:
            r=PhotoRules('.'.join(e['reactants']));t=list(r.initial)
            for edit in e['edits']:
                k=r.ix(*edit['atoms']);assert t[k]==edit['before'];t[k]=edit['after']
            assert tuple(sorted(r.info(tuple(t))['key'].split('.')))==tuple(e['products'])
    assert result['paths'][-1]['common_selected_reference_window_nm']==[]
    print('PASS all reported photo/dark continuation edits independently replayed; 0/1/2 counts verified')
