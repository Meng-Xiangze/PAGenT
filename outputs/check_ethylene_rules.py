"""Regression checks for transferable rules, not preloaded mechanisms."""
from ethylene_search import Rules
from reaction_rules_v3 import Rules as FrozenRules

def normalized(smiles):
    r=Rules(smiles)
    return r.info(r.initial)['key']

cases=[('C=C.O=O','[CH2]CO[O]'),
       ('CC=C.O=O','[CH2]C(C)O[O]'),
       ('C[C]=O','[CH3].[C-]#[O+]'),
       ('CC[C]=O','C[CH2].[C-]#[O+]'),
       ('C[O].O=O','C=O.O[O]'),
       ('[CH]=O.O=O','[C-]#[O+].O[O]')]
for start,target in cases:
    r=Rules(start); info=r.info(r.initial)
    assert normalized(target) in {new['key'] for _,new,_ in r.generate(r.initial,info)}
    print('PASS',start,'->',target)
assert normalized('[CH2]C=O')==normalized('C=C[O]')
print('PASS radical resonance is one species, not a reaction step')
r=FrozenRules('C=C.O=O')
assert normalized('[CH2]CO[O]') not in {i['key'] for _,i,_ in r.generate(r.initial,r.info(r.initial))}
print('PASS frozen-v3 negative control: direct open-shell pi addition absent')
