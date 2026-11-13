"""Compare one recorded PVC 6π path with replay and bounded fresh search.

All reactions come from saved searches or an explicitly labelled, guided
counterfactual re-enumeration. The full molecule inventory is replayed; no
whole-molecule causal pruning or intermediate injection is performed here.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem

from elementary_event_network import ElementaryBondNetwork
from reaction_rules_v3 import molecule
from report_pvc_benzene import FAMILY_ZH,OP_ZH,physical_text,render_path
from search_pvc_benzene import chlorine_fates,inventory,molecular_features
from search_pvc_hcl_budget import hcl_entities,hcl_created

B=Path(__file__).resolve().parent
SIX_PI='thermal 6pi electrocyclic closure'


def read(name):
    p=B/name
    return json.loads(p.read_text(encoding='utf-8'))


def input_hashes(d):
    """Report exact recorded source differences, without rewriting history."""
    missing=[];different=[]
    for name,want in d.get('source_sha256',{}).items():
        p=B/name
        if not p.exists():missing.append(name)
        elif hashlib.sha256(p.read_bytes()).hexdigest()!=want:different.append(name)
    return {'recorded':len(d.get('source_sha256',{})), 'missing':missing,'different':different}


def reactants_and_products(edge):
    return Counter(edge['reactant_tokens']),Counter(edge['product_tokens'])


def guard_ok(edge,guards):
    source=molecule('.'.join(edge['reactants']));maps=edge['source_atom_maps']
    for edit in edge.get('physical_edits',edge['edits']):
        for index in edit['atoms']:
            atom=source.GetAtomWithIdx(index)
            if maps[index] in guards:raise AssertionError(('Guard atom reacted',maps[index]))
            if atom.GetSymbol()=='H' and any(a.GetAtomMapNum() in guards for a in atom.GetNeighbors()):
                raise AssertionError('Frozen endpoint hydrogen reacted')


def replay(source_kind,source_file,start,model,path,original_index=None):
    """Validate every recorded event, mappings, current/gross HCl and energy."""
    net=ElementaryBondNetwork(atom_limit=1000,guard_maps=model['guard_maps'])
    expected=inventory(net,start);state=Counter(start);gross=0;consumed=0;ledger=[]
    initial_hcl=sum(hcl_entities(net,start).values())
    for number,edge in enumerate(path['steps'],1):
        before,after=reactants_and_products(edge)
        if any(state[t]<n for t,n in before.items()):
            raise AssertionError(('Molecule token unavailable',source_kind,number))
        guard_ok(edge,set(model['guard_maps']))
        hbefore=hcl_entities(net,list(before.elements()))
        hafter=hcl_entities(net,list(after.elements()))
        new=hcl_created(net,edge);lost=sum((hbefore-hafter).values())
        gross+=new;consumed+=lost
        state.subtract(before);state+=after
        tokens=tuple(sorted(state.elements()))
        if inventory(net,tokens)!=expected:raise AssertionError(('Atom identity changed',number))
        present=sum(hcl_entities(net,tokens).values())
        if present!=initial_hcl+gross-consumed:raise AssertionError(('HCl accounting mismatch',number))
        ledger.append({'step':number,'formed':new,'consumed':lost,'gross_formed':gross,'net_present':present})
    final=tuple(sorted(state.elements()))
    if Counter(final)!=Counter(path['final_tokens']):raise AssertionError('Final mixture differs from record')
    if path.get('HCl_gross_produced',gross)!=gross:raise AssertionError('Recorded gross HCl mismatch')
    fates=chlorine_fates(net,final)
    if fates!=path['chlorine_fates']:raise AssertionError('Chlorine fate mismatch')
    if sum(x['energy']['dH_bond_kJ_mol'] for x in path['steps'])!=path['net_dH_bond_kJ_mol']:
        raise AssertionError('Per-step formal energies do not sum to recorded net')
    benzene=molecular_features(net.graph(path['benzene_token']))
    if not benzene['benzene'] or path['benzene_token'] not in final:
        raise AssertionError('Goal is not a free neutral benzene molecule')
    if benzene['benzene_C_maps']!=path['benzene_C_maps']:raise AssertionError('Benzene maps mismatch')
    norm=render_path(start,path,model)
    if norm['status']!='ready':raise ValueError(('A/F replay deferred',norm))
    if abs(norm['net_dH_bond_kJ_mol']-path['net_dH_bond_kJ_mol'])>1e-8:
        raise AssertionError('A/F replay energy mismatch')
    residues=[];radicals=[]
    for token in final:
        if token==path['benzene_token']:continue
        mol=molecule(net.graph(token))
        if not any(a.GetSymbol()=='C' for a in mol.GetAtoms()):continue
        residues.append(Chem.MolToSmiles(Chem.RemoveHs(mol)))
        radicals.extend({'element':a.GetSymbol(),'map':a.GetAtomMapNum(),'unpaired':a.GetNumRadicalElectrons()}
                        for a in mol.GetAtoms() if a.GetNumRadicalElectrons())
    return {'source_kind':source_kind,'source_file':source_file,'original_index':original_index,
            'path':path,'normalized':norm,'hcl_ledger':ledger,'HCl_gross_produced':gross,
            'HCl_net_present':sum(hcl_entities(net,final).values()),'HCl_consumed':consumed,
            'benzene_C_maps':path['benzene_C_maps'],'chlorine_fates':fates,
            'organic_residues_mapped_smiles':residues,'residual_radical_sites':radicals}


def sixpi_candidates(paths):
    candidates=[]
    for index,path in enumerate(paths):
        ancestry=sixpi_ancestry(path)
        if not ancestry['direct_sixpi_to_benzene']:continue
        if path['HCl_count']!=3 or path.get('HCl_gross_produced',999)>3:continue
        # Presentation preference: avoid isolated H, then shorter candidates.
        atoms=sum(sum(molecule(g).GetNumAtoms()==1 and molecule(g).GetAtomWithIdx(0).GetSymbol()=='H'
                      for g in e['products']) for e in path['steps'])
        candidates.append((atoms,len(path['steps']),sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in path['steps']),index,path))
    return sorted(candidates,key=lambda v:v[:4])


def sixpi_ancestry(path):
    """Show a recorded 6π ring contains the actual target benzene carbons.

    The six C-C ring bonds must remain intact after closure; a historical
    closure that subsequently opens and reforms does not pass this check.
    """
    target=set(path['benzene_C_maps'])
    for index,edge in enumerate(path['steps']):
        if edge['family']!=SIX_PI:continue
        maps=edge['source_atom_maps'];mol=molecule('.'.join(edge['reactants']))
        ring=set();formed=[]
        for edit in edge.get('physical_edits',edge['edits']):
            x,y=edit['atoms'];ax,ay=mol.GetAtomWithIdx(x),mol.GetAtomWithIdx(y)
            if ax.GetSymbol()!='C' or ay.GetSymbol()!='C':continue
            pair=tuple(sorted((maps[x],maps[y])))
            ring.add(pair)
            if edit['before']==0 and edit['after']==1:formed.append(pair)
        sites={v for bond in ring for v in bond}
        if len(ring)!=6 or sites!=target or len(formed)!=1:continue
        broken=[]
        for later in path['steps'][index+1:]:
            lm=later['source_atom_maps'];m=molecule('.'.join(later['reactants']))
            for edit in later.get('physical_edits',later['edits']):
                x,y=edit['atoms']
                if m.GetAtomWithIdx(x).GetSymbol()!=m.GetAtomWithIdx(y).GetSymbol() or m.GetAtomWithIdx(x).GetSymbol()!='C':continue
                pair=tuple(sorted((lm[x],lm[y])))
                if pair in ring and edit['before'] and not edit['after']:broken.append(pair)
        if not broken:
            return {'direct_sixpi_to_benzene':True,'closure_step':index+1,'ring_carbon_maps':sorted(sites),
                    'formed_ring_bond':list(formed[0]),'ring_bonds':sorted(map(list,ring)),
                    'later_ring_bond_cleavages':broken}
    return {'direct_sixpi_to_benzene':False,'reason':'No surviving six-pi carbon ring matches the benzene target'}


def route_markdown(record,title):
    path=record['path'];norm=record['normalized'];ledger=record['hcl_ledger']
    original=('，原始索引 '+str(record['original_index']) if record['original_index'] is not None else '')
    lines=[f'## {title}','',
           f"来源：`{record['source_kind']}` / `{record['source_file']}`{original}；共 {len(path['steps'])} 步。",
           f"游离苯碳映射 `{path['benzene_C_maps']}`；HCl 累计生成 {record['HCl_gross_produced']}，"
           f"净存在 {record['HCl_net_present']}，累计消耗 {record['HCl_consumed']}；吸光 0 次。",
           '氯的最终去向：`'+json.dumps(record['chlorine_fates'],ensure_ascii=False)+'`。',
           '终态所有组分（含苯、两侧残链和 HCl）：$$'+' + '.join(norm['final_components_latex'])+'$$',
           '有限模型下的全部有机残链（保留碳/氯映射）：`'+json.dumps(record['organic_residues_mapped_smiles'],ensure_ascii=False)+'`。',
           '残链中的自由基中心：`'+json.dumps(record['residual_radical_sites'],ensure_ascii=False)+'`。',
           f"全部终态相对初始链段的形式 ΔH：{path['net_dH_bond_kJ_mol']:+.0f} kJ/mol。",'']
    for step,entry in zip(norm['steps'],ledger):
        name=FAMILY_ZH.get(step['family'],step['family'])
        ops='、'.join(OP_ZH.get(x,x) for x in step['event_operations']) or '图规则候选'
        lines.extend([f"{step['step']}. **{name}**（`{step['family']}`；{ops}）",
                      '   $$'+' + '.join(step['reactants_latex'])+r'\longrightarrow '+' + '.join(step['products_latex'])+'$$',
                      f"   真实键编辑：{physical_text(step)}。",
                      f"   形式 ΔH {step['energy']['dH_bond_kJ_mol']:+.0f} kJ/mol；"
                      f"HCl 本步生成 {entry['formed']}、累计生成 {entry['gross_formed']}、净存在 {entry['net_present']}；吸光 0。"])
        if step['family']==SIX_PI:
            lines.append('   此处所有键变化属于同一个 6π 协同闭环候选；位点构型和势垒待定。')
        if step['energy'].get('aromatic_or_conjugated_edit'):
            lines.append('   平均键能未包含芳香/共轭稳定化修正。')
        if step.get('evidence'):
            ev=step['evidence'];doi=ev.get('doi',[])
            if isinstance(doi,str):doi=[doi]
            refs='、'.join(f'[{x}](https://doi.org/{x})' for x in doi)
            lines.append('   依据：'+(refs+'；' if refs else '')+str(ev.get('reference_scope',ev.get('scope','具体位点待验证'))) + '。')
        lines.append('')
    return lines


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--old',default='pvc6_benzene_search_v3.json')
    ap.add_argument('--old-index',type=int,default=13)
    ap.add_argument('--counterfactual',default='pvc_sixpi_counterfactual.json')
    ap.add_argument('--fresh',default='pvc4_hcl3_budget.json')
    ap.add_argument('--fresh-large',default='pvc6_hcl3_budget.json')
    ap.add_argument('--out',default='pvc_sixpi_comparison.md')
    ap.add_argument('--region-json',default='pvc_sixpi_comparison.json')
    a=ap.parse_args();old=read(a.old);cf=read(a.counterfactual);fresh=read(a.fresh);large=read(a.fresh_large)
    if not all(x.get('complete') for x in (old,fresh,large)):raise ValueError('A bounded search is incomplete')
    for x in (old,fresh,large):
        if x.get('mandatory_intermediates') or x.get('seed_intermediates'):
            raise ValueError('A supposed free search has seeded/mandatory intermediates')
        if not x.get('no_DFT') or x.get('light') or x.get('external_oxygen'):
            raise ValueError('Recorded search conditions differ')
    if cf['source_index']!=a.old_index or cf['source_file']!=a.old:
        raise ValueError('Counterfactual does not match the selected old path')
    if any(x['HCl_goal']['net_molecules']!=3 or x['HCl_goal']['gross_generation_limit']!=3 for x in (fresh,large)):
        raise ValueError('Fresh searches do not have the stated 3 HCl constraint')
    if old['paths'][a.old_index]['steps']!=cf['original']['original_steps']:
        raise ValueError('Counterfactual original events differ from selected old path')
    if Counter(old['start'])!=Counter(cf['initial_species']):raise ValueError('Different start inventory')
    oldr=replay('old_free_search',a.old,old['start'],old['model'],old['paths'][a.old_index],a.old_index)
    cfr=replay('counterfactual_replay',a.counterfactual,cf['initial_species'],cf['model'],cf['counterfactual']['path'])
    oldr['title']='旧自由搜索：4 HCl / 7 步'
    cfr['title']='有引导的反事实：3 HCl / 6 步'
    for item in (oldr,cfr):
        item['sixpi_ancestry']=sixpi_ancestry(item['path'])
        if not item['sixpi_ancestry']['direct_sixpi_to_benzene']:
            raise AssertionError('Recorded six-pi ring did not survive to the benzene')
    if oldr['benzene_C_maps']!=cfr['benzene_C_maps']:raise AssertionError('Counterfactual benzene mapping differs')
    if abs(oldr['path']['net_dH_bond_kJ_mol']-cfr['path']['net_dH_bond_kJ_mol']-cf['difference_kJ_mol'])>1e-8:
        raise AssertionError('Counterfactual energy difference inconsistent')
    candidates=sixpi_candidates(fresh['paths']);fresh_results=[]
    large_candidates=sixpi_candidates(large['paths'])
    large_clean=[x for x in large_candidates if x[0]==0]
    if candidates:
        _,_,_,index,path=candidates[0]
        fresh_results.append(replay('fresh_free_search',a.fresh,fresh['start'],fresh['model'],path,index))
        fresh_results[0]['title']='从饱和 PVC 新搜：3 HCl / 6π 典型路径'
        fresh_results[0]['sixpi_ancestry']=sixpi_ancestry(path)
    routes=[oldr,cfr]+fresh_results
    hashes={'old':input_hashes(old),'fresh':input_hashes(fresh),'fresh_large':input_hashes(large)}
    large_detail=('这些候选全部涉及单独 H 原子，因此不作为本次典型展示'
                  if large_candidates and not large_clean else f'其中 {len(large_clean)} 条没有产生单独 H 原子')
    lines=['# PVC 热解生成苯：6π 路径与 3 HCl 对照','',
           f"旧路径及反事实来自 `{old['model']['formula']}` 六重复单元窗口；新自由搜索来自 `{fresh['model']['formula']}` "
           f"{fresh['model']['repeats']} 重复单元窗口。各自起点均为饱和、有限保护边界的 PVC，无光、无外加氧气，未运行 DFT。",
           '不同窗口的全部初末态不同；不同窗口的形式总 ΔH 不视作同一配平反应的直接能量对比。',
           'A 是活动区，Fᵢ 是原始完整分子图中保留连接的冻结片段，pⱼ 是真实跨界键；成对的 e 标记是同一闭环键。F 的编号跟随每一步分区变化，不代表创造端基。',
           '以下完整回放，不以整分子级依赖裁剪删边；每步真实键编辑保留 C/Cl 映射，H 的本步序号不代表同位素身份。',
           'HCl 累计按每次新生成的唯一 Cl 映射记录，分离说明当前净存在数量；重复形成同一 Cl 对应的 HCl 会再次计入累计。',
           '各步和总 ΔH 是全部组分的平均键能形式差，不是活化势垒；芳香稳定化、共轭修正、构象和真实链的固相效应均未计入。','',
           '## 来源与比较口径','',
           f"- 旧自由搜索：从饱和 PVC 出发，不预设必经中间体；有限束宽中记录到 `{a.old}` 第 {a.old_index} 条。",
           '- 反事实重放：从同一起点删除旧第 1 步，再按旧步骤的真实物理中心逐项重新枚举；这是有引导的规则诊断，不是新自由搜索。',
           '- 新自由搜索：从饱和 PVC 出发，以游离苯和净 3 HCl、累计生成不超过 3 HCl 为目标/预算；不规定是否经过 6π 或任何指定中间体。',
           f"  设置：`{json.dumps(fresh['settings'],ensure_ascii=False)}`；扩展 {fresh['expanded']} 个状态，"
           f"找到 {len(fresh['paths'])} 条候选，各类计数 `{json.dumps(fresh.get('classes',{}),ensure_ascii=False)}`。",
           f"- 另在六重复单元窗口执行同一 HCl 条件搜索：`{a.fresh_large}` 扩展 {large['expanded']} 状态，"
           f"得到 {len(large['paths'])} 条候选，其中 {len(large_candidates)} 条 6π 环保留到苯；"
           f"{large_detail}。未命中不证明不存在。",
           '- 上述候选按反应族和位点去重，且束排序按实际产生的成环族分层；这些计数不是独立机理数，也不是反应概率。',
           '- 旧第 1 步的 C12=C13 和 Cl21 不属于苯 C6–C11 的环内改键，但 C12 是后续断链的离去侧；其键级和残余氯可能影响真实自由基稳定性及势垒，故删步后能够回放并非动力学等价证明。',
           '- 旧第 2、3、4 步建立的 C10=C11、C8=C9、C6=C7 才是该候选 6π 成环的三条参与双键。',
           '- 旧搜索的排序对当时 HCl 库存含 −0.5/个的形式分数，并按 HCl 库存分层；束宽和其他结构指标亦参与选择。旧数据没有记录所有被丢弃状态，不能据此断言某条 3 HCl 支路具体在哪一层被挤掉。',
           f"- 搜索时记录的源码哈希核对：旧 `{json.dumps(hashes['old'],ensure_ascii=False)}`；新四单元 `{json.dumps(hashes['fresh'],ensure_ascii=False)}`；新六单元 `{json.dumps(hashes['fresh_large'],ensure_ascii=False)}`。",'']
    lines+=route_markdown(oldr,oldr['title'])
    lines+=route_markdown(cfr,cfr['title'])
    if fresh_results:
        x=fresh_results[0]['sixpi_ancestry']
        lines += [f"新结果中的第 {x['closure_step']} 步形成 C{x['formed_ring_bond'][0]}–C{x['formed_ring_bond'][1]} 环键；该六碳环未再断开，最终正是苯的碳映射 `{x['ring_carbon_maps']}`。",'']
        lines+=route_markdown(fresh_results[0],fresh_results[0]['title'])
    else:
        lines += ['## 新自由搜索：6π 分支','',
                  '在本次有限预算内没有找到满足 3 HCl 条件的 6π 路径；这不否定该路径或反事实规则回放。','']
    payload={'source_files':{'old':a.old,'counterfactual':a.counterfactual,'fresh':a.fresh,'fresh_large':a.fresh_large},
             'search_source_hash_audit':hashes,'routes':routes,
             'fresh_search':{'complete':fresh['complete'],'expanded':fresh['expanded'],'paths':len(fresh['paths']),
                             'classes':fresh.get('classes',{}),'sixpi_matches':len(candidates),'settings':fresh['settings']},
             'fresh_large_search':{'complete':large['complete'],'expanded':large['expanded'],'paths':len(large['paths']),
                                   'classes':large.get('classes',{}),'sixpi_matches':len(large_candidates),
                                   'sixpi_without_free_H':len(large_clean),'settings':large['settings']},
             'counterfactual_retained_steps':cf['retained_steps'],'no_DFT':True,
             'scope':'Finite protected PVC; complete inventory replay; no path pruned by molecular dependency.'}
    (B/a.out).write_text('\n'.join(lines),encoding='utf-8')
    (B/a.region_json).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',len(routes),'complete inventory routes,',sum(len(x['path']['steps']) for x in routes),'steps;',len(candidates),'fresh 6pi matches')


if __name__=='__main__':main()
