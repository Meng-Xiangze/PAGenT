"""Phone-width white/black figure from A/F/port graph-derived expressions."""
import json,io,re,hashlib,os
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties,findfont,fontManager

B=Path(__file__).resolve().parent
data=json.loads((B/'pe_pp_region_paths.json').read_text(encoding='utf-8'))
WIDTH=1080;MARGIN=60;INNER=WIDTH-2*MARGIN
FONT=os.environ.get('POLYMER_CJK_FONT')
if not FONT:
    available={f.name:f.fname for f in fontManager.ttflist}
    FONT=next((available[name] for name in ('Microsoft YaHei','Noto Sans CJK SC','Noto Sans CJK JP','PingFang SC','SimHei') if name in available),None)
if not FONT or not Path(FONT).is_file():
    raise FileNotFoundError('Install a Chinese font or set POLYMER_CJK_FONT to its font file')
FALLBACK=findfont('DejaVu Sans')
@lru_cache(None)
def font(size,fallback=False):return ImageFont.truetype(FALLBACK if fallback else FONT,size)
def draw_text(draw,xy,s,size):
    x,y=xy
    for ch in s:
        f=font(size,ch in '₂₃ₗᵣᵢⱼ')
        draw.text((x,y+size),ch,font=f,fill='black',anchor='ls');x+=draw.textlength(ch,font=f)
probe=ImageDraw.Draw(Image.new('RGB',(WIDTH,20),'white'));blocks=[]
def gap(h):blocks.append(('gap',h,None))
def text(s,size=35,after=12):
    line='';f=font(size)
    for token in re.findall(r'[A-Za-z0-9_]+|.',s):
        if probe.textlength(line+token,font=f)>INNER:
            blocks.append(('text',line,size));line=token
        else:line+=token
    if line:blocks.append(('text',line,size))
    gap(after)
@lru_cache(None)
def math_image(s):
    buf=io.BytesIO();math_to_image('$\\mathrm{'+s+'}$',buf,prop=FontProperties(size=23),dpi=150,format='png',color='black')
    im=Image.open(buf).convert('RGBA');out=Image.new('RGB',im.size,'white');out.paste(im,mask=im.getchannel('A'))
    return out
def split_bonds(s):
    parts=[];start=0;depth=0;i=0
    while i<len(s):
        if s[i]=='(':depth+=1
        elif s[i]==')':depth-=1
        if s.startswith('{-}',i) and depth==0:
            parts.append(s[start:i]);start=i+3;i+=2
        i+=1
    parts.append(s[start:]);return parts
def formula(s,prefix=''):
    if math_image(prefix+s).width<=INNER:pieces=[prefix+s]
    else:
        pieces=[];parts=split_bonds(s);line=prefix+parts[0]
        for part in parts[1:]:
            if math_image(line+'{-}'+part+'{-}').width>INNER:
                pieces.append(line+'{-}');line='{-}'+part
            else:line+='{-}'+part
        pieces.append(line)
    for piece in pieces:
        im=math_image(piece)
        if im.width>INNER:im=im.resize((INNER,round(im.height*INNER/im.width)),Image.Resampling.LANCZOS)
        blocks.append(('math',im,None));gap(10)
def reaction(step):
    for i,s in enumerate(step['reactants_latex']):formula(s,'' if i==0 else r'+\ ')
    for i,s in enumerate(step['products_latex']):formula(s,r'\longrightarrow\ ' if i==0 else r'+\ ')

text('PE / PP 光氧化',64,8);text('典型 CO₂ 生成路径',54,24)
text('统一表达：活动区 A / 冻结片段 F / 连接口 p',34,18)
formula(r'F_i^{(p_j)}{-}A{-}F_k^{(p_l)}')
text('Fᵢ 表示完整保存的冻结片段，pⱼ 标识一条真实连接键。同一 Fᵢ 的多个口仍属于同一片段。',32,16)
text('只有 A 内发生键变化；需要外部结构时先扩大 A。边界切口不会自动生成氢、链端或自由基。',32,16)
text('A 扩大时冻结区的边界随之更新；原子身份和完整连接关系始终保留。',30,16)
text('吸光步骤单独标记；[E] 为显式羰基双自由基。ΔH 单位 kJ/mol；正值吸热、负值放热，0 保留。',32,16)
text('数值沿用平均键能模型，不是势垒或实测光子能量。无必经中间体，未跑 DFT。',32,22)
current=None
for index,route in enumerate(data['routes']):
    group={'pe_bond_final.json':'PE 主链 CH₂（碳编号 C2）',
           'pp_bond_final.json':'PP 主链三级碳（碳编号 C3）',
           'pp_ch2_bond_final.json':'PP 主链 CH₂（碳编号 C2）'}[route['source']]
    if group!=current:
        gap(32);blocks.append(('rule',None,None));gap(30);current=group
        text(group+' → CO₂',48,15)
        text('冻结片段编号在本条路径内使用；不同路径的同号不代表同一块材料。',30,14)
    gap(25);text(str(index%3+1)+'. '+('暗反应路线' if not route['photons'] else f"吸光 {route['photons']} 次的路线"),43,12)
    text(f"净键能估算：{route['net_dH_bond_kJ_mol']:+.0f} kJ/mol",33,18)
    for step in route['steps']:
        text(f"第 {step['step']} 步"+(' · 吸光' if step['photons'] else ''),35,8)
        if step['expanded']['added_atoms']:text('A 扩大，连接口随边界更新。',28,9)
        reaction(step)
        text(f"ΔH ≈ {step['energy']['dH_bond_kJ_mol']:+.0f} kJ/mol",32,28)
gap(24);blocks.append(('rule',None,None));gap(26)
text('说明',42,12)
text('过长结构换行时，行末和行首的横线接续同一条键，不表示断键。',30,16)
text('图中的 A/F/p 来自保留完整连接关系的结构数据。冻结区按连通分量分组，完整分子的连通性不由活动区单独判断。',30,16)
text('现有 9 条模型路径已逐步嵌入一致的长链邻域，保留原子身份并核对价态、边界、吸光事件和键能值；这不是新一轮无限网络搜索。',30,16)
text('未展开的更远延伸若成为必要输入，程序返回“窗口不足”，不把它当作不可反应。',30,18)
height=110+sum(v if k=='gap' else s+16 if k=='text' else v.height+6 if k=='math' else 2 for k,v,s in blocks)
out=Image.new('RGB',(WIDTH,height),'white');draw=ImageDraw.Draw(out);y=55;section_positions=[]
for kind,value,size in blocks:
    if kind=='gap':y+=value
    elif kind=='text':
        if size==48:section_positions.append(y)
        draw_text(draw,(MARGIN,y),value,size);y+=size+16
    elif kind=='math':out.paste(value,((WIDTH-value.width)//2,y));y+=value.height+6
    else:draw.line((MARGIN,y,WIDTH-MARGIN,y),fill='black',width=2);y+=2
assert y<height
out.save(B/'pe_pp_region_mobile.png',optimize=True);out.save(B/'pe_pp_paths_mobile.png',optimize=True)
out.crop((0,0,WIDTH,min(height,2600))).save(B/'pe_pp_region_preview.png')
(B/'region_figure_layout.json').write_text(json.dumps({'size':out.size,'sections_y':section_positions,
    'source_sha256':hashlib.sha256((B/'pe_pp_region_paths.json').read_bytes()).hexdigest(),
    'routes_drawn':len(data['routes']),'steps_drawn':sum(len(r['steps']) for r in data['routes'])}),encoding='utf-8')
print('Saved',out.size,'pe_pp_region_mobile.png')
