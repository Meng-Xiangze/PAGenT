"""Audit and display new PBAT searches with explicit electronic identities.

Only completed *_elementary_paths.json runs are read.  A selected sequence is
an observed, token-replayable molecular dependency subset, not a proof of the
minimum number of photons or of an elementary transition state.
"""
import argparse,hashlib,json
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
from report_pbat_candidates import causal_subset,compact,excitation_sites,explain_flags
from search_pbat import GROUPS

B=Path(__file__).resolve().parent
RDLogger.DisableLog('rdApp.warning')
O2_LABEL={'X3Sigma_g-':'³O₂(X³Σg⁻)','a1Delta_g':'¹O₂(a¹Δg)',
          'b1Sigma_g+':'¹O₂(b¹Σg⁺)','unknown':'O₂(电子态待定)'}
C_ROLE_LABEL={'inner_A_carbonyl':'己二酸内侧羰基碳','inner_T_carbonyl':'对苯二甲酸内侧羰基碳',
              'BDO_alpha_O':'丁二醇桥邻氧碳','BDO_inner_CH2':'丁二醇桥内部碳',
              'adipate_alpha_CH2':'己二酸邻羰基碳','adipate_inner_CH2':'己二酸内部碳',
              'aryl_ipso':'芳环取代碳','aryl_CH':'芳环 CH 碳'}
EXTRA_FLAG_LABEL={'short H-transfer transition':'涉及四元或更小迁氢构型，几何和势垒待定',
                  'oxygen-transfer evidence pending':'氧转移的具体计算化学依据待定'}
EVENT_LABEL={'photon_absorption':'吸光','electronic_transition':'电子态转换',
             'energy_transfer':'电子能量转移','hydrogen_transfer':'氢原子转移',
             'oxygen_transfer':'氧原子转移','bond_cleavage':'断键／裂解',
             'bond_formation':'成键','chemical_reaction':'化学改键',
             'bond_reaction':'化学改键','fragment_separation':'相关片段分离',
             'electronic_relaxation':'电子态弛豫','chemical':'化学基元候选',
             'concerted_reaction':'协同改键'}
OPERATION_LABEL={'hydrogen_transfer':'氢转移','oxygen_transfer':'氧转移',
                 'bond_cleavage':'断键','bond_formation':'成键',
                 'bond_order_change':'键级变化','photon_absorption':'吸光',
                 'electronic_representation_change':'电子图示变化',
                 'electronic_transition':'电子态转换',
                 'fragment_separation':'相关片段分离'}

def descriptor(token,states):
    if token in states:return states[token]
    if token.startswith('G|'):return {'graph':token[2:],'kind':'ordinary_graph'}
    if token.startswith(('O|','E|')):
        fields=json.loads(token[2:])
        if len(fields)<3:raise ValueError(('Malformed electronic token',token))
        kind,state,graph=fields[:3]
        return {'kind':kind,'spin':state,'term':state if token.startswith('O|') else None,'graph':graph}
    raise ValueError(('Unknown token',token))

def graph(token,states):return descriptor(token,states)['graph']

def is_oxygen_graph(smiles):
    m=molecule(smiles)
    return m.GetNumAtoms()==2 and m.GetNumBonds()==1 and all(a.GetSymbol()=='O' for a in m.GetAtoms())

def oxygen_term(token,states):
    d=descriptor(token,states)
    if not is_oxygen_graph(d['graph']):return None
    if token.startswith('O|'):return d.get('term') or json.loads(token[2:])[1]
    # A bare graph, wherever encountered, is not evidence of a physical term.
    return 'unknown'

def oxygen_in_ensemble(token,states):
    d=descriptor(token,states)
    if d.get('kind')!='correlated_fragment_ensemble':return 0
    return sum(is_oxygen_graph(part) for part in d['graph'].split('.'))

