"""Select and audit observed PBAT paths; never prescribe search intermediates.

Scans completed search JSON files containing strata, including balanced and
revised runs. Guided diagnostics and searches with seeded/mandatory species are
not presented as free-search results. No DFT or network access is used.
"""
import argparse,json,re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from rdkit import Chem,RDLogger
from analyze_pbat import prune_cycles,risks
from bond_energy_model import BondEnergy
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules
from polymer_photo_search import inventory
from reaction_rules_v3 import molecule,charge_state_allowed,STATE_POLICY

B=Path(__file__).resolve().parent
RDLogger.DisableLog('rdApp.warning')

def load_runs():
    runs=[]
    for f in sorted(B.glob('pbat_*.json')):
        if 'guided' in f.name.lower():continue
        try:d=json.loads(f.read_text(encoding='utf-8'))
        except (json.JSONDecodeError,UnicodeError):
            print('SKIP incomplete JSON',f.name,flush=True);continue
        if d.get('substrate')!='PBAT' or 'strata' not in d:continue
        if d.get('mandatory_intermediates') or d.get('seed_intermediates'):
            print('SKIP seeded/mandatory search',f.name,flush=True);continue
        runs.append((f,d))
    return runs

def graph(token,states):
    if token.startswith('G|'):return token[2:]
    if token.startswith('E|'):return states[token]['graph']
    raise ValueError(('Unknown token',token))

@lru_cache(None)
def allowed_graph(s):
    """Apply the same component-level state policy as the reaction rules."""
    return charge_state_allowed(s)

@lru_cache(None)
def single_atom_fragment(s):
    return molecule(s).GetNumAtoms()==1

def allowed_record(start,record,states):
    """Validate the entire observed record, including excited-state drawings.

    Historical paths are retained on disk, but a path that visited a forbidden
    charge-separated structure is not carried into a current-policy report.
    """
    tokens=set(start);drawings=[]
    for edge in record['steps']:
        tokens.update(edge['reactant_tokens']);tokens.update(edge['product_tokens'])
        drawings.extend(edge['reactants']);drawings.extend(edge['products'])
        if edge.get('reactant_resonance_graph'):
            drawings.append(edge['reactant_resonance_graph'])
        desc=edge.get('explicit_electronic_state') or {}
        if desc.get('initial_representation'):drawings.append(desc['initial_representation'])
        drawings.extend(x['graph'] for x in desc.get('resonance_forms',()))
    for token in tokens:
        drawings.append(graph(token,states))
        if token.startswith('E|'):
            desc=states[token]
            if desc.get('initial_representation'):drawings.append(desc['initial_representation'])
            drawings.extend(x['graph'] for x in desc.get('resonance_forms',()))
    return all(allowed_graph(s) for s in drawings)

def compact(s,target_maps):
    m=Chem.MolFromSmiles(s)
    if m is None:raise ValueError(('Invalid molecule',s))
    for a in m.GetAtoms():
        if a.GetAtomMapNum() not in target_maps:a.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(m))

@lru_cache(None)
def membership(reactants):
    r=EsterRules('.'.join(reactants));inf=r.info(r.initial)
    return {(n['key'],e['family']) for _,n,e in r.generate(r.initial,inf)}

def causal_subset(start,steps,target):
    """Conservatively trace whole-molecule dependencies to one mapped CO2.

    Exact tokens preserve connectivity, atom maps, and electronic state.  This
    is a replayable subset of an observed run, not a proof of a global minimum
    or of a unique atom-level causal mechanism.
    """
    needed=Counter([target]);chosen=[]
    for i in range(len(steps)-1,-1,-1):
        e=steps[i];matched=needed & Counter(e['product_tokens'])
        if matched:
            needed.subtract(matched);needed+=Counter()
            needed.update(e['reactant_tokens']);chosen.append(i)
    assert not (needed-Counter(start)),('Dependency not supplied at start',needed-Counter(start))
    chosen.reverse();state=Counter(start)
    for i in chosen:
        e=steps[i];r=Counter(e['reactant_tokens'])
        assert not (r-state),('Causal subset cannot replay',i,r-state)
        state.subtract(r);state+=Counter();state.update(e['product_tokens'])
    assert state[target]>0,'Causal subset does not produce the same mapped CO2'
    return [steps[i] for i in chosen],chosen,state

