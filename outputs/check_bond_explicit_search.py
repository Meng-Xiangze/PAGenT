from bond_energy_model import BondEnergy,TABLE
from explicit_bond_network import ExplicitBondNetwork
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules

b=BondEnergy()
assert b.reaction(['C','O=O'],['[CH3]','O[O]'])['dH_bond_kJ_mol']==207
assert b.reaction(['COO'],['C[O]','[OH]'])['dH_bond_kJ_mol']==146
assert b.reaction(['COO'],['CO[O]','[H]'])['dH_bond_kJ_mol']==366
for s in ('[CH2]C=O','[CH2]C(C)=O','[CH2]C(=O)OCC'):
    r=EsterRules(s);i=r.info(r.initial)
    hs=[b.species(r.raw(v)['key'])['potential'] for v in i['resonance_forms']]
    assert max(hs)-min(hs)<1e-9
n=ExplicitBondNetwork();s=mapped_species('C=O');token=n.ordinary(s)
edge=next(e for e in n.excitation(token) if e['family']=='carbonyl diradical excitation')
ex=edge['product_tokens'][0]
assert ex.startswith('E|') and ex!=token and not n.excitation(ex)
assert edge['energy']['dH_bond_kJ_mol']==TABLE['C=O']-TABLE['C-O']
split=next(e for e in n.candidates((ex,)) if tuple(sorted(e['products']))==tuple(sorted(mapped_species('[H].[CH]=O').split('.'))))
transfer=next(e for e in n.candidates(split['product_tokens']) if tuple(sorted(e['products']))==tuple(sorted(mapped_species('[H][H].[C-]#[O+]').split('.'))))
assert split['photons']==transfer['photons']==0
total=sum(e['energy']['dH_bond_kJ_mol'] for e in (edge,split,transfer))
assert abs(total-b.reaction([s],transfer['products'])['dH_bond_kJ_mol'])<1e-8
print('PASS O2/HO2 bookkeeping; consistent peroxide O-O and O-H bond energies')
print('PASS resonance-invariant energy; explicit excited node not re-excitable')
print('PASS HCHO -> diradical -> H/HCO -> H2/CO uses generic search edges; path energy telescopes')
