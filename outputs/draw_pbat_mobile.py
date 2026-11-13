"""Draw a phone-width white/black figure from the replayed PBAT A/F graphs."""
import argparse,hashlib,io,json,os,re
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties,findfont,fontManager

B=Path(__file__).resolve().parent
WIDTH=1080;MARGIN=60;INNER=WIDTH-2*MARGIN
FONT=os.environ.get('POLYMER_CJK_FONT')
if not FONT:
    fonts={f.name:f.fname for f in fontManager.ttflist}
    FONT=next((fonts[name] for name in ('Microsoft YaHei','Noto Sans CJK SC',
         'Noto Sans CJK JP','PingFang SC','SimHei') if name in fonts),None)
if not FONT or not Path(FONT).is_file():
    raise FileNotFoundError('Install a Chinese font or set POLYMER_CJK_FONT')
FALLBACK=findfont('DejaVu Sans')
@lru_cache(None)
def font(size,fallback=False):return ImageFont.truetype(FALLBACK if fallback else FONT,size)
def draw_text(draw,xy,s,size):
    x,y=xy
    for ch in s:
        f=font(size,ch in '₂₃ₗᵣᵢⱼΔβ')
        draw.text((x,y+size),ch,font=f,fill='black',anchor='ls');x+=draw.textlength(ch,font=f)

probe=ImageDraw.Draw(Image.new('RGB',(WIDTH,20),'white'));blocks=[]
def gap(h):blocks.append(('gap',h,None))
def text(s,size=34,after=12):
    line='';f=font(size)
    for token in re.findall(r'[A-Za-z0-9_]+|.',str(s)):
        if line and probe.textlength(line+token,font=f)>INNER:
            blocks.append(('text',line,size));line=token
        else:line+=token
    if line:blocks.append(('text',line,size))
    gap(after)
@lru_cache(None)
def math_image(s):
    buf=io.BytesIO()
    math_to_image('$\\mathrm{'+s+'}$',buf,prop=FontProperties(size=23),dpi=150,format='png',color='black')
    im=Image.open(buf).convert('RGBA');out=Image.new('RGB',im.size,'white');out.paste(im,mask=im.getchannel('A'))
    return out
def formula(s,prefix=''):
    # Parentheses are literal mathtext characters; splitting on a whole
    # single-bond token is safe even within a displayed branch.  Matching
    # line-end and line-start dashes mark one continuous bond.
    if math_image(prefix+s).width<=INNER:pieces=[prefix+s]
    else:
        parts=s.split('{-}');pieces=[];line=prefix+parts[0]
        for part in parts[1:]:
            if math_image(line+'{-}'+part+'{-}').width>INNER:
                pieces.append(line+'{-}');line='{-}'+part
            else:line+='{-}'+part
        pieces.append(line)
    for p in pieces:
        im=math_image(p)
        if im.width>INNER:im=im.resize((INNER,round(im.height*INNER/im.width)),Image.Resampling.LANCZOS)
        blocks.append(('math',im,None));gap(8)
def reaction(step):
    for i,s in enumerate(step['reactants_latex']):formula(s,'' if i==0 else r'+\ ')
    for i,s in enumerate(step['products_latex']):formula(s,r'\longrightarrow\ ' if i==0 else r'+\ ')
FAMILIES={'sigma homolysis':'单键均裂','beta scission':'β 裂解',
 'carbonyl diradical excitation':'羰基吸光激发','radical addition to pi bond':'自由基加成 π 键',
 'radical recombination':'自由基复合','closed-shell six-center elimination':'闭壳层六中心消除',
 'disproportionation / open-shell pi H acceptor':'自由基受体夺氢 / 歧化',
 'open-shell pi H abstraction':'开壳层夺氢','lone-pair-assisted alpha fragment elimination':'孤对电子参与的 α 裂解',
 'atom transfer / pi rearrangement':'原子转移与 π 键重排','peroxide oxygen transfer':'过氧键氧转移',
 'H atom abstraction':'氢原子转移'}
RISK={'thermal homolysis initiation':'初始单键均裂吸热较大，是否能发生需进一步验证。',
 'aromatic/conjugation correction absent':'芳香共轭修正未计入平均键能。',
 'legacy net edits contain resonance; physical center not recorded':'旧搜索记录仅有净编辑，不能单独确认物理反应中心。',
 'small/bridged-ring route; strain/geometry unmodeled':'涉及小环或桥环，模型未计环张力与几何约束。',
 'charge-separated intermediate':'含电荷分离中间体和氧转移，可信度待进一步验证。',
 'one-center multiple radical electrons':'存在同中心多自由基，电子态需进一步验证。'}