def collect(runs):
    paths=[];rejected=Counter()
    for f,d in runs:
        roles={int(k):v for k,v in d['model']['roles'].items()}
        for group in d['strata']:
            for index,record in enumerate(group['paths']):
                if not allowed_record(d['start'],record,d['electronic_states']):
                    rejected[(f.name,group['goal_class'])]+=1
                    continue
                observed=record['steps']
                steps,removed=prune_cycles(d['start'],observed)
                state=list(d['start'])
                for e in steps:
                    for t in e['reactant_tokens']:state.remove(t)
                    state+=e['product_tokens']
                gross=sum(e['reactant_tokens'].count('G|O=O') for e in steps)
                net=d['start'].count('G|O=O')-state.count('G|O=O')
                origins=[]
                for t in state:
                    if not t.startswith('G|'):continue
                    m=molecule(t[2:]);atoms=list(m.GetAtoms())
                    cs=[a for a in atoms if a.GetSymbol()=='C']
                    os=[a for a in atoms if a.GetSymbol()=='O']
                    if len(atoms)==3 and len(cs)==1 and len(os)==2 and m.GetNumBonds()==2 and all(b.GetBondTypeAsDouble()==2 for b in m.GetBonds()):
                        origins.append((t,{'C_map':cs[0].GetAtomMapNum(),'C_role':roles.get(cs[0].GetAtomMapNum(),'unknown'),
                                           'O_maps':sorted(a.GetAtomMapNum() for a in os)}))
                # A missing origin after pruning means this candidate cannot be
                # represented as a complete first-CO2 sequence.
                if not origins:continue
                original_index={id(e):i+1 for i,e in enumerate(observed)}
                for target,origin in origins:
                    causal,chosen,causal_state=causal_subset(d['start'],steps,target)
                    flags=risks(causal)
                    if any(e.get('resonance_requires_boundary_expansion') for e in causal):
                        flags.append('resonance crosses guarded boundary; expansion pending')
                    if any(e.get('reactant_resonance_expanded') and 'physical_edits' not in e for e in causal):
                        flags.append('legacy net edits contain resonance; physical center not recorded')
                    original_steps=[original_index[id(steps[i])] for i in chosen]
                    omitted=[i+1 for i in range(len(observed)) if i+1 not in original_steps]
                    omitted_events={'steps':omitted,
                                    'photons':sum(observed[i-1]['photons'] for i in omitted),
                                    'O2_consumptions':sum(observed[i-1]['reactant_tokens'].count('G|O=O') for i in omitted)}
                    gross=sum(e['reactant_tokens'].count('G|O=O') for e in causal)
                    net=d['start'].count('G|O=O')-causal_state['G|O=O']
                    assert not (0 in origin['O_maps'] and gross==0)
                    paths.append({'file':f.name,'case':d['model']['name'],'goal':group['goal_class'],'index':index,
                                  'steps':causal,'removed':removed,'ph':sum(e['photons'] for e in causal),
                                  'original_step_numbers':original_steps,
                                  'omitted_events':omitted_events,
                                  'observed_counts':{'steps':len(observed),'photons':sum(e['photons'] for e in observed)},
                                  'cycle_free_counts':{'steps':len(steps),'photons':sum(e['photons'] for e in steps)},
                                  'O2_gross':gross,'O2_net':net,'origins':[origin],'flags':sorted(set(flags)),
                                  'net_bond_energy':sum(e['energy']['dH_bond_kJ_mol'] for e in causal),
                                  'model':d['model'],'start':d['start'],'states':d['electronic_states'],
                                  'settings':d['settings']})
    return paths,rejected

