"""Editable publication figures and traceable, unexecuted handoff packages."""
import csv,io,json,time,zipfile,html,re,base64
from pathlib import Path
from .common import digest,read,load_result,rows,KERNEL
from .presentation import view

LABELS={
 'zh':{'title':'反应机理候选','step':'步骤','representation':'表示展开','reactants':'反应物','products':'产物','released':'游离产物','pending':'待定','energy':'不显示能量数值','photons':'吸光次数','history':'搜索历程','network':'混合物状态与事件','missing':'未记录时间轨迹','source':'来源','conditions':'任务条件','stop':'停止原因','verify':'回放检查'},
 'en':{'title':'Reaction mechanism candidates','step':'Step','representation':'Representation change','reactants':'Reactants','products':'Products','released':'Released products','pending':'Pending','energy':'Energy numbers are not shown','photons':'Photons','history':'Search history','network':'Mixture states and events','missing':'Time history not recorded','source':'Source','conditions':'Task conditions','stop':'Stop reason','verify':'Replay verification'}}

def text(x,y,value,size=18,color='#243634'):
 original=str(value);value=original.replace('⋯','···')
 sub=str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789');sup=str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻','0123456789+−')
 parts=[]
 for part in re.split(r'([₀₁₂₃₄₅₆₇₈₉]+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+)',value):
  if not part:continue
  if part[0] in '₀₁₂₃₄₅₆₇₈₉':parts.append('<tspan baseline-shift="sub" font-size="70%">'+html.escape(part.translate(sub))+'</tspan>')
  elif part[0] in '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻':parts.append('<tspan baseline-shift="super" font-size="70%">'+html.escape(part.translate(sup))+'</tspan>')
  else:parts.append(html.escape(part))
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" aria-label="{html.escape(original,quote=True)}">'+''.join(parts)+'</text>'

def embedded_font():
 p=Path(__file__).parent/'static'/'fonts'/'NotoSansSC-subset.woff2'
 if not p.exists():return ''
 return '@font-face{font-family:Research;src:url(data:font/woff2;base64,'+base64.b64encode(p.read_bytes()).decode()+') format("woff2");}'

INK,ACCENT,MUTED,PAPER='#161616','#1c1c1c','#8a8a8a','#f3f3f4'

def display_formula(value):
 """Show isolated dioxygen as O=O. Stored chemistry is left unchanged."""
 text=str(value).strip()
 if text in ('[O][O]','O=O','O2','O₂'):return 'O=O'
 return str(value)

def export_identity(meta, archive, job):
 """Polymer or task name, plus the task's calendar date, for figure headers."""
 task=str((archive or {}).get('title') or (meta or {}).get('title') or '').strip()
 material=(job or {}).get('polymer') or (job or {}).get('polymer_definition') or {}
 polymer=str(material.get('id') or material.get('name') or '').strip() if isinstance(material, dict) else ''
 if polymer and task and polymer.casefold() not in task.casefold():label=f'{polymer} · {task}'
 else:label=task or polymer
 if len(label)>96:label=label[:93].rstrip()+'…'
 created=(meta or {}).get('created')
 date=time.strftime('%Y-%m-%d', time.localtime(created)) if isinstance(created,(int,float)) and created>0 else ''
 return label, date

def _caption(settings):
 settings=settings or {}
 parts=[str(settings.get('document_title') or '').strip(), str(settings.get('document_date') or '').strip()]
 return ' · '.join(part for part in parts if part)

def _banner(primary, secondary='', width=None):
 rows=[primary]
 if secondary:rows.append(secondary)
 height=28+len(rows)*26
 span=f'{width:.2f}' if width else '100%'
 body=f'<rect class="figure-banner" width="{span}" height="{height}" fill="{PAPER}"/><rect width="5" height="{height}" fill="{ACCENT}"/>'
 body+=text(28,26,'PAGenT',12,MUTED)
 y=52
 for i,row in enumerate(rows):
  body+=text(28,y,row,20 if i==0 else 13,INK if i==0 else MUTED)
  y+=24 if i==0 else 20
 return body, height+12

def _mm(value):
 text=f'{value:.3f}'.rstrip('0').rstrip('.')
 return text or '0'

def canvas(body,w=1200,h=800,width_mm=180,title='',embed=True,fill='white'):
 style=(embedded_font() if embed else '')+'text{font-family:Research,"Noto Sans CJK SC",sans-serif}svg{shape-rendering:geometricPrecision;text-rendering:geometricPrecision}'
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{_mm(width_mm)}mm" height="{_mm(width_mm*h/w)}mm" viewBox="0 0 {w:.2f} {h:.2f}"><title>{html.escape(title)}</title><style>{style}</style><rect width="{w:.2f}" height="{h:.2f}" fill="{fill}"/>{body}</svg>'

def inner(svg):
 body=re.sub(r'^.*?<svg[^>]*>','',svg,flags=re.S).rsplit('</svg>',1)[0]
 return re.sub(r'<style>[^<]*@font-face.*?</style>','',body,flags=re.S)

def _event_kind(step):
 if step.get('kind')=='oxygen_reservoir_supply' or step.get('raw_event',{}).get('event_kind')=='oxygen_reservoir_supply':return 'supply'
 return 'reaction' if step['physical'] else 'representation'

def _event_heading(step,language):
 l=LABELS[language];zh=language=='zh';kind=_event_kind(step)
 title=step.get('title',{}).get(language,step['rule'].split('.')[-1].replace('_',' '))
 if kind=='supply':
  return ('外部氧气供给' if zh else 'External oxygen supply','从外部储库加入氧分子，不计入化学反应步骤。' if zh else 'Dioxygen enters from an external reservoir. This is not a chemical step.',('', '加入体系' if zh else 'Added to system'))
 if kind=='representation':
  return (l['representation']+' · '+title,'表示发生变化，不计入化学反应步骤。' if zh else 'The representation changes, not the chemistry.',('展开前','展开后') if zh else ('Before expansion','After expansion'))
 note=''
 label=step.get('provenance_label')
 if label:
  note=label if language=='en' else label+'（用户断言，未经文献核验）'
 elif step.get('added_kind')=='literature':
  note='Added literature rule' if language=='en' else '新增文献规则'
 return (f"{l['step']} {step.get('chemical_index') or step['index']+1} · {title}",note,(l['reactants'],l['products']))

def _drawing_size(d,bond=31):
 # Both sides use one bond-scale. Fallback preserves older stored drawings.
 try:current=float(d.get('bond_px') or 25)
 except (TypeError,ValueError):current=25
 if not 0<current<1000:current=25
 factor=bond/current
 return (float(d.get('natural_width') or 680)*factor,float(d.get('natural_height') or 235)*factor)

def _ordered(drawings):
 return sorted(drawings,key=lambda d:not d.get('continuation'))

def _light(step):
 count=step.get('photons',0)
 return (str(count) if count>1 else '')+'hν' if count else ''

def _advance(char):
 return 1 if ord(char)>255 else .58