def compact_token(token,states,marks):
    term=oxygen_term(token,states)
    if term is not None:
        text=O2_LABEL.get(term,'O₂('+str(term)+')')
        if token.startswith('E|'):text+=' [分离片段的电子赋态待定]'
        return text
    d=descriptor(token,states);text=compact(d['graph'],marks)
    if token.startswith('E|'):
        if d.get('kind')=='correlated_fragment_ensemble':
            text='⟨'+text.replace('.', '；')+'⟩ [相关片段，未断言已逃逸]'
            if oxygen_in_ensemble(token,states):text+=' [相关 O₂ 电子态待定]'
        elif d.get('kind')=='separated_fragment_pending':
            text+=' [分离片段的电子赋态待定]'
        elif d.get('manifold')=='product_surface_pending':
            text+=' [反应后电子态待定]'
        text+=' [电子态:'+str(d.get('spin','unknown'))+']'
    return text

def label_kind(e):
    kind=e.get('event_kind') or ('photon_absorption' if e.get('photons',0) else 'chemical_reaction')
    return kind,EVENT_LABEL.get(kind,kind)

def delta_text(v):return '待定' if v is None else f'{v:+.0f}'

def component_signature(seq):
    """Canonical explicit-H components, preserving atom maps and bond orders."""
    return Counter(Chem.MolToSmiles(molecule(piece),canonical=True)
                   for smiles in seq for piece in smiles.split('.'))

def oxygen_balance_text(n):
    if n>0:return f'净消耗 O₂ {n} 个'
    if n<0:return f'净生成 O₂ {-n} 个'
    return 'O₂ 净变化 0 个'

def all_allowed(start,steps,states):
    def allowed(smiles):
        if not charge_state_allowed(smiles):return False
        m=molecule(smiles)
        return all(sum(m.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in component)<3
                   for component in Chem.GetMolFrags(m,asMols=False))
    for token in list(start)+[t for e in steps for t in e['reactant_tokens']+e['product_tokens']]:
        d=descriptor(token,states)
        if not allowed(d['graph']):return False
        initial=d.get('initial_representation')
        if initial and not allowed(initial):return False
        if any(not allowed(f['graph']) for f in d.get('resonance_forms',[])):return False
    return True

def co2_token(token,states):
    if not token.startswith('G|'):return None
    m=molecule(graph(token,states));atoms=list(m.GetAtoms())
    c=[a for a in atoms if a.GetSymbol()=='C'];o=[a for a in atoms if a.GetSymbol()=='O']
    if (len(atoms)==3 and len(c)==1 and len(o)==2 and m.GetNumBonds()==2
        and all(b.GetBondTypeAsDouble()==2 for b in m.GetBonds())
        and not any(a.GetNumRadicalElectrons() for a in atoms)):
        return {'C_map':c[0].GetAtomMapNum(),'O_maps':sorted(a.GetAtomMapNum() for a in o)}
    return None

def oxygen_count(state,states):
    return sum(n*((oxygen_term(t,states) is not None)+oxygen_in_ensemble(t,states)) for t,n in Counter(state).items())

def endpoint_energy(start,end,states):
    energy=BondEnergy()
    def model(t):
        d=descriptor(t,states)
        return energy.electronic_species(d) if t.startswith(('E|','O|')) else energy.species(d['graph'])
    return energy.reaction([graph(t,states) for t in start],[graph(t,states) for t in end],0,
                           [model(t) for t in start],[model(t) for t in end])

def edit_fingerprint(edits):
    if edits is None:return None
    return tuple(sorted((tuple(sorted(e['atoms'])),e['before'],e['after']) for e in edits))

@lru_cache(None)
def membership(reactants,target,family,physical):
    r=EsterRules('.'.join(reactants));info=r.info(r.initial)
    if info is None:raise ValueError('Unsupported reactant graph')
    return any(n['key']==target and e['family']==family and
               (physical is None or edit_fingerprint(e.get('physical_edits',e['edits']))==physical)
               for _,n,e in r.generate(r.initial,info))