def select(paths):
    def quality(p):
        # Selection is post-search presentation only; no candidates are added.
        singleton_fragments=sum(single_atom_fragment(s) for e in p['steps'] for s in e['products'])
        return (sum('boundary' in f for f in p['flags']),
                sum('small/bridged' in f for f in p['flags']),
                singleton_fragments+sum('one-center' in f for f in p['flags']),
                len(p['steps']),len(p['flags']),len(p['removed']),p['file'],p['index'])
    def pick(pred):
        xs=[p for p in paths if len(p['origins'])==1 and pred(p)]
        return min(xs,key=quality) if xs else None
    is_a=lambda p:any(o['C_role']=='inner_A_carbonyl' for o in p['origins'])
    is_t=lambda p:any(o['C_role']=='inner_T_carbonyl' for o in p['origins'])
    is_b=lambda p:any(o['C_role'].startswith('BDO_') for o in p['origins'])
    is_ring=lambda p:any(o['C_role'].startswith('aryl_') for o in p['origins'])
    o2_in_co2=lambda p:any(0 in o['O_maps'] for o in p['origins'])
    six_center=lambda p:any('six-center' in e['family'] for e in p['steps'])
    selections=[
      ('AA 羰基：暗反应、无O₂参与',lambda p:p['case']=='AA' and is_a(p) and p['ph']==0 and p['O2_gross']==0),
      ('AA 羰基：吸光、无O₂参与',lambda p:p['case']=='AA' and is_a(p) and p['ph']>0 and p['O2_gross']==0),
      ('AA 羰基：O₂的氧进入CO₂',lambda p:p['case']=='AA' and is_a(p) and p['O2_gross']>0 and o2_in_co2(p)),
      ('AA 羰基：暗反应，O₂参与前体反应但未供氧',lambda p:p['case']=='AA' and is_a(p) and p['ph']==0 and p['O2_gross']>0 and not o2_in_co2(p) and six_center(p)),
      ('AA 羰基：吸光，O₂参与前体反应但未供氧',lambda p:p['case']=='AA' and is_a(p) and p['ph']==1 and p['O2_gross']>0 and not o2_in_co2(p) and six_center(p)),
      ('AT A侧羰基：吸光参考',lambda p:p['case']=='AT' and is_a(p) and p['ph']>0 and p['O2_gross']==0),
      ('TT T侧羰基：暗反应参考',lambda p:p['case']=='TT' and is_t(p) and p['ph']==0 and p['O2_gross']==0),
      ('TT T侧羰基：吸光参考',lambda p:p['case']=='TT' and is_t(p) and p['ph']>0 and p['O2_gross']==0),
      ('丁二醇主链碳：探索性候选',lambda p:is_b(p)),
      ('芳环碳：探索性候选',lambda p:is_ring(p)),
    ]
    return [(name,pick(pred)) for name,pred in selections]