def _line_units(value):
 return sum(_advance(char) for char in value)

def step_svg(step,language='zh',settings=None,canvas_width=None):
 """Draw one step. The canvas is the content width plus the usual side margin.

 A wider canvas_width, used when several steps share one pathway figure, keeps
 this step's card and accent rule the full width of that figure.
 """
 settings=settings or {};width=settings.get('width_mm',180);kind=_event_kind(step)
 fontsize=settings.get('font_size',9)*1200/(width*72/25.4)
 offset=settings.get('label_offset',0);heading,note,roles=_event_heading(step,language)
 margin=32;arrow_gap=136
 sides=tuple(_ordered(drawings) for drawings in (step['reactants'],step['products']))
 vertical=width==85
 groups=(sides[1],) if kind=='supply' else sides
 capacity=1136 if vertical or kind=='supply' else 500
 gap=28; max_height=180 if not vertical else 235
 raw=[[_drawing_size(d,48 if vertical else 37) for d in g] for g in groups]
 scale=min([1]+[(capacity-min(gap*max(0,len(row)-1),capacity*.32))/sum(w for w,h in row) for row in raw if row]+[max_height/h for row in raw for w,h in row])
 def group_width(sizes):
  if len(sizes)<2:return sum(w*scale for w,h in sizes)
  gap_size=min(gap,capacity*.32/(len(sizes)-1))
  return sum(w*scale for w,h in sizes)+gap_size*(len(sizes)-1)
 spans=[group_width(sizes) for sizes in raw]
 if vertical or kind=='supply':
  mol_fitted=max(spans+[0])+2*margin
  centers=[mol_fitted/2 for _ in spans]
 else:
  left=spans[0] if spans else 0;right=spans[1] if len(spans)>1 else 0
  mol_fitted=margin+left+arrow_gap+right+margin
  centers=[margin+left/2, mol_fitted-margin-right/2]
 width_px=max(mol_fitted, float(canvas_width or 0))
 available=max(width_px-2*margin, 1)
 lines=[];line='';units=0
 for char in heading:
  advance=_advance(char)
  if units+advance>available/fontsize and line:lines.append(line);line='';units=0
  line+=char;units+=advance
 if line:lines.append(line)
 text_span=max([_line_units(line)*fontsize for line in lines]+([_line_units(note)*fontsize*.78] if note else [0]))
 width_px=max(width_px, text_span+2*margin)
 shift=(width_px-mol_fitted)/2
 centers=[center+shift for center in centers]
 y=max(fontsize+5,35+offset,fontsize+12+offset)
 body=f'<rect class="figure-step" width="{width_px:.2f}" height="4" fill="{ACCENT}"/>'+''.join(text(margin,y+i*fontsize*1.25,line,fontsize,ACCENT) for i,line in enumerate(lines))
 y+=len(lines)*fontsize*1.25
 if note:body+=text(margin,y,note,fontsize*.78,MUTED);y+=fontsize*1.2
 def row(drawings,sizes,center,top):
  gap_size=min(gap,capacity*.32/max(1,len(sizes)-1))
  sizes=[(w*scale,h*scale) for w,h in sizes]
  width_total=sum(w for w,h in sizes)+gap_size*max(0,len(sizes)-1)
  height=max((h for w,h in sizes),default=36);x=center-width_total/2;content=''
  has_state=False
  for i,(d,(w,h)) in enumerate(zip(drawings,sizes)):
   yy=top+(height-h)/2
   content+=f'<svg x="{x:.2f}" y="{yy:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{d.get("view_box","0 0 680 235")}">{inner(d["svg"])}</svg>'
   label=(d.get('electronic_label') or {}).get(language)
   if label:content+=text(x,top+height+fontsize*.72,label,fontsize*.72,MUTED);has_state=True
   x+=w
   if i+1<len(sizes):
    content+=f'<text x="{x+gap_size/2:.2f}" y="{top+height/2+fontsize*.3:.2f}" text-anchor="middle" font-size="{min(fontsize,gap_size):.2f}" fill="{MUTED}">+</text>'
    x+=gap_size
  return content,height+(fontsize if has_state else 0)
 if vertical or kind=='supply':
  for j,group in enumerate(groups):
   label=roles[1] if kind=='supply' else roles[j]
   body+=text(margin,y,label,fontsize*.82,MUTED);y+=fontsize*.5
   part,h=row(group,raw[j],centers[j],y);body+=part;y+=h+fontsize*.85
   if j==0 and kind=='reaction':
    body+=f'<path class="reaction-direction" d="M{centers[0]:.2f} {y-4:.2f} v32 m-8 -8 l8 8 l8 -8" fill="none" stroke="{ACCENT}" stroke-width="2.25"/>'
    if _light(step):body+=text(centers[0]+17,y+17,_light(step),fontsize*.72)
    y+=46
   elif j==0 and kind=='representation':y+=18
 else:
  edges=[centers[i]-(spans[i]/2 if i<len(spans) else 0) for i in range(len(roles))]
  for x,label in zip(edges,roles):body+=text(x,y,label,fontsize*.82,MUTED)
  top=y+fontsize*.4;h=max([36]+[hh*scale for g in raw for w,hh in g])
  for center,group,sizes in zip(centers,groups,raw):
   local_height=max((hh*scale for _,hh in sizes),default=36)
   part,end=row(group,sizes,center,top+(h-local_height)/2);body+=part;h_caption=end-local_height
   y=max(y,top+(h+local_height)/2+h_caption)
  if kind=='reaction' and len(centers)==2:
   mid=top+h/2;mid_x=(centers[0]+spans[0]/2+centers[1]-spans[1]/2)/2
   body+=f'<path class="reaction-direction" d="M{mid_x-33:.2f} {mid:.2f} H{mid_x+33:.2f} m-10 -7 l10 7 l-10 7" fill="none" stroke="{ACCENT}" stroke-width="2.25"/>'
   if _light(step):body+=f'<text x="{mid_x:.2f}" y="{mid-14:.2f}" text-anchor="middle" font-size="{fontsize*.72}">{_light(step)}</text>'
 height=max(120,y+28)
 # Same user-unit scale as the former 1200-wide column, so a tighter canvas is narrower on the page.
 return canvas(body,w=width_px,h=height,width_mm=width*width_px/1200,title=heading,embed=settings.get('embed_font',True))

