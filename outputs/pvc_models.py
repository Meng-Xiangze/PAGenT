"""Finite protected PVC neighborhoods: no hand-placed unsaturation or fragments.

The actual model is one connected graph: a six-repeat internal segment and
two saturated boundary atoms, with their pendant chlorine where applicable.
Artificial terminal hydrogens are retained for valence and frozen by guarding
their parent atoms. The outside continuation is not fabricated as chemistry.
"""
import argparse
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from reaction_rules_v3 import molecule


def build_model(repeats=6):
    if repeats < 3:
        raise ValueError('At least three PVC repeat units are needed for six chain carbons')
    # C0 belongs to the frozen left continuation; C1..C(2n) are the
    # six repeated -CH2-CH(Cl)- units; C(2n+1) freezes the right continuation.
    rw=Chem.RWMol();chain=[];chlorines=[]
    for _ in range(2*repeats+2):chain.append(rw.AddAtom(Chem.Atom('C')))
    for a,b in zip(chain,chain[1:]):rw.AddBond(a,b,Chem.BondType.SINGLE)
    for pos in range(0,2*repeats+1,2):
        c=rw.AddAtom(Chem.Atom('Cl'));rw.AddBond(chain[pos],c,Chem.BondType.SINGLE)
        chlorines.append((pos,c))
    m=rw.GetMol();Chem.SanitizeMol(m)
    for a in m.GetAtoms():a.SetAtomMapNum(a.GetIdx()+1)
    m=Chem.AddHs(m);smiles=Chem.MolToSmiles(m)
    roles={i+1:('left_frozen_continuation' if i==0 else
                 'right_frozen_continuation' if i==len(chain)-1 else
                 'internal_CH2' if i%2 else 'internal_CHCl') for i in chain}
    roles.update({idx+1:('left_frozen_Cl' if pos==0 else 'internal_Cl') for pos,idx in chlorines})
    guards=[chain[0]+1,chain[-1]+1,chlorines[0][1]+1]
    out={'name':'PVC_saturated_window','repeats':repeats,'smiles':smiles,
         'formula':rdMolDescriptors.CalcMolFormula(m),'roles':roles,
         'backbone_maps':[i+1 for i in chain],
         'active_segment_carbon_maps':[i+1 for i in chain[1:-1]],
         'internal_chlorine_maps':[idx+1 for pos,idx in chlorines if pos],
         'guard_maps':sorted(guards),
         'boundaries':[{'side':'left','guard_carbon_map':chain[0]+1,
                        'protected_chlorine_map':chlorines[0][1]+1,
                        'continuation':'...-CH2-CH(Cl)-',
                        'artificial_H_on_guard_carbon':1},
                       {'side':'right','guard_carbon_map':chain[-1]+1,
                        'continuation':'-CH2-CH(Cl)-...',
                        'artificial_H_on_guard_carbon':1}],
         'scope':'Finite saturated polymer neighborhood; protected endpoint hydrogens cannot react.',
         'limitations':['Frozen capped neighborhood, not an actual simulated infinite chain.',
                        'Head-to-tail PVC connectivity only; stereochemistry and defects are not sampled.',
                        'Initial input is saturated PVC only; HCl, hydrogen, radicals and aromatic intermediates are not seeded.']}
    validate(out);return out


def validate(model):
    m=molecule(model['smiles']);heavy=[a for a in m.GetAtoms() if a.GetSymbol()!='H']
    maps=[a.GetAtomMapNum() for a in heavy]
    assert len(maps)==len(set(maps)) and all(maps)
    assert len(Chem.GetMolFrags(m))==1
    assert all(not a.GetFormalCharge() and not a.GetNumRadicalElectrons() for a in m.GetAtoms())
    assert all(b.GetBondTypeAsDouble()==1 for b in m.GetBonds())
    counts=Counter(a.GetSymbol() for a in m.GetAtoms());n=model['repeats']
    assert counts==Counter({'C':2*n+2,'H':3*n+5,'Cl':n+1}),(counts,model)
    bymap={a.GetAtomMapNum():a for a in heavy}
    for j,k in enumerate(model['active_segment_carbon_maps']):
        a=bymap[k];ns=Counter(x.GetSymbol() for x in a.GetNeighbors())
        assert ns['C']==2 and ns['Cl']==j%2 and ns['H']==2-j%2,(j,k,ns)
    assert all(bymap[k].GetSymbol() in ('C','Cl') for k in model['guard_maps'])
    assert not any(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetSymbol()=='H')
    return True


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repeats',type=int,default=6);ap.add_argument('--out',type=Path)
    args=ap.parse_args();model=build_model(args.repeats)
    print(model['formula'],'chain C maps:',model['backbone_maps'],'guard:',model['guard_maps'])
    if args.out:args.out.write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS connected saturated head-to-tail PVC model, boundaries, atom maps and formula')