def special_membership(e,states):
    """Replay state-dependent channels that do not belong to EsterRules."""
    if e['family']=='excited carbonyl alpha cleavage':
        from carbonyl_excited_rules import generate
        if len(e['reactant_tokens'])!=1:return False
        source=descriptor(e['reactant_tokens'][0],states)
        if source.get('kind')!='carbonyl_excited_diradical':return False
        r=EsterRules('.'.join(e['reactants']));info=r.info(r.initial)
        target=mapped_species('.'.join(e['products']))
        return any(product['key']==target and
                   edit_fingerprint(rule_edge['physical_edits'])==edit_fingerprint(e.get('physical_edits')) and
                   edit_fingerprint(rule_edge['electronic_representation_edits'])==edit_fingerprint(e.get('electronic_representation_edits'))
                   for _,product,rule_edge in generate(r,r.initial,info))
    from elementary_event_network import ElementaryBondNetwork
    net=ElementaryBondNetwork(limit=1024,atom_limit=80)
    net.descriptors.update(states)
    return any(candidate['family']==e['family'] and
               sorted(candidate['product_tokens'])==sorted(e['product_tokens']) and
               edit_fingerprint(candidate.get('physical_edits'))==edit_fingerprint(e.get('physical_edits'))
               for candidate in net.candidates(tuple(e['reactant_tokens'])))

def audit(path):
    """Check token replay, graph edits, rule family, atom and state energies."""
    states=path['states'];state=list(path['start']);expected=inventory(tuple(graph(t,states) for t in state))
    energy=BondEnergy();total_bond=0.;photons=0;guard=set(path['model']['guard_maps'])
    def model(t):
        d=descriptor(t,states)
        return energy.electronic_species(d) if t.startswith(('E|','O|')) else energy.species(d['graph'])
    for j,e in enumerate(path['steps'],1):
        kind,_=label_kind(e);ph=e.get('photons',0);photons+=ph
        if ph:
            assert ph==1 and kind=='photon_absorption',(j,kind,ph)
            rule=PhotoRules(e['reactants'][0]);info=rule.info(rule.initial)
            assert len(e['reactants'])==1 and e['reactant_tokens'][0].startswith('G|') and rule.can_absorb(rule.initial,info)
            assert any('E|'+s['state_key'] in e['product_tokens'] and edge['family']==e['family']
                       for s,edge in rule.elementary_absorptions(rule.initial,info)),(j,'absorption rule mismatch')
        else:assert kind!='photon_absorption',(j,kind,ph)
        assert len(e['reactant_tokens'])==len(e['reactants']) and len(e['product_tokens'])==len(e['products']),(j,'token/graph alignment')
        for t,s in zip(e['reactant_tokens'],e['reactants']):
            assert graph(t,states)==s,(j,t,s)
        for t,s in zip(e['product_tokens'],e['products']):
            assert graph(t,states)==s,(j,t,s)
        initial=inventory(tuple(graph(t,states) for t in e['reactant_tokens']))
        final=inventory(tuple(graph(t,states) for t in e['product_tokens']))
        assert initial==final,(j,'reaction inventory')
        if e.get('edits'):
            r=EsterRules('.'.join(e['reactants']));t=list(r.initial)
            for edit in e['edits']:
                k=r.ix(*edit['atoms']);assert t[k]==edit['before'],(j,edit);t[k]=edit['after']
            new=r.info(tuple(t));assert new is not None,(j,'invalid graph')
            assert new['key']==mapped_species('.'.join(e['products'])),(j,'product graph mismatch')
            if e.get('physical_edits') is not None:
                affected={e['source_atom_maps'][i] for edit in e['physical_edits'] for i in edit['atoms']}
                assert not affected&guard,(j,'protected boundary')
            if not ph and kind not in ('electronic_transition','energy_transfer','intersystem_crossing','fragment_separation'):
                if e['family'] in ('excited carbonyl alpha cleavage','excited peroxide O-O cleavage'):
                    valid=special_membership(e,states)
                else:
                    valid=membership(tuple(e['reactants']),new['key'],e.get('original_family',e['family']),
                                     edit_fingerprint(e.get('physical_edits')))
                    if not valid:valid=special_membership(e,states)
                assert valid,(j,e['family'])
        else:
            # One state token may represent several correlated fragments: cage
            # separation changes token grouping, never graph or atom inventory.
            assert component_signature(e['reactants'])==component_signature(e['products']),(j,'state-only graph changed')
        before=[model(t) for t in e['reactant_tokens']];after=[model(t) for t in e['product_tokens']]
        check=energy.reaction(e['reactants'],e['products'],ph,before,after)
        for field in ('dH_bond_kJ_mol','dH_state_aware_kJ_mol'):
            a,b=check.get(field),e['energy'].get(field)
            assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-7),(j,field,a,b)
        total_bond+=check['dH_bond_kJ_mol']
        for t in e['reactant_tokens']:state.remove(t)
        state+=e['product_tokens']
        assert inventory(tuple(graph(t,states) for t in state))==expected,(j,'state inventory')
    assert photons==path['ph']
    direct=endpoint_energy(path['start'],state,states)
    assert abs(total_bond-direct['dH_bond_kJ_mol'])<1e-7,('non-telescoping formal energy',total_bond,direct)
    assert any(co2_token(t,states) and co2_token(t,states)['C_map']==path['origins'][0]['C_map'] for t in state)
    path['endpoint_energy']=direct;path['end']=state
    return True

