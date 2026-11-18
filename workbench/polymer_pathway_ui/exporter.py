"""Editable publication figures and traceable, unexecuted handoff packages."""
import csv,io,json,zipfile,html,re,base64
from pathlib import Path
from .common import digest,read,load_result,rows,KERNEL
from .presentation import view

LABELS={
 'zh':{'title':'反应机理候选','step':'步骤','representation':'表示展开','reactants':'反应物','products':'剩余链 / 参与物','released':'游离产物','pending':'待定','energy':'平均键能粗估','photons':'吸光次数','history':'搜索历程','network':'混合物状态与事件','missing':'未记录时间轨迹','source':'来源','conditions':'任务条件','stop':'停止原因','verify':'回放检查'},
 'en':{'title':'Reaction mechanism candidates','step':'Step','representation':'Representation change','reactants':'Reactants','products':'Remaining chain / participants','released':'Released products','pending':'Pending','energy':'Average-bond-energy estimate','photons':'Photons','history':'Search history','network':'Mixture states and events','missing':'Time history not recorded','source':'Source','conditions':'Task conditions','stop':'Stop reason','verify':'Replay verification'}}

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

def canvas(body,w=1200,h=800,width_mm=180,title=''):
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width_mm}mm" height="{width_mm*h/w:.3f}mm" viewBox="0 0 {w} {h}"><title>{html.escape(title)}</title><style>{embedded_font()}text{{font-family:Research,"Noto Sans CJK SC",sans-serif}}</style><rect width="100%" height="100%" fill="white"/>{body}</svg>'

def inner(svg):
 body=re.sub(r'^.*?<svg[^>]*>','',svg,flags=re.S).rsplit('</svg>',1)[0]
 return re.sub(r'<style>[^<]*@font-face.*?</style>','',body,flags=re.S)

