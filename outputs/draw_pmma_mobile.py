"""Render replayed PMMA -> MMA routes as a phone-width black/white figure."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image,ImageDraw,PngImagePlugin
import draw_pbat_mobile as base
from report_pmma_mma import oxygen_state_names,oxygen_balance_text,GROUPS,GROUP_LABELS
from report_pbat_candidates import explain_flags

B=Path(__file__).resolve().parent
NAMES={**base.FAMILIES,
    'excited carbonyl alpha cleavage':'激发态羰基 α 断键',
    'excited peroxide O-O cleavage':'激发态过氧键断裂',
    'peroxide electronic excitation':'过氧键吸光激发',
    'conditional internal conversion':'内转换（条件候选）',
    'conditional intersystem crossing':'系间窜越（条件候选）',
    'conditional electronic deactivation':'电子态失活（条件候选）',
    'conditional triplet energy transfer':'向氧传递电子能量（条件候选）',
    'product electronic relaxation':'产物电子态弛豫（待定）',
    'fragment correlation release':'相关片段分离（待定）'}


def number(x):
    return '待定' if x is None else f'{x:+.0f}'


def label_states(tokens,states):
    return '、'.join(oxygen_state_names(tokens,states)) or '无'


def draw_text(draw,xy,s,size):
    x,y=xy
    for ch in s:
        f=base.font(size,ch in '₂₃ₗᵣᵢⱼΔβ⁻⁺₁ₐ')
        draw.text((x,y+size),ch,font=f,fill='black',anchor='ls')
        x+=draw.textlength(ch,font=f)


def add_chain_port_labels(latex,snapshot,ports):
    """Show which frozen fragment still contains a real chain continuation."""
    owners={}
    for port in ports:
        side={'left':'L','right':'R'}.get(port.get('side'))
        if side is None:continue
        owner=next((f['id'] for f in snapshot['partition']['frozen_fragments']
                    if port['anchor_atom_id'] in f['atoms']),None)
        if owner:owners.setdefault(owner,[]).append(side)
    for owner,sides in owners.items():
        number=owner.removeprefix('F')
        suffix=','.join(r'q_{'+s+'}' for s in sorted(set(sides)))
        latex=latex.replace('F_{'+number+'}','F_{'+number+','+suffix+'}')
    return latex


def display_routes(data,max_per_group):
    counts={};routes=[]
    for route in data['routes']:
        key=route['source_kind'];count=counts.get(key,0)
        if count<max_per_group:routes.append(route);counts[key]=count+1
    return routes


def build(data,routes):
    base.blocks.clear()
    text,formula,gap=base.text,base.formula,base.gap
    text('PMMA → MMA',64,5)
    text('四种光／氧条件：候选路径',42,12)
    formula(r'\cdots{-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}CH_2{-}C(CH_3)(C(=O)OCH_3){-}\cdots')
    text('qL、qR 表示原始续链口：含它们的 F 仍向真实长链延伸。',31,5)
    text('内链断裂后形成的新自由基链端可以继续反应。',31,9)
    text('光和氧是可用条件；下文按实际吸光与 O₂ 参与分组。',31,10)
    summary=data.get('summary',{})
    for label in ('无光、无氧','无光、有氧','有光、无氧','有光、有氧'):
        row=summary.get(label,{})
        if row:text(label.replace('、','＋')+'：记录 '+str(row.get('observed_candidates',0))+' 条候选',30,4)
    text('多次搜索记录可重复；数量不能当作产率或概率。',29,10)
    present={r['source_kind'] for r in routes}
    missing=[GROUP_LABELS[g] for g in GROUPS if GROUP_LABELS[g] not in present]
    if missing:text('本轮未展示：'+'；'.join(missing)+'。有限搜索未命中并不排除。',29,9)
    text('ΔH 为平均键能估算，不是势垒或光子能量；无 DFT。',30,10)
    sections=[]
    for i,route in enumerate(routes,1):
        p=route['path'];n=route['normalized'];states=p['states']
        gap(12);base.blocks.append(('rule',None,None));gap(16);sections.append((i,len(base.blocks)))
        text(f"{i}. {route['source_kind']}",39,8)
        text(f"吸光 {route['actual_photons']} 次；{oxygen_balance_text(p['O2_net'])}。",31,5)
        if route.get('replayable_conditions'):
            text('可重放：'+'；'.join(x.replace('、','＋') for x in route['replayable_conditions']),28,8)
        if route.get('oxygen_involved'):
            text('O₂ 参与本序列，但其对 MMA 形成的必要性仍待验证。',29,7)
        if not p.get('subsequence_optimization_complete',True):
            text('本条删支优化未完成，光／氧必要性待定。',29,7)
        replay=(p.get('boundary_resolution') or {}).get('finite_window_replay')
        if n.get('protected_boundary_pending') and not (isinstance(replay,dict) and replay.get('status')=='passed'):
            text('邻接续链接口，须增加真实链段后检查。',29,7)
        origin=p['MMA_provenance']
        text('MMA 的重原子取自原相邻主链及其甲基、酯侧基。' if origin['intact_local_repeat_skeleton']
             else 'MMA 双键的位置或原子来源与直接主链释放不同，需检查映射。',29,9)
        if p.get('same_net_physical_edits_as'):
            text('与另一条暗／光路径的净物理改键相同；引发事件和末态电子赋值不同。',28,7)
        for warning in explain_flags(p.get('flags',[])):
            text('待核查：'+warning+'。',28,6)
        for step,edge in zip(n['steps'],p['steps']):
            name=NAMES.get(step['family'],step['family'])
            text(f"第 {step['step']} 步 · {name}"+(' · 吸光 1 次' if step['photons'] else ''),33,5)
            if step['photons']:
                bonds=step.get('excitation_bond_maps') or []
                if bonds:text('吸光键原子映射：'+'—'.join(str(x) for x in bonds)+'；波段与态能量待定。',28,5)
                else:text('吸光分子见下式；波段与态能量待定。',28,5)
                if step['family']=='carbonyl diradical excitation':
                    text('羰基双自由基是激发态示意，保留 σ 连接。',28,5)
            if step.get('acyl_bond_note'):text(step['acyl_bond_note'],28,5)
            before=oxygen_state_names(edge['reactant_tokens'],states)
            after=oxygen_state_names(edge['product_tokens'],states)
            if before or after:text('O₂ 态：'+( '、'.join(before) if before else '无')+' → '+('、'.join(after) if after else '无'),28,5)
            source_reactants=step.get('reactant_resonance_latex') or step['reactants_latex']
            if step.get('reactant_resonance_latex'):
                text('采用等价的反应物共振式；重绘不是新增步骤。',28,5)
            labeled={**step,'reactants_latex':[add_chain_port_labels(x,step['before'],n.get('original_chain_ports',[]))
                                               for x in source_reactants],
                     'products_latex':[add_chain_port_labels(x,step['after'],n.get('original_chain_ports',[]))
                                               for x in step['products_latex']]}
            base.reaction(labeled)
            en=step['energy'];formal=number(en.get('dH_bond_kJ_mol'));aware=number(en.get('dH_state_aware_kJ_mol'))
            text('ΔH 键能 ≈ '+formal+'；含态修正 '+aware+' kJ/mol',30,5)
            if step.get('display_resonance_edits'):
                text('端点含共振重绘，额外键级变化并非另一步反应。',28,7)
            if step['family'] in ('beta scission','excited carbonyl alpha cleavage') and step.get('source_excitation_consumed'):
                label='β 裂解' if step['family']=='beta scission' else '羰基 α 断键'
                text('激发双自由基上的 '+label+' 候选：PMMA 酯激发态势能面可达性待定。',28,5)
                text('不是已证实的 Norrish I/II；此处形式键能差不是真实反应焓。',28,7)
            if p['ph'] and step['family']=='H atom abstraction':
                text('片段供氢所需构象、相遇和扩散待定。',28,7)
            gap(12)
        text('末态全部组分',32,6)
        final_snapshot=n['steps'][-1]['after']
        for j,fragment in enumerate(n['final_components_latex']):
            formula(add_chain_port_labels(fragment,final_snapshot,n.get('original_chain_ports',[])),'' if not j else r'+\ ')
        end_o=oxygen_state_names(p['end'],states)
        if end_o:text('末态分子氧：'+'、'.join(end_o),28,8)
        boundary=p.get('boundary_resolution') or {}
        replay=boundary.get('finite_window_replay')
        if replay in (None,'pending'):
            text('目标不含续链口；全路径扩链后逐步复核待定。',28,8)
        elif isinstance(replay,dict) and replay.get('status')=='passed':
            text('两侧各扩一重复单元后，展示步骤逐项重枚举通过。',28,8)
        else:text('全路径扩链复核未通过或结果待核查。',28,8)
    gap(8);base.blocks.append(('rule',None,None));gap(16)
    text('读图',37,8)
    text('F 是冻结原有图；p 是活动区跨界键。qL／qR 标示原始续链口。',29,8)
    text('折行横线仍是同一连接键；[E] 表示受激或产物电子态待定。',29,8)
    text('成对的 e 标注同一闭环键；∥ 表示通过冻结图相连的同一分子。',29,8)
    text('完整映射、自由基残链、续链检验、逐步回放见配套 JSON。',29,8)
    text('未命中的光／氧类别不能据此排除；光子数只针对所展示序列。',29,8)
    return sections


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,default=B/'pmma_mma_comparison.json')
    parser.add_argument('--out',type=Path,default=B/'pmma_mma_mobile.png')
    parser.add_argument('--max-per-group',type=int,default=1)
    args=parser.parse_args()
    if args.max_per_group<1:parser.error('--max-per-group must be positive')
    data=json.loads(args.input.read_text(encoding='utf-8'))
    routes=display_routes(data,args.max_per_group)
    sections=build(data,routes)
    height=110+sum(v if k=='gap' else s+16 if k=='text' else v.height+6 if k=='math' else 2
                   for k,v,s in base.blocks)
    image=Image.new('RGB',(base.WIDTH,height),'white');draw=ImageDraw.Draw(image);y=55;positions={}
    wanted={index:route for route,index in sections}
    for index,(kind,value,size) in enumerate(base.blocks):
        if index in wanted:positions[str(wanted[index])]=y
        if kind=='gap':y+=value
        elif kind=='text':draw_text(draw,(base.MARGIN,y),value,size);y+=size+16
        elif kind=='math':image.paste(value,((base.WIDTH-value.width)//2,y));y+=value.height+6
        else:draw.line((base.MARGIN,y,base.WIDTH-base.MARGIN,y),fill='black',width=2);y+=2
    assert y<height
    args.out.parent.mkdir(parents=True,exist_ok=True)
    input_sha=hashlib.sha256(args.input.read_bytes()).hexdigest()
    pnginfo=PngImagePlugin.PngInfo();pnginfo.add_text('comparison_json_sha256',input_sha)
    if data.get('boundary_audit_sha256'):
        pnginfo.add_text('boundary_audit_sha256',data['boundary_audit_sha256'])
    image.save(args.out,optimize=True,pnginfo=pnginfo)
    preview=args.out.with_name(args.out.stem+'_preview.png')
    image.crop((0,0,base.WIDTH,min(height,2600))).save(preview,optimize=True)
    footer=args.out.with_name(args.out.stem+'_footer_preview.png')
    image.crop((0,max(0,height-1600),base.WIDTH,height)).save(footer,optimize=True)
    meta={'size':image.size,'source_sha256':input_sha,'boundary_audit_sha256':data.get('boundary_audit_sha256'),
          'renderer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'routes_drawn':len(routes),
          'steps_drawn':sum(len(x['normalized']['steps']) for x in routes),
          'route_source_indices':[(r['path']['file'],r['path']['index']) for r in routes],
          'route_y':positions,'preview':preview.name,'footer_preview':footer.name}
    args.out.with_name(args.out.stem+'_layout.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Saved',image.size,args.out,flush=True)


if __name__=='__main__':main()