def audit(p):
    energy=BondEnergy();state=list(p['start']);states=p['states']
    expected=inventory(tuple(graph(t,states) for t in state));guard=set(p['model']['guard_maps'])
    maps=set(o['C_map'] for o in p['origins']);total=0
    def model(t):return energy.electronic_species(states[t]) if t.startswith('E|') else energy.species(graph(t,states))
    for e in p['steps']:
        r=EsterRules('.'.join(e['reactants']));s=list(r.initial);u=s.copy()
        for edit in e['edits']:
            k=r.ix(*edit['atoms']);assert u[k]==edit['before'];u[k]=edit['after']
        target=mapped_species('.'.join(e['products']));assert r.info(tuple(u))['key']==target
        if 'physical_edits' in e and 'resonance_edits' in e:
            v=s.copy()
            for edit in e['resonance_edits']:
                k=r.ix(*edit['atoms']);assert v[k]==edit['before'];v[k]=edit['after']
                assert bool(edit['before'])==bool(edit['after'])
            assert r.raw(tuple(v))['key']==e['reactant_resonance_graph']
            for edit in e['physical_edits']:
                k=r.ix(*edit['atoms']);assert v[k]==edit['before'];v[k]=edit['after']
            assert v==u
            assert not guard.intersection(e['source_atom_maps'][a] for edit in e['physical_edits'] for a in edit['atoms'])
        else:
            assert not guard.intersection(e['source_atom_maps'][a] for edit in e['edits'] for a in edit['atoms'])
        if e['photons']:
            pr=PhotoRules(e['reactants'][0]);i=pr.info(pr.initial)
            assert len(e['reactants'])==1 and pr.can_absorb(pr.initial,i)
            assert any(tuple(sorted(s['graph'].split('.')))==tuple(sorted(e['products'])) and ed['family']==e['family']
                       for s,ed in pr.light_absorptions(pr.initial,i))
        else:
            assert (target,e.get('original_family',e['family'])) in membership(tuple(e['reactants']))
        current=energy.reaction(e['reactants'],e['products'],e['photons'],
                                [model(t) for t in e['reactant_tokens']],
                                [model(t) for t in e['product_tokens']])
        assert abs(current['dH_bond_kJ_mol']-e['energy']['dH_bond_kJ_mol'])<1e-7
        for t in e['reactant_tokens']:state.remove(t)
        state+=e['product_tokens'];assert inventory(tuple(graph(t,states) for t in state))==expected
        total+=current['dH_bond_kJ_mol']
    assert abs(total-p['net_bond_energy'])<1e-7
    direct=energy.reaction([graph(t,states) for t in p['start']],[graph(t,states) for t in state],0,
                           [model(t) for t in p['start']],[model(t) for t in state])
    assert abs(total-direct['dH_bond_kJ_mol'])<1e-7
    return True

def reaction_line(e,marks):
    return (' + '.join(compact(s,marks) for s in e['reactants'])+' → '+
            ' + '.join(compact(s,marks) for s in e['products']))

def excitation_sites(p):
    sites=[];roles=p['model']['roles']
    for n,e in enumerate(p['steps'],1):
        if not e['photons']:continue
        d=e.get('explicit_electronic_state',{})
        if not d.get('initial_representation'):continue
        m=molecule(d['initial_representation'])
        atoms=[{'element':a.GetSymbol(),'map':a.GetAtomMapNum(),
                'role':roles.get(str(a.GetAtomMapNum()),roles.get(a.GetAtomMapNum(),'unknown'))}
               for a in m.GetAtoms() if a.GetNumRadicalElectrons()]
        sites.append({'step':n,'original_step':p['original_step_numbers'][n-1],
                      'kind':d.get('kind'),'initial_diradical_atoms':atoms})
    return sites

def explain_flags(flags):
    names={'aromatic/conjugation correction absent':'芳香／共轭稳定化修正缺失',
           'small/bridged-ring route; strain/geometry unmodeled':'存在小环或桥环，未计环张力及构型约束',
           'one-center multiple radical electrons':'存在单中心多自由基电子，电子态待验证',
           'charge-separated intermediate':'含电荷分离结构，未计电荷分离能修正',
           'explicit H atom; cage escape unresolved':'出现游离H原子，笼效应未处理',
           'thermal homolysis initiation':'起始为热均裂，未估算活化势垒',
           'resonance crosses guarded boundary; expansion pending':'共振跨越保护边界，须扩窗后重算',
           'legacy net edits contain resonance; physical center not recorded':'旧结果含共振净改键，未单独记录真实反应中心'}
    return [names.get(f,f) for f in flags]

