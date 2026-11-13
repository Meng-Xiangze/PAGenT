"""Protected saturated PMMA neighborhoods with actual mapped chain context.

The finite model has n complete reactive -CH2-C(CH3)(CO2CH3)- units,
a protected quaternary continuation (with its complete ester and methyl)
on the left, and a protected methylene continuation on the right. Artificial
hydrogens at those two outer caps are frozen, not polymer end-group chemistry.
No O2, chromophore, radical or intermediate is preloaded.
"""
import argparse
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from reaction_rules_v3 import molecule


def continuation_ports(boundaries):
    """Describe open chain continuations separately from artificial cap H."""
    return [{'id':'original_'+b['side'], 'anchor_map':b['guard_backbone_map'],
             'side':b['side'], 'continuation':b['continuation'],
             'external_connection':{'identity':'original_'+b['side']+'_external',
                                    'bond_order':1},
             'artificial_H':b['artificial_H_on_guard_carbon'],
             'status':'open'} for b in boundaries]


def build_model(repeats=3):
    if repeats < 2:
        raise ValueError('At least two active PMMA repeats are required')
    rw=Chem.RWMol(); roles={}; guards=set()
    def add(element,role,guard=False):
        i=rw.AddAtom(Chem.Atom(element));roles[i]=role
        if guard:guards.add(i)
        return i
    def bond(a,b,order=Chem.BondType.SINGLE):rw.AddBond(a,b,order)
    # Q0 - B1 - Q1 - ... - Bn - Qn - B(n+1).
    chain=[add('C',('guard_left_quaternary' if pos==0 else
                    'guard_right_methylene' if pos==2*repeats+1 else
                    'backbone_methylene' if pos%2 else 'backbone_quaternary'),
               pos in (0,2*repeats+1)) for pos in range(2*repeats+2)]
    for a,b in zip(chain,chain[1:]):bond(a,b)
    units=[]
    for k in range(repeats+1):
        q=chain[2*k];guard=(k==0)
        methyl=add('C','guard_pendant_methyl' if guard else 'pendant_methyl',guard)
        carbonyl=add('C','guard_ester_carbonyl' if guard else 'ester_carbonyl',guard)
        oxo=add('O','guard_carbonyl_oxygen' if guard else 'carbonyl_oxygen',guard)
        ester_o=add('O','guard_ester_oxygen' if guard else 'ester_oxygen',guard)
        methoxy=add('C','guard_methoxy_carbon' if guard else 'methoxy_carbon',guard)
        bond(q,methyl);bond(q,carbonyl);bond(carbonyl,oxo,Chem.BondType.DOUBLE)
        bond(carbonyl,ester_o);bond(ester_o,methoxy)
        if k:
            units.append({'index':k,'backbone_CH2':chain[2*k-1]+1,'backbone_quaternary':q+1,
                'pendant_methyl':methyl+1,'carbonyl_C':carbonyl+1,'carbonyl_O':oxo+1,
                'ester_O':ester_o+1,'methoxy_C':methoxy+1})
    mol=rw.GetMol();Chem.SanitizeMol(mol)
    for atom in mol.GetAtoms():atom.SetAtomMapNum(atom.GetIdx()+1)
    mol=Chem.AddHs(mol)
    result={'name':'PMMA_saturated_protected_window','repeats':repeats,
        'smiles':Chem.MolToSmiles(mol),'formula':rdMolDescriptors.CalcMolFormula(mol),
        'roles':{i+1:v for i,v in roles.items()},'guard_maps':sorted(i+1 for i in guards),
        'backbone_maps':[i+1 for i in chain],
        'active_backbone_maps':[i+1 for i in chain[1:-1]],'units':units,
        'boundaries':[{'side':'left','guard_backbone_map':chain[0]+1,
            'guard_maps':sorted(i+1 for i in guards if i!=chain[-1]),
            'continuation':'...-CH2-C(CH3)(C(=O)OCH3)-',
            'artificial_H_on_guard_carbon':1},
            {'side':'right','guard_backbone_map':chain[-1]+1,
             'guard_maps':[chain[-1]+1],
             'continuation':'-CH2-C(CH3)(C(=O)OCH3)-...',
             'artificial_H_on_guard_carbon':1}],
        'limits':['Finite saturated head-to-tail PMMA model; frozen caps are not reactive chain ends.',
                  'Backbone homolysis inside the active region may create real new radical chain ends.',
                  'Stereochemistry, defects and a truly infinite environment are not sampled.',
                  'Repeat-unit labels are bookkeeping; neighboring CH2 and quaternary atoms can define an equivalent local MMA motif.']}
    result['ports']=continuation_ports(result['boundaries'])
    validate_model(result)
    return result


