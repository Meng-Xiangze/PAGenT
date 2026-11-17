"""Editable publication figures and traceable, unexecuted handoff packages."""
import csv,io,json,zipfile,html,re,base64
from pathlib import Path
from .common import digest,read,load_result,rows,KERNEL
from .presentation import view

LABELS={
 'zh':{'title':'反应机理候选','step':'步骤','representation':'表示展开','reactants':'反应物','products':'剩余链 / 参与物','released':'游离产物','pending':'待定','energy':'平均键能粗估','photons':'吸光次数','history':'搜索历程','network':'混合物状态与事件','missing':'未记录时间轨迹','source':'来源','conditions':'任务条件','stop':'停止原因','verify':'回放检查'},
 'en':{'title':'Reaction mechanism candidates','step':'Step','representation':'Representation change','reactants':'Reactants','products':'Remaining chain / participants','released':'Released products','pending':'Pending','energy':'Average-bond-energy estimate','photons':'Photons','history':'Search history','network':'Mixture states and events','missing':'Time history not recorded','source':'Source','conditions':'Task conditions','stop':'Stop reason','verify':'Replay verification'}}

def text(x,y,value,size=18,color='#243634'):
 return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{html.escape(str(value))}</text>'

def embedded_font():
 p=Path(__file__).parent/'static'/'fonts'/'NotoSansSC-subset.woff2'
 if not p.exists():return ''
 return '@font-face{font-family:Research;src:url(data:font/woff2;base64,'+base64.b64encode(p.read_bytes()).decode()+') format("woff2");}'

def canvas(body,w=1200,h=800,width_mm=180,title=''):
 return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width_mm}mm" height="{width_mm*h/w:.3f}mm" viewBox="0 0 {w} {h}"><title>{html.escape(title)}</title><style>{embedded_font()}text{{font-family:Research,"Noto Sans CJK SC",sans-serif}}</style><rect width="100%" height="100%" fill="white"/>{body}</svg>'

def inner(svg):return re.sub(r'^.*?<svg[^>]*>','',svg,flags=re.S).rsplit('</svg>',1)[0]

def step_svg(step,language='zh',settings=None):
 settings=settings or {};l=LABELS[language];width=settings.get('width_mm',180)
 fontsize=settings.get('font_size',9)*1200/(width*72/25.4)
 offset=settings.get('label_offset',0);body=text(38,48+offset,f"{l['step']} {step['index']+1:02d} · {step['rule'].split('.')[-1].replace('_',' ')}",fontsize)
 if not step['physical']:
  body+=text(38,78+offset,l['representation'],fontsize*.85)
 energy=step['energy'].get('dH_state_aware_kJ_mol')
 left=step['reactants'];right=step['products'];height=max(len(left),len(right),1)*220+125
 body+=text(38,105,l['reactants'],fontsize*.8)+text(680,105,l['products'],fontsize*.8)
 body+='<path d="M567 200 H633 M622 193 L633 200 L622 207" fill="none" stroke="#456660" stroke-width="2"/>'
 for column,drawings in enumerate((left,right)):
  for i,d in enumerate(sorted(drawings,key=lambda x:not x['continuation'])):
   x=30 if column==0 else 665;y=120+i*220
   body+=f'<svg x="{x}" y="{y}" width="505" height="190" viewBox="0 0 680 235">{inner(d["svg"])}</svg>'
   if column==1 and not d['polymer']:body+=text(x+12,y+204,l['released'] if d['token'] not in [a['token'] for a in left] else l['products'],fontsize*.65)
 footer=f"{l['energy']}: {l['pending'] if energy is None else str(round(energy,2))+' kJ mol⁻¹'}   ·   {l['photons']}: {step['photons']}" if step['physical'] else l['representation']+' · ΔE —'
 body+=text(38,height-18,footer,fontsize*.72)
 return canvas(body,h=height,width_mm=width,title=step['rule'])