def generic(path):
    fam=[e['family'] for e in path['steps']]
    target=path['origins'][0]['C_map']
    def excites_target(e):
        desc=e.get('explicit_electronic_state',{})
        if desc.get('kind')!='carbonyl_excited_diradical':return False
        m=molecule(desc['initial_representation'])
        return any(a.GetAtomMapNum()==target and a.GetNumRadicalElectrons()>0 for a in m.GetAtoms())
    if fam==['sigma homolysis','beta scission']:
        return [r'1. $R{-}C(=O){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$',
                r'2. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$']
    if fam==['carbonyl diradical excitation','beta scission','beta scission'] and excites_target(path['steps'][0]):
        return [r'1. $R{-}C(=O){-}O{-}Q+h\nu\rightarrow R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q$',
                r'2. $R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$',
                r'3. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$']
    if fam==['sigma homolysis','radical addition to pi bond','radical recombination','sigma homolysis','beta scission']:
        return [r'1. $R{-}C(=O){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$',
                r'2. ${}^{\bullet}C(=O){-}O{-}Q+O_2\rightarrow{}^{\bullet}O{-}O{-}C(=O){-}O{-}Q$',
                r'3. $R^{\bullet}+{}^{\bullet}O{-}O{-}C(=O){-}O{-}Q\rightarrow R{-}O{-}O{-}C(=O){-}O{-}Q$',
                r'4. $R{-}O{-}O{-}C(=O){-}O{-}Q\rightarrow R{-}O^{\bullet}+{}^{\bullet}O{-}C(=O){-}O{-}Q$',
                r'5. ${}^{\bullet}O{-}C(=O){-}O{-}Q\rightarrow CO_2+{}^{\bullet}O{-}Q$']
    if fam==['closed-shell six-center elimination','sigma homolysis','disproportionation / open-shell pi H acceptor']:
        return [r'1. $R{-}C(=O){-}O{-}CH_2{-}CH_2{-}Q\rightarrow R{-}C(=O)OH+CH_2{=}CH{-}Q$',
                r'2. $R{-}C(=O)OH\rightarrow R^{\bullet}+{}^{\bullet}C(=O)OH$',
                r'3. ${}^{\bullet}C(=O)OH+O_2\rightarrow CO_2+HO_2^{\bullet}$']
    if (fam==['closed-shell six-center elimination','carbonyl diradical excitation','beta scission',
             'disproportionation / open-shell pi H acceptor'] and excites_target(path['steps'][1])):
        return [r'1. $R{-}C(=O){-}O{-}CH_2{-}CH_2{-}Q\rightarrow R{-}C(=O)OH+CH_2{=}CH{-}Q$',
                r'2. $R{-}C(=O)OH+h\nu\rightarrow R{-}C^{\bullet}(O^{\bullet})OH$',
                r'3. $R{-}C^{\bullet}(O^{\bullet})OH\rightarrow R^{\bullet}+{}^{\bullet}C(=O)OH$',
                r'4. ${}^{\bullet}C(=O)OH+O_2\rightarrow CO_2+HO_2^{\bullet}$']
    return []