def _report_step(step,language,extra=''):
 kind=_event_kind(step);heading,note,roles=_event_heading(step,language)
 def side(drawings,label):
  members=[]
  for i,d in enumerate(_ordered(drawings)):
   w,_=_drawing_size(d,30)
   caption=(d.get('electronic_label') or {}).get(language)
   plus='<span class="report-plus" aria-hidden="true">+</span>' if i else ''
   members.append(f'<div class="report-species" style="--molecule-width:{w:.1f}px">{plus}<figure>{d["svg"]}'+
     (f'<figcaption>{html.escape(caption)}</figcaption>' if caption else '')+'</figure></div>')
  return f'<div class="report-side"><h4>{html.escape(label)}</h4><div class="report-mixture">'+(
   ''.join(members) if members else '—')+'</div></div>'
 after=side(step['products'],roles[1]);before=side(step['reactants'],roles[0]) if kind!='supply' else ''
 direction=(f'<div class="report-direction"><span aria-hidden="true">→</span><small>{_light(step)}</small></div>' if kind=='reaction' else '')
 return (f'<section class="report-step report-{kind}"><h3>{html.escape(heading)}</h3>'+
  (f'<p class="event-note">{html.escape(note)}</p>' if note else '')+
  f'<div class="report-diagram">{before}{direction}{after}</div>{extra}</section>')

REPORT_CSS='''*{box-sizing:border-box}body{max-width:1120px;margin:26px auto;padding:0 20px;background:#f8faf7;color:#22362d;font:16px/1.55 Research,"Noto Sans CJK SC",sans-serif}article+article{border-top:2px solid #bdcec1;margin-top:3rem;padding-top:1.5rem}h1,h2,h3,h4{line-height:1.3}h1{margin:.65em 0 .45em}h2{margin:1.2em 0 .55em}.note,.model-summary{padding:.85rem 1rem;border-radius:10px;background:#edf3eb}table{border-collapse:collapse;width:100%;table-layout:fixed}td,th{padding:6px 10px;border:1px solid #d7e2d8;text-align:left;overflow-wrap:anywhere}th{width:33%;background:#edf3eb}.report-step{margin:.75rem 0;padding:.75rem .9rem;border:1px solid #dbe6db;background:white;border-radius:10px;break-inside:avoid}.report-step h3{margin:0 0 .4rem;font-size:1rem}.event-note{margin:.25rem 0 .55rem;color:#4a685b;font-size:.9rem}.report-supply,.report-representation{background:#f3f7f3}.report-diagram{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:.55rem 1rem}.report-representation .report-diagram{grid-template-columns:repeat(2,minmax(0,1fr))}.report-supply .report-diagram{grid-template-columns:minmax(0,1fr)}.report-side{min-width:0;display:flex;flex-direction:column}.report-side{max-width:48%}.report-side h4{margin:0 0 .35rem;color:#1b3126;font-size:.95rem;font-weight:650}.report-mixture{display:flex;align-items:center;justify-content:center;gap:.25rem .5rem;flex:1;flex-wrap:wrap;min-width:0}.report-species{display:flex;align-items:center;gap:.4rem;max-width:100%;min-width:0}.report-mixture figure{margin:0;width:var(--molecule-width);max-width:100%;min-width:0}.report-mixture svg{display:block;width:100%;height:auto}.report-mixture figcaption{text-align:center;font-size:.77rem;color:#4a685b}.report-plus,.report-direction{color:#33564b;text-align:center;font-size:1.5rem}.report-direction{display:flex;align-items:center;justify-content:center;flex-direction:column;line-height:1}.report-direction small{font-size:.8rem;margin-top:.25rem}.report-direction small:empty{display:none}.model-summary{margin:1rem 0}.summary-text,pre{white-space:pre-wrap;overflow-wrap:anywhere}details{margin:.5rem 0;color:#426450}details>summary{cursor:pointer;font-size:.85rem}.equation{padding:0 .4rem}.equation pre{margin:.4rem 0;font-size:.9rem}
@media(max-width:620px){body{margin:12px auto;padding:0 12px;font-size:15px}h1{font-size:1.35rem}.report-step{padding:.65rem .7rem}.report-diagram,.report-representation .report-diagram{flex-direction:column;align-items:stretch;gap:.2rem}.report-side{max-width:none}.report-mixture{row-gap:.1rem}.report-mixture figure{width:calc(var(--molecule-width) * .84)}.report-direction{flex-direction:row;gap:.45rem}.report-direction span{transform:rotate(90deg)}.report-direction small{margin:0}.report-representation .report-side+.report-side{border-top:1px solid #dbe6db;padding-top:.3rem}.report-direction+.report-side{margin-top:.2rem}th{width:37%}td,th{padding:5px 7px}}
@media print{body{max-width:none;background:white;margin:0;padding:0;font-size:10pt}button,.raw{display:none}article+article{break-before:page}.report-step{border-radius:0;margin:.45rem 0}.report-diagram{grid-template-columns:minmax(0,1fr) 38px minmax(0,1fr)}.report-representation .report-diagram{grid-template-columns:repeat(2,minmax(0,1fr))}.report-direction span{transform:none}.report-mixture figure{max-width:100%}.report-mixture svg{max-height:43mm}h2,h3{break-after:avoid}@page{size:A4;margin:12mm}}'''


def _report_classes(settings):
 horizontal=settings.get('orientation')=='horizontal'
 return ('report-horizontal' if horizontal else 'report-vertical')+(' report-narrow' if settings.get('width_mm')==85 else '')

def _paper(settings):
 return '@page{size:A4 landscape;margin:12mm}' if settings.get('orientation')=='horizontal' else ''

REPORT_CSS += """
:root{--ink:#161616;--muted:#8a8a8a;--paper:#ffffff;--sidebar:#f3f3f4;--pill:#ececed;--bubble:#f3f3f4;--accent:#1c1c1c;--radius-sm:10px;--radius-md:16px;--radius-lg:22px}
.report-path{display:grid;grid-template-columns:minmax(0,1fr)}
.report-narrow .report-diagram{grid-template-columns:minmax(0,1fr)}
.report-narrow .report-direction{flex-direction:row;gap:.4rem}
.report-narrow .report-direction span{transform:rotate(90deg)}
@media(min-width:800px){.report-horizontal .report-path{grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}.report-horizontal .report-path .report-step{margin:0}.report-horizontal .report-diagram{flex-direction:column;align-items:stretch}.report-horizontal .report-direction{flex-direction:row;gap:.4rem}.report-horizontal .report-direction span{transform:rotate(90deg)}}
@media print{.report-horizontal .report-path{grid-template-columns:repeat(2,minmax(0,1fr));gap:4mm}.report-horizontal .report-diagram{flex-direction:column;align-items:stretch}.report-horizontal .report-direction span{transform:rotate(90deg)}.report-narrow .report-side+.report-side{padding-top:2mm}}
body{max-width:980px;margin:40px auto;padding:0 28px 48px;background:var(--paper);color:var(--ink);font-family:ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Research,"PingFang SC","Noto Sans SC",sans-serif;font-size:15px;line-height:1.55}
button{border:0;background:var(--accent);color:#fff;border-radius:var(--radius-sm);padding:8px 14px;font:inherit;cursor:pointer}
h1{font-weight:560;letter-spacing:-.4px;color:var(--ink)}
h2{font-size:1.15rem;font-weight:560;color:var(--ink)}
.report-banner{margin:8px 0 22px;padding:22px 26px 18px;background:var(--bubble);border:0;border-radius:var(--radius-md)}
.report-kicker{margin:0 0 6px;font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted)}
.report-banner h1{margin:0;font-size:26px;line-height:1.25}
.report-meta,.report-lede{margin:8px 0 0;color:var(--muted);font-size:13px}
.note,.model-summary{background:var(--bubble);border:0;border-radius:var(--radius-md)}
table{background:var(--paper);border-radius:var(--radius-sm);overflow:hidden}
th{background:var(--bubble);color:var(--ink);font-weight:560}
td,th{border-color:var(--pill);padding:8px 12px}
.report-step{margin:14px 0;padding:18px 20px 16px;border:0;border-radius:var(--radius-md);background:var(--bubble);box-shadow:none}
.report-step h3{color:var(--ink);font-size:1.05rem;font-weight:560;letter-spacing:-.2px}
.report-side h4{color:var(--muted);font-size:.78rem;letter-spacing:.04em;text-transform:uppercase}
.report-plus,.report-direction{color:var(--ink)}
.event-note,.report-mixture figcaption,details{color:var(--muted)}
.report-supply,.report-representation{background:var(--pill)}
article+article{border-top:1px solid var(--pill)}
@media(max-width:620px){.report-representation .report-side+.report-side{border-top:1px solid var(--pill)}}
@media print{body{background:#fff;color:var(--ink)}.report-step,.report-banner,.note,.model-summary{background:#fff;border:1px solid var(--pill);box-shadow:none}}
"""