def validate_model(model):
    m=molecule(model['smiles']);n=model['repeats'];atoms=list(m.GetAtoms())
    heavy=[a for a in atoms if a.GetSymbol()!='H'];maps=[a.GetAtomMapNum() for a in heavy]
    assert len(Chem.GetMolFrags(m))==1 and len(set(maps))==len(maps) and all(maps)
    assert not any(a.GetAtomMapNum() for a in atoms if a.GetSymbol()=='H')
    assert not any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in atoms)
    assert Counter(a.GetSymbol() for a in atoms)==Counter({'C':5*(n+1),'H':8*(n+1)+2,'O':2*(n+1)})
    bymap={a.GetAtomMapNum():a for a in heavy}
    assert len({p['id'] for p in model['ports']})==len(model['ports'])
    for p in model['ports']:
        assert p['anchor_map'] in bymap and p['status']=='open'
        assert p['external_connection']['bond_order']==1
        assert sum(x.GetSymbol()=='H' for x in bymap[p['anchor_map']].GetNeighbors()) >= p['artificial_H']
    def bo(a,b):
        x=m.GetBondBetweenAtoms(bymap[a].GetIdx(),bymap[b].GetIdx())
        return int(x.GetBondTypeAsDouble()) if x else 0
    assert all(bo(a,b)==1 for a,b in zip(model['backbone_maps'],model['backbone_maps'][1:]))
    for u in model['units']:
        q=u['backbone_quaternary'];b=u['backbone_CH2'];c=u['carbonyl_C']
        assert bo(q,b)==bo(q,u['pendant_methyl'])==bo(q,c)==1
        assert bo(c,u['carbonyl_O'])==2 and bo(c,u['ester_O'])==bo(u['ester_O'],u['methoxy_C'])==1
        assert sum(x.GetSymbol()=='H' for x in bymap[b].GetNeighbors())==2
        assert sum(x.GetSymbol()=='H' for x in bymap[q].GetNeighbors())==0
        assert not ({q,b,c,u['pendant_methyl'],u['carbonyl_O'],u['ester_O'],u['methoxy_C']} & set(model['guard_maps']))
    return True