def write_report(runs,selected,out,rejected):
    lines=['# PBAT候选路径：搜索结果与逐步核对', '',
      'A为己二酸结构，T为对苯二甲酸结构，B为丁二醇连接段。AA、AT、TT为不同局部序列，不赋组成比例。',
      '数据为带保护外侧甲酯封端的有限模型；没有设定必经中间体，没有跑DFT。氧气起始库存两分子。',
      '当前状态规则不生成链内电荷分离结构。中性CO的独立二原子三键Lewis编码属于图表示，化学物种保持中性。',
      '旧规则的丁二醇碳五步路径（pbat_AT_BDO_dark_balanced.json记录0）含O⁺=C⁻，按当前约束撤回；历史原始文件保留。',
      '下列旧搜索记录先按当前状态规则筛选其完整原始序列，再对展示的路径逐步回放；旧搜索的数量不代表使用当前规则重新搜索的数量。',
      '展示时优先避免边界待展开、小环及单原子碎片，再比较步骤数；这是展示排序，不是动力学结论。',
      '逐条先删除完整化学状态精确回环，再从目标CO₂按分子 token 反向追踪并正向回放，剔除无助于目标的旁支。保留同一连通分子上的变化，故这是保守的分子级依赖，不证明原子级因果或全网络最优。',
      '下述吸光次数是**所列因果子路径的次数**，不是全网络最少次数；每条另列原始及去回环后的次数。',
      '“O₂参与次数”统计消耗事件，净消耗同时考虑生成O₂；净消耗0不必然等于完全未参与。',
      '每步ΔH为近似键能模型值，非活化势垒、量子产率或实测光子能量。芳环／共轭稳定修正缺失时，数值仅为形式估算。',
      '光谱参考波段和吸收概率：待定；本次未查光谱数据，不能由键能反推出吸收波长。',
      'O₂按三重态开放壳层处理；只允许非自由基、闭壳层分子吸光。羰基激发记作局域双自由基，未区分其单重态／三重态或计算自旋跃迁。',
      'SMILES中只保留最终CO₂来源碳的原子映射号，如 `[C:13]`；O₂中的原始氧未单独编号，不能据此区分两个O₂分子。',
      '羰基激发的初始局域C/O双自由基和其后出现的共振表达属于同一状态，不另外计一步或一次吸光。','',
      '## 搜索来源','']
    for f,d in runs:
        groups=', '.join(f"{g['goal_class']}：原记录{len(g['paths'])}条、排除{rejected[(f.name,g['goal_class'])]}条/{g['expanded']}状态" for g in d['strata'])
        st=d['settings'];policy=d.get('state_policy');policy=policy.get('version') if isinstance(policy,dict) else policy
        origin='当前状态规则' if policy==STATE_POLICY['version'] else '旧规则历史搜索'
        lines.append(f"- `{f.name}`（{origin}）：{groups}；束宽{st['beam']}、深度{st['depth']}、预算{st['budget']}、局部候选上限{st['local']}。")
        cfg=d.get('rule_configuration') or {}
        if cfg.get('CO_oxygen_transfer',cfg.get('co_oxygen_transfer')) is False:
            lines.append('  该搜索进程启动时尚未载入之后新增的CO氧转移规则；逐步回放使用当前源码，不能把此搜索视为已覆盖该新增反应族。')
    for j,(title,p) in enumerate(selected,1):
        lines+=['',f'## {j}. {title}','']
        if p is None:
            lines.append('当前纳入的有限预算搜索尚未找到此类可展示序列。');continue
        audit(p)
        marks={o['C_map'] for o in p['origins']}
        confidence='待扩窗；不能视为边界已验证' if any('boundary' in x for x in p['flags']) else '规则候选；势垒和动力学待比较'
        lines.append(f"来源 `{p['file']}` / `{p['goal']}`，记录 {p['index']}；状态：{confidence}。")
        lines.append(f"吸光 **{p['ph']}次**；O₂参与 **{p['O2_gross']}次**、净消耗 **{p['O2_net']}个**；净键能估算 **{p['net_bond_energy']:+.0f} kJ/mol**。")
        lines.append('CO₂来源：'+json.dumps(p['origins'],ensure_ascii=False)+'。')
        for site in excitation_sites(p):
            lines.append(f"第 {site['step']} 步的初始吸光位点（元素、映射号、结构角色）："+
                         json.dumps(site['initial_diradical_atoms'],ensure_ascii=False)+'。')
            c={x['map'] for x in site['initial_diradical_atoms'] if x['element']=='C'}
            if c and p['origins'][0]['C_map'] not in c:
                lines.append('**初始吸光羰基与 CO₂ 来源碳不同；后续关联涉及反应与共振，不能把目标碳写成直接吸光。**')
        if p['O2_gross']==0:
            oxygen='所列生成序列中 O₂ 未参与。'
        elif any(0 in o['O_maps'] for o in p['origins']):
            oxygen='O₂ 参与所列前体反应，且其氧进入 CO₂。'
        else:
            oxygen='O₂ 参与所列目标前体的分子级依赖链，CO₂ 的两个氧均来自初始聚合物片段；具体作用见步骤。'
        lines.append(oxygen)
        lines.append(f"原记录 {p['observed_counts']['steps']}步/{p['observed_counts']['photons']}次吸光；去回环后 {p['cycle_free_counts']['steps']}步/{p['cycle_free_counts']['photons']}次；因果子路径 {len(p['steps'])}步/{p['ph']}次，对应原步号 {p['original_step_numbers']}。")
        if p['omitted_events']['steps']:
            lines.append(f"剔除原步号 {p['omitted_events']['steps']}（其中吸光{p['omitted_events']['photons']}次、O₂消耗事件{p['omitted_events']['O2_consumptions']}次）；这些步骤未进入所列 CO₂ 的分子级依赖链。")
        if p['removed']:lines.append('删除的完整状态回环：'+json.dumps(p['removed'],ensure_ascii=False)+'。')
        if p['flags']:lines.append('待审查：'+'；'.join(explain_flags(p['flags']))+'。')
        g=generic(p)
        if g:
            lines+=['','局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。','']+g+['']
        lines+=['','逐步映射记录：','']
        for k,e in enumerate(p['steps'],1):
            lines.append(f"{k}.（原步{p['original_step_numbers'][k-1]}）`{reaction_line(e,marks)}`  ")
            lines.append(f"   {e['family']}；ΔH≈{e['energy']['dH_bond_kJ_mol']:+.0f} kJ/mol；"+('**吸光1次**' if e['photons'] else '不吸光')+'。')
            if e.get('resonance_requires_boundary_expansion'):
                lines.append('   **共振触及保护边界，需先扩窗。**')
            if e['photons'] and e.get('explicit_electronic_state',{}).get('kind')=='carbonyl_excited_diradical':
                s=e['explicit_electronic_state']['initial_representation']
                lines.append('   吸光后初始局域双自由基画法：`'+compact(s,marks)+'`；后续可用共振等价画法。')
            if e['energy'].get('aromatic_or_conjugated_edit'):
                lines.append('   芳香／共轭能修正待定；此数值不能用于证明该步优先。')
    lines+=['','完整规则回放、原子及映射守恒、净键能求和和吸光资格已对以上展示路径核查。',
            '两分子O₂、局部截断和束宽都是搜索预算；无结果不等于物理禁止。']
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')