def _svg_box(svg):
 match=re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
 return float(match[1]), float(match[2])

def path_svg(path,language='zh',settings=None):
 settings=settings or {};horizontal=settings.get('orientation')=='horizontal'
 column=settings.get('width_mm',180)
 drawn=[step_svg(step,language,settings) for step in path['steps']]
 boxes=[_svg_box(svg) for svg in drawn]
 if horizontal:
  gap=24
  w=sum(box[0] for box in boxes)+gap*max(0,len(boxes)-1)
  # The previous horizontal canvas was one 1200-wide slot per step, plus the 24-unit gutter.
  reference=max(1200, len(boxes)*1224-24) if boxes else 1200
 else:
  w=max((box[0] for box in boxes), default=1200)
  reference=1200
  drawn=[step_svg(step,language,settings,canvas_width=w) for step in path['steps']]
  boxes=[_svg_box(svg) for svg in drawn]
  shared=max((box[0] for box in boxes), default=w)
  if shared>w+.01:
   w=shared
   drawn=[step_svg(step,language,settings,canvas_width=w) for step in path['steps']]
   boxes=[_svg_box(svg) for svg in drawn]
  w=max((box[0] for box in boxes), default=w)
 heading=f"{LABELS[language]['title']} · {path['rank']:02d}"
 banner,top=_banner(heading,_caption(settings),width=w)
 parts=[];x=0;y=top+8
 for svg,(width,height) in zip(drawn,boxes):
  parts.append(f'<svg x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" viewBox="0 0 {width:.2f} {height:.2f}">{inner(svg)}</svg>')
  if horizontal:x+=width+gap
  else:y+=height+18
 h=(max((box[1] for box in boxes), default=100)+top+36) if horizontal else y+12
 if horizontal and boxes:w=max(w, x-gap)
 if w<=0:w=1200
 identity={'path_id':path['id'],'event_ids':[step['event_id'] for step in path['steps']]}
 metadata='<metadata id="pagent-path">'+html.escape(json.dumps(identity,ensure_ascii=False))+'</metadata>'
 return canvas(metadata+banner+''.join(parts),w=w,h=h,width_mm=column*w/reference,title=heading,fill=PAPER)

def history_svg(trace,language='zh',settings=None,history=()):
 points=[t for t in trace if t.get('kind')=='progress'];l=LABELS[language];settings=settings or {}
 banner,shift=_banner(l['history'],_caption(settings))
 body=''
 if not points:
  layers=[r for r in history if 'candidate_states' in r and 'expanded' in r]
  if not layers:return canvas(banner+f'<g transform="translate(0,{shift})">'+body+text(35,48,l['missing'],16,MUTED)+'</g>',h=220+shift,width_mm=settings.get('width_mm',180),title=l['history'],fill=PAPER)
  maximum=max(1,max(r['candidate_states'] for r in layers));xmax=max(1,max(r['expanded'] for r in layers))
  body+=text(35,83,l['missing']+' · x = expanded states; y = candidate states',16)
  coords=' '.join(f"{90+r['expanded']/xmax*1000:.2f},{430-r['candidate_states']/maximum*300:.2f}" for r in layers)
  body+=f'<path d="M90 110 V430 H1130" fill="none" stroke="#71807b"/><polyline data-series="saved_layer_candidates" points="{coords}" stroke="#275e55" fill="none" stroke-width="2"/>'
  for r in layers:body+=text(90+r['expanded']/xmax*1000,460,f"{r['expanded']} / {r['candidate_states']}",13)
  return canvas(banner+f'<g transform="translate(0,{shift})">{body}</g>',h=510+shift,width_mm=settings.get('width_mm',180),title=l['history'],fill=PAPER)
 origin=min(r['time'] for r in trace if r.get('time') is not None)
 elapsed=lambda r:max(0,r['time']-origin)
 xmax=max(1,max(elapsed(r) for r in trace if r.get('time') is not None));ymax=max(1,max(t['expanded'] for t in points));pmax=max(1,max(t['candidate_paths'] for t in points))
 body+='<path d="M90 115 V430 H1090 V115" fill="none" stroke="#8aa094"/>'
 for i in range(6):
  x=90+i*200;y=430-i*60
  body+=f'<path d="M{x} 430 v5 M90 {y} H1090" stroke="#e6ebe4" fill="none"/>'+text(x-8,454,f'{xmax*i/5:.0f}',13,MUTED)+text(45,y+4,f'{ymax*i/5:.1f}',12,MUTED)+text(1100,y+4,f'{pmax*i/5:.1f}',12,MUTED)
 for key,maximum,color,dash in [('expanded',ymax,ACCENT,''),('candidate_paths',pmax,'#9a7b45','6 4')]:
  coords=[];previous=None
  for point in points:
   x=90+elapsed(point)/xmax*1000;y=430-point[key]/maximum*300
   if previous is not None:coords.append(f'{x:.2f},{previous:.2f}')
   coords.append(f'{x:.2f},{y:.2f}');previous=y
   body+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2" fill="{color}"/>'
  coords=' '.join(coords)
  body+=f'<polyline data-series="{key}" points="{coords}" stroke="{color}" stroke-dasharray="{dash}" fill="none" stroke-width="2"/>'
  label=('已展开状态（左轴）' if key=='expanded' else '候选路径（右轴）') if language=='zh' else ('Expanded states (left axis)' if key=='expanded' else 'Candidate paths (right axis)')
  body+=text(110,76 if key=='expanded' else 101,label,16,color)
 events=[r for r in trace if r['kind']!='progress' and r.get('time') is not None]
 for i,event in enumerate(events):
  x=90+elapsed(event)/xmax*1000;label=event['kind'];label={'prepare':'解析','task_ready':'搜索','search':'搜索','resume':'续搜','paused':'暂停','generation_reviewed':'完成'}.get(label,label) if language=='zh' else label
  body+=f'<path d="M{x:.2f} 125 V430" stroke="#c5d0c6" stroke-dasharray="3 5"/>'+text(min(1060,x),485+(i%3)*18,label,11,MUTED)
 body+=text(90,560,'任务墙钟时间 / s · 实际采样' if language=='zh' else 'Task wall time / s · recorded samples',15,MUTED)
 return canvas(banner+f'<g transform="translate(0,{shift})">{body}</g>',h=595+shift,width_mm=settings.get('width_mm',180),title=l['history'],fill=PAPER)

