"""Regress the explicit carbonyl alpha cleavage without triradicals."""
from elementary_event_network import ElementaryBondNetwork
from reaction_rules_v3 import molecule
from rdkit import Chem
from polymer_photo_search import inventory

for parent in ('CC=O','CC(=O)C','CC(=O)OC','C=CC=O','O=C1CCCC1'):
    n=ElementaryBondNetwork(limit=32,atom_limit=80)
    initial=n.initial(parent)
    tested=0
    for absorption in n.excitation(initial):
        for edge in n.candidates(absorption['product_tokens']):
            if edge['family']!='excited carbonyl alpha cleavage':continue
            tested+=1
            assert edge['photons']==0
            assert edge['source_excitation_consumed'] is True
            assert len(edge['physical_edits'])==1 and edge['physical_edits'][0]['after']==0
            assert edge['electronic_representation_edits'][0]['before']==1
            assert edge['electronic_representation_edits'][0]['after']==2
            assert inventory(edge['reactants'])==inventory(edge['products'])
            for g in edge['products']:
                m=molecule(g)
                assert all(sum(a.GetNumRadicalElectrons() for a in part.GetAtoms())<=2
                           for part in Chem.GetMolFrags(m,asMols=True))
            assert all(t.startswith('E|') for t in edge['product_tokens'])
            assert all(n.descriptor(t)['manifold']=='product_surface_pending' for t in edge['product_tokens'])
    assert tested, parent
print('PASS aldehyde, ketone, ester, conjugated carbonyl and cyclic ketone alpha cleavage')
print('PASS C=O representation restoration and physical sigma scission separated within one 0-photon event')
print('PASS acyl center 1 unpaired electron, neutral mapping/inventory and per-species radical policy')
