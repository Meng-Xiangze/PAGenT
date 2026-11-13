"""Replay a PVC 6π route after removing one adjacent-chain HCl event.

This is a labeled counterfactual diagnostic, not an unseeded path search.
Each retained event is re-enumerated from the new actual reactant graph and
matched by mapped physical edits, including equivalent unmapped H roles.
No structure is supplied as a starting intermediate and no DFT is run.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from rdkit import Chem
from elementary_event_network import ElementaryBondNetwork
from reaction_rules_v3 import molecule
from report_pvc_benzene import render_path,physical_text,FAMILY_ZH
from search_pvc_benzene import molecular_features,inventory,chlorine_fates

B=Path(__file__).resolve().parent


def physical_signature(edge):
    """Mapped heavy edits plus hydrogen's actual donor/acceptor role.

    H atoms are unmapped, so global indices are never equated across graphs.
    Incident edits on the same H remain grouped; equivalent H atoms on the
    same donor are interchangeable. Heavy atom identities are exact maps.
    """
    mol=molecule('.'.join(edge['reactants']));atoms=list(mol.GetAtoms())
    maps=edge['source_atom_maps'];assert len(atoms)==len(maps)
    def heavy(i):
        a=atoms[i]
        if not maps[i]:raise ValueError(('Heavy atom lacks mapping',i,a.GetSymbol()))
        return (a.GetSymbol(),maps[i])
    non_h=[];hydrogen={}
    for edit in edge.get('physical_edits',edge['edits']):
        a,b=edit['atoms'];before,after=edit['before'],edit['after']
        ah=atoms[a].GetSymbol()=='H';bh=atoms[b].GetSymbol()=='H'
        if not ah and not bh:
            non_h.append((tuple(sorted((heavy(a),heavy(b)))),before,after))
        elif ah and bh:
            hydrogen.setdefault(a,[]).append((('H',0),before,after))
            hydrogen.setdefault(b,[]).append((('H',0),before,after))
        else:
            h,x=(a,b) if ah else (b,a)
            hydrogen.setdefault(h,[]).append((heavy(x),before,after))
    h_roles=tuple(sorted(tuple(sorted(role)) for role in hydrogen.values()))
    return tuple(sorted(non_h)),h_roles


def involved_heavy_maps(edge):
    mol=molecule('.'.join(edge['reactants']));atoms=list(mol.GetAtoms())
    return {edge['source_atom_maps'][i] for e in edge.get('physical_edits',edge['edits'])
            for i in e['atoms'] if atoms[i].GetSymbol()!='H'}


def rematch(network,state,old):
    """Find an actual enumerated event on the current state, no target patch."""
    needed=involved_heavy_maps(old);signature=physical_signature(old)
    matches=[]
    # All events on this recorded route are unary.  A current component must
    # contain the full mapped physical center; spectator HCl is not reactive.
    for token in sorted(set(state)):
        maps={a.GetAtomMapNum() for a in molecule(network.graph(token)).GetAtoms() if a.GetSymbol()!='H'}
        if not needed<=maps:continue
        for edge in network.candidates((token,)):
            if edge['family']!=old['family'] or physical_signature(edge)!=signature:continue
            matches.append((token,edge))
    if not matches:raise ValueError({'step_family':old['family'],'needed_maps':sorted(needed),
                                      'message':'No matching physical event was generated on the modified state'})
    # Equivalent H or resonance representations can lead to equal chemistry;
    # use the deterministic token order and record the alternative count.
    matches.sort(key=lambda item:(item[1]['product_tokens'],item[0]))
    return matches[0][0],matches[0][1],len(matches)


def summarize_mixture(network,state,target):
    other=[];rad=[]
    for token in state:
        if token==target:continue
        g=network.graph(token);features=molecular_features(g);m=molecule(g)
        if features['carbons']:
            for atom in m.GetAtoms():
                if atom.GetNumRadicalElectrons():rad.append({'element':atom.GetSymbol(),'map':atom.GetAtomMapNum()})
            other.append(Chem.MolToSmiles(Chem.RemoveHs(m)))
    return {'HCl_count':sum(molecular_features(network.graph(t))['hcl'] for t in state),
            'H2_count':sum(molecular_features(network.graph(t))['h2'] for t in state),
            'chlorine_fates':chlorine_fates(network,state),
            'organic_residue_mapped_smiles':other,'residual_radical_sites':rad}


def audit(source_path=B/'pvc6_benzene_search_v3.json',source_index=13):
    data=json.loads(source_path.read_text(encoding='utf8'))
    if not data.get('complete') or data.get('seed_intermediates') or data.get('mandatory_intermediates'):
        raise ValueError('Input must be a completed unseeded search record')
    for f,digest in data['source_sha256'].items():
        if hashlib.sha256((B/f).read_bytes()).hexdigest()!=digest:raise ValueError('Source changed: '+f)
    original=data['paths'][source_index];old_steps=original['steps'];target_maps=[6,7,8,9,10,11]
    if original['benzene_C_maps']!=target_maps:raise ValueError('Unexpected benzene origin in input record')
    assert len(old_steps)==7 and old_steps[4]['family']=='thermal 6pi electrocyclic closure'
    omitted=old_steps[0]
    assert omitted['family']=='neutral beta-HCl elimination'
    heavy,h=physical_signature(omitted)
    # This exact event removes Cl21 from C13 and H from C12 to generate C12=C13.
    assert ((('C',12),('C',13)),1,2) in heavy
    assert ((('C',13),('Cl',21)),1,0) in heavy
    assert h==(((('C',12),1,0),(('Cl',21),0,1)),)
    net=ElementaryBondNetwork(limit=512,atom_limit=80,guard_maps=data['model']['guard_maps'])
    start=tuple(data['start']);state=list(start);expected=inventory(net,start);steps=[];matches=[]
    for original_index,old in enumerate(old_steps[1:],2):
        reactant,new,alternatives=rematch(net,state,old)
        state.remove(reactant);state.extend(new['product_tokens']);state.sort()
        if inventory(net,state)!=expected:raise AssertionError('Mapped atom inventory changed')
        if any(new['source_atom_maps'][i] in net.guard_maps for e in new['physical_edits'] for i in e['atoms']):
            raise AssertionError('Physical event touched the protected cap')
        assert not new['photons']
        steps.append(new);matches.append({'original_step':original_index,'family':new['family'],
                                          'physical_signature_equal':True,'equivalent_matches':alternatives})
    state=tuple(sorted(state))
    products=[t for t in state if t.startswith('G|') and molecular_features(net.graph(t))['benzene']]
    if len(products)!=1 or molecular_features(net.graph(products[0]))['benzene_C_maps']!=target_maps:
        raise AssertionError('The target mapped benzene was not regenerated')
    target=products[0];summary=summarize_mixture(net,state,target)
    original_summary=summarize_mixture(net,tuple(original['final_tokens']),original['benzene_token'])
    dh=sum(e['energy']['dH_bond_kJ_mol'] for e in steps)
    endpoint=net.energy.reaction(tuple(net.graph(t) for t in start),tuple(net.graph(t) for t in state),0,
        [net.potential_model(t) for t in start],[net.potential_model(t) for t in state])
    assert abs(dh-endpoint['dH_bond_kJ_mol'])<1e-7
    path={'steps':steps,'photons':0,'benzene_token':target,'benzene_C_maps':target_maps,'final_tokens':state,
          'net_dH_bond_kJ_mol':dh,'HCl_count':summary['HCl_count'],'H2_count':summary['H2_count'],
          'chlorine_fates':summary['chlorine_fates'],'endpoint_energy':endpoint}
    normalized=render_path(start,path,data['model'])
    if normalized['status']!='ready':raise ValueError(('Region replay deferred',normalized))
    return {'label':'counterfactual diagnostic; guided replay, not an unseeded search result',
            'source_file':source_path.name,'source_index':source_index,'no_DFT':True,
            'no_external_oxygen':True,'no_light':True,'initial_species':list(start),
            'model':data['model'],'omitted_original_step':omitted,'retained_steps':matches,
            'original':{'net_dH_bond_kJ_mol':original['net_dH_bond_kJ_mol'],
                        'summary':original_summary,'original_steps':old_steps},
            'counterfactual':{'net_dH_bond_kJ_mol':dh,'summary':summary,
                              'path':path,'normalized':normalized},
            'difference_kJ_mol':original['net_dH_bond_kJ_mol']-dh,
            'limits':['A guided physical-edit replay verifies rule reachability, not a free search, transition state, rate, or reaction necessity.',
                      'The identity of originally unlabelled H atoms is equivalent by mapped donor/acceptor role, not isotope tracing.',
                      'Formal bond energies omit aromatic stabilization and barriers.']}


def write_report(result,path):
    c=result['counterfactual'];o=result['original'];steps=c['normalized']['steps']
    lines=['# PVC 热解 6π 路径：额外一次 HCl 消除的反事实核查','',
           '从原饱和 PVC 起点，删除原路径中 C12/C13–Cl21 处的一次 HCl 消除，其余步骤逐项从当前图由规则重新枚举；氢按同一映射供体/受体匹配等价氢。',
           '这是**有引导的反事实重放**，不是自由搜索结果。无氧、无光，未运行 DFT。','',
           f"原路径：{o['summary']['HCl_count']} HCl，形式总 ΔH {o['net_dH_bond_kJ_mol']:+.0f} kJ/mol。",
           f"删去一次消除后：{c['summary']['HCl_count']} HCl，形式总 ΔH {c['net_dH_bond_kJ_mol']:+.0f} kJ/mol；差值 {result['difference_kJ_mol']:+.0f} kJ/mol。",
           '两条都产生同一映射 C6–C11 的游离苯；未消除的 Cl21 保留在右侧残链上。',
           '下述能量比较对象包括苯、所有 HCl 与两侧残链，不是苯的单独生成焓。',
           f"原路径两侧残链：`{o['summary']['organic_residue_mapped_smiles']}`。",
           f"反事实两侧残链：`{c['summary']['organic_residue_mapped_smiles']}`。",'']
    lines.insert(-1,'两条路径的链端自由基均位于 C5·、C12·；前述残链以带原子映射的 SMILES 表示。')
    for s in steps:
        name=FAMILY_ZH.get(s['family'],s['family'])
        lines += [f"{s['step']}. **{name}**（`{s['family']}`）",
                  '   $$'+' + '.join(s['reactants_latex'])+r'\longrightarrow '+' + '.join(s['products_latex'])+'$$',
                  f"   实际物理键编辑：{physical_text(s)}；形式 ΔH {s['energy']['dH_bond_kJ_mol']:+.0f} kJ/mol；吸光 0。",'']
    lines+=['A 为活动区，Fᵢ 是原图中的冻结连接部分，pⱼ 是真实跨界键；∥ 表示由冻结部分仍然相连。',
            '键能差不是活化势垒；适用的构象、自旋、芳香与共轭修正需另行验证。','']
    path.write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',default='pvc6_benzene_search_v3.json')
    ap.add_argument('--index',type=int,default=13);ap.add_argument('--json-out',default='pvc_sixpi_counterfactual.json')
    ap.add_argument('--md-out',default='pvc_sixpi_counterfactual.md');a=ap.parse_args()
    result=audit(B/a.source,a.index)
    (B/a.json_out).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    write_report(result,B/a.md_out)
    print(json.dumps({'original_dH':result['original']['net_dH_bond_kJ_mol'],
         'counterfactual_dH':result['counterfactual']['net_dH_bond_kJ_mol'],
         'original_HCl':result['original']['summary']['HCl_count'],
         'counterfactual_HCl':result['counterfactual']['summary']['HCl_count'],
         'replayed_steps':len(result['retained_steps'])},ensure_ascii=False))