def network_svg(graph,language='zh',settings=None):
 settings=settings or {};family=settings.get('family');phase=settings.get('phase');limit=settings.get('network_limit',24)
 links=[t for t in graph['links'] if (not family or t['family']==family)]
 eligible={t[k] for t in links for k in ('source','target')} if family else None
 chosen=[n for n in graph['nodes'] if (eligible is None or n['id'] in eligible) and (not phase or n['phase']==phase) and n['depth']<=settings.get('max_depth',100)]
 selected={n['id'] for n in chosen if n['selected']};neighbors={t[k] for t in links if t['source'] in selected or t['target'] in selected for k in ('source','target')}
 ordered=sorted(chosen,key=lambda n:(not n['selected'],n['id'] not in neighbors,n['depth'],n['id']))[:limit]
 layers={};positions={}
 for n in sorted(ordered,key=lambda n:n['depth']):
  row=layers.get(n['depth'],0);layers[n['depth']]=row+1;positions[n['id']]=(75+n['depth']*225,110+row*68)
 w=max([x for x,y in positions.values()]+[1000])+100;h=max([y for x,y in positions.values()]+[200])+95
 banner,shift=_banner(LABELS[language]['network'],_caption(settings))
 body=''
 for link in links:
  if link['source'] not in positions or link['target'] not in positions:continue
  x,y=positions[link['source']];a,b=positions[link['target']];color=ACCENT if link['selected'] else '#d5ddd6'
  body+=f'<path data-event="{link["event"]}" d="M{x} {y} L{a} {b}" stroke="{color}" fill="none" stroke-width="{2 if link["selected"] else 1}"/>'
  mx,my=(x+a)/2,(y+b)/2
  body+=f'<rect x="{mx-3}" y="{my-3}" width="6" height="6" fill="{color}"><title>{html.escape(link["rule"])} | {link["event"]}</title></rect>'
 for node in ordered:
  x,y=positions[node['id']];body+=f'<circle data-mixture="{node["id"]}" cx="{x}" cy="{y}" r="7" fill="{ACCENT if node["selected"] else "#d5ddd6"}"><title>{html.escape(node["id"])}</title></circle>'+text(x-15,y+25,node['id'][:6],11,MUTED)
 body+=text(35,h-20,f'{len(ordered)} / {len(graph["nodes"])} mixtures · event squares · depth →',13,MUTED)
 return canvas(banner+f'<g transform="translate(0,{shift})">{body}</g>',w=w,h=h+shift,width_mm=settings.get('width_mm',180),title=LABELS[language]['network'],fill=PAPER)

def energy_svg(path,language='zh',settings=None):
 note='不显示键能或反应焓数值。' if language!='en' else 'Bond-energy and reaction-enthalpy numbers are not shown.'
 return canvas(text(40,80,note,18,MUTED),w=900,h=160,width_mm=(settings or {}).get('width_mm',180),fill=PAPER)

def selector_label(value,language='zh'):
 if isinstance(value,str):return value
 pattern=value.get('smiles') or value.get('smarts') or '—'
 scope=value.get('scope','fragment' if value.get('smarts') else 'molecule')
 labels={'molecule':('独立游离分子','Separate molecule'),'polymer_fragment':('仍连接高分子的片段','Polymer-connected fragment'),'fragment':('任意组分中的局部结构','Local motif in any component')}
 return pattern+' · '+labels.get(scope,('范围待核验','Scope pending'))[0 if language=='zh' else 1]

def _report_header(title, settings, lede=''):
 meta=html.escape(_caption(settings))
 return (f'<header class="report-banner"><p class="report-kicker">PAGenT</p><h1>{html.escape(title)}</h1>'
         +(f'<p class="report-meta">{meta}</p>' if meta else '')
         +(f'<p class="report-lede">{html.escape(lede)}</p>' if lede else '')+'</header>')

