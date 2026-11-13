"""Regression of neutral chlorine and generic four-center HX candidates."""
from collections import Counter
from rdkit import Chem
from ester_rules import EsterRules,mapped_species
from reaction_rules_v3 import Rules,molecule,charge_state_allowed
from bond_energy_model import BondEnergy,TABLE
from explicit_bond_network import ExplicitBondNetwork
from halogen_rules import generate as eliminate


def events(graph):
    rules=EsterRules(graph);initial=rules.info(rules.initial)
    assert initial is not None,graph
    return rules,initial,list(eliminate(rules,rules.initial,initial))


def inventory(graph):
    return Counter((a.GetSymbol(),a.GetAtomMapNum()) for a in molecule(graph).GetAtoms())


for initial,product in [('CCCl','C=C.[H]Cl'),('CCCCl','C=CC.[H]Cl'),
                        ('CC(Cl)C','C=CC.[H]Cl'),('CC(Cl)CC','C=CCC.[H]Cl')]:
    r,inf,edges=events(initial)
    expected=mapped_species(product)
    assert expected in {new['key'] for _,new,_ in edges},(initial,product)
    for target,new,edge in edges:
        assert inventory(inf['key'])==inventory(new['key'])
        assert charge_state_allowed(new['key'])
        assert edge['photons']==0 and len(edge['physical_edits'])==4
        assert sorted((x['before'],x['after']) for x in edge['physical_edits'])==[(0,1),(1,0),(1,0),(1,2)]
        assert all(sum(new['r'][i] for i in comp)<=2 for comp in new['components'])

# No neighboring C-H, no directly adjacent beta carbon, and no alkyl
# chloride/closed-shell component mean this particular template is ineligible.
for graph in ('CCl','CCl.C','ClC1C(C)(C)C1(C)C','C=CCCl','[CH2]CCl.[CH3]'):
    r,inf,edges=events(graph)
    assert not edges,graph

# Explicit atom maps, including hydrogens, survive the graph event.
r,inf,edges=events('[H:10][C:1]([H:11])([H:12])[C:2]([H:13])([H:14])[Cl:3]')
assert edges and all(inventory(inf['key'])==inventory(new['key']) for _,new,_ in edges)
assert all(any(a.GetSymbol()=='Cl' and a.GetAtomMapNum()==3 for a in molecule(new['key']).GetAtoms())
           for _,new,_ in edges)

for graph in ('[Cl]','[H]Cl','ClCl','CCl','ClO'):
    rules=EsterRules(graph)
    assert rules.info(rules.initial) is not None,graph
    assert BondEnergy().species(graph)['potential'] is not None
try:
    Rules('[Cl-]')
except ValueError:
    pass
else:
    raise AssertionError('Chloride ion is outside the neutral model')

# Shared graph potential adds a numerical, editable chlorine term and
# telescopes exactly; the estimate is not a barrier or a fitted PVC energy.
before=mapped_species('CCCl');after=mapped_species('C=C.[H]Cl')
energy=BondEnergy().reaction((before,),tuple(after.split('.')))
expected=TABLE['C-Cl']+TABLE['C-H']+TABLE['C-C']-TABLE['C=C']-TABLE['H-Cl']
assert abs(energy['dH_bond_kJ_mol']-expected)<1e-9

net=ExplicitBondNetwork(limit=32,atom_limit=80)
candidate=net.candidates((net.ordinary(before),))
assert any(e['family']=='neutral beta-HCl elimination' for e in candidate)
assert all(e['energy']['dH_bond_kJ_mol']==expected for e in candidate
           if e['family']=='neutral beta-HCl elimination')

print('PASS neutral CHOCl, closed-shell HCl, chlorine radical and ion exclusion')
print('PASS beta-HCl elimination on four substrates; no remote beta H, alkene or radical shortcut')
print('PASS atom maps, element conservation, 4 concerted graph edits, chlorine bond-potential telescoping')
print('PASS shared EsterRules/network discovery without a named PVC template')
