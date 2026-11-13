"""Meaningful regressions for PVC model, benzene identity and dark search."""
import argparse
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem,RDLogger
from elementary_event_network import ElementaryBondNetwork
from pvc_models import build_model,validate
from reaction_rules_v3 import molecule
from search_pvc_benzene import molecular_features,run

RDLogger.DisableLog('rdApp.warning')
B=Path(__file__).resolve().parent


# Canonical Kekule representations are the same benzene.  A C6H6 ring with
# a cumulated pair of double bonds has the same atom count and is NOT benzene.
assert molecular_features('c1ccccc1')['benzene']
assert molecular_features('C1=CC=CC=C1')['benzene']
assert not molecular_features('C1=CC=C=CC1')['benzene']
assert not molecular_features('Cc1ccccc1')['benzene']
assert not molecular_features('C1=CC=CCC1')['benzene']
mapped='[CH:3]1=[CH:4][CH:5]=[CH:6][CH:7]=[CH:8]1'
assert molecular_features(mapped)['benzene']
assert molecular_features(mapped)['benzene_C_maps']==[3,4,5,6,7,8]

# Input has only saturated PVC; guards retain a chemically real continuation
# and prevent reaction of every artificial terminal H via its parent carbon.
for n in (4,6):
    model=build_model(n);assert validate(model)
    m=molecule(model['smiles']);counts=Counter(a.GetSymbol() for a in m.GetAtoms())
    assert counts==Counter({'C':2*n+2,'H':3*n+5,'Cl':n+1})
    assert len(model['active_segment_carbon_maps'])==2*n
    assert len(model['internal_chlorine_maps'])==n
    assert set(model['guard_maps']).isdisjoint(model['active_segment_carbon_maps'])
    net=ElementaryBondNetwork(48,atom_limit=80,guard_maps=model['guard_maps'])
    start=net.initial(model['smiles']);edges=net.candidates((start,))
    assert any(e['family']=='neutral beta-HCl elimination' for e in edges)
    for e in edges:
        assert e['photons']==0
        assert all(e['source_atom_maps'][idx] not in model['guard_maps']
                   for edit in e.get('physical_edits',e['edits']) for idx in edit['atoms'])
        before=Counter((a.GetSymbol(),a.GetIsotope(),a.GetAtomMapNum())
                       for s in e['reactants'] for a in molecule(s).GetAtoms())
        after=Counter((a.GetSymbol(),a.GetIsotope(),a.GetAtomMapNum())
                      for s in e['products'] for a in molecule(s).GetAtoms())
        assert before==after

# Run the public entry as a one-level search and inspect actual metadata.
(B/'../work').mkdir(parents=True,exist_ok=True)
args=argparse.Namespace(repeats=4,beam=8,depth=1,budget=1,local=48,atom_limit=80,
                        max_paths=2,small_bath_policy='skip-closed-pairs',
                        out='../work/check_pvc_search_smoke.json')
run(args)
record=json.loads((B/args.out).read_text(encoding='utf8'))
assert record['complete'] and len(record['start'])==1
assert not record['mandatory_intermediates'] and not record['seed_intermediates']
assert not record['light'] and not record['external_oxygen'] and record['no_DFT']
assert record['history'][0]['candidate_states']>0
assert not record['paths']  # One local event cannot produce free benzene here.
assert record['history'][0]['frontier_feature_ranges']['HCl']==[0,1]

print('PASS benzene/aromatic identity incl. C6H6 cumulated-ring negative case')
print('PASS saturated protected PVC model, unique chlorine maps and source atom conservation')
print('PASS real one-level unseeded zero-photon/zero-O2 search preserves HCl and alternative families')