def report(v,verification,language,settings,*,fragment=False):
 l=LABELS[language];job=v['job'];zh=language=='zh';conditions=job.get('conditions',{});limits=job.get('search',{})
 target=job.get('target',{});reagents=job.get('reactants',[]);constraints=job.get('constraints',{})
 material=job.get('polymer_definition',job.get('polymer')) or {}
 fields=[(('目标产物' if zh else 'Target product'),target.get('smiles') or target.get('smarts') or (('无目标网络展开' if zh else 'Untargeted network expansion') if job.get('mode')=='network' else ('目标条件见任务数据' if zh else 'See task data for the target condition'))),
         (('结构范围' if zh else 'Target scope'),('网络探索' if zh else 'Network exploration') if job.get('mode')=='network' else ('游离分子' if zh else 'Released molecule') if target.get('scope')=='molecule' else ('任意组分中的局部结构' if zh else 'Local motif in any component') if target.get('scope')=='fragment' else ('高分子局部结构' if zh else 'Polymer motif')),
         (('热反应' if zh else 'Thermal reactions'),('允许' if zh else 'Allowed') if conditions.get('allow_thermal') else ('不启用' if zh else 'Disabled')),
         (('光照条件' if zh else 'Illumination'),('光照' if zh else 'Light') if conditions.get('max_photons',0)!=0 else ('无光' if zh else 'Dark')),
         (('离子过程' if zh else 'Ionic processes'),('受限离子通道' if zh else 'Restricted ionic channels') if conditions.get('enable_ionic') else ('不启用' if zh else 'Disabled')),
         (('氧气来源' if zh else 'Oxygen source'),('外部氧气储库' if zh else 'External dioxygen reservoir') if conditions.get('oxygen_reservoir') else ('无外部氧气供给' if zh else 'No external oxygen supply')),
         (('显式试剂' if zh else 'Explicit reagents'),' ; '.join((display_formula(r.get('smiles',''))+' × '+str(r.get('count',1))) if isinstance(r,dict) else display_formula(r)+' × 1' for r in reagents) or ('无额外试剂' if zh else 'No additional reagents')),
         (('重复结构' if zh else 'Repeat structure'),material.get('repeat_smiles') or ('真实续链上下文，见结构数据' if zh else 'Real continuation context; see structure data')),
         (('搜索深度' if zh else 'Search depth'),limits.get('depth','—')),
         (('状态展开上限' if zh else 'State expansion limit'),limits.get('budget','—')),
         (('本轮时间限制' if zh else 'Time limit'),str(limits['time_budget_seconds'])+' s' if limits.get('time_budget_seconds') is not None else ('不设置' if zh else 'Disabled')),
         (('必经条件的位置' if zh else 'Intermediate requirement location'),('体系中曾出现' if zh else 'Appeared anywhere in the system') if constraints.get('scope')=='appearance' else ('位于目标生成依赖链上' if zh else 'On the target dependency chain')),
         (('无序必经结构' if zh else 'Unordered required structures'),' ; '.join(selector_label(x,language) for x in constraints.get('via',[])) or ('无' if zh else 'None')),
         (('有序必经结构' if zh else 'Ordered required structures'),' → '.join(selector_label(x,language) for x in constraints.get('ordered',[])) or ('无' if zh else 'None'))]
 assumptions=[item.strip() for item in (job.get('assumptions') or []) if isinstance(item,str) and item.strip()]
 if assumptions:fields.append((('假定条件' if zh else 'Assumed conditions'),('；' if zh else '; ').join(assumptions)))
 reasons={'path_limit':('达到请求路径数','Requested path count reached'),'depth_limit':('达到搜索深度','Depth limit reached'),'wall_time_budget':('达到时间限制','Time limit reached'),'expansion_budget':('达到状态展开上限','Expansion limit reached'),'frontier_exhausted':('可用前沿已耗尽','Frontier exhausted'),'bounded_frontier_exhausted':('当前前沿已耗尽，仍保存部分分支','Current frontier exhausted; some branches remain saved'),'user_stopped':('用户停止并保存','Stopped and saved by user')}
 stop=reasons.get(v['stop_reason'],('已结束，详见运行记录','Ended; see run record'))[0 if zh else 1]
 status={'passed':('通过','Passed'),'historical_version':('历史版本，当前格式待核验','Historical version; current-format verification pending'),'pending':('待核验','Pending')}.get(verification.get('status','pending'),('未通过或待处理','Failed or needs attention'))[0 if zh else 1]
 chemical_fields={
  ('目标产物' if zh else 'Target product'):bool(target.get('smiles') or target.get('smarts')),
  ('显式试剂' if zh else 'Explicit reagents'):bool(reagents),
  ('重复结构' if zh else 'Repeat structure'):bool(material.get('repeat_smiles')),
  ('无序必经结构' if zh else 'Unordered required structures'):bool(constraints.get('via')),
  ('有序必经结构' if zh else 'Ordered required structures'):bool(constraints.get('ordered'))}
 caption=_caption(settings)
 md=[f'# PAGenT · {l["title"]}']
 if caption:md.append(caption)
 md.append(f'## {l["conditions"]}')
 for label,value in fields:
  rendered='`'+str(value)+'`' if chemical_fields.get(label) else str(value)
  md.append(f'- **{label}**：{rendered}')
 md.extend([f'{l["stop"]}：{stop}',f'{l["verify"]}：{status}'])
 figures=[]
 for path in v['paths']:
  md.append(f'## {l["title"]} {path["rank"]}')
  figures.append(f'<h2>{("路径" if zh else "Pathway")} {path["rank"]}</h2><div class="report-path">')
  for step in path['steps']:
   heading,note,_=_event_heading(step,language)
   md.append(f'### {heading}')
   if note:md.append(note)
   if _light(step):md.append(f'{l["photons"]}：{step["photons"]}')
   if step.get('equation'):
    eq=step['equation'];md.extend([eq['description'][language],'$$\n'+eq['latex']+'\n$$',eq['legend'][language]])
   md.extend(['<details><summary>'+('技术记录' if zh else 'Technical record')+'</summary>','', '```json',json.dumps({'event':step['event_id'],'rule':step['rule'],'edits':step['edits'],'evidence':step['evidence'],'inventory':step['inventory']},ensure_ascii=False,indent=2),'```','</details>'])
   eq=step.get('equation')
   written=''
   if fragment and eq:
    written='<details class="equation"><summary>'+('机理书写' if zh else 'Written mechanism')+'</summary><pre>'+html.escape(eq['text'])+'</pre></details>'
    def species_rows(items):
     return '<ul>'+''.join('<li>'+str(count)+' × <code>'+html.escape(item['mapped_smiles'])+'</code></li>' for item,count in items)+'</ul>'
    left=species_rows((d,1) for d in step['reactants'])
    right=species_rows((d,1) for d in step['products'])
    spectators=species_rows((v['drawing'],v['count']) for v in step['spectators']) if step['spectators'] else ('无' if zh else 'None')
    written+=('<details><summary>'+('完整物料账（含未参与组分）' if zh else 'Full material ledger (including spectators)')
      +'</summary><h4>'+('反应前：参与物种' if zh else 'Before: reacting species')+'</h4>'+left
      +'<h4>'+('反应后：生成或留存物种' if zh else 'After: resulting species')+'</h4>'+right
      +'<h4>'+('反应前后相同：未参与物种（计入两侧）' if zh else 'Unchanged species (included on both sides)')+'</h4>'+spectators+'</details>')
   figures.append(_report_step(step,language,written+(('<details><summary>LaTeX</summary><pre>'+html.escape(eq['latex'])+'</pre></details>') if eq else '')))
  figures.append('</div>')
 markdown='\n\n'.join(md)
 table='<table>'+''.join('<tr><th>'+html.escape(str(label))+'</th><td>'+html.escape(str(value))+'</td></tr>' for label,value in fields)+'</table>'
 if fragment:
  details='<p>'+html.escape(l['stop']+'：'+stop)+' · '+html.escape(l['verify']+'：'+status)+'</p>'
  return markdown,details+'<h2>'+l['conditions']+'</h2>'+table+''.join(figures)
 document=(f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
   '<meta name="viewport" content="width=device-width, initial-scale=1">'
   f'<title>PAGenT · {l["title"]}</title><style>{embedded_font() + REPORT_CSS + _paper(settings)}</style></head><body class="{_report_classes(settings)}">'
   '<button type="button" onclick="window.print()">'+('打印 / PDF' if zh else 'Print / PDF')+'</button>'
   +_report_header(f'PAGenT · {l["title"]}',settings,f'{l["stop"]}：{stop} · {l["verify"]}：{status}')
   +f'<h2>{l["conditions"]}</h2>{table}'+''.join(figures)
   +'<details class="raw"><summary>'+('原始技术记录' if zh else 'Raw technical records')+'</summary><pre>'
   +html.escape(json.dumps({'job':job,'verification':verification},ensure_ascii=False,indent=2))+'</pre></details></body></html>')

 return markdown,document

