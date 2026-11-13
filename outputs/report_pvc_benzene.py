"""Replay genuine PVC search hits into a full-graph A/F/port path report."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from rdkit import Chem

from normalize_pbat_paths import replay_with_aromatic_alignment
from normalize_region_paths import fragments
from reaction_rules_v3 import molecule
from region_graph import RegionGraph
from search_pvc_benzene import molecular_features,chlorine_fates,inventory
from ester_rules import EsterRules
from elementary_event_network import ElementaryBondNetwork
from report_pbat_candidates import causal_subset

B=Path(__file__).resolve().parent
VAL={'C':4,'H':1,'O':2,'Cl':1}
FAMILY_ZH={
    'neutral beta-HCl elimination':'邻位协同脱 HCl',
    'sigma homolysis':'σ 键均裂',
    'radical recombination':'自由基复合成键',
    'thermal 6pi electrocyclic closure':'热 6π 电环化闭环',
    'thermal 6pi electrocyclic ring opening':'热 6π 电环化开环',
    'thermal 1,5 hydrogen sigmatropic shift':'热 1,5 氢迁移',
    'thermal 1,4 molecular H2 elimination':'协同分子脱氢',
    'beta scission':'自由基 β 断裂',
    'H atom abstraction':'自由基抽氢',
    'disproportionation / radical H acceptor':'自由基受氢歧化',
    'disproportionation / H loss':'歧化并产生氢原子',
}
OP_ZH={'bond_cleavage':'断键','bond_formation':'成键','bond_order_change':'键级变化',
       'hydrogen_transfer':'氢转移','oxygen_transfer':'氧转移'}


def validate_graph(g):
    for u,a in g.nodes(data=True):
        assert not a['charge'],('nonneutral graph',u)
        order=sum(g.edges[u,v]['order'] for v in g.neighbors(u))
        assert VAL[a['element']]-order==a['radicals'],(u,a,order)


def audit_edge(edge):
    """Re-enumerate the saved family, target and true physical edits."""
    r=EsterRules('.'.join(edge['reactants']));initial=r.info(r.initial)
    product=EsterRules('.'.join(edge['products']));wanted=product.info(product.initial)['key']
    family=edge.get('original_family',edge['family'])
    def edits_key(edits):
        return tuple(sorted((tuple(sorted(ed['atoms'])),ed['before'],ed['after']) for ed in edits))
    wanted_edits=edits_key(edge.get('physical_edits',edge['edits']))
    for _target,new,candidate in r.generate(r.initial,initial):
        if candidate['family']!=family or new['key']!=wanted:continue
        if edits_key(candidate.get('physical_edits',candidate['edits']))==wanted_edits:return True
    raise AssertionError(('Recorded event not reproducible from its local rules',family))


def choose(paths,limit):
    # Avoid presenting site translations and reordered instances of the same
    # rule multiset as independent mechanisms. Keep all records in raw JSON.
    out=[];seen=set()
    def free_h(p):
        return sum(1 for e in p['steps'] for g in e['products']
                   if molecule(g).GetNumAtoms()==1 and molecule(g).GetAtomWithIdx(0).GetSymbol()=='H')
    ordinary=[p for p in paths if not free_h(p)]
    if ordinary:paths=ordinary
    def score(p):
        return (free_h(p),len(p['steps']),sum(e.get('new_atomic_fragments',0) for e in p['steps']),
                sum(max(0,e['energy']['dH_bond_kJ_mol']) for e in p['steps']))
    for path in sorted(paths,key=score):
        sig=tuple(sorted(Counter(e['family'] for e in path['steps']).items()))
        if sig in seen:continue
        seen.add(sig);out.append(path)
        if len(out)>=limit:break
    return out


def causal_path(start,path,index):
    """Remove whole-molecule branches unnecessary for the recorded benzene.

    This does not infer atom-flow causality within a connected polymer. Each
    retained edge is a recorded event, and the resulting inventory is replayed.
    """
    steps,indices,state=causal_subset(start,path['steps'],path['benzene_token'])
    final=tuple(sorted(state.elements()));net=ElementaryBondNetwork()
    assert inventory(net,start)==inventory(net,final)
    hcl=sum(molecular_features(net.graph(t))['hcl'] for t in final)
    h2=sum(molecular_features(net.graph(t))['h2'] for t in final)
    return {**path,'steps':steps,'final_tokens':final,'HCl_count':hcl,'H2_count':h2,
            'chlorine_fates':chlorine_fates(net,final),
            'net_dH_bond_kJ_mol':sum(e['energy']['dH_bond_kJ_mol'] for e in steps),
            'original_index':index,'original_step_numbers':[i+1 for i in indices],
            'original_step_count':len(path['steps'])}


def render_path(start,path,model):
    core,records,_=replay_with_aromatic_alignment(start,path['steps'])
    # A starts empty. Only genuinely involved atoms and their explicit attached
    # hydrogens enter it; F is the connected remainder of the actual input.
    for _,a in core.nodes(data=True):
        if a['source_map'] in model['guard_maps']:a['unexpanded_boundary']=True
    rg=RegionGraph(core,set(),atom_budget=1000)
    old_counts=Counter(a['element'] for a in core.nodes.values())
    steps=[]
    for number,rec in enumerate(records,1):
        edge=rec['edge'];audit_edge(edge)
        required={x for edit in rec['edits'] for x in (edit['a'],edit['b'])}
        # Do not expose an entire reactive molecule merely because unchanged
        # atom attributes were included in the record.
        attrs={u:change for u,change in rec['attrs'].items()
               if any(rg.graph.nodes[u].get(k)!=v for k,v in change.items())}
        status=rg.ensure_support(required|set(attrs),context_radius=0)
        if status['status']!='ready':
            return {'status':'window_insufficient','reason':status,'step':number,'steps':steps}
        before=rg.snapshot();reactants=fragments(rg.graph,rg.active,before['partition'],rec['reactant_ids'])
        result=rg.apply(rec['edits'],attrs,context_radius=0)
        if result['status']!='ready':return {'status':'window_insufficient','reason':result,'step':number,'steps':steps}
        validate_graph(rg.graph)
        assert Counter(a['element'] for a in rg.graph.nodes.values())==old_counts
        after=rg.snapshot();products=fragments(rg.graph,rg.active,after['partition'],rec['reactant_ids'])
        reactants=['HCl' if x=='ClH' else x for x in reactants]
        products=['HCl' if x=='ClH' else x for x in products]
        steps.append({'step':number,'family':edge['family'],'event_kind':edge.get('event_kind'),
                      'event_operations':edge.get('event_operations',[]),'photons':edge['photons'],
                      'reactants_latex':reactants,'products_latex':products,'energy':edge['energy'],
                      'source_graphs':edge['reactants'],'product_graphs':edge['products'],
                      'physical_edits':edge.get('physical_edits',edge['edits']),
                      'resonance_edits':edge.get('resonance_edits',[]),
                      'source_atom_maps':edge['source_atom_maps'],
                      'elementary_status':edge.get('elementary_status','pending'),
                      'evidence':edge.get('evidence'),
                      'geometry':edge.get('geometry','pending'),
                      'H_transfers':edge.get('H_transfers',[]),'before':before,'after':after,
                      'expansion':status})
    assert all(s['photons']==0 for s in steps)
    final_view=rg.snapshot()
    final_components=fragments(rg.graph,rg.active,final_view['partition'],set(rg.graph))
    final_components=['HCl' if x=='ClH' else x for x in final_components]
    return {'status':'ready','steps':steps,'initial':core_to_json(core),
            'final_components_latex':final_components,
            'net_dH_bond_kJ_mol':sum(s['energy']['dH_bond_kJ_mol'] for s in steps)}


def core_to_json(g):
    return {'atoms':[{'id':u,**a} for u,a in sorted(g.nodes(data=True))],
            'bonds':[{'a':a,'b':b,**d} for a,b,d in sorted(g.edges(data=True))]}


def compact(graph):
    m=Chem.MolFromSmiles(graph)
    if m is None:raise ValueError('Invalid recorded product: '+graph)
    return Chem.MolToSmiles(Chem.RemoveHs(m))


def physical_text(step):
    m=molecule('.'.join(step['source_graphs']));atoms=list(m.GetAtoms())
    assert len(atoms)==len(step['source_atom_maps'])
    def label(idx):
        atom=atoms[idx];mapping=step['source_atom_maps'][idx]
        return atom.GetSymbol()+str(mapping) if mapping else atom.GetSymbol()+'[本步序号'+str(idx)+']'
    return '；'.join(label(ed['atoms'][0])+'—'+label(ed['atoms'][1])+': '+str(ed['before'])+'→'+str(ed['after'])
                    for ed in step['physical_edits'])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',default='pvc_benzene_search.json');ap.add_argument('--limit',type=int,default=5)
    ap.add_argument('--out',default='pvc_benzene_routes.md');ap.add_argument('--region-json',default='pvc_benzene_region_paths.json')
    a=ap.parse_args();source=B/a.input;data=json.loads(source.read_text(encoding='utf-8'))
    if not data.get('complete'):raise ValueError('Search did not complete under its declared budget')
    if data.get('seed_intermediates') or data.get('mandatory_intermediates'):raise ValueError('Seeded results are not free search')
    for f,sha in data['source_sha256'].items():
        if hashlib.sha256((B/f).read_bytes()).hexdigest()!=sha:raise ValueError('Source changed since search: '+f)
    results=[];deferred=[]
    pruned=[causal_path(data['start'],path,index) for index,path in enumerate(data['paths'])]
    for path in choose(pruned,a.limit):
        norm=render_path(data['start'],path,data['model'])
        if norm['status']!='ready':deferred.append(norm);continue
        assert abs(norm['net_dH_bond_kJ_mol']-path['net_dH_bond_kJ_mol'])<1e-7
        assert molecular_features(path['benzene_token'][2:])['benzene']
        results.append({'path':path,'normalized':norm})
    lines=['# PVC 热解生成苯：规则搜索候选路径','',
       '初始物仅是有保护边界的饱和 PVC 局部链段；无光、无外加氧气、无预设必经中间体，也未运行 DFT。',
       '目标为独立中性 C₆H₆ 苯，不把仍连接聚合物的苯环当作生成游离苯。',
       'A 是活动区；Fᵢ 是真实输入图中未展开的冻结连通部分；pⱼ 是真实跨界键。F 和端口不是新增分子或断链。',
       '同一物种内的 ∥ 表示片段仍通过冻结部分相连；成对的 ⟨eₙ⟩ 标记表示同一条真实环闭合键的两个端点。',
       '模型中保留的人工封端氢不可反应；触及冻结边界或共振重绘需要边界时应扩展真实链段后重搜。',
       'Cl 与 C 均带唯一映射；H 未区分同位素身份，映射 0 的氢按等价图记录。',
       '每步 ΔH 为工程平均键能的形式差（kJ/mol），不是活化势垒；芳香稳定化和共轭修正未计算。',
       '展示优先选择没有游离氢原子的路径，并按反应族去重；其余搜索记录仍保留在原始 JSON 中。',
       '展示路径经可回放的整分子依赖裁剪，去掉与目标苯无关的游离旁支；同一长链分子内部的远端反应未必能排除，因此不是严格的原子级因果证明。',
       '自由基、脱氯化氢与协同改键均是规则生成的候选；具体势垒、构型及固相效应待进一步验证。',
       '',f"搜索参数：`{json.dumps(data['settings'],ensure_ascii=False)}`。",
       f"已扩展 {data['expanded']} 个状态，找到 {len(data['paths'])} 条游离苯候选；展示 {len(results)} 条，延迟 {len(deferred)} 条。",
       '有限束宽与深度没有搜到的过程仍可能存在。','']
    for k,item in enumerate(results,1):
        path=item['path'];norm=item['normalized'];fates=path['chlorine_fates']
        radical_sites=[]
        for token in path['final_tokens']:
            if not token.startswith('G|'):continue
            for atom in molecule(token[2:]).GetAtoms():
                if atom.GetNumRadicalElectrons():
                    radical_sites.append(atom.GetSymbol()+str(atom.GetAtomMapNum()) if atom.GetAtomMapNum() else atom.GetSymbol()+'(未单独映射)')
        lines += [f'## 路径 {k}','',
            f"游离苯碳映射：`{path['benzene_C_maps']}`；HCl：{path['HCl_count']}；H₂：{path['H2_count']}；吸光：0 次。",
            f"原始候选第 {path['original_index']} 条，共 {path['original_step_count']} 步；展示对应原步号 `{path['original_step_numbers']}`。",
            f"氯映射去向：`{json.dumps(fates,ensure_ascii=False)}`；最终自由基中心：`{radical_sites}`。",
            '最终全部组分（含两侧残链及 HCl）：$$'+' + '.join(norm['final_components_latex'])+'$$',
            f"以上全部终态相对初始 PVC 有限窗口的形式总 ΔH：{path['net_dH_bond_kJ_mol']:+.0f} kJ/mol。",'']
        for s in norm['steps']:
            energy=s['energy'];ops='、'.join(OP_ZH.get(x,x) for x in s['event_operations']) or '规则生成的化学改键'
            name=FAMILY_ZH.get(s['family'],s['family'])
            lines += [f"{s['step']}. **{name}**（`{s['family']}`；{ops}）",
                '   $$'+' + '.join(s['reactants_latex'])+r'\longrightarrow '+' + '.join(s['products_latex'])+'$$',
                f"   实际物理键编辑：{physical_text(s)}。",
                f"   形式 ΔH {energy['dH_bond_kJ_mol']:+.0f} kJ/mol；吸光 0；基元依据：{s['elementary_status']}。"]
            if energy.get('aromatic_or_conjugated_edit'):lines.append('   共轭/芳香修正待定。')
            if s['H_transfers']:
                sizes=[x.get('transition_cycle_size') for x in s['H_transfers'] if x.get('intramolecular')]
                if sizes:lines.append('   分子内迁氢候选环大小：'+str(sizes)+'；几何与势垒待定。')
            if s['evidence']:
                lines.append('   来源及适用范围：`'+json.dumps(s['evidence'],ensure_ascii=False)+'`。')
            lines.append('')
    if not results:
        lines += ['当前预算下没有可展示的完整游离苯路径。保留搜索记录，并可增加束宽、深度或反应规则后重跑；不把缺失路径编造成结果。','']
    (B/a.out).write_text('\n'.join(lines),encoding='utf-8')
    (B/a.region_json).write_text(json.dumps({'source':a.input,'scope':data['model']['scope'],
        'path_count':len(results),'deferred':deferred,'routes':results},ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',len(results),'paths,',sum(len(x['normalized']['steps']) for x in results),'steps; deferred',len(deferred))


if __name__=='__main__':main()
