import json
from pathlib import Path
from photo_rules import PhotoRules
from electronic_states import state_from_graph,electronic_energy
from ester_rules import mapped_species

for s in ('[H]','[OH]','[CH3]','C[O]','[CH2][O]','O=O','C=O.O=O'):
    r=PhotoRules(s);i=r.info(r.initial)
    if i is None:continue
    assert not list(r.light_absorptions(r.initial,i))
try:PhotoRules('[O-][O+]')
except ValueError:pass
else:raise AssertionError('Charge-separated input must be rejected, not reinterpreted')
for s in ('C=O','CC=O','CC(C)=O','CCOC(C)=O','C=CC=O','OO'):
    r=PhotoRules(s);i=r.info(r.initial);states=list(r.light_absorptions(r.initial,i));assert states
    for st,e in states:
        assert st['unpaired_electrons']==2 and e['photons']==1
        assert electronic_energy(st)['H'] is None
        assert not r.can_absorb(tuple(st['bond_orders']),r.info(tuple(st['bond_orders'])),st)
        assert not list(r.light_absorptions(tuple(st['bond_orders']),r.info(tuple(st['bond_orders'])),st))
        for form in st['resonance_forms']:
            v=tuple(form['bond_orders']);assert sum(r.raw(v)['r'])==2
            assert all(bool(a)==bool(b) for a,b in zip(st['bond_orders'],v))
            same=state_from_graph(r,v,kind=st['kind'],parent=st['parent_ground_species'])
            assert same['state_key']==st['state_key']
        singlet=state_from_graph(r,tuple(st['bond_orders']),kind=st['kind'],parent=i['key'],spin='singlet')
        triplet=state_from_graph(r,tuple(st['bond_orders']),kind=st['kind'],parent=i['key'],spin='triplet')
        assert singlet['state_key']!=triplet['state_key']
r=PhotoRules('C=CC=O');i=r.info(r.initial)
assert any(len(st['resonance_forms'])>1 for st,e in r.light_absorptions(r.initial,i))
r=PhotoRules('C=O');i=r.info(r.initial)
edge=next(e for _,n,e in r.light_channels(r.initial,i) if e['family']=='formaldehyde molecular photolysis')
trace=r.expand_light_channel(r.initial,i,edge,max_steps=2)
assert trace and trace['search_steps']==2 and trace['total_absorptions']==1
assert trace['continuation'][0]['after']==mapped_species('[H].[CH]=O')
assert trace['continuation'][1]['after']==mapped_species('[H][H].[C-]#[O+]')
assert all(e['photons']==0 for e in trace['continuation'])
Path(__file__).with_name('formaldehyde_explicit_photo_trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS only ordinary closed-shell ground molecules absorb; radicals/pairs/O2 excluded')
print('PASS carbonyl diradicals, singlet/triplet identities and resonance invariance')
print('PASS HCHO excitation -> H+HCO -> H2+CO by generic rules; one absorption total')