def expand_boundary(model,extra_units=1):
    """Graft complete PMMA continuation on both ends, preserving old maps.

    Each pass replaces exactly one artificial cap H on each guard carbon.
    Newly outermost quaternary/ester group and methylene are protected; all
    atoms previously present retain map numbers. This is a finite extension,
    not a claim of an infinite-chain calculation or a source of radicals.
    """
    if extra_units<0:raise ValueError('extra_units must be nonnegative')
    result=model
    for _ in range(extra_units):
        original=result;rw=Chem.RWMol(molecule(original['smiles']))
        roles={int(k):v for k,v in original['roles'].items()}
        left,right=original['backbone_maps'][0],original['backbone_maps'][-1]
        old_guard=set(original['guard_maps']);counter=max(roles)+1
        def idx(mapping):
            found=[a.GetIdx() for a in rw.GetAtoms() if a.GetAtomMapNum()==mapping]
            if len(found)!=1:raise ValueError(('Missing/nonunique graft anchor',mapping))
            return found[0]
        for anchor in (left,right):
            ai=idx(anchor);hs=[n.GetIdx() for n in rw.GetAtomWithIdx(ai).GetNeighbors()
                               if n.GetSymbol()=='H' and n.GetAtomMapNum()==0]
            if not hs:raise ValueError(('No artificial H available for continuation',anchor))
            rw.RemoveAtom(hs[0])
        def add(element,role):
            nonlocal counter
            atom=Chem.Atom(element);atom.SetAtomMapNum(counter);i=rw.AddAtom(atom)
            roles[counter]=role;counter+=1;return i,atom.GetAtomMapNum()
        def bond(i,j,order=Chem.BondType.SINGLE):rw.AddBond(i,j,order)
        def side(q,prefix):
            me,m_me=add('C',prefix+'pendant_methyl');ca,m_ca=add('C',prefix+'ester_carbonyl')
            ox,m_ox=add('O',prefix+'carbonyl_oxygen');eo,m_eo=add('O',prefix+'ester_oxygen')
            mo,m_mo=add('C',prefix+'methoxy_carbon')
            bond(q,me);bond(q,ca);bond(ca,ox,Chem.BondType.DOUBLE);bond(ca,eo);bond(eo,mo)
            return {'pendant_methyl':m_me,'carbonyl_C':m_ca,'carbonyl_O':m_ox,
                    'ester_O':m_eo,'methoxy_C':m_mo}
        lb,m_lb=add('C','backbone_methylene');lq,m_lq=add('C','guard_left_quaternary')
        bond(idx(left),lb);bond(lb,lq);left_side=side(lq,'guard_')
        rq,m_rq=add('C','backbone_quaternary');rb,m_rb=add('C','guard_right_methylene')
        bond(idx(right),rq);bond(rq,rb);right_side=side(rq,'')
        mol=rw.GetMol();Chem.SanitizeMol(mol);mol=Chem.AddHs(mol)
        roles[left]='backbone_quaternary';roles[right]='backbone_methylene'
        for x in old_guard-{left,right}:
            if roles[x].startswith('guard_'):roles[x]=roles[x][6:]
        old_by_role={v:k for k,v in original['roles'].items() if v.startswith('guard_')}
        old_by_role={v:int(k) for v,k in old_by_role.items()}
        left_unit={'index':'extended_left','backbone_CH2':m_lb,'backbone_quaternary':left,
                   'pendant_methyl':old_by_role['guard_pendant_methyl'],
                   'carbonyl_C':old_by_role['guard_ester_carbonyl'],
                   'carbonyl_O':old_by_role['guard_carbonyl_oxygen'],
                   'ester_O':old_by_role['guard_ester_oxygen'],
                   'methoxy_C':old_by_role['guard_methoxy_carbon']}
        right_unit={'index':'extended_right','backbone_CH2':right,'backbone_quaternary':m_rq,**right_side}
        chain=[m_lq,m_lb]+original['backbone_maps']+[m_rq,m_rb]
        guards=[m_lq,m_rb]+list(left_side.values())
        result={**original,'name':'PMMA_saturated_extended_window','repeats':original['repeats']+2,
            'smiles':Chem.MolToSmiles(mol),'formula':rdMolDescriptors.CalcMolFormula(mol),
            'roles':roles,'guard_maps':sorted(guards),'backbone_maps':chain,
            'active_backbone_maps':chain[1:-1],'units':[left_unit]+original['units']+[right_unit],
            'boundaries':[{'side':'left','guard_backbone_map':m_lq,'guard_maps':sorted([m_lq]+list(left_side.values())),
                'continuation':'...-CH2-C(CH3)(C(=O)OCH3)-','artificial_H_on_guard_carbon':1},
                {'side':'right','guard_backbone_map':m_rb,'guard_maps':[m_rb],
                 'continuation':'-CH2-C(CH3)(C(=O)OCH3)-...','artificial_H_on_guard_carbon':1}],
            'extension':{'parent_repeats':original['repeats'],'passes':1,'preserved_heavy_maps':sorted(original['roles']),
                         'replaced_artificial_H_at_maps':[left,right]}}
        result['ports']=continuation_ports(result['boundaries'])
        validate_model(result)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repeats',type=int,default=3);p.add_argument('--out',type=Path);a=p.parse_args()
    model=build_model(a.repeats)
    print('PASS PMMA protected model',model['formula'],'atoms',molecule(model['smiles']).GetNumAtoms(),'guards',model['guard_maps'])
    if a.out:a.out.write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf-8')