def standalone_html(result, verification, settings, *, review=None):
 """Portable, inert, bilingual-capable result and mapped DFT handoff."""
 from collections import Counter
 from rdkit import Chem
 from disk_backend.src.mechanism_io import _network,_state_record
 paths=result.get('paths') or []
 selected=sorted(set(settings.get('ranks') or range(1,len(paths)+1)))
 fingerprint=digest(result)
 model_summary=None
 if review and (verification.get('status')=='passed' and verification.get('result_sha256')==fingerprint
                and verification.get('paths_replayed')==len(paths)):
  from polymer_mechanism_agent.reporting import matching_model_summary
  matched=next((value for rank in selected if (value:=matching_model_summary(review,fingerprint,rank))),None)
  if matched:
   summary,lang=matched
   covered=[rank for rank in review['selected_ranks'] if type(rank) is int and 1<=rank<=len(paths)]
   model_summary={'model_summary':summary,'summary_language':lang,'result_sha256':fingerprint,'selected_ranks':covered}
 shown={**result,'paths':[paths[rank-1] for rank in selected]}
 settings={**settings,'embed_font':False}
 projection=view(shown,settings=settings)
 for path,rank in zip(projection['paths'],selected):path['rank']=rank
 network=_network(result)
 tokens=set(result['initial_tokens'])
 data_paths=[]
 for raw,path in zip(shown['paths'],projection['paths']):
  steps=[];inventory=Counter(result['initial_tokens'])
  # The view keeps each drawn step's raw index and omits every event that
  # is not a chemical step. Pair by that index so a later product is not read
  # from an omitted bookkeeping step.
  drawn={item['index']:item for item in path['steps']}
  for index,edge in enumerate(raw['steps']):
   reactants=edge['reactant_tokens'];products=edge['product_tokens']
   tokens.update(reactants+products)
   item=drawn.get(index)
   if item is None:
    inventory.subtract(reactants);inventory.update(products);inventory=+inventory
    continue
   steps.append({'index':item['index']+1,'chemical_step':item['chemical_index'],
     'event_id':item['event_id'],'rule_id':item['rule'],'event_kind':item['kind'],
     'physical':item['physical'],'photons':item['photons'],'reactants':reactants,'products':products,
     'source_atom_maps':edge.get('source_atom_maps',[]),'bond_edits':item['edits'],
     'radical_edits':edge.get('radical_edits',[]),'charge_edits':edge.get('charge_edits',[]),
     'electronic_representation_edits':edge.get('electronic_representation_edits',[]),
     'inventory_before':dict(inventory),'inventory_after':item['inventory'],
     'unchanged_inventory':dict(inventory-Counter(reactants)),
     'evidence':item['evidence'],'equation':item['equation'],
     **({'reservoir':edge['reservoir']} if 'reservoir' in edge else {})})
   inventory=Counter(item['inventory'])
  data_paths.append({'rank':path['rank'],'path_id':path['id'],'target_token':path['target'],
   'steps':steps,'endpoint':path['endpoint'],'target_dependency':path['dependency'],
   'condition_participation':path['participation'],'photons':path['photons'],
   **({'atom_provenance':raw['atom_provenance']} if 'atom_provenance' in raw else {}),
   'final_inventory':dict(Counter(raw.get('final_tokens',[])))})
 states={}
 for token in sorted(tokens):
  record=_state_record(network,token)
  graph=network.graph(token)
  record['mapped_smiles']=Chem.MolToSmiles(graph) if isinstance(graph,Chem.Mol) else graph
  states[token]=record
 for path in projection['paths']:
  for step in path['steps']:
   sides=step['reactants']+step['products']+[v['drawing'] for v in step['spectators']]
   for drawing in sides:drawing['mapped_smiles']=states[drawing['token']]['mapped_smiles']
 payload={'schema_version':'pagent-html-handoff-v1','source_sha256':result['source_sha256'],
  'result_sha256':fingerprint,'input_sha256':result.get('input_sha256'),
  'verification':verification,'no_calculation_performed':True,'geometry_status':'not_generated',
  'job':result['job'],'input_ledger':result['input_ledger'],'initial_inventory':dict(Counter(result['initial_tokens'])),
  'paths':data_paths,'states':states,
  **({'atom_provenance':result['atom_provenance']} if 'atom_provenance' in result else {})}
 if model_summary:payload['model_summary']=model_summary
 # In application/json script elements HTML still recognizes a closing tag; escape
 # the tag delimiters without changing the values a downstream JSON parser sees.
 escaped=json.dumps(payload,ensure_ascii=False,separators=(',',':')).translate(
  {ord('<'):r'\u003c',ord('>'):r'\u003e',ord('&'):r'\u0026',0x2028:r'\u2028',0x2029:r'\u2029'})
 languages=['zh','en'] if settings.get('language')=='both' else [settings.get('language','zh')]
 fragments=[]
 if model_summary:
  text=html.escape(model_summary['model_summary'])
  generation_language=model_summary['summary_language']
  label={'zh':'模型撰写的机理说明','en':'Model-written mechanism interpretation'}
  note={'zh':'按生成时的语言原样保留，与下方引擎核验的反应图分开。',
        'en':'Preserved in its original generation language, separate from the engine-checked reaction diagrams below.'}
  ranks=', '.join(map(str,model_summary['selected_ranks']))
  rank_label={'zh':'说明涵盖路径','en':'Pathways covered by this interpretation'}
  caption=''.join(f'<div lang="{lang}"><h2>{label[lang]}</h2><p>{note[lang]}</p><small>{rank_label[lang]}: {ranks}</small></div>' for lang in languages)
  fragments.append(f'<aside class="model-summary">{caption}<div class="summary-text" lang="{generation_language}">{text}</div></aside>')
 for lang in languages:
  zh=lang=='zh'
  title='独立机理报告' if zh else 'Standalone mechanism report'
  note=('原子映射、形式电荷、自由基、反应改键和聚合物边界数据位于嵌入的 JSON（pagent-handoff）。图是二维示意；未生成三维几何、未执行 DFT。回放通过只表示图、电子状态记录和物料可重放，不代表势能面或速率已验证。'
        if zh else 'The embedded JSON (pagent-handoff) contains atom maps, formal charges, radical states, reaction edits and polymer boundaries. Figures are 2D depictions; 3D geometries were not generated and no DFT was run. Replay verifies recorded graph, state and inventory, not the potential energy surface or reaction rate.')
  legend='虚线：无限续链；双斜杠：省略的有限链段。' if zh else 'Dashed line: infinite continuation. Double slash: omitted finite segment.'
  _,body=report(projection,verification,lang,settings,fragment=True)
  fragments.append(f'<article lang="{lang}">{_report_header("PAGenT · "+title,settings)}<p class="note">{note}</p><p class="note">{legend}</p>{body}</article>')
 css=embedded_font()+REPORT_CSS+_paper(settings)
 csp="default-src 'none'; style-src 'unsafe-inline'; font-src data:; img-src data:;"
 return (f'<!doctype html><html lang="{languages[0]}"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width, initial-scale=1">'
         f'<meta http-equiv="Content-Security-Policy" content="{csp}">'
         f'<title>PAGenT</title><style>{css}</style></head><body class="{_report_classes(settings)}">'
         +''.join(fragments)+f'<script type="application/json" id="pagent-handoff">{escaped}</script></body></html>')


