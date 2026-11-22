"""Mapped 2D drawings and path/state views, independent of chemistry records."""
from copy import deepcopy
import html,json,re,hashlib,math
from pathlib import Path
from .notation import condensed,equation
from .species_svg import apply_short_carbon_labels,depict_coordinates,mol_svg_drawer,skeletal_mol
from statistics import median
RENDERER_SHA256=hashlib.sha256(Path(__file__).read_bytes()+Path(__file__).with_name('notation.py').read_bytes()+Path(__file__).with_name('species_svg.py').read_bytes()).hexdigest()
from collections import Counter
from .common import digest,rows

RULE_TITLES={'sigma homolysis':'单键均裂','beta scission':'β 裂解','radical addition to pi bond':'自由基加成','H atom abstraction':'氢原子转移','triplet O2 radical capture':'三重态氧捕获','proton transfer':'质子转移','proton_transfer_hetero':'质子转移','nucleophilic carbonyl addition':'亲核加成羰基','carbonyl_nucleophilic_addition':'亲核加成羰基','tetrahedral carbonyl elimination':'四面体中间体消除','nucleophilic substitution':'亲核取代','sp3_nucleophilic_substitution':'亲核取代','carbonyl electronic excitation':'羰基吸光激发','excited carbonyl alpha cleavage':'激发态羰基 α 断键','real polymer continuation expansion':'真实续链展开'}
RULE_TITLES.update({
 'E2 elimination':'E2 消除',
 'acid-assisted siloxane substitution':'酸促进硅氧键取代',
 'complete multiple-bond dissociation':'多重键完全断裂',
 'intramolecular H migration':'分子内氢迁移',
 'neutral beta-HCl elimination':'中性 β-HCl 消除',
 'neutral beta-HX elimination':'中性 β-HX 消除',
 'polymer reaction window activation':'反应区域展开',
 'radical disproportionation':'自由基歧化',
 'radical recombination':'自由基复合',
 'siloxane substitution':'硅氧键取代',
 'singlet O2 radical capture':'单线态氧捕获自由基',
 'sulfide peroxide oxygen transfer':'过氧化物向硫醚转氧',
 'triplet O2 H abstraction':'三重态氧夺氢',
 'product electronic relaxation':'产物电子弛豫',
 'conditional electronic deactivation':'条件电子失活',
 'conditional internal conversion':'条件内转换',
 'conditional intersystem crossing':'条件系间窜越',
 'conditional triplet energy transfer':'条件三线态能量转移',
 'O2 electronic representation normalization':'氧气电子态表示整理',
 'fragment correlation release':'关联碎片释放',
 'closed-shell six-center elimination':'闭壳层六中心消除',
 'peroxide photodissociation':'过氧化物光解',
 'excited peroxide O-O cleavage':'激发态过氧键断裂',
 'carbonyl diradical excitation':'羰基双自由基激发',
 'peroxy radical addition to CO':'过氧自由基对一氧化碳加成',
 'base-assisted siloxane substitution':'碱促进硅氧键取代',
 'sulfoxide peroxide oxygen transfer':'过氧化物向亚砜转氧',
 'atom abstraction':'原子夺取',
 'acyl radical decarbonylation':'酰基自由基脱羰',
})
def event_title(edge):
 family=edge.get('family') or edge['rule_id'].split('.')[-1].replace('_',' ')
 ros_titles={'singlet O2 ene hydroperoxide candidate':'单线态氧烯反应（净过程）',
  'singlet O2 diene diradical addition':'单线态氧与共轭二烯加成',
  'diene peroxide diradical ring closure':'二烯过氧双自由基闭环',
  'singlet O2 sulfide persulfoxide addition':'单线态氧与硫醚加成',
  'persulfoxide protic solvent addition':'水或醇加成于过硫氧化物',
  'persulfoxide outer oxygen transfer':'过硫氧化物向硫中心转氧'}
 if family in ros_titles:return {'zh':ros_titles[family],'en':family}
 return {'zh':RULE_TITLES.get(family,family.replace('_',' ')),'en':family.replace('_',' ')}

def mapped_edits(edge):
 maps=edge.get('source_atom_maps',[])
 return [{**edit,'maps':[maps[i] if 0<=i<len(maps) else None for i in edit['atoms']]} for edit in edge.get('physical_edits',[])]

