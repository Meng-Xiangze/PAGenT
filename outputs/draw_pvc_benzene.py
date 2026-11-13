"""Phone-width black/white reactions from audited PVC active/frozen graphs."""
import argparse,hashlib,json
from PIL import Image,ImageDraw
from draw_pbat_mobile import B,WIDTH,MARGIN,blocks,text,gap,reaction,font

def draw_text(draw,xy,value,size):
    x,y=xy
    for ch in value:
        f=font(size,ch in '₀₁₂₃₄₅₆₇₈₉ₗᵣᵢⱼΔβπ')
        draw.text((x,y+size),ch,font=f,fill='black',anchor='ls')
        x+=draw.textlength(ch,font=f)

NAMES={'neutral beta-HCl elimination':'协同脱 HCl（候选）',
       'sigma homolysis':'单键均裂','radical recombination':'双自由基成环／复合',
       'H atom abstraction':'氢原子转移','beta scission':'β 裂解',
       'disproportionation / radical H acceptor':'自由基受体抽氢／歧化',
       'thermal 6pi electrocyclic closure':'热 6π 电环化',
       'thermal 1,5 hydrogen sigmatropic shift':'热 [1,5]-H 迁移',
       'thermal 1,4 molecular H2 elimination':'协同脱 H₂（候选）'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',default='pvc6_benzene_region_v3.json')
    p.add_argument('--out',default='pvc_benzene_mobile.png')
    p.add_argument('--comparison',action='store_true',help='Label recorded, counterfactual and fresh-search sources separately')
    a=p.parse_args()
    data=json.loads((B/a.input).read_text(encoding='utf-8'))
    if data.get('superseded'):raise ValueError('Withdrawn report input')
    text('PVC 热解生成苯',64,12)
    text('6π 路径：3 与 4 个 HCl 对照' if a.comparison else '程序搜索的典型候选路径',44,22)
    text('无光、无外加 O₂；起始只有饱和 PVC 链段，不预设必经中间体。',32,14)
    text('目标严格匹配独立苯分子；环状 C₆H₆ 异构体和仍连在链上的芳环均不算命中。',32,14)
    text('F 为保留原连接的冻结链段，p 为真实端口。外侧保护碳和人工封端 H 不参与反应。',32,14)
    text('成对 e 标记表示同一条环闭合键；∥ 表示经同一个冻结片段相连。',30,14)
    text('能量为平均键能的形式差，单位 kJ/mol；不是势垒。未计芳香稳定化、构象和固相效应，未运行 DFT。',32,18)
    text('本轮无温度／速率模型；四中心脱 HCl 与成环几何均待具体体系验证。',30,18)
    if a.comparison:
        text('旧记录、删步核查、独立重搜分别标注。删步核查按已知物理中心重新枚举，不属于自由搜索。',30,15)
        text('旧记录和删步核查使用同一六重复单元窗口；新重搜展示四重复单元窗口，不直接比较不同窗口的整体系热量。',30,18)
    total=0
    for k,item in enumerate(data['routes'],1):
        path=item['path'];steps=item['normalized']['steps'];total+=len(steps)
        gap(20);blocks.append(('rule',None,None));gap(22)
        text(item.get('title') or f'路径 {k} · {len(steps)} 步',43,14)
        text('苯碳映射：'+', '.join(map(str,path['benzene_C_maps'])),31,12)
        text(f"HCl {path['HCl_count']} 个；H₂ {path['H2_count']} 个；吸光 0 次。",32,12)
        if item.get('HCl_gross_produced') is not None:
            text(f"累计生成 HCl {item['HCl_gross_produced']} 个；累计消耗 {item['HCl_consumed']} 个。",30,12)
        text(f"整条记录形式 ΔH {path['net_dH_bond_kJ_mol']:+.0f}；包括图中保留的全部残链和自由基。",31,17)
        for s in steps:
            text(f"第 {s['step']} 步 · "+NAMES.get(s['family'],s['family']),34,10)
            reaction(s)
            text(f"形式 ΔH {s['energy']['dH_bond_kJ_mol']:+.0f}；吸光 0 次。",31,18)
    gap(20);blocks.append(('rule',None,None));gap(22)
    text('所有结构来自保存的搜索或反事实重枚举记录，并通过逐步原子回放；未画出的 F 内结构保存在完整 JSON。',30,14)
    text('不同反应顺序和位点可产生重复候选，候选条数不等于独立机理数或产率。',30,16)
    height=110+sum(v if k=='gap' else s+16 if k=='text' else v.height+6 if k=='math' else 2 for k,v,s in blocks)
    out=Image.new('RGB',(WIDTH,height),'white');d=ImageDraw.Draw(out);y=55
    for kind,value,size in blocks:
        if kind=='gap':y+=value
        elif kind=='text':draw_text(d,(MARGIN,y),value,size);y+=size+16
        elif kind=='math':out.paste(value,((WIDTH-value.width)//2,y));y+=value.height+6
        else:d.line((MARGIN,y,WIDTH-MARGIN,y),fill='black',width=2);y+=2
    assert y<height
    out.save(B/a.out,optimize=True);stem=(B/a.out).stem
    out.crop((0,0,WIDTH,min(2600,height))).save(B/(stem+'_preview.png'))
    (B/(stem+'_layout.json')).write_text(json.dumps({'size':out.size,'routes':len(data['routes']),
        'steps':total,'source_sha256':hashlib.sha256((B/a.input).read_bytes()).hexdigest()},indent=2),encoding='utf-8')
    print('PASS',out.size,len(data['routes']),'routes',total,'steps')

if __name__=='__main__':main()
