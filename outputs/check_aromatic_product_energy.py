"""Check that an aromatic product triggers an unparameterized-energy flag."""
from rdkit import Chem
from explicit_bond_network import ExplicitBondNetwork
from reaction_rules_v3 import molecule


def benzene_fragment(graph):
    mol=molecule(graph)
    return (sum(a.GetSymbol()=='C' for a in mol.GetAtoms())==6 and
            sum(a.GetSymbol()=='H' for a in mol.GetAtoms())==6 and
            all(a.GetIsAromatic() for a in Chem.MolFromSmiles(graph).GetAtoms()
                if a.GetSymbol()=='C'))


for graph in ('C1=CCC=CC1','[CH:1]1=[CH:2][CH2:3][CH:4]=[CH:5][CH2:6]1'):
    net=ExplicitBondNetwork(limit=128,atom_limit=80)
    token=net.ordinary(graph)
    matches=[edge for edge in net.candidates((token,))
             if edge['family']=='thermal 1,4 molecular H2 elimination'
             and any(benzene_fragment(g) for g in edge['products'])]
    assert matches,graph
    assert all(edge['energy'].get('aromatic_or_conjugated_edit') and
               edge['energy'].get('missing_correction') for edge in matches)

net=ExplicitBondNetwork(limit=128,atom_limit=80)
token=net.ordinary('CCCl')
nonaromatic=[edge for edge in net.candidates((token,)) if edge['family']=='neutral beta-HCl elimination']
assert nonaromatic and all(not edge['energy'].get('aromatic_or_conjugated_edit') for edge in nonaromatic)
print('PASS nonaromatic cyclohexadiene -> benzene flags aromatic product correction, mapped and unmapped')
print('PASS nonaromatic beta-HCl elimination is not marked aromatic')