def path_svg(path,language='zh',settings=None):
 settings=settings or {};parts=[];y=100;x=0;horizontal=settings.get('orientation')=='horizontal'
 for step in path['steps']:
  svg=step_svg(step,language,settings);height=float(re.search(r'viewBox="0 0 1200 ([\d.]+)"',svg)[1]);parts.append(f'<svg x="{x}" y="{y}" width="1200" height="{height}" viewBox="0 0 1200 {height}">{inner(svg)}</svg>')
  if horizontal:x+=1200
  else:y+=height+15
 h=max([float(re.search(r'viewBox="0 0 1200 ([\d.]+)"',step_svg(s,language,settings))[1]) for s in path['steps']]+[100])+120 if horizontal else y
 w=max(1200,x) if horizontal else 1200
 body=text(38,48,f"{LABELS[language]['title']} · {path['rank']:02d}",26)+''.join(parts)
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
 chosen=[n for n in graph['nodes'] if (not phase or n['phase']==phase) and n['depth']<=settings.get('max_depth',100)]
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

def report(v,verification,language,settings):
 l=LABELS[language];job=v['job'];summary={'target':job.get('target'),'conditions':job.get('conditions'),'search':job.get('search'),'constraints':job.get('constraints'),'polymer_definition':job.get('polymer_definition',job.get('polymer'))}
 md=[f'# {l["title"]}',f'## {l["conditions"]}', '```json',json.dumps(summary,ensure_ascii=False,indent=2),'```',f'{l["stop"]}: {v["stop_reason"]}',f'{l["verify"]}: {verification.get("status","pending")}']
 figures=[]
 for path in v['paths']:
  md.append(f'## {l["title"]} {path["rank"]}')
  for step in path['steps']:
   md.extend([f'### {l["step"]} {step["index"]+1}: {step["rule"]}',f'{l["energy"]}: {step["energy"].get("dH_state_aware_kJ_mol",l["pending"])} kJ mol⁻¹; {l["photons"]}: {step["photons"]}',f'Event: {step["event_id"]}', '```json',json.dumps({'edits':step['edits'],'evidence':step['evidence'],'pending':step['energy'].get('state_energy_pending',[]),'inventory':step['inventory']},ensure_ascii=False,indent=2),'```'])
   figures.append('<section>'+step_svg(step,language,settings)+'</section>')
 markdown='\n\n'.join(md)
 document='<!doctype html><html lang="'+language+'"><meta charset="utf-8"><title>'+l['title']+'</title><style>body{margin:32px;color:#243634;font:15px sans-serif}svg{max-width:100%;height:auto}section{break-inside:avoid;margin-bottom:25px}pre{white-space:pre-wrap;overflow-wrap:anywhere} @media print{button,.raw{display:none}body{margin:0}@page{size:A4;margin:12mm}}</style><button onclick="print()">'+('打印 / PDF' if language=='zh' else 'Print / PDF')+'</button><h1>'+l['title']+'</h1><p>'+html.escape(l['stop']+': '+v['stop_reason'])+'</p>'+''.join(figures)+'<h2>'+l['conditions']+'</h2><pre>'+html.escape(json.dumps(summary,ensure_ascii=False,indent=2))+'</pre><h2>'+l['verify']+'</h2><p>'+html.escape(verification.get('status','pending'))+'</p><details class="raw"><summary>JSON</summary><pre>'+html.escape(json.dumps({'job':job,'verification':verification},ensure_ascii=False,indent=2))+'</pre></details></html>'
 return markdown,document

def bundle(result,verification,trace,settings,layout,checkpoint=None):
 from disk_backend.src.mechanism_io import _network,_state_record
 import mechanism_api as api
 from rdkit import Chem
 from rdkit.Chem import rdDepictor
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
 putjson('result.json',result);putjson('selected_paths.json',display_result['paths']);putjson('task.json',result['job']);putjson('verification.json',verification);putjson('layout.json',layout);putjson('figure_settings.json',settings);putjson('trace.json',trace)
 # Existing QM adapter exports actual event and context records; never run it.
 import tempfile
 with tempfile.TemporaryDirectory() as td:
  out=Path(td)/'handoff.json';api.export_result(result,str(out),storage='memory',kind='qm',event_ids=list(dict.fromkeys(x for x in event_ids if x)))
  qm=read(out)
 network=_network(result);tokens=sorted(set(result['initial_tokens']+[t for p in display_result['paths'] for e in p['steps'] for t in e['reactant_tokens']+e['product_tokens']]))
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

