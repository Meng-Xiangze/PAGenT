"""Regression for mapped-H-role matching and real six-step replay."""
from copy import deepcopy
from pathlib import Path

from audit_pvc_sixpi import audit,physical_signature
from reaction_rules_v3 import molecule


def bond_in_component(tokens,a,b):
    for token in tokens:
        m=molecule(token[2:]);indices={x.GetAtomMapNum():x.GetIdx() for x in m.GetAtoms() if x.GetAtomMapNum()}
        if a in indices and b in indices:
            bond=m.GetBondBetweenAtoms(indices[a],indices[b])
            return None if bond is None else int(bond.GetBondTypeAsDouble())
    return None


result=audit()
old=result['original'];new=result['counterfactual'];path=new['path']
assert result['label'].startswith('counterfactual diagnostic') and result['no_DFT']
assert old['summary']['HCl_count']==4 and new['summary']['HCl_count']==3
assert old['summary']['H2_count']==new['summary']['H2_count']==0
assert old['summary']['chlorine_fates']['HCl']==[18,19,20,21]
assert new['summary']['chlorine_fates']['HCl']==[18,19,20]
assert 21 in new['summary']['chlorine_fates']['organic_or_other']
assert old['net_dH_bond_kJ_mol']==568 and new['net_dH_bond_kJ_mol']==513
assert result['difference_kJ_mol']==55
assert len(path['steps'])==6 and path['benzene_C_maps']==[6,7,8,9,10,11]
assert [x['family'] for x in path['steps']]==['neutral beta-HCl elimination']*3+[
    'thermal 6pi electrocyclic closure','sigma homolysis','beta scission']
assert all(r['physical_signature_equal'] and r['equivalent_matches']>=1 for r in result['retained_steps'])
assert bond_in_component(old['original_steps'][-1]['product_tokens'],12,13) is None  # old terminal product may be spectator
assert bond_in_component(old['original_steps'][-2]['product_tokens'],12,13)==2
assert bond_in_component(path['final_tokens'],12,13)==1
assert {r['map'] for r in old['summary']['residual_radical_sites']}=={5,12}
assert {r['map'] for r in new['summary']['residual_radical_sites']}=={5,12}
assert new['normalized']['status']=='ready' and len(new['normalized']['steps'])==6
for edge in path['steps']:
    assert edge['photons']==0
    assert all(edge['source_atom_maps'][i] not in result['model']['guard_maps']
               for e in edge['physical_edits'] for i in e['atoms'])
    assert all(not (molecule(g).GetNumAtoms()==1 and molecule(g).GetAtomWithIdx(0).GetSymbol()=='H')
               for g in edge['products'])

# Exchange two equivalent source hydrogens on C12, consistently in all
# edits: role matching must be identical. Changing the donor is not equal.
event=result['omitted_original_step'];mol=molecule('.'.join(event['reactants']))
c12=event['source_atom_maps'].index(12);c10=event['source_atom_maps'].index(10)
hs=[n.GetIdx() for n in mol.GetAtomWithIdx(c12).GetNeighbors() if n.GetSymbol()=='H']
assert len(hs)==2
used=next(i for edit in event['physical_edits'] for i in edit['atoms'] if i in hs)
other=next(i for i in hs if i!=used)
swapped=deepcopy(event)
for edit in swapped['physical_edits']:edit['atoms']=[other if i==used else i for i in edit['atoms']]
assert physical_signature(event)==physical_signature(swapped)
wrong=deepcopy(event)
for edit in wrong['physical_edits']:
    if c12 in edit['atoms'] and used in edit['atoms']:
        edit['atoms']=[c10 if i==c12 else i for i in edit['atoms']]
assert physical_signature(event)!=physical_signature(wrong)

print('PASS independently regenerated 3 HCl + 6pi + two cleavage events from original PVC')
print('PASS exact mapped benzene and protected boundaries; Cl21/right-residue C12-C13 bond differs')
print('PASS hydrogen equivalence by donor/acceptor roles; incorrect donor rejected')
