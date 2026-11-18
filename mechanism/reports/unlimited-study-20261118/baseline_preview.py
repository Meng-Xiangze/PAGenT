"""Publish the 24 already-recorded baseline paths without rerunning a search."""
import argparse
import csv
import gzip
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('unlimited_export',HERE/'export_results.py')
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)


def read(path):
    if path.suffix=='.gz':
        with gzip.open(path,'rt',encoding='utf8') as stream:return json.load(stream)
    return json.loads(path.read_text(encoding='utf8'))


def adjacent_peroxyl_h_transfer(event, network):
    """Recognise H abstraction from the carbon bearing the accepting O-O group."""
    if len(event.get('reactant_tokens',[])) != 1:return False
    mol=e.helper._mol(network,event['reactant_tokens'][0])
    by_map={a.GetAtomMapNum():a for a in mol.GetAtoms() if a.GetAtomMapNum()}
    maps=event.get('source_atom_maps',[])
    broken=[];formed=[]
    for edit in event.get('physical_edits',[]):
        if any(i>=len(maps) for i in edit['atoms']):continue
        atoms=[by_map.get(maps[i]) for i in edit['atoms']]
        if None in atoms:continue
        pair={a.GetSymbol():a for a in atoms}
        if set(pair)=={'C','H'} and edit.get('before',0)>0 and edit.get('after')==0:
            broken.append((pair['C'],pair['H']))
        if set(pair)=={'O','H'} and edit.get('before')==0 and edit.get('after',0)>0:
            formed.append((pair['O'],pair['H']))
    for carbon,hydrogen in broken:
        for oxygen,new_hydrogen in formed:
            if hydrogen.GetAtomMapNum()!=new_hydrogen.GetAtomMapNum():continue
            if any(inner.GetSymbol()=='O' and mol.GetBondBetweenAtoms(carbon.GetIdx(),inner.GetIdx())
                   for inner in oxygen.GetNeighbors()):return True
    return False


