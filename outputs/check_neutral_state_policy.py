"""Model-wide neutral states, CO encoding, and genuine peroxide transfer."""
import json
from pathlib import Path
from reaction_rules_v3 import Rules,charge_state_allowed,STATE_POLICY
from ester_rules import EsterRules,mapped_species
from explicit_bond_network import ExplicitBondNetwork

for s in ('[OH-]','[CH3+]','CO=[CH-]','C[O+]=[CH-]','[O-][O+]','[Na+]'):
    assert not charge_state_allowed(s),s
    try:Rules(s)
    except ValueError:pass
    else:raise AssertionError(('Disallowed input was reinterpreted',s))

for s in ('C=O','O=O','[CH3]','O[O]','[C-]#[O+]','[C-]#[O+].O'):
    assert charge_state_allowed(s),s
    r=EsterRules(s);assert r.info(r.initial) is not None,s

old=json.loads(Path(__file__).with_name('pbat_AT_BDO_dark_balanced.json').read_text(encoding='utf-8'))
step=old['strata'][0]['paths'][0]['steps'][1]
r=EsterRules('.'.join(step['reactants']));t=list(r.initial)
for edit in step['edits']:t[r.ix(*edit['atoms'])]=edit['after']
assert r.info(tuple(t)) is None,'Old PBAT charge-separated fragmentation still valid'
assert all(charge_state_allowed(n['key']) for _,n,_ in r.generate(r.initial,r.info(r.initial)))
print('PASS historical PBAT charge-separated step excluded at shared valence layer')

for initial,target,family in (
    ('[CH]=O.[OH]','[C-]#[O+].O','lone-pair-assisted dehydrogenation / radical H acceptor'),
    ('[CH3].O[O]','C[O].[OH]','peroxide oxygen transfer'),
    ('[C-]#[O+].O[O]','O=C=O.[OH]','CO peroxide oxygen transfer'),
):
    r=EsterRules(initial);events=list(r.generate(r.initial,r.info(r.initial)))
    expected=mapped_species(target)
    assert any(n['key']==expected and e['family']==family for _,n,e in events),(initial,target)
    assert all(charge_state_allowed(n['key']) for _,n,_ in events)
    assert not any(e['family']=='atom transfer / pi rearrangement' for _,_,e in events)
print('PASS neutral CO route and peroxide O transfer retained; charge-driven template absent')

n=ExplicitBondNetwork(limit=32,atom_limit=80)
try:n.ordinary('C[O+]=[CH-]')
except ValueError:pass
else:raise AssertionError('Network accepted charge-separated ordinary token')
co=n.ordinary(mapped_species('[C-]#[O+]'))
for e in n.candidates((co,n.ordinary(mapped_species('[OH]')))):
    assert e['family']!='atom transfer / pi rearrangement'
    assert all(charge_state_allowed(s) for s in e['products'])
    assert e['family']!='CO peroxide oxygen transfer','OH is not a peroxide O donor'
assert STATE_POLICY['charge_separated_intermediates'] is False
print('PASS ionic inputs rejected; isolated CO Lewis representation remains compatible')