def molecule(network,token):
 from rdkit import Chem
 raw=network.graph(token);params=Chem.SmilesParserParams();params.removeHs=False
 return Chem.Mol(raw) if isinstance(raw,Chem.Mol) else Chem.MolFromSmiles(raw,params)

def continuation_info(descriptor,port):
 """Resolve composite aliases back to the actual exterior provider identity."""
 snapshot=descriptor.get('snapshot') or {};metadata=snapshot.get('metadata',{})
 content=(descriptor.get('provider') or {}).get('content') or {}
 external=port.get('external_id','');namespace=metadata.get('map_namespace','')
 while content.get('kind')=='composite':
  ns,sep,inner=external.partition('::')
  member=next((m for m in content.get('members',[]) if m['namespace']==ns),None)
  if not sep or member is None:break
  namespace=ns;external=inner;content=(member.get('provider') or {}).get('content') or {}
 infinite=content.get('kind') in ('repeating_chain','periodic_network')
 if not content:infinite=str(snapshot.get('provider_id','')).startswith('repeat-chain-v1') or metadata.get('model')=='repeat_smiles'
 return {'infinite':infinite,'label':'J'+digest([namespace,external])[:3].upper()}

def draw(network,token,anchors,focus=(),maps=False,mono=False,compact=True,edits=(),side='reactant',clean=False,show_h_maps=(),anchor_out=None):
 full=molecule(network,token)
 raw=skeletal_mol(full,set(focus)|set(show_h_maps))
 from rdkit import Chem
 mol=Chem.Mol(raw)
 if clean:focus=();edits=()
 descriptor=network.descriptor(token);snapshot=descriptor.get('snapshot') or {}
 depict_coordinates(mol,anchors,maps)
 if anchor_out is not None:
  conf=mol.GetConformer()
  for atom in mol.GetAtoms():
   m=atom.GetAtomMapNum()
   if m and atom.GetAtomicNum()>1:
    p=conf.GetAtomPosition(atom.GetIdx());anchor_out[m]=(p.x,p.y)
 ports=snapshot.get('open_ports',[])
 port_info={p['anchor_map']:continuation_info(descriptor,p) for p in ports}
 infinite=bool(ports) and all(info['infinite'] for info in port_info.values())
 canvas_width=max(420,min(1600,mol.GetNumAtoms()*28+100));canvas_height=280
 drawer=mol_svg_drawer(canvas_width,canvas_height,noFreetype=True);opt=drawer.drawOptions();opt.clearBackground=False;opt.bondLineWidth=1.5;opt.fixedBondLength=25 if compact else 34;opt.minFontSize=14;opt.maxFontSize=18;opt.padding=.12
 opt.useBWAtomPalette()
 labels=[];port_markers={}
 for a in mol.GetAtoms():
  if a.GetAtomicNum()==0:
   neighbors=[n.GetAtomMapNum() for n in a.GetNeighbors()]
   port=next((p for p in ports if p.get('anchor_map') in neighbors),{})
   info=port_info.get(port.get('anchor_map'),{'infinite':False,'label':'P'+str(neighbors[0] if neighbors else a.GetIdx())});label=info['label']
   opt.atomLabels[a.GetIdx()]=' '
   port_markers[a.GetIdx()]=info
   labels.append({'label':label,'infinite':info['infinite'],'anchor_maps':neighbors,'ports':[port] if port else []})
  if maps and a.GetAtomicNum() and a.GetAtomMapNum():opt.atomLabels[a.GetIdx()]=a.GetSymbol()+':'+str(a.GetAtomMapNum())
  a.SetAtomMapNum(a.GetAtomMapNum())
 # Remove default map numbers from atom labels, retain a separate clickable overlay.
 if not maps:
  for a in mol.GetAtoms():a.SetAtomMapNum(0)
 selected=[a.GetIdx() for a in raw.GetAtoms() if a.GetAtomMapNum() in focus]
 selected=[i for i in selected if i<mol.GetNumAtoms()]
 bond_colors={};map_index={a.GetAtomMapNum():a.GetIdx() for a in raw.GetAtoms()}
 for edit in edits:
  pair=edit.get('maps',[])
  if len(pair)!=2 or any(m not in map_index for m in pair):continue
  bond=mol.GetBondBetweenAtoms(map_index[pair[0]],map_index[pair[1]])
  if bond is None:continue
  color=(.8,.34,.3) if edit['after']==0 else (.17,.58,.46) if edit['before']==0 else (.8,.6,.24)
  bond_colors[bond.GetIdx()]=(.45,.45,.45) if mono else color
 apply_short_carbon_labels(mol,drawer)
 drawer.DrawMolecule(mol,highlightAtoms=selected,highlightAtomColors={i:((.8,.8,.8) if mono else (.83,.9,.85)) for i in selected},highlightBonds=list(bond_colors),highlightBondColors=bond_colors)
 drawer.FinishDrawing();svg=drawer.GetDrawingText()
 circles=[];marker_points=[]
 for atom in mol.GetAtoms():
  if atom.GetAtomicNum()==0:
   p=drawer.GetDrawCoords(atom.GetIdx())
   neighbor=next(iter(raw.GetAtomWithIdx(atom.GetIdx()).GetNeighbors()),None)
   if neighbor is None:continue
   info=port_markers[atom.GetIdx()]
   real=drawer.GetDrawCoords(neighbor.GetIdx());dx=p.x-real.x;dy=p.y-real.y;length=math.hypot(dx,dy)
   if length<1e-6:continue
   dx/=length;dy/=length
   if info['infinite']:
    boundary=mol.GetBondBetweenAtoms(atom.GetIdx(),neighbor.GetIdx()).GetIdx()
    # The virtual port bond itself is dashed, in its true backbone direction.
    svg=re.sub(r'<path\b(?=[^>]*class=[\'"][^\'"]*\bbond-'+str(boundary)+r'\b)[^>]*?/>','',svg,flags=re.S)
    # A wavy continuation tail is a display abbreviation, never a stereo bond.
    endx=p.x+dx*12;endy=p.y+dy*12;span=math.hypot(endx-real.x,endy-real.y)
    wave=[]
    for k in range(49):
     t=k/48;along=span*t;offset=2.1*math.sin(t*math.pi*6)
     wave.append(('M' if k==0 else 'L')+f'{real.x+dx*along-dy*offset:.2f} {real.y+dy*along+dx*offset:.2f}')
    circles.append('<g class="infinite-continuation"><path class="infinite-continuation-bond wavy-continuation" data-boundary="true" data-meaning="omitted-polymer-continuation" d="'+" ".join(wave)+'" stroke="#111111" stroke-width="1.5" fill="none"/><title>Unshown polymer continuation</title></g>')
    marker_points.append((endx,endy))
   else:
    # Start at the dummy endpoint of the drawn bond, not at a horizontal
    # offset chosen from the canvas midpoint. Put the label beyond the arrow.
    def at(along,across=0):return p.x+dx*along-dy*across,p.y+dy*along+dx*across
    def pair(along,across=0):return ' '.join(f'{v:.2f}' for v in at(along,across))
    distance=14
    arrow=f'M{pair(-6)} L{pair(distance)} M{pair(4,-2.8)} L{pair(0)} L{pair(4,2.8)} M{pair(distance-4,-2.8)} L{pair(distance)} L{pair(distance-4,2.8)}'
    label=info['label']
    extent=(abs(dx)*4.5*len(label)+abs(dy)*6)
    tx,ty=at(distance+extent+5)
    ink='#111111' if clean else '#486758'
    circles.append(f'<g class="external-continuation" data-meaning="external-polymer-connection"><path class="external-continuation-bond" d="{arrow}" stroke="{ink}" stroke-width="1.2" stroke-linejoin="round" fill="none"/><text x="{tx:.2f}" y="{ty+4:.2f}" text-anchor="middle" font-size="13" fill="{ink}">{html.escape(label)}</text><title>External polymer connection {html.escape(label)}</title></g>')
    marker_points.extend((at(distance),(tx-4.5*len(label),ty-7),(tx+4.5*len(label),ty+7)))
 for atom in raw.GetAtoms():
  m=atom.GetAtomMapNum()
  if m:
   point=drawer.GetDrawCoords(atom.GetIdx());circles.append(f'<circle class="map-hit map-{m}" data-map="{m}" cx="{point.x:.2f}" cy="{point.y:.2f}" r="9" fill="#000000" fill-opacity="0" stroke="none"><title>#{m}</title></circle>')
 svg=svg.replace('</svg>',''.join(circles)+'</svg>')
 points=[drawer.GetDrawCoords(a.GetIdx()) for a in mol.GetAtoms()]
 if points:
  x0=min([p.x for p in points]+[x for x,y in marker_points])-35;y0=min([p.y for p in points]+[y for x,y in marker_points])-30
  x1=max([p.x for p in points]+[x for x,y in marker_points])+35;y1=max([p.y for p in points]+[y for x,y in marker_points])+30
  box=f'{x0:.2f} {y0:.2f} {max(100,x1-x0):.2f} {max(85,y1-y0):.2f}'
  svg=re.sub(r"viewBox=['\"][^'\"]+['\"]",f'viewBox="{box}"',svg,count=1)
 else:box=f'0 0 {canvas_width} {canvas_height}'
 dimensions=list(map(float,box.split()))
 svg=re.sub(r'width=["\'][^"\']+["\']',f'width="{dimensions[2]}px"',svg,count=1)
 svg=re.sub(r'height=["\'][^"\']+["\']',f'height="{dimensions[3]}px"',svg,count=1)
 charge=sum(a.GetFormalCharge() for a in raw.GetAtoms() if a.GetAtomicNum());radicals=sum(a.GetNumRadicalElectrons() for a in raw.GetAtoms() if a.GetAtomicNum())
 electronic={'X3Sigma_g-':{'zh':'³O₂ · 基态三重态','en':'³O₂ · Ground triplet'},'a1Delta_g':{'zh':'¹O₂ · 单重态 Δ','en':'¹O₂ · Singlet Δ'},'b1Sigma_g+':{'zh':'¹O₂ · 单重态 Σ','en':'¹O₂ · Singlet Σ'}}.get(descriptor.get('term'))
 if not electronic and descriptor.get('kind')=='oxygen_electronic_state':electronic={'zh':'O₂ · 电子态待定','en':'O₂ · Electronic state pending'}
 if not electronic and descriptor.get('manifold') in ('S1_model','T1_model','Sn_unresolved','Tn_unresolved'):electronic={'zh':'激发态模型','en':'Excited-state model'}
 heavy_bonds=[];all_bonds=[]
 for bond in mol.GetBonds():
  a,b=bond.GetBeginAtom(),bond.GetEndAtom()
  if not a.GetAtomicNum() or not b.GetAtomicNum():continue
  p,q=points[a.GetIdx()],points[b.GetIdx()];length=math.hypot(p.x-q.x,p.y-q.y)
  if length>0:
   all_bonds.append(length)
   if a.GetAtomicNum()>1 and b.GetAtomicNum()>1:heavy_bonds.append(length)
 scale={'bond_px':median(heavy_bonds or all_bonds)} if all_bonds else {}
 formula=condensed(raw,full,port_info)
 if descriptor.get('kind')=='oxygen_electronic_state' and descriptor.get('term') in ('X3Sigma_g-','a1Delta_g','b1Sigma_g+'):
  spin='3' if descriptor['term']=='X3Sigma_g-' else '1';formula={'latex':'{}^{'+spin+r'}\mathrm{O}_{2}','text':('³' if spin=='3' else '¹')+'O₂'}
 return {**scale,'token':token,'svg':svg,'condensed':formula,'mapped_smiles':Chem.MolToSmiles(full),'charge':charge,'radical_count':radicals,'electronic_label':electronic,'view_box':box,'natural_width':dimensions[2],'natural_height':dimensions[3],'highlighted_bonds':[{'maps':e.get('maps'),'before':e['before'],'after':e['after']} for e in edits],'polymer':bool(snapshot.get('open_ports')),'infinite':infinite and bool(ports),'continuation':bool(snapshot),'connections':labels,'open_ports':ports,'descriptor_kind':descriptor.get('kind'),'map_ids':[a.GetAtomMapNum() for a in full.GetAtoms() if a.GetAtomMapNum()], 'visible_map_ids':[a.GetAtomMapNum() for a in raw.GetAtoms() if a.GetAtomMapNum()]}