def releases_methyl_radical(event, network):
    if event.get('family')!='sigma homolysis':return False
    for token in event.get('product_tokens',[]):
        atoms=list(e.helper._mol(network,token).GetAtoms())
        elements=[atom.GetSymbol() for atom in atoms]
        if (elements.count('C')==1 and elements.count('H')==3 and len(elements)==4
                and sum(atom.GetNumRadicalElectrons() for atom in atoms)==1):return True
    return False


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',required=True,type=Path)
    args=parser.parse_args()
    run=args.run.resolve(); entries=read(run/'regression/frozen_manifest.json')['cases']
    entries=[item for item in entries if item['group']=='baseline']
    if len(entries)!=24:raise ValueError('Expected 24 baseline inputs')
    folder=HERE/'baseline-preview';folder.mkdir(exist_ok=True)
    reports=[];details=[]
    for item in entries:
        name=item['id']; source=run/'regression/baseline'
        assess=read(source/(name+'.assessment.json'))
        result=read(source/(name+'.result.json.gz'))
        if result['job']['search'].get('time_budget_seconds','missing') is not None:
            raise ValueError('Not an unlimited-search result: '+name)
        if not result['paths']:
            reports.append([name,'无命中','—','—','—']);continue
        result,network=e.helper.compact(result)
        verification=e.verify_result(result)
        if verification.get('status')!='passed':raise ValueError('Replay failed: '+name)
        path=result['paths'][0]
        target=result['job']['target'];scope=target.get('scope')
        if scope=='molecule':
            released=(path['target_token'] in path['final_tokens'] and path['target_token'] not in result['initial_tokens']
                      and not path['target_token'].startswith('C|'))
            target_note='游离目标' if released else '游离目标未确认'
        else:target_note='局部链段／端基'
        v=e.view(result)['paths'][0]
        physical=[(event,render) for event,render in zip(path['steps'],v['steps'])
                  if event.get('event_kind')!='context_expansion' and
                  (event.get('physical_event') is not False or event.get('physical_edits'))]
        families=' → '.join(render['title']['zh'] for _,render in physical)
        cuts=[]
        for event,_ in physical:
            symbols={}
            for token in event.get('reactant_tokens',[]):
                for atom in e.helper._mol(network,token).GetAtoms():
                    if atom.GetAtomMapNum():symbols[atom.GetAtomMapNum()]=atom.GetSymbol()
            maps=event.get('source_atom_maps',[])
            for edit in event.get('physical_edits',[]):
                if edit.get('before',0)>0 and edit.get('after')==0:
                    idx=edit['atoms']; ids=[maps[i] if i<len(maps) else 0 for i in idx]
                    cuts.append('–'.join((symbols.get(x,'?')+str(x) if x else '?') for x in ids))
        cuts=list(dict.fromkeys(cuts))
        issue=[]
        if assess.get('suspicious_steps'):
            issue.extend(x.get('reason','候选步骤待审') for x in assess['suspicious_steps'])
        if any(s['family']=='nucleophilic substitution' for s,_ in physical):issue.append('取代的位阻与势垒待核')
        if any(s['family']=='excited carbonyl alpha cleavage' for s,_ in physical):issue.append('光激发与 α 断裂势能面待核')
        if any(adjacent_peroxyl_h_transfer(s,network) for s,_ in physical):issue.append('过氧基所连碳的 α-H 分子内迁移；几何与势垒待核')
        if any(releases_methyl_radical(s,network) for s,_ in physical):issue.append('断 C–CH₃ 生成甲基自由基；非主链引发')
        if any(s.get('family')=='neutral beta-HCl elimination' and len(s.get('physical_edits',[]))==4 for s,_ in physical):
            issue.append('四处改键合写净脱 HCl；协同性待核')
        issue=list(dict.fromkeys(issue))
        note='；'.join(issue) if issue else '无单独审阅标记'
        target_text=target.get('smiles',target.get('smarts',''))
        case_links='['+name+'](baseline-preview/'+name+'.result.json.gz) · [判据](baseline-preview/'+name+'.assessment.json)'
        reports.append([case_links,families,target_note,', '.join(cuts) or '未记录断键',note])
        details += ['## '+name,'', '目标：`'+target_text+'`；'+target_note+'。','']
        if name in ('pmma_dark_mma','pmma_light_mma'):
            (folder/(name+'.zh.svg')).write_text(e.path_svg(v,'zh'),encoding='utf8')
            details += ['![本轮实际路径](baseline-preview/'+name+'.zh.svg)','']
        for index,(event,render) in enumerate(physical,1):
            details += ['**'+str(index)+'．'+render['title']['zh']+'**','']
            equation=render.get('equation')
            if equation:details += ['$$',equation['latex'],'$$','']
            else:details += [render.get('description',{}).get('zh','见结构和事件数据。'),'']
        details += ['[映射结构与完整物料](baseline-preview/'+name+'.result.json.gz) · '
                    '[冻结判据与回放结果](baseline-preview/'+name+'.assessment.json)','']
        if 'source_input' in assess:
            assess['source_input']='../case_inputs/baseline/'+name+'.job.json'
        (folder/(name+'.assessment.json')).write_text(json.dumps(assess,ensure_ascii=False,indent=2),encoding='utf8')
        with gzip.open(folder/(name+'.result.json.gz'),'wt',encoding='utf8') as stream:
            json.dump(result,stream,ensure_ascii=False,separators=(',',':'))
    lines=['# 已完成的 24 个基础案例：代表路径','',
      '本表读取本轮已完成的实际路径；每项展示搜索按冻结评价找到的第一条合格路径。省略号表示真实续链；局部链段目标仍与聚合物连接。元素符号后的数字是原子映射号，断键来自实际事件。中间的续链展开属于表示变化，不算化学步骤。','',
      '以下结果均通过各自冻结的端点筛查与路径回放。候选步骤的势垒未在本轮计算，表中另列需要具体审阅的步骤。','',
      '| 案例 | 实际化学步骤 | 目标 | 实际断键（原子映射） | 审阅要点 |',
      '| --- | --- | --- | --- | --- |']
    def clean(x):return str(x).replace('|','\\|').replace('\n',' ')
    lines.extend('| '+' | '.join(clean(x) for x in row)+' |' for row in reports)
    lines+=['','## PMMA、PBAT 与单线态氧的阅读提示','',
      '- PMMA 暗反应先均裂，再由链自由基 β 裂解释放游离 MMA；光路径另见逐步记录中的吸光与后续断键。',
      '- PBAT 的 AA、AT、TT 分列；三者的选中路线均为氢氧根对酯的烷基侧进攻，形成羧酸盐端与醇端。水在库存中，但未进入这一步的化学改键。',
      '- 下方另附本轮聚丁二烯与单线态氧的实际净烯反应，氧气由库存提供，吸光次数为零。',
      '', '## 逐案方程式','']+details
    extra_source=run/'regression/deep/pb_singlet_ene.result.json.gz'
    if extra_source.exists():
        raw=read(extra_source);compact,network=e.helper.compact(raw)
        if e.verify_result(compact).get('status')!='passed':raise ValueError('Singlet-oxygen path replay failed')
        with gzip.open(folder/'pb_singlet_ene.result.json.gz','wt',encoding='utf8') as stream:json.dump(compact,stream,ensure_ascii=False,separators=(',',':'))
        example_assessment=read(run/'regression/deep/pb_singlet_ene.assessment.json')
        (folder/'pb_singlet_ene.assessment.json').write_text(json.dumps(example_assessment,ensure_ascii=False,indent=2),encoding='utf8')
        item=e.view(compact)['paths'][0]
        lines += ['## 聚丁二烯与单线态氧','', '真实库存提供 `¹O₂`；所选净烯反应未吸光。','']
        for step in item['steps']:
            equation=step.get('equation')
            if equation:lines += ['**'+step['title']['zh']+'**','','$$',equation['latex'],'$$','']
        lines += ['[映射结构与完整物料](baseline-preview/pb_singlet_ene.result.json.gz) · '
                  '[冻结判据与回放结果](baseline-preview/pb_singlet_ene.assessment.json)','']
    (HERE/'BASELINE_REPRESENTATIVES.zh.md').write_text('\n'.join(lines),encoding='utf8')
    with (folder/'baseline_summary.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.writer(stream);writer.writerow(['case','chemical_steps','target','cleaved_bonds_atom_maps','review'])
        writer.writerows([[row[0].split(']',1)[0].removeprefix('['),*row[1:]] for row in reports])
    print('Recorded 24 baseline paths and the singlet-oxygen example')

if __name__=='__main__':main()