def export_json(selected,out):
    records=[]
    for title,p in selected:
        if p is None:continue
        used={t for e in p['steps'] for t in e['reactant_tokens']+e['product_tokens'] if t.startswith('E|')}
        item={k:v for k,v in p.items() if k!='states'}
        item.update({'title':title,'states':{t:p['states'][t] for t in sorted(used)},
                     'excitation_sites':excitation_sites(p)})
        records.append(item)
    out.write_text(json.dumps({'substrate':'PBAT','no_DFT':True,'state_policy':STATE_POLICY,
                               'selection_note':'Observed, exact-cycle-free, and backward molecular dependency subsets; not global minima',
                               'selected':records},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=B/'pbat_neutral_routes.md')
    parser.add_argument('--json-out',type=Path,default=B/'pbat_neutral_typical_paths.json')
    args=parser.parse_args()
    runs=load_runs();paths,rejected=collect(runs);selected=select(paths)
    print('Collected',len(paths),'paths from',len(runs),'runs; excluded',sum(rejected.values()),
          'charge-policy records; auditing',sum(p is not None for _,p in selected),'representatives',flush=True)
    write_report(runs,selected,args.out,rejected)
    export_json(selected,args.json_out)
    print('PASS report:',args.out,'representative paths audited',flush=True)
if __name__=='__main__':main()