def view(result,trace=(),settings=None):
 from disk_backend.src.mechanism_io import _network
 settings=settings or {};network=_network(result);paths=[]
 for rank,path in enumerate(result.get('paths',[]),1):
  def render(t, anchors=None, show_h_maps=(), anchor_out=None):
   return draw(network,t,anchors or {},(),settings.get('maps',False),settings.get('mono',False),settings.get('compact',True),clean=True,show_h_maps=show_h_maps,anchor_out=anchor_out)
  drawings={}; layout={}
  def default(t):
   if t not in drawings:
    anchors=dict(layout.get(t,{}))
    layout[t]={}
    drawings[t]=render(t,anchors,anchor_out=layout[t])
   return drawings[t]
  steps=[];inventory=Counter(result['initial_tokens']);chemical_index=0
  for index,edge in enumerate(path['steps']):
   event_id=next((eid for eid,e in result['network']['events'].items() if digest(e)==digest(edge)),None)
   physical=edge.get('physical_event',edge.get('event_kind')!='context_expansion')
   if physical:chemical_index+=1
   edits=mapped_edits(edge)
   changed={m for edit in edits if edit['before']!=edit['after'] for m in (edit.get('maps') or ()) if m}
   # Verified physical edit maps are the source of truth for exposed H.
   reactants=[];reactant_anchors=[]
   for t in edge['reactant_tokens']:
    default(t)
    anchors={}
    reactants.append(render(t,layout[t],changed,anchors) if changed else default(t))
    reactant_anchors.append(anchors or layout[t])
   products=[]
   for t in edge['product_tokens']:
    if not physical:
     products.append(default(t));continue
    product_maps={a.GetAtomMapNum() for a in molecule(network,t).GetAtoms() if a.GetAtomicNum()>1}
    anchors=max(reactant_anchors,key=lambda xy:len(product_maps & xy.keys()),default={})
    out={}
    products.append(render(t,anchors,changed,out))
    # Reuse the shared orientation when this newly generated token reacts next.
    if t not in drawings:layout[t]=out
   spectators=inventory-Counter(edge['reactant_tokens'])
   inventory.subtract(edge['reactant_tokens']);inventory.update(edge['product_tokens']);inventory=+inventory
   shown_event={k:v for k,v in edge.items() if k!='energy'}
   steps.append({'index':index,'title':event_title(edge),'chemical_index':chemical_index if physical else None,'event_id':event_id,'rule':edge['rule_id'],'kind':edge.get('event_kind'),'physical':physical,'photons':edge.get('photons',0),'edits':edits,'evidence':edge.get('evidence'),'reactants':reactants,'products':products,'spectators':[{'drawing':default(t),'count':n} for t,n in spectators.items()],'inventory':dict(inventory),'raw_event':shown_event})
  for step in steps:
   step['equation']=equation(step) if step['physical'] else None
  paths.append({'rank':rank,'id':digest(path),'photons':path.get('photons'),'target':path['target_token'],'steps':steps,'initial':[default(t) for t in result['initial_tokens']],'participation':path.get('condition_participation'),'endpoint':path.get('endpoint'),'dependency':path.get('target_dependency')})
 return {'paths':paths,'network_counts':{'mixtures':len(result['network']['mixtures']),'events':len(result['network']['events'])},'job':result['job'],'expanded':result['expanded'],'stop_reason':result['stop_reason'],'history':result.get('history',[]),'trace':list(trace),'truncation':result.get('truncation_diagnostics'),'input_ledger':result['input_ledger'],'network':search_graph(result),'source_sha256':result['source_sha256']}

def search_graph(result):
 mixtures=result['network']['mixtures'];events=result['network']['events'];trans=result['network']['transitions']
 selected=set()
 for p in result.get('paths',[]):
  cursor=p['node_id']
  while cursor:
   selected.add(cursor);cursor=mixtures[cursor].get('parent')
 # Selection is a view only: retain all recorded transitions for later filtering.
 nodes=[{'id':k,'depth':v['depth'],'selected':k in selected,'phase':v.get('electronic_phase'),'tokens':v['tokens']} for k,v in mixtures.items()]
 links=[{**t,'rule':events[t['event']]['rule_id'],'kind':events[t['event']].get('event_kind'),'family':events[t['event']].get('family'),'reactants':events[t['event']]['reactant_tokens'],'products':events[t['event']]['product_tokens'],'selected':t['target'] in selected and mixtures[t['target']].get('parent')==t['source'] and mixtures[t['target']].get('event')==t['event']} for t in trans]
 return {'nodes':nodes,'links':links,'scope':'complete recorded mixture transitions; event instances keep coexistence'}
