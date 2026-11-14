"""Tag carbonyl addition from edits; attach data only to exact channels."""
import json
from pathlib import Path
from functools import lru_cache
from .aromatic_rules import canonical_species
from .reaction_rules_v3 import molecule

def addition_tag(r,edge):
    if edge['family']!='radical addition to pi bond':return None
    edits=edge['edits'];inf=r.info(r.initial)
    for e in edits:
        i,j=e['atoms']
        if e['before']!=2 or e['after']!=1 or {r.elements[i],r.elements[j]}!={'C','O'}:continue
        c=i if r.elements[i]=='C' else j;o=j if c==i else i
        if inf['q'][c] or inf['q'][o] or inf['r'][c] or inf['r'][o]:continue
        for a in edits:
            if a['before']!=0 or a['after']!=1:continue
            ends=set(a['atoms']);site=next((x for x in (c,o) if x in ends),None)
            if site is None:continue
            radical=next(iter(ends-{site}));nb=inf['neighbors'][radical]
            typ=r.elements[radical]+'-centered'
            if r.elements[radical]=='C':typ+='_'+str(sum(r.elements[n]=='C' for n in nb))+'C-neighbors'
            if r.elements[radical]=='O':
                typ='peroxy' if any(r.elements[n]=='O' for n in nb) else 'OH' if any(r.elements[n]=='H' for n in nb) else 'alkoxy'
            cn=inf['neighbors'][c]
            substrate='aldehyde' if any(r.elements[n]=='H' for n in cn) else 'ketone'
            if any(r.elements[n]=='O' and n!=o for n in cn):substrate='acid_or_ester'
            return {'class':'carbonyl radical addition','attack_end':r.elements[site],
                    'radical_class':typ,'substrate_class':substrate,
                    'reaction_center_maps':[getattr(r,'atom_maps',[0]*r.n)[k] for k in (c,o,radical)],
                    'stabilization':'adduct fate/pressure/cage unresolved'}
    return None

@lru_cache(maxsize=128)
def plain(s):
    m=molecule(s)
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    from rdkit import Chem
    return canonical_species(Chem.MolToSmiles(m))

@lru_cache(maxsize=128)
def records():
    p=Path(__file__).with_name('carbonyl_kinetics_candidates.json')
    return json.loads(p.read_text(encoding='utf-8'))['records'] if p.exists() else []

def evidence(reactants,products,tag):
    if not tag:return None
    rr=sorted(plain(s) for s in reactants);pp=sorted(plain(s) for s in products);matches=[]
    for e in records():
        if e['addition_end']!=tag['attack_end']:continue
        if sorted(plain(s) for s in e['addition_reactants'])==rr and sorted(plain(s) for s in e['addition_products'])==pp:
            matches.append({'training_index':e['index'],'direction':e['addition_direction'],
                            'stored_kinetics':e['stored_kinetics'],'description':e['short_description']})
    return {'matches':matches,'status':'exact structural candidates; phase/T/P and provenance need checking' if matches else 'pending; no exact channel data',
            'rate_used_in_ranking':False}