def readme_text(job):
 """English package note. Assumed conditions are listed when the task recorded any."""
 note=('Structure/reaction handoff only. JSON preserves open continuation and shared external connectivity. '
       'SDF coordinates are 2D display coordinates, not quantum geometry. Unknown energies and spins remain pending. '
       'No credentials or API contexts are included.\n')
 assumptions=[item.strip() for item in (job or {}).get('assumptions') or [] if isinstance(item,str) and item.strip()]
 if assumptions:
  note+='Assumed conditions:\n'+''.join(f'- {item}\n' for item in assumptions)
 return note

def bundle(result,verification,trace,settings,layout,checkpoint=None):
 from disk_backend.src.mechanism_io import _network,_state_record
 import mechanism_api as api
 from rdkit import Chem
 from rdkit.Chem import rdDepictor
 # A checkpoint's original location is local to the creator's machine.
 result={key:value for key,value in result.items() if key!='checkpoint_reference'}
 if checkpoint and Path(checkpoint).exists():result['checkpoint_reference']='checkpoint.json.gz'
 languages=['zh','en'] if settings.get('language')=='both' else [settings.get('language','zh')]
 selected=settings.get('ranks') or list(range(1,len(result['paths'])+1))
 display_result={**result,'paths':[p for i,p in enumerate(result['paths'],1) if i in selected]}
 v=view(display_result,trace,settings);files={};csvrows=[];event_ids=[]
 for item,original_rank in zip(v['paths'],selected):item['rank']=original_rank
 def put(name,data):files[name]=data if isinstance(data,bytes) else data.encode('utf-8')
 def putjson(name,data):put(name,json.dumps(data,ensure_ascii=False,indent=2))
 for language in languages:
  md,document=report(v,verification,language,settings);put(f'report.{language}.md',md);put(f'report.{language}.html',document)
  put(f'figures/search-history.{language}.svg',history_svg(trace,language,settings,v['history']));put(f'figures/search-network.{language}.svg',network_svg(v['network'],language,settings))
  for path in v['paths']:
   put(f'figures/path-{path["rank"]}.{language}.svg',path_svg(path,language,settings))
   for step in path['steps']:put(f'figures/path-{path["rank"]}-step-{step["index"]+1}.{language}.svg',step_svg(step,language,settings))
 for path in v['paths']:
  for step in path['steps']:
   event_ids.append(step['event_id']);csvrows.append({'path':path['rank'],'step':step['index']+1,'event_id':step['event_id'],'rule':step['rule'],'physical':step['physical'],'photons':step['photons'],'inventory':json.dumps(step['inventory'],ensure_ascii=False),'evidence':json.dumps(step['evidence'],ensure_ascii=False)})
 def csvfile(name,data):
  if not data:return
  stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=list(data[0]),extrasaction='ignore');writer.writeheader();writer.writerows(data);put(name,'\ufeff'+stream.getvalue())
 csvfile('tables/steps.csv',csvrows);csvfile('tables/search-history.csv',[{'kind':r.get('kind'),'time':r.get('time'),'elapsed_seconds':r.get('total_elapsed_seconds',r.get('elapsed_seconds')),'expanded':r.get('expanded'),'paths':r.get('candidate_paths')} for r in trace]);csvfile('tables/participation.csv',[{'path':p['rank'],'participation':json.dumps(p['participation'],ensure_ascii=False)} for p in v['paths']])
 putjson('equations.json',[{'path':p['rank'],'steps':[{'event_id':s['event_id'],'equation':s.get('equation')} for s in p['steps'] if s.get('equation')]} for p in v['paths']]);putjson('result.json',result);putjson('selected_paths.json',display_result['paths']);putjson('task.json',result['job']);putjson('verification.json',verification);putjson('layout.json',layout);putjson('figure_settings.json',settings);putjson('trace.json',trace)
 if result['job']['mode']=='network':
  event_ids=list(result['network']['events'])
  csvfile('tables/network-events.csv',[{'event_id':eid,'rule':e['rule_id'],'photons':e.get('photons',0),'reactants':json.dumps(e['reactant_tokens']),'products':json.dumps(e['product_tokens'])} for eid,e in result['network']['events'].items()])
 # Existing QM adapter exports actual event and context records; never run it.
 import tempfile
 with tempfile.TemporaryDirectory() as td:
  out=Path(td)/'handoff.json';api.export_result(result,str(out),storage='memory',kind='qm',event_ids=list(dict.fromkeys(x for x in event_ids if x)))
  qm=read(out)
 network=_network(result);tokens=sorted(set(result['initial_tokens']+[t for p in display_result['paths'] for e in p['steps'] for t in e['reactant_tokens']+e['product_tokens']]))
 if result['job']['mode']=='network':
  tokens=sorted(set(result['initial_tokens']+[t for e in result['network']['events'].values() for t in e['reactant_tokens']+e['product_tokens']]))
  qm['mixture_states']={key:{k:value.get(k) for k in ('tokens','depth','parent','event')} for key,value in result['network']['mixtures'].items()}
 qm['path_inventory']=[{'path_id':p['id'],'steps':[{'event_id':s['event_id'],'inventory':s['inventory']} for s in p['steps']]} for p in v['paths']]
 qm['initial_inventory']=dict(__import__('collections').Counter(result['initial_tokens']));qm['states']=[_state_record(network,t) for t in tokens];qm['source_rule_manifest']=result['source_sha256'];putjson('handoff/requests.json',qm)
 sdf=io.StringIO();writer=Chem.SDWriter(sdf);smiles=[]
 for token in tokens:
  mol=network.graph(token);mol=Chem.Mol(mol) if isinstance(mol,Chem.Mol) else Chem.MolFromSmiles(mol)
  if not any(a.GetAtomicNum()==0 for a in mol.GetAtoms()):
   mol=Chem.Mol(mol);mol.RemoveAllConformers();rdDepictor.Compute2DCoords(mol);mol.SetProp('state_id',token);mol.SetProp('geometry_status','display_2D_only');writer.write(mol);smiles.append({'state_id':token,'mapped_smiles':Chem.MolToSmiles(mol)})
 writer.flush();put('handoff/molecules.2d.sdf',sdf.getvalue());writer.close();csvfile('handoff/mapped_smiles.csv',smiles)
 if checkpoint and Path(checkpoint).exists():put('checkpoint.json.gz',Path(checkpoint).read_bytes())
 put('README.txt',readme_text(result.get('job') or {}))
 putjson('manifest.json',{'schema':'polymer-research-package-v1','generator':'PAGenT','source_sha256':result['source_sha256'],'renderer_sha256':{name:__import__('hashlib').sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in ('presentation.py','exporter.py')},'path_ids':[p['id'] for p in v['paths']],'files':{name:__import__('hashlib').sha256(data).hexdigest() for name,data in files.items()}})
 stream=io.BytesIO()
 with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in files.items():z.writestr(name,data)
 return stream.getvalue()
