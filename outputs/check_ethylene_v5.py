"""Verify metadata, coverage repairs and absence of species blacklists."""
from ethylene_search import Rules
from ethylene_repair_v5 import metadata
from reaction_rules_v3 import molecule

def key(s):
    r=Rules(s);return r.info(r.initial)['key']

def find(start,target):
    r=Rules(start);inf=r.info(r.initial)
    for t,new,e in r.generate(r.initial,inf):
        if new['key']==key(target):return metadata(r,r.initial,inf,t,new,e)
    raise AssertionError((start,target))

e=find('[CH2]C=O','C[C]=O')
assert e['family']=='intramolecular H migration'
assert e['H_transfers'][0]['transition_cycle_size']==3
e=find('[CH2]CC=O','CC[C]=O')
assert e['family']=='intramolecular H migration'
assert e['H_transfers'][0]['transition_cycle_size']==4
print('PASS two carbon skeletons: H migration classified by atom mapping/geometry')

find('C[CH2].O=O','CCO[O]')
find('[CH3].O=O','CO[O]')
find('[CH3].[OH]','CO')
find('CO[O].[OH]','C[O].O[O]')
print('PASS existing association/oxidation routes for methyl and ethyl radicals')

# These are STILL generated. Repair is not a ban on these molecule names.
e=find('[CH2]C=O.[OH]','CC=O.[O]')
assert e['new_atomic_fragments']==1
find('[CH3].O=O','[CH2].O[O]')
print('PASS OH donation/atomic product and carbene channel retained as candidates')

for smiles in ('C1=COO1','c1ccccc1'):
    mol=molecule(smiles)
    assert all(b.GetBondTypeAsDouble() in (1,2,3) for b in mol.GetBonds())
    a=key(smiles);assert key(a)==a
    assert sum(x.GetNumRadicalElectrons() for x in molecule(a).GetAtoms())==0
print('PASS Kekule round trip: no aromatic 1.5 -> 1 truncation or fake radicals')

# Fresh parser/caches, independently replay saved transition records.
from pathlib import Path
import json,random
saved=Path(__file__).with_name('ethylene_v5.json')
if saved.exists():
    data=json.loads(saved.read_text())
    chosen=random.Random(20261112).sample(data['network']['edges'],min(400,len(data['network']['edges'])))
    for before,after,edge in chosen:
        r=Rules(before);state=list(r.initial)
        for edit in edge['edits']:
            i=r.ix(*edit['atoms']);assert state[i]==edit['before'];state[i]=edit['after']
        assert r.info(tuple(state))['key']==after
    print('PASS 400 saved edges replayed with freshly parsed atom mappings')