ORIGIN={'inner_A_carbonyl':'己二酸单元内侧羰基碳','inner_T_carbonyl':'对苯二甲酸单元内侧羰基碳',
        'BDO_alpha_O':'丁二醇桥中与氧相邻的碳','BDO_inner_CH2':'丁二醇桥内部亚甲基碳',
        'aryl_ipso':'芳环取代碳','aryl_CH':'芳环 CH 碳'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='pbat_neutral_region_paths.json')
    ap.add_argument('--out',default='pbat_neutral_mobile.png');args=ap.parse_args()
    data=json.loads((B/args.input).read_text(encoding='utf-8'))
    text('PBAT 光氧老化',64,8);text('CO₂ 生成：模型路径',53,22)
    text('局部序列：AA / AT / TT',38,14)
    text('A 表示己二酸片段，T 表示对苯二甲酸片段；中间是丁二醇桥。',32,15)
    text('F 是实际冻结图；p 是真实连接键。相同 F 的多个连接口仍属于同一片段。',32,10)
    formula(r'F_i^{(p_j)}{-}A{-}F_k^{(p_l)}')
    text('这里 A 是活动区。反应需要更大的局部结构时，先扩大 A；边界不凭空生成氢或自由基。',32,15)
    text('源模型是保留封端的有限图，封端只在 F 中；远处聚合链的连接需要另行展开。',32,15)
    text('当前不涉及电荷分离；旧的丁二醇碳五步路径已撤回。',32,15)
    text('O₂ 按三重态基态处理；O=O 是键图简写，具体反应自旋跨越尚未验证。',32,15)
    text('逐步标记吸光。次数是当前记录经因果裁剪后的次数，不是证明全局最少吸光次数。',32,15)
    text('ΔH 为平均键能差，单位 kJ/mol；保留 0。它不是反应势垒、实测吸收能或速率。',32,15)
    text('以下均为程序候选，无预设必经中间体；未进行 DFT。',32,20)
    if not any(r['goal']=='BDO' for r in data['routes']):
        text('当前有限预算未得到可展示的丁二醇碳 CO₂ 路径；不代表该类别不可能。',32,20)
    sections=[]
    for i,r in enumerate(data['routes'],1):
        gap(20);blocks.append(('rule',None,None));gap(22)
        text(f'{i}. '+(r.get('title') or r['name']),42,12)
        sections.append(len(blocks))
        text(f"本路径吸光 {r['photons']} 次；净消耗 O₂ {r['O2_net_consumed']} 分子。",32,12)
        origins='，'.join(ORIGIN.get(o['C_role'],o['C_role'])+'，映射号 '+str(o['C_map']) for o in r['CO2_origins'])
        text('CO₂ 的碳来源：'+origins,30,12)
        for risk in r['risks']:
            text('注意：'+RISK.get(risk,risk),30,10)
        if r['protected_boundary_pending']:
            text('该候选的反应位点邻接受保护封端；须将真实聚合链扩窗后再验证。',30,12)
        photo_carbon={a['map'] for s in r['steps'] if s.get('excitation_site')
                      for a in s['excitation_site']['initial_diradical_atoms'] if a['element']=='C'}
        origin_carbon={o['C_map'] for o in r['CO2_origins']}
        if r['case']=='TT' and photo_carbon and photo_carbon.isdisjoint(origin_carbon):
            text('吸光羰基与最终 CO₂ 的碳不同；这条候选通过模型的共振表达关联。',30,12)
        for s in r['steps']:
            name=FAMILIES.get(s['family'],s['family'])
            text(f"第 {s['step']} 步 · {name}"+(' · 吸光' if s['photons'] else ''),34,8)
            if s.get('excitation_site'):
                site=s['excitation_site']['initial_diradical_atoms']
                identifiers=' / '.join(a['element']+str(a['map']) for a in site)
                text('本步羰基吸光原子映射：'+identifiers+'（按本步结构）。',28,7)
            if s['expanded']['added_atoms']:text('活动区扩大；连接口随之更新。',28,7)
            if s['expanded']['protected_boundary_pending']:text('上下文触及受保护边界，待扩窗。',28,7)
            reaction(s)
            text(f"ΔH ≈ {s['energy']['dH_bond_kJ_mol']:+.0f} kJ/mol",31,24)
    gap(12);blocks.append(('rule',None,None));gap(22)
    text('读图说明',40,12)
    text('同一行或上下行末尾与开头的横线表示同一条连续键；未画出的 F 内连接保存在完整图数据中。',30,15)
    text('一对相同编号的 e 表示同一条环闭合键，标记内的横线或等号给出键级；∥ 表示通过冻结图相连。',30,15)
    text('[E] 表示以显式双自由基表征的激发态；图示自由基位置可反映已记录的共振表达。',30,15)
    text('每条路径的片段编号仅在该路径内使用；原子映射与完整来源参见配套 JSON。',30,18)
    height=110+sum(v if k=='gap' else s+16 if k=='text' else v.height+6 if k=='math' else 2 for k,v,s in blocks)
    out=Image.new('RGB',(WIDTH,height),'white');draw=ImageDraw.Draw(out);y=55
    for kind,value,size in blocks:
        if kind=='gap':y+=value
        elif kind=='text':draw_text(draw,(MARGIN,y),value,size);y+=size+16
        elif kind=='math':out.paste(value,((WIDTH-value.width)//2,y));y+=value.height+6
        else:draw.line((MARGIN,y,WIDTH-MARGIN,y),fill='black',width=2);y+=2
    assert y<height
    out.save(B/args.out,optimize=True)
    prefix=Path(args.out).stem
    out.crop((0,0,WIDTH,min(height,2600))).save(B/(prefix+'_preview.png'))
    (B/(prefix+'_layout.json')).write_text(json.dumps({'size':out.size,'source_sha256':hashlib.sha256((B/args.input).read_bytes()).hexdigest(),
      'routes_drawn':len(data['routes']),'steps_drawn':sum(len(r['steps']) for r in data['routes'])}),encoding='utf-8')
    print('Saved',out.size,args.out)
if __name__=='__main__':main()