def read_runs():
    runs=[]
    for file in sorted(B.glob('pbat_*_elementary_paths.json')):
        data=json.loads(file.read_text(encoding='utf-8'))
        if data.get('substrate')!='PBAT' or 'strata' not in data:continue
        if data.get('mandatory_intermediates') or data.get('seed_intermediates'):
            raise ValueError(('Pre-seeded path result is not eligible',file.name))
        hashes=data.get('source_sha256')
        if not hashes:raise ValueError(('Unversioned search result is not eligible',file.name))
        stale=[name for name,want in hashes.items() if not (B/name).is_file() or
               hashlib.sha256((B/name).read_bytes()).hexdigest()!=want]
        if stale:raise ValueError(('Search result must be rerun after source changes',file.name,stale))
        configured=data['settings']['goals'].split(',')
        expected={goal for goal in configured if any(data['model']['target_maps'][role] for role in GROUPS[goal])}
        completed={group['goal_class'] for group in data['strata'] if group.get('complete') is True}
        if expected-completed:raise ValueError(('Search checkpoint incomplete',file.name,sorted(expected-completed)))
        runs.append((file,data))
    return runs

def collect(runs):
    found=[]
    for file,data in runs:
        states=data['electronic_states'];roles={int(k):v for k,v in data['model']['roles'].items()}
        for group in data['strata']:
            for index,record in enumerate(group['paths']):
                observed=record['steps']
                if not all_allowed(data['start'],observed,states):raise ValueError((file.name,index,'neutral/radical policy'))
                steps,removed=prune_cycles(data['start'],observed);state=list(data['start'])
                for e in steps:
                    for t in e['reactant_tokens']:state.remove(t)
                    state+=e['product_tokens']
                for target in state:
                    origin=co2_token(target,states)
                    if origin is None or origin['C_map'] not in group['target_maps']:continue
                    origin['C_role']=roles.get(origin['C_map'],'unknown')
                    causal,chosen,causal_state=causal_subset(data['start'],steps,target)
                    subset=[t for t,n in causal_state.items() for _ in range(n)]
                    flags=risks(causal)
                    if any((h.get('transition_cycle_size') or 99)<=4 for e in causal for h in e.get('H_transfers',[])):
                        flags.append('short H-transfer transition')
                    if any('oxygen_transfer' in e.get('event_operations',[]) and not e.get('evidence') for e in causal):
                        flags.append('oxygen-transfer evidence pending')
                    if any(e.get('resonance_requires_boundary_expansion') for e in causal):flags.append('resonance crosses guarded boundary; expansion pending')
                    if any(oxygen_term(t,states)=='unknown' or oxygen_in_ensemble(t,states) for t in causal_state):flags.append('new oxygen electronic state pending')
                    ph=sum(e.get('photons',0) for e in causal)
                    old_numbers={id(e):i+1 for i,e in enumerate(observed)}
                    p={'file':file.name,'case':data['model']['name'],'goal':group['goal_class'],'index':index,
                       'model':data['model'],'start':data['start'],'states':states,'settings':data['settings'],
                       'steps':causal,'ph':ph,'origins':[origin],'flags':sorted(set(flags)),
                       'original_step_numbers':[old_numbers[id(steps[i])] for i in chosen],
                       'observed_counts':{'steps':len(observed),'photons':sum(e.get('photons',0) for e in observed)},
                       'cycle_free_counts':{'steps':len(steps),'photons':sum(e.get('photons',0) for e in steps)},
                       'removed':removed,'O2_net':oxygen_count(data['start'],states)-oxygen_count(subset,states),
                       'O2_gross':sum(oxygen_count(e['reactant_tokens'],states) for e in causal
                                      if label_kind(e)[0] not in ('electronic_transition','energy_transfer','intersystem_crossing','fragment_separation')),
                       'net_bond_energy':sum(e['energy']['dH_bond_kJ_mol'] for e in causal)}
                    found.append(p)
    return found