def step_svg(step,language='zh',settings=None):
 settings=settings or {};l=LABELS[language];width=settings.get('width_mm',180)
 fontsize=settings.get('font_size',9)*1200/(width*72/25.4)
 offset=settings.get('label_offset',0)
 title=step.get('title',{}).get(language,step['rule'].split('.')[-1].replace('_',' '))
 heading=f"{l['step']} {(step.get('chemical_index') or step['index']+1):02d} · {title}" if step['physical'] else l['representation']+' · '+title
 lines=[];line='';units=0
 for char in heading:
  advance=1 if ord(char)>255 else .58
  if units+advance>1120/fontsize and line:lines.append(line);line='';units=0
  line+=char;units+=advance
 if line:lines.append(line)
 body=''.join(text(38,60+offset+i*fontsize*1.25,line,fontsize) for i,line in enumerate(lines));top=110+(len(lines)-1)*fontsize*1.25
 energy=step['energy'].get('dH_state_aware_kJ_mol')
 left=step['reactants'];right=step['products'];single=width==85
 roles=(l['reactants'],l['products']) if step['physical'] else (('展开前','展开后') if language=='zh' else ('Before expansion','After expansion'))
 def caption(d,column):
  label=l['released'] if step['physical'] and column==1 and not d['polymer'] and d['token'] not in [a['token'] for a in left] else (('～ 未展开续链' if language=='zh' else '~ Unshown continuation') if d['infinite'] else ('↔ 外部网络续接' if language=='zh' else '↔ External network')) if d['polymer'] else ''
  if d.get('electronic_label'):label+=' · '+d['electronic_label'][language]
  elif d.get('radical_count'):label+=' · '+(('单自由基' if d['radical_count']==1 else '双自由基') if language=='zh' else ('Monoradical' if d['radical_count']==1 else 'Diradical'))
  if d.get('charge'):label+=' · '+('电荷 ' if language=='zh' else 'Charge ')+f"{d['charge']:+d}"
  return label.strip(' ·')
 def molecule_block(d,x,y,w,h,column):
  content=f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{d.get("view_box","0 0 680 235")}">{inner(d["svg"])}</svg>'
  label=caption(d,column)
  if label:content+=text(x+12,y+h+fontsize*.75,label,fontsize*.72)
  return content
 if single:
  y=top+20
  for column,drawings in enumerate((left,right)):
   body+=text(38,y,roles[column],fontsize*.85);y+=24
   for d in sorted(drawings,key=lambda x:not x['continuation']):
    natural_w=d.get('natural_width',680);natural_h=d.get('natural_height',235)
    w=min(1100,natural_w*3);h=max(150,w*natural_h/natural_w)
    body+=molecule_block(d,(1200-w)/2,y,w,h,column);y+=h+fontsize*1.5
   if column==0:
    body+=f'<path d="M600 {y+8} v65 m-12 -15 l12 15 l12 -15" fill="none" stroke="#456660" stroke-width="3"/>';y+=125
  height=y+fontsize*2.5+35
 else:
  height=max(len(left),len(right),1)*220+top+65
  body+=text(38,top,roles[0],fontsize*.8)+text(680,top,roles[1],fontsize*.8)
  body+=f'<path d="M567 {top+90} H633 M622 {top+83} L633 {top+90} L622 {top+97}" fill="none" stroke="#456660" stroke-width="2"/>'
  for column,drawings in enumerate((left,right)):
   for i,d in enumerate(sorted(drawings,key=lambda x:not x['continuation'])):
    body+=molecule_block(d,30 if column==0 else 665,top+15+i*220,505,175,column)
 if step['physical']:
  body+=text(38,height-fontsize*(2.6 if single else 1.55),(('本步改键以灰色高亮示出' if language=='zh' else 'Changed bonds are highlighted in grey') if settings.get('mono') else ('断键 / 成键 / 键级变化：红 / 绿 / 金' if language=='zh' else 'Broken / formed / order changed: red / green / gold')),fontsize*.62)
  footer=f"{l['photons']}: {step['photons']}"
 else:footer=l['representation']
 body+=text(38,height-18,footer,fontsize*.72)
 eq=step.get('equation')
 if eq:
  def wrap(value,size):
   lines=[];line='';units=0
   for char in value:
    advance=1 if ord(char)>255 else .58
    if units+advance>1110/size and line:lines.append(line);line='';units=0
    line+=char;units+=advance
   return lines+([line] if line else [])
  plain=re.sub(r'([A-Z][a-z]?)([0-9]+)',lambda m:m[0] if m[1]=='J' else m[1]+m[2].translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')),eq['text'])
  plain=re.sub(r'\^([0-9]*)([+−])',lambda m:(m[1]+m[2]).translate(str.maketrans('0123456789+−','⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻')),plain)
  y=height+fontsize*1.3
  body+=text(38,y,'文字机理方程式' if language=='zh' else 'Mechanism equation',fontsize*.85);y+=fontsize*1.3
  for line in wrap(eq['description'][language],fontsize*.75):body+=text(38,y,line,fontsize*.75);y+=fontsize*1.05
  y+=fontsize*.35
  for row in plain.splitlines():
   for line in wrap(row,fontsize*.85):body+=text(38,y,line,fontsize*.85);y+=fontsize*1.25
  body+='<metadata class="latex-equation">'+html.escape(eq['latex'])+'</metadata>';height=y+30
 return canvas(body,h=height,width_mm=width,title=title)

def path_svg(path,language='zh',settings=None):
 settings=settings or {};parts=[];y=100;x=0;horizontal=settings.get('orientation')=='horizontal'
 for step in path['steps']:
  svg=step_svg(step,language,settings);height=float(re.search(r'viewBox="0 0 1200 ([\d.]+)"',svg)[1]);parts.append(f'<svg x="{x}" y="{y}" width="1200" height="{height}" viewBox="0 0 1200 {height}">{inner(svg)}</svg>')
  if horizontal:x+=1200
  else:y+=height+15
 h=max([float(re.search(r'viewBox="0 0 1200 ([\d.]+)"',step_svg(s,language,settings))[1]) for s in path['steps']]+[100])+120 if horizontal else y
 w=max(1200,x) if horizontal else 1200
 identity={'path_id':path['id'],'event_ids':[step['event_id'] for step in path['steps']]}
 metadata='<metadata id="pagent-path">'+html.escape(json.dumps(identity,ensure_ascii=False))+'</metadata>'
 body=metadata+text(38,48,f"{LABELS[language]['title']} · {path['rank']:02d}",26)+''.join(parts)
 return canvas(body,w=w,h=h,width_mm=settings.get('width_mm',180),title=LABELS[language]['title'])

def history_svg(trace,language='zh',settings=None,history=()):
 points=[t for t in trace if t.get('kind')=='progress'];l=LABELS[language]
 body=text(35,45,l['history'],26)
 if not points:
  layers=[r for r in history if 'candidate_states' in r and 'expanded' in r]
  if not layers:return canvas(body+text(35,95,l['missing']),h=220,width_mm=(settings or {}).get('width_mm',180))
  maximum=max(1,max(r['candidate_states'] for r in layers));xmax=max(1,max(r['expanded'] for r in layers))
  body+=text(35,83,l['missing']+' · x = expanded states; y = candidate states',16)
  coords=' '.join(f"{90+r['expanded']/xmax*1000:.2f},{430-r['candidate_states']/maximum*300:.2f}" for r in layers)
  body+=f'<path d="M90 110 V430 H1130" fill="none" stroke="#71807b"/><polyline data-series="saved_layer_candidates" points="{coords}" stroke="#275e55" fill="none" stroke-width="2"/>'
  for r in layers:body+=text(90+r['expanded']/xmax*1000,460,f"{r['expanded']} / {r['candidate_states']}",13)
  return canvas(body,h=510,width_mm=(settings or {}).get('width_mm',180))
 origin=min(r['time'] for r in trace if r.get('time') is not None)
 elapsed=lambda r:max(0,r['time']-origin)
 xmax=max(1,max(elapsed(r) for r in trace if r.get('time') is not None));ymax=max(1,max(t['expanded'] for t in points));pmax=max(1,max(t['candidate_paths'] for t in points))
 body+='<path d="M90 115 V430 H1090 V115" fill="none" stroke="#71807b"/>'
 for i in range(6):
  x=90+i*200;y=430-i*60
  body+=f'<path d="M{x} 430 v5 M90 {y} H1090" stroke="#e3e7e1" fill="none"/>'+text(x-8,454,f'{xmax*i/5:.0f}',13)+text(45,y+4,f'{ymax*i/5:.1f}',12)+text(1100,y+4,f'{pmax*i/5:.1f}',12)
 for key,maximum,color,dash in [('expanded',ymax,'#275e55',''),('candidate_paths',pmax,'#927553','6 4')]:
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
  x=90+elapsed(event)/xmax*1000;label=event['kind'];label={'prepare':'解析','task_ready':'待确认','search':'搜索','resume':'续搜','paused':'暂停','generation_reviewed':'完成'}.get(label,label) if language=='zh' else label
  body+=f'<path d="M{x:.2f} 125 V430" stroke="#b5bcb3" stroke-dasharray="3 5"/>'+text(min(1060,x),485+(i%3)*18,label,11)
 body+=text(90,560,'任务墙钟时间 / s · 实际采样' if language=='zh' else 'Task wall time / s · recorded samples',16)
 return canvas(body,h=595,width_mm=(settings or {}).get('width_mm',180))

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
 body=text(35,40,LABELS[language]['network'],24)
 for link in links:
  if link['source'] not in positions or link['target'] not in positions:continue
  x,y=positions[link['source']];a,b=positions[link['target']];color='#28665b' if link['selected'] else '#d2d8d5'
  body+=f'<path data-event="{link["event"]}" d="M{x} {y} L{a} {b}" stroke="{color}" fill="none" stroke-width="{2 if link["selected"] else 1}"/>'
  mx,my=(x+a)/2,(y+b)/2
  body+=f'<rect x="{mx-3}" y="{my-3}" width="6" height="6" fill="{color}"><title>{html.escape(link["rule"])} | {link["event"]}</title></rect>'
 for node in ordered:
  x,y=positions[node['id']];body+=f'<circle data-mixture="{node["id"]}" cx="{x}" cy="{y}" r="7" fill="{"#28665b" if node["selected"] else "#d2d8d5"}"><title>{html.escape(node["id"])}</title></circle>'+text(x-15,y+25,node['id'][:6],11)
 body+=text(35,h-20,f'{len(ordered)} / {len(graph["nodes"])} mixtures · event squares · depth →',14)
 return canvas(body,w=w,h=h,width_mm=settings.get('width_mm',180))

def energy_svg(path,language='zh',settings=None):
 values=[0]+[s['cumulative_energy'] for s in path['steps'] if s['physical']];known=[v for v in values if v is not None];lo=min(known);hi=max(known);span=max(30,hi-lo)
 body=text(30,40,LABELS[language]['energy']+' / kJ mol⁻¹',22)
 for i,v in enumerate(values):
  x=80+i*190
  if v is None:body+=text(x,250,LABELS[language]['pending'],17);continue
  y=390-(v-lo)/span*285;body+=f'<path d="M{x} {y} h95" stroke="#275e55" stroke-width="2"/>'+text(x,y-12,f'{v:.1f}',16)
 return canvas(body,w=max(1000,160+190*len(values)),h=470,width_mm=(settings or {}).get('width_mm',180))

def selector_label(value,language='zh'):
 if isinstance(value,str):return value
 pattern=value.get('smiles') or value.get('smarts') or '—'
 scope=value.get('scope','fragment' if value.get('smarts') else 'molecule')
 labels={'molecule':('独立游离分子','Separate molecule'),'polymer_fragment':('仍连接高分子的片段','Polymer-connected fragment'),'fragment':('任意组分中的局部结构','Local motif in any component')}
 return pattern+' · '+labels.get(scope,('范围待核验','Scope pending'))[0 if language=='zh' else 1]

def report(v,verification,language,settings):
 l=LABELS[language];job=v['job'];zh=language=='zh';conditions=job.get('conditions',{});limits=job.get('search',{})
 target=job.get('target',{});reagents=job.get('reactants',[]);constraints=job.get('constraints',{})
 material=job.get('polymer_definition',job.get('polymer')) or {}
 fields=[(('目标产物' if zh else 'Target product'),target.get('smiles') or target.get('smarts') or (('无目标网络展开' if zh else 'Untargeted network expansion') if job.get('mode')=='network' else ('目标条件见任务数据' if zh else 'See task data for the target condition'))),
         (('结构范围' if zh else 'Target scope'),('网络探索' if zh else 'Network exploration') if job.get('mode')=='network' else ('游离分子' if zh else 'Released molecule') if target.get('scope')=='molecule' else ('任意组分中的局部结构' if zh else 'Local motif in any component') if target.get('scope')=='fragment' else ('高分子局部结构' if zh else 'Polymer motif')),
         (('热反应' if zh else 'Thermal reactions'),('允许' if zh else 'Allowed') if conditions.get('allow_thermal') else ('不启用' if zh else 'Disabled')),
         (('吸光上限' if zh else 'Photon limit'),str(conditions.get('max_photons',0))),
         (('离子过程' if zh else 'Ionic processes'),('受限离子通道' if zh else 'Restricted ionic channels') if conditions.get('enable_ionic') else ('不启用' if zh else 'Disabled')),
         (('显式试剂' if zh else 'Explicit reagents'),' ; '.join(str(r.get('smiles',''))+' × '+str(r.get('count',1)) for r in reagents) or ('无额外试剂' if zh else 'No additional reagents')),
         (('重复结构' if zh else 'Repeat structure'),material.get('repeat_smiles') or ('真实续链上下文，见结构数据' if zh else 'Real continuation context; see structure data')),
         (('搜索深度' if zh else 'Search depth'),limits.get('depth','—')),
         (('状态展开上限' if zh else 'State expansion limit'),limits.get('budget','—')),
         (('本轮时间限制' if zh else 'Time limit'),str(limits['time_budget_seconds'])+' s' if limits.get('time_budget_seconds') is not None else ('不设置' if zh else 'Disabled')),
         (('必经条件的位置' if zh else 'Intermediate requirement location'),('体系中曾出现' if zh else 'Appeared anywhere in the system') if constraints.get('scope')=='appearance' else ('位于目标生成依赖链上' if zh else 'On the target dependency chain')),
         (('无序必经结构' if zh else 'Unordered required structures'),' ; '.join(selector_label(x,language) for x in constraints.get('via',[])) or ('无' if zh else 'None')),
         (('有序必经结构' if zh else 'Ordered required structures'),' → '.join(selector_label(x,language) for x in constraints.get('ordered',[])) or ('无' if zh else 'None'))]
 reasons={'path_limit':('达到请求路径数','Requested path count reached'),'depth_limit':('达到搜索深度','Depth limit reached'),'wall_time_budget':('达到时间限制','Time limit reached'),'expansion_budget':('达到状态展开上限','Expansion limit reached'),'frontier_exhausted':('可用前沿已耗尽','Frontier exhausted'),'bounded_frontier_exhausted':('当前前沿已耗尽，仍保存部分分支','Current frontier exhausted; some branches remain saved'),'user_stopped':('用户停止并保存','Stopped and saved by user')}
 stop=reasons.get(v['stop_reason'],('已结束，详见运行记录','Ended; see run record'))[0 if zh else 1]
 status={'passed':('通过','Passed'),'historical_version':('历史版本，当前格式待核验','Historical version; current-format verification pending'),'pending':('待核验','Pending')}.get(verification.get('status','pending'),('未通过或待处理','Failed or needs attention'))[0 if zh else 1]
 chemical_fields={
  ('目标产物' if zh else 'Target product'):bool(target.get('smiles') or target.get('smarts')),
  ('显式试剂' if zh else 'Explicit reagents'):bool(reagents),
  ('重复结构' if zh else 'Repeat structure'):bool(material.get('repeat_smiles')),
  ('无序必经结构' if zh else 'Unordered required structures'):bool(constraints.get('via')),
  ('有序必经结构' if zh else 'Ordered required structures'):bool(constraints.get('ordered'))}
 md=[f'# PAGenT · {l["title"]}',f'## {l["conditions"]}']
 for label,value in fields:
  rendered='`'+str(value)+'`' if chemical_fields.get(label) else str(value)
  md.append(f'- **{label}**：{rendered}')
 md.extend([f'{l["stop"]}：{stop}',f'{l["verify"]}：{status}'])
 figures=[]
 for path in v['paths']:
  md.append(f'## {l["title"]} {path["rank"]}')
  for step in path['steps']:
   title=step.get('title',{}).get(language,step['rule'].split('.')[-1].replace('_',' '))
   if step['physical']:
    number=step.get('chemical_index') or step['index']+1;energy=step['energy'].get('dH_state_aware_kJ_mol')
    value=l['pending'] if energy is None else f'{energy:+.1f} kJ mol⁻¹'
    md.extend([f'### {l["step"]} {number} · {title}',f'{l["energy"]}：{value}；{l["photons"]}：{step["photons"]}'])
   else:md.extend([f'### {l["representation"]}',('真实结构的表示展开，不计化学步骤或能量台阶。' if zh else 'Real-context representation change; not a chemical step or energy level.')])
   if step.get('equation'):
    eq=step['equation'];md.extend([eq['description'][language],'$$\n'+eq['latex']+'\n$$',eq['legend'][language]])
   md.extend(['<details><summary>'+('技术记录' if zh else 'Technical record')+'</summary>','', '```json',json.dumps({'event':step['event_id'],'rule':step['rule'],'edits':step['edits'],'evidence':step['evidence'],'pending':step['energy'].get('state_energy_pending',[]),'inventory':step['inventory']},ensure_ascii=False,indent=2),'```','</details>'])
   eq=step.get('equation')
   figures.append('<section>'+step_svg(step,language,settings)+(('<details><summary>LaTeX</summary><pre>'+html.escape(eq['latex'])+'</pre></details>') if eq else '')+'</section>')
 markdown='\n\n'.join(md)
 table='<table>'+''.join('<tr><th>'+html.escape(str(label))+'</th><td>'+html.escape(str(value))+'</td></tr>' for label,value in fields)+'</table>'
 document='<!doctype html><html lang="'+language+'"><meta charset="utf-8"><title>PAGenT · '+l['title']+'</title><style>body{max-width:1100px;margin:32px auto;padding:0 20px;color:#243634;font:15px/1.8 sans-serif}svg{max-width:100%;height:auto}section{break-inside:avoid;margin-bottom:25px}pre{white-space:pre-wrap;overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}td,th{padding:8px 12px;border:1px solid #dfe5df;text-align:left;overflow-wrap:anywhere}th{width:160px;background:#f3f6f1} @media print{button,.raw{display:none}body{margin:0;padding:0}section>svg{max-height:265mm;max-width:186mm;width:auto;height:auto}@page{size:A4;margin:12mm}}</style><button onclick="print()">'+('打印 / PDF' if zh else 'Print / PDF')+'</button><h1>PAGenT · '+l['title']+'</h1><p>'+html.escape(l['stop']+'：'+stop)+'</p><h2>'+l['conditions']+'</h2>'+table+''.join(figures)+'<h2>'+l['verify']+'</h2><p>'+html.escape(status)+'</p><details class="raw"><summary>'+('原始技术记录' if zh else 'Raw technical records')+'</summary><pre>'+html.escape(json.dumps({'job':job,'verification':verification},ensure_ascii=False,indent=2))+'</pre></details></html>'
 return markdown,document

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
   put(f'figures/path-{path["rank"]}.{language}.svg',path_svg(path,language,settings));put(f'figures/energy-{path["rank"]}.{language}.svg',energy_svg(path,language,settings))
   for step in path['steps']:put(f'figures/path-{path["rank"]}-step-{step["index"]+1}.{language}.svg',step_svg(step,language,settings))
 for path in v['paths']:
  for step in path['steps']:
   event_ids.append(step['event_id']);csvrows.append({'path':path['rank'],'step':step['index']+1,'event_id':step['event_id'],'rule':step['rule'],'physical':step['physical'],'energy_kJ_mol':step['energy'].get('dH_state_aware_kJ_mol'),'photons':step['photons'],'pending':json.dumps(step['energy'].get('state_energy_pending',[]),ensure_ascii=False),'inventory':json.dumps(step['inventory'],ensure_ascii=False),'evidence':json.dumps(step['evidence'],ensure_ascii=False)})
 def csvfile(name,data):
  if not data:return
  stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=list(data[0]),extrasaction='ignore');writer.writeheader();writer.writerows(data);put(name,'\ufeff'+stream.getvalue())
 csvfile('tables/steps.csv',csvrows);csvfile('tables/search-history.csv',[{'kind':r.get('kind'),'time':r.get('time'),'elapsed_seconds':r.get('total_elapsed_seconds',r.get('elapsed_seconds')),'expanded':r.get('expanded'),'paths':r.get('candidate_paths')} for r in trace]);csvfile('tables/participation.csv',[{'path':p['rank'],'participation':json.dumps(p['participation'],ensure_ascii=False)} for p in v['paths']])
 putjson('equations.json',[{'path':p['rank'],'steps':[{'event_id':s['event_id'],'equation':s.get('equation')} for s in p['steps'] if s.get('equation')]} for p in v['paths']]);putjson('result.json',result);putjson('selected_paths.json',display_result['paths']);putjson('task.json',result['job']);putjson('verification.json',verification);putjson('layout.json',layout);putjson('figure_settings.json',settings);putjson('trace.json',trace)
 if result['job']['mode']=='network':
  event_ids=list(result['network']['events'])
  csvfile('tables/network-events.csv',[{'event_id':eid,'rule':e['rule_id'],'photons':e.get('photons',0),'energy_kJ_mol':(e.get('energy') or {}).get('dH_state_aware_kJ_mol'),'reactants':json.dumps(e['reactant_tokens']),'products':json.dumps(e['product_tokens'])} for eid,e in result['network']['events'].items()])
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
 put('README.txt','Structure/reaction handoff only. JSON preserves open continuation and shared external connectivity. SDF coordinates are 2D display coordinates, not quantum geometry. Unknown energies and spins remain pending. No credentials or API contexts are included.\n')
 putjson('manifest.json',{'schema':'polymer-research-package-v1','generator':'PAGenT','source_sha256':result['source_sha256'],'renderer_sha256':{name:__import__('hashlib').sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in ('presentation.py','exporter.py')},'path_ids':[p['id'] for p in v['paths']],'files':{name:__import__('hashlib').sha256(data).hexdigest() for name,data in files.items()}})
 stream=io.BytesIO()
 with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in files.items():z.writestr(name,data)
 return stream.getvalue()
