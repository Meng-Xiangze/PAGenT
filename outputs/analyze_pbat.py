"""Audit/deduplicate observed PBAT paths without prescribing intermediates."""
import json
from pathlib import Path
from collections import Counter
from functools import lru_cache
from rdkit import Chem
from ester_rules import EsterRules,mapped_species
from photo_rules import PhotoRules
from polymer_photo_search import inventory

B=Path(__file__).resolve().parent
def prune_cycles(start,steps):
    state=tuple(sorted(start));states=[state];path=[];where={state:0};removed=[]
    for e in steps:
        ns=list(state)
        for t in e['reactant_tokens']:ns.remove(t)
        ns=tuple(sorted(ns+e['product_tokens']))
        if ns in where:
            at=where[ns];discard=path[at:]+[e];removed.append({'steps':len(discard),'absorptions':sum(x['photons'] for x in discard)})
            path=path[:at];states=states[:at+1];where={s:i for i,s in enumerate(states)}
        else:path.append(e);states.append(ns);where[ns]=len(path)
        state=ns
    return path,removed
def plain(s):
    m=Chem.MolFromSmiles(s)
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(m))
@lru_cache(None)
def membership(reactants):
    r=EsterRules('.'.join(reactants));i=r.info(r.initial)
    return {(n['key'],e['family']) for t,n,e in r.generate(r.initial,i)}
def risks(path):
    tags=set()
    for e in path:
        if e['energy'].get('aromatic_or_conjugated_edit'):tags.add('aromatic/conjugation correction absent')
        for s in e['products']:
            m=Chem.MolFromSmiles(s)
            if any(len(c)<=4 for c in m.GetRingInfo().AtomRings()):tags.add('small/bridged-ring route; strain/geometry unmodeled')
            if any(a.GetNumRadicalElectrons()>=2 for a in m.GetAtoms()):tags.add('one-center multiple radical electrons')
            if any(a.GetFormalCharge() for a in m.GetAtoms()) and m.GetNumHeavyAtoms()!=2:tags.add('charge-separated intermediate')
            if s=='[H]':tags.add('explicit H atom; cage escape unresolved')
    if path and path[0]['family']=='sigma homolysis':tags.add('thermal homolysis initiation')
    return sorted(tags)