def select(paths):
    def quality(p):
        return (sum('boundary' in f for f in p['flags']),sum('small/bridged' in f for f in p['flags']),
                sum('one-center' in f or 'explicit H' in f for f in p['flags']),
                len(p['steps']),len(p['flags']),p['file'],p['index'])
    groups={}
    for p in sorted(paths,key=quality):
        role=p['origins'][0]['C_role'];key=(p['case'],role,p['ph'],p['O2_gross']>0)
        groups.setdefault(key,p)
    # The group keys depend only on origin/photons/O2 participation, never an
    # assumed intermediate or reaction family.
    return [groups[k] for k in sorted(groups,key=lambda k:(k[2]>0,k[2],k[0],k[1],k[3]))]

def event_states(tokens,states):
    return [{'token':t,'kind':descriptor(t,states).get('kind'),
             'spin':descriptor(t,states).get('spin'),'oxygen_term':oxygen_term(t,states),
             'oxygen_in_ensemble':oxygen_in_ensemble(t,states)}
            for t in tokens if t.startswith(('O|','E|'))]

def excitation_consumed(edge,states):
    if edge.get('source_excitation_consumed'):return True
    if label_kind(edge)[0] not in ('bond_reaction','hydrogen_transfer','oxygen_transfer'):return False
    return (any(t.startswith('E|') for t in edge['reactant_tokens']) and
            any(descriptor(t,states).get('source_excitation_consumed') for t in edge['product_tokens']))

def edit_text(edge,edits):
    atoms=list(molecule('.'.join(edge['reactants'])).GetAtoms())
    def name(i):
        mapping=edge['source_atom_maps'][i]
        return atoms[i].GetSymbol()+(str(mapping) if mapping else '(未映射)')
    return '，'.join(f"{name(x['atoms'][0])}—{name(x['atoms'][1])} {x['before']}→{x['after']}" for x in edits)