def main():
    runs=[];allpaths=[];checked=0
    for f in sorted(B.glob('pbat_*paths.json')):
        d=json.loads(f.read_text(encoding='utf-8'))
        if 'strata' not in d:continue
        for group in d['strata']:
            runs.append({'file':f.name,'case':d['model']['name'],'goal':group['goal_class'],'expanded':group['expanded'],
                         'records':len(group['paths']),'settings':d['settings']})
            for index,original in enumerate(group['paths']):
                path,removed=prune_cycles(d['start'],original['steps'])
                state=list(d['start']);expected=inventory(tuple(t[2:] if t.startswith('G|') else d['electronic_states'][t]['graph'] for t in state))
                for e in path:
                    r=EsterRules('.'.join(e['reactants']));s=list(r.initial)
                    for edit in e['edits']:
                        k=r.ix(*edit['atoms']);assert s[k]==edit['before'];s[k]=edit['after']
                    target=mapped_species('.'.join(e['products']));assert r.info(tuple(s))['key']==target
                    if e['photons']:
                        pr=PhotoRules(e['reactants'][0]);inf=pr.info(pr.initial);assert len(e['reactants'])==1 and pr.can_absorb(pr.initial,inf)
                        assert any(tuple(sorted(st['graph'].split('.')))==tuple(sorted(e['products'])) and pe['family']==e['family'] for st,pe in pr.light_absorptions(pr.initial,inf)),(f.name,e['family'],e['products'])
                    else:assert (target,e.get('original_family',e['family'])) in membership(tuple(e['reactants']))
                    for t in e['reactant_tokens']:state.remove(t)
                    state+=e['product_tokens']
                    graphs=tuple(t[2:] if t.startswith('G|') else d['electronic_states'][t]['graph'] for t in state)
                    assert inventory(graphs)==expected;checked+=1
                origins=[]
                for t in state:
                    if not t.startswith('G|'):continue
                    m=Chem.MolFromSmiles(t[2:])
                    if m.GetNumHeavyAtoms()!=3 or m.GetNumAtoms()!=3:continue
                    cs=[a for a in m.GetAtoms() if a.GetSymbol()=='C'];os=[a for a in m.GetAtoms() if a.GetSymbol()=='O']
                    if len(cs)==1 and len(os)==2 and all(b.GetBondTypeAsDouble()==2 for b in m.GetBonds()):
                        origins.append({'C_map':cs[0].GetAtomMapNum(),'C_role':d['model']['roles'].get(str(cs[0].GetAtomMapNum()),d['model']['roles'].get(cs[0].GetAtomMapNum())),
                                        'O_maps':[a.GetAtomMapNum() for a in os]})
                allpaths.append({'source_file':f.name,'case':d['model']['name'],'goal':group['goal_class'],'index':index,
                    'start':d['start'],'steps':path,'original_absorptions':original['photons'],
                    'absorptions_after_exact_cycle_removal':sum(e['photons'] for e in path),'removed_cycles':removed,
                    'O2_net_consumed':2-state.count('G|O=O'),'CO2_origins':origins,'risks':risks(path),
                    'net_dH_bond_kJ_mol':sum(e['energy']['dH_bond_kJ_mol'] for e in path)})
    selected=[];seen=set()
    for p in sorted(allpaths,key=lambda p:(len(p['risks']),len(p['steps']),p['absorptions_after_exact_cycle_removal'])):
        role=tuple(sorted(o['C_role'] or 'unknown' for o in p['CO2_origins']))
        sig=(p['case'],role,p['absorptions_after_exact_cycle_removal'],p['O2_net_consumed']>0,tuple(e['family'] for e in p['steps']))
        if sig not in seen:seen.add(sig);selected.append(p)
    result={'runs':runs,'all_paths':allpaths,'representatives':selected,'checked_steps':checked,
            'no_DFT':True,'mandatory_intermediates':[],
            'photon_definition':'Events on observed sequence after deleting exact full-state loops; not proof of global minimum',
            'spectra':'pending','quantum_yields':'pending','copolymer_ratio':None}
    (B/'pbat_analysis.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['PBAT首轮规则搜索：CO2的碳来源、氧气参与及吸光事件','A=己二酸单元；T=对苯二甲酸单元；桥为-O-(CH2)4-O-。AA/AT/TT分别搜索，不分配组成概率。',
           '没有预加或必经中间体；未跑DFT。键能值不是势垒、激发态实测能量或波长。芳香稳定能/环张力修正缺失的路径单独标记。',
           '外侧甲酯封端属于受保护有限边界，不允许其参与反应或供氢；未找到的类别是预算内未找到，不是排除。',
           '已删除完整化学状态精确返回原点的无效循环；剩余吸光事件数仍不是全局最小值证明。','']
    for run in runs:lines.append(json.dumps(run,ensure_ascii=False))
    for j,p in enumerate(selected,1):
        lines+=['',f"候选{j} {p['case']} / {p['goal']}；吸光{p['absorptions_after_exact_cycle_removal']}（原记录{p['original_absorptions']}）；净耗O2={p['O2_net_consumed']}；ΔH≈{p['net_dH_bond_kJ_mol']:+.0f}",
                'CO2来源：'+json.dumps(p['CO2_origins'],ensure_ascii=False),'风险：'+'；'.join(p['risks'])]
        for i,e in enumerate(p['steps'],1):lines.append(f" {i}. "+' + '.join(map(plain,e['reactants']))+' -> '+' + '.join(map(plain,e['products']))+f"；{e['family']}；ΔH≈{e['energy']['dH_bond_kJ_mol']:+.0f}；吸光{e['photons']}")
    (B/'pbat_report.txt').write_text('\n'.join(lines),encoding='utf-8')
    print('PASS',len(allpaths),'observed paths;',checked,'steps replayed;',len(selected),'mechanism/source representatives')
if __name__=='__main__':main()