def write_report(runs,selected,out,json_out):
    lines=['# PBAT 基元候选路径：电子态与逐步回放','',
           'AA、AT、TT 是有限保护边界局部邻域；起始不预设必经中间体。无 DFT，结果不是产率或势垒排序。',
           '只纳入本轮带 elementary 标识的新搜索；0次吸光表示所列路径未吸光，并不代表反应发生在常温。',
           '吸光、电子态转换、H／O 转移与其他化学改键按记录分开；多个协同改键仍可属于同一个候选事件。',
           '羰基吸光后的 C=O → C–O 是激发态的形式双自由基图示变化，保留 σ 连接；不把它当作实证的独立 π 键断裂事件。',
           '单个连通物种的未成对电子数限定少于 3；羰基激发后的 α 键断裂，可在同一事件内恢复 C=O 图示，不额外计作一次吸光或独立反应。',
           '本模型不把原吸光节点的激发资格传给化学产物；产物电子态另行记录并可保持待定。',
           '相关片段用尖括号表示；分离后状态仍可待定，后续若有电子弛豫则单独记录，O₂ 不自动指定基态；笼效应和实际逃逸动力学待定。',
           'O₂的 X³Σg⁻、a¹Δg、b¹Σg⁺ 与未知态保持独立；未知状态不可自动当成基态。',
           '已知 O₂ 态偏置参考 [NIST 氧分子电子谱常数](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1805) 的气相 Tₑ（a 态 7918.1 cm⁻¹，b 态 13195.1 cm⁻¹）：约 +94.72、+157.85 kJ/mol。它近似电子势能面极小值之差，未计零点与介质效应。',
           '本轮只实现条件性的三重态羰基 → a¹Δg 能量转移；b¹Σg⁺ 虽可表示与计能，未作为生成分支搜索，因此没有 b 态结果不能作排除。',
           '逐步键能差是形式估计；态修正是该形式估计加已知电子态偏置，并不是可靠的激发态能；缺数据时标待定。吸光的形式键能差不是光子能量或波长。',
           '光子数为删去完整状态回环与无贡献分子旁支后的所列序列次数，不证明全局最少。',
           '依赖裁剪以完整分子为单位；同一聚合物上的远端变化可能仍被保留，因此路径消耗 O₂ 不等于 O₂ 必然直接促进该 CO₂ 的形成。',
           '原子映射 C 正数来自聚合物；外加 O₂ 的氧未单独映射，0 指氧源而非具体同位素。','',
           '## 规则依据与适用范围','',
           '- 羰基 α 裂解：[小分子酮激发态势能面与酰基产物研究](https://authors.library.caltech.edu/records/zm8m4-p1d02)可参考 C–C 裂解；PBAT 酯的 C–O／C–H 裂解与具体自旋面待定。模型中的 C=O 恢复是同事件内的电子图示变化。',
           '- 过氧化物：小分子 ROOH 的 [激发态势能模型](https://doi.org/10.1021/acs.jpca.5c00762)（282 nm 条件）和[甲基过氧化氢非绝热轨迹](https://doi.org/10.1021/acs.jpca.1c07785)（193 nm 条件）支持将吸光与 O–O 断键分开描述；这些波长不代表 PBAT 的吸收波段，也不证明稳定激发态极小值。',
           '- 三重态羰基向 O₂ 转移：[指定芳香酮的时间分辨实验](https://doi.org/10.1016/0009-2614(93)85427-P)支持作为条件性候选；该分支的计算化学依据、PBAT 酯供体三重态能级与具体转移面均待定。',
           '- 过氧自由基成环：[QOOH 模型体系的过渡态与反应路径](https://doi.org/10.1021/acs.jpca.3c03918)支持规则族；具体 PBAT 位点几何和势垒待计算。',
           '- 酮基氢过氧化物成环及裂解：参考 [Korcek 相关反应计算研究](https://doi.org/10.1021/ja4034439)及[计算路径研究](https://doi.org/10.1021/acs.jctc.5b00407)；适用性须逐个位点检验。',
           '- 其余图规则在各步骤标“依据待定”；图编辑可重放不等于已找到量子化学过渡态。PBAT 具体位点的几何、自旋面及势垒均待验证。','',
           '## 搜索记录','']
    for file,d in runs:
        groups=', '.join(f"{x['goal_class']}: {x['expanded']}状态/{len(x['paths'])}条" for x in d['strata'])
        lines.append(f"- `{file.name}`：{groups}；设置 `{json.dumps(d['settings'],ensure_ascii=False,sort_keys=True)}`。")
    lines.append('未搜到的类别仅表示在上述有限预算内未命中，不代表该路径不存在。')
    exported=[];previous_section=None
    for i,p in enumerate(selected,1):
        audit(p);marks={x['C_map'] for x in p['origins']}
        section='暗反应路径' if p['ph']==0 else '吸光路径'
        if section!=previous_section:
            lines+=['',f'## {section}']
            previous_section=section
        role=p['origins'][0]['C_role']
        title=f"{p['case']} / {C_ROLE_LABEL.get(role,role)} / "+('暗路径' if p['ph']==0 else f"吸光{p['ph']}次")
        p['title']=title;endpoint=p['endpoint_energy']
        lines += ['',f'### {i}. {title}','',f"来源 `{p['file']}` 第 {p['index']} 条；吸光 {p['ph']} 次；{oxygen_balance_text(p['O2_net'])}。",
                  'CO₂原子来源：'+json.dumps(p['origins'],ensure_ascii=False)+'。',
                  f"整体形式键能差 {delta_text(endpoint.get('dH_bond_kJ_mol'))} kJ/mol；端态可得的态修正值 {delta_text(endpoint.get('dH_state_aware_kJ_mol'))} kJ/mol。",
                  f"原始 {p['observed_counts']['steps']} 步/{p['observed_counts']['photons']}次吸光；展示 {len(p['steps'])}步/{p['ph']}次吸光；对应原步号 {p['original_step_numbers']}。"]
        if p['flags']:
            translated=[EXTRA_FLAG_LABEL.get(f,explain_flags([f])[0]) for f in p['flags']]
            lines.append('待核查：'+'；'.join(translated)+'。')
        lines.append('')
        for j,e in enumerate(p['steps'],1):
            kind,kind_cn=label_kind(e)
            lhs=' + '.join(compact_token(t,p['states'],marks) for t in e['reactant_tokens'])
            rhs=' + '.join(compact_token(t,p['states'],marks) for t in e['product_tokens'])
            en=e['energy'];provenance=e.get('evidence') or e.get('reference') or e.get('source_reference')
            info=f"吸光 {e.get('photons',0)} 次；形式键能差 {delta_text(en.get('dH_bond_kJ_mol'))}；态修正 {delta_text(en.get('dH_state_aware_kJ_mol'))} kJ/mol"
            if e.get('event_operations'):
                info+='；事件操作：'+'、'.join(OPERATION_LABEL.get(op,op) for op in e['event_operations'])
            if e.get('photons'):info+='；参考波段待定'
            if excitation_consumed(e,p['states']):info+='；原吸光节点的激发资格不继承'
            if not provenance:info+='；计算依据待定'
            lines += [f"{j}. **{kind_cn}**（`{e['family']}`；原步 {p['original_step_numbers'][j-1]}）：`{lhs} → {rhs}`  ",f'   {info}。']
            if e.get('physical_edits') and e.get('electronic_representation_edits'):
                lines.append('   物理键改动：'+edit_text(e,e['physical_edits'])+'；同事件内电子图示变化：'+edit_text(e,e['electronic_representation_edits'])+'。')
            if e.get('resonance_requires_boundary_expansion'):lines.append('   **共振触及保护边界，须扩窗。**')
            if isinstance(provenance,dict) and (provenance.get('doi') or provenance.get('url')):
                references=[f'[{doi}](https://doi.org/{doi})' for doi in provenance.get('doi',[])]
                references += [f'[模型研究 {i}]({url})' for i,url in enumerate(provenance.get('url',[]),1)]
                details=['参考：'+'、'.join(references)]
                if provenance.get('method'):details.append(str(provenance['method']))
                if provenance.get('evidence_grade'):details.append('证据类型：'+str(provenance['evidence_grade']))
                scope=provenance.get('reference_scope') or provenance.get('scope')
                if scope:details.append('适用范围：'+str(scope))
                lines.append('   '+'；'.join(details)+'。')
            elif provenance:lines.append('   依据：'+(json.dumps(provenance,ensure_ascii=False) if not isinstance(provenance,str) else provenance)+'。')
        used=set(p['start'])|{t for e in p['steps'] for t in e['reactant_tokens']+e['product_tokens']}
        item={k:v for k,v in p.items() if k!='states'}
        item['states']={t:descriptor(t,p['states']) for t in sorted(used) if t.startswith(('E|','O|'))}
        item['excitation_sites']=excitation_sites(p)
        item['events']=[{'step':j,'kind':label_kind(e)[0],'photons':e.get('photons',0),
                         'reactant_states':event_states(e['reactant_tokens'],p['states']),
                         'product_states':event_states(e['product_tokens'],p['states'])}
                        for j,e in enumerate(p['steps'],1)]
        exported.append(item)
    if not selected:lines+=['','本轮有限预算尚未找到 CO₂ 形成路径；这不是对其他路径的排除。']
    lines+=['','**核查范围**：所列序列完成状态令牌及元素守恒、图编辑和形式键能重放。自旋面、稳定极小值、几何和势垒仍待具体体系验证。']
    out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    json_out.write_text(json.dumps({'substrate':'PBAT','no_DFT':True,'state_policy':STATE_POLICY,
                                   'selection_note':'Observed paths, exact token cycles and molecular-dependency side branches removed; no global minimum claim',
                                   'selected':exported},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS',len(selected),'representatives; report',out,'data',json_out,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=B/'pbat_elementary_routes.md')
    ap.add_argument('--json-out',type=Path,default=B/'pbat_elementary_typical_paths.json')
    ap.add_argument('--min-runs',type=int,default=1,help='Reject incomplete collections with fewer completed input files')
    a=ap.parse_args()
    runs=read_runs()
    if len(runs)<a.min_runs:raise ValueError(('Missing completed search runs',len(runs),a.min_runs))
    paths=collect(runs);selected=select(paths)
    print('Runs',len(runs),'observed',len(paths),'representatives',len(selected),flush=True)
    write_report(runs,selected,a.out,a.json_out)

if __name__=='__main__':main()
