"""Mapped 2D drawings and path/state views, independent of chemistry records."""
from copy import deepcopy
import html,json,re,hashlib,math
from pathlib import Path
from .notation import condensed,equation
from .species_svg import apply_short_carbon_labels,decorate_boundaries,depict_coordinates,emphasize_formal_charges,enlarge_dummy_asterisks,mark_unpaired_electrons,mol_svg_drawer,prepare_draw_options,skeletal_mol
from statistics import median
RENDERER_SHA256=hashlib.sha256(Path(__file__).read_bytes()+Path(__file__).with_name('notation.py').read_bytes()+Path(__file__).with_name('species_svg.py').read_bytes()).hexdigest()
from collections import Counter
from .common import digest,rows

RULE_TITLES={'sigma homolysis':'单键均裂','beta scission':'β 裂解','radical addition to pi bond':'自由基加成','H atom abstraction':'氢原子转移','triplet O2 radical capture':'三重态氧捕获','proton transfer':'质子转移','proton_transfer_hetero':'质子转移','nucleophilic carbonyl addition':'亲核加成羰基','carbonyl_nucleophilic_addition':'亲核加成羰基','tetrahedral carbonyl elimination':'四面体中间体消除','nucleophilic substitution':'亲核取代','sp3_nucleophilic_substitution':'亲核取代','carbonyl electronic excitation':'羰基吸光激发','excited carbonyl alpha cleavage':'激发态羰基 α 断键','real polymer continuation expansion':'真实续链展开'}
RULE_TITLES.update({
 'E2 elimination':'E2 消除',
 'acid-assisted siloxane substitution':'酸促进硅氧键取代',
 'protonated siloxane addition':'质子化硅氧烷加成',
 'pentacoordinate silicon collapse':'五配位硅中间体解离',
 'complete multiple-bond dissociation':'多重键完全断裂',
 'intramolecular H migration':'分子内氢迁移',
 'double hydrogen shift':'双氢迁移',
 'four-centre hydrogen shift':'四中心单氢迁移',
 'alder ene':'Alder-ene 氢烯反应',
 'hydride transfer':'氢负离子转移',
 'thermal 1,4 molecular H2 elimination':'六元环二烯芳构化脱 H₂',
 'neutral beta-HCl elimination':'中性 β-HCl 消除',
 'neutral beta-HBr elimination':'中性 β-HBr 消除',
 'neutral beta-HF elimination':'中性 β-HF 消除',
 'X-Y pi addition/elimination':'π 键上的 X–Y 加成与消除',
 'photo-Fries radical-pair recombination':'光 Fries 自由基对偶合',
 'allylic or tertiary carbon–halogen heterolysis':'烯丙基或叔碳碳–卤键异裂',
 'halide beta-hydrogen abstraction':'卤离子夺取 β 氢',
 'excited carbonyl beta cleavage':'激发态羰基 β 断键',
 'polymer reaction window activation':'反应区域展开',
 'radical disproportionation':'自由基歧化',
 'radical recombination':'自由基复合',
 'siloxane substitution':'硅氧键取代',
 'anionic silicon addition':'阴离子对硅加成',
 'anionic pentacoordinate silicon collapse':'五配位硅阴离子离去',
 '1,3-dipolar cycloaddition':'1,3-偶极环加成',
 'ozone alkene cycloaddition':'臭氧对烯烃环加成',
 'carbonyl-forming elimination':'成羰基消除',
 'protonated acetal heterolysis':'质子化缩醛异裂',
 'tetracoordinate silicon addition':'四配位硅亲核加成',
 'pentacoordinate silicon ligand departure':'五配位硅配体离去',
 'thermal 6pi electrocyclic':'热6π电环化',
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
 'disulfide photohomolysis':'二硫键光均裂',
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
  'singlet O2 perepoxide addition':'单线态氧加成生成过氧环氧化物',
  'perepoxide allylic hydrogen abstraction':'过氧环氧化物夺取烯丙位氢',
  'singlet O2 diene diradical addition':'单线态氧与共轭二烯加成',
  'singlet O2 diene [4+2] cycloaddition':'单线态氧与1,3-二烯的协同[4+2]环加成',
  'diene peroxide diradical ring closure':'二烯过氧双自由基闭环',
  'singlet O2 sulfide persulfoxide addition':'单线态氧与硫醚加成',
  'persulfoxide protic solvent addition':'水或醇加成于过硫氧化物',
  'hydroperoxysulfonium alkoxide addition':'烷氧负离子对氢过氧锍盐加成',
  'persulfoxide outer oxygen transfer':'过硫氧化物向硫中心转氧',
  'singlet oxygen physical deactivation':'单线态氧物理失活',
  'hydroperoxyl H-atom disproportionation':'氢过氧自由基氢原子歧化',
  'hydroperoxyl superoxide electron transfer':'氢过氧自由基与超氧阴离子的电子转移'}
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
 from disk_backend.src.polymer_context import boundary_provenance
 kind,namespace,external=boundary_provenance(descriptor,port)
 return {'kind':kind,'infinite':kind=='infinite','label':'J'+digest([namespace,external])[:3].upper()}


def is_display_methyl(descriptor, port):
 """Reveal a recorded terminal CH3 branch, never treat it as omitted chain."""
 content=(descriptor.get('provider') or {}).get('content') or {}
 external=port.get('external_id','')
 while content.get('kind')=='composite':
  namespace,sep,external=external.partition('::')
  members=[m['provider']['content'] for m in content.get('members',[]) if m.get('namespace')==namespace]
  if not sep or len(members)!=1:return False
  content=members[0]
 if content.get('kind')!='static' or port.get('bond_order')!=1:return False
 block=next((b for b in content.get('blocks',[]) if b['external_id']==external),None)
 if not block or block.get('new_ports'):return False
 connections=block.get('connections',[])
 if len(connections)!=1 or connections[0]['port_id']!=port['id']:return False
 carbon=connections[0]['local_id'];graph=block['graph'];nodes={n['id']:n['attrs'] for n in graph['nodes']}
 neutral=lambda a: not any(a.get(k) for k in ('isotope','formal_charge','radical_electrons','aromatic'))
 if len(nodes)!=4 or nodes.get(carbon,{}).get('element')!='C' or not all(
     neutral(a) and a['element']==('C' if i==carbon else 'H') for i,a in nodes.items()):return False
 bonds=graph['bonds']
 if len(bonds)!=3 or {frozenset((b['a'],b['b'])) for b in bonds if b['attrs']['order']==1}!={
      frozenset((carbon,i)) for i in nodes if i!=carbon}:return False
 return True


def _display_oxygen(mol):
 """Draw an isolated oxygen electronic state as O=O, with no radical dots.

 The stored graph is left unchanged. Electron counting still reads that graph,
 including a diradical Lewis form such as [O][O].
 """
 from rdkit import Chem
 if mol.GetNumAtoms()!=2 or mol.GetNumBonds()!=1:return mol
 if any(a.GetAtomicNum()!=8 or a.GetFormalCharge() for a in mol.GetAtoms()):return mol
 rw=Chem.RWMol(mol)
 bond=rw.GetBondWithIdx(0);bond.SetBondType(Chem.BondType.DOUBLE);bond.SetIsAromatic(False)
 for atom in rw.GetAtoms():
  atom.SetNumRadicalElectrons(0);atom.SetIsAromatic(False);atom.SetNoImplicit(True)
 out=rw.GetMol();out.UpdatePropertyCache(strict=False)
 return out

def draw(network,token,anchors,focus=(),maps=False,mono=False,compact=True,edits=(),side='reactant',clean=False,show_h_maps=(),anchor_out=None,cutoffs=()):
 full=molecule(network,token)
 from rdkit import Chem
 if clean:focus=();edits=()
 descriptor=network.descriptor(token);snapshot=descriptor.get('snapshot') or {}
 # Every isolated O2 state is drawn as a double bond. Known terms keep the
 # ³O₂/¹O₂ label below; an unknown term may keep the pending label.
 pictured=_display_oxygen(full) if descriptor.get('kind')=='oxygen_electronic_state' else full
 raw=skeletal_mol(pictured,set(focus)|set(show_h_maps))
 ports=snapshot.get('open_ports',[])
 from disk_backend.src.polymer_context import resolved_boundary_ports
 resolved=dict(resolved_boundary_ports(raw,ports))
 unresolved_count=len(ports)-len(resolved)
 for index,port in list(resolved.items()):
  if not is_display_methyl(descriptor,port):continue
  atom=raw.GetAtomWithIdx(index)
  atom.SetAtomicNum(6);atom.SetNumExplicitHs(3)
  atom.ClearProp('_PolymerBoundaryPort')
  atom.ClearProp('_PolymerExternalInstance')
  # The static provider can be replicated; its local maps are not always
  # globally allocated yet. Do not emit them as selectable reaction maps.
  atom.SetAtomMapNum(0)
  del resolved[index]
 raw.UpdatePropertyCache(strict=False)
 mol=Chem.Mol(raw)
 depict_coordinates(mol,anchors,maps)
 if anchor_out is not None:
  conf=mol.GetConformer()
  for atom in mol.GetAtoms():
   m=atom.GetAtomMapNum()
   if m and atom.GetAtomicNum()>1:
    p=conf.GetAtomPosition(atom.GetIdx());anchor_out[m]=(p.x,p.y)
 port_info={p['anchor_map']:continuation_info(descriptor,p) for p in resolved.values()}
 infinite=not unresolved_count and bool(resolved) and all(continuation_info(descriptor,p)['infinite'] for p in resolved.values())
 canvas_width=max(420,min(1600,mol.GetNumAtoms()*28+100));canvas_height=280
 drawer=mol_svg_drawer(canvas_width,canvas_height,noFreetype=True);opt=prepare_draw_options(drawer);opt.clearBackground=False;opt.bondLineWidth=1.5;opt.fixedBondLength=25 if compact else 34;opt.minFontSize=14;opt.maxFontSize=18;opt.padding=.12
 opt.useBWAtomPalette()
 from polymer_mechanism_agent.cutoff_depiction import cutoff_cap_indices
 labels=[];port_markers={i:'finite' for i in cutoff_cap_indices(mol,cutoffs)}
 for a in mol.GetAtoms():
  if a.GetAtomicNum()==0:
   neighbors=[n.GetAtomMapNum() for n in a.GetNeighbors()]
   port=resolved.get(a.GetIdx())
   if port:
    info=continuation_info(descriptor,port)
    labels.append({'label':info['label'],'infinite':info['infinite'],'kind':info['kind'],'anchor_maps':neighbors,'ports':[port]})
    if info['kind']!='unknown':
     opt.atomLabels[a.GetIdx()]=' '
     port_markers[a.GetIdx()]=info['kind']
     raw.GetAtomWithIdx(a.GetIdx()).SetProp('_omitted_chain_label','~' if info['infinite'] else '…')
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
 drawer.FinishDrawing();svg=emphasize_formal_charges(drawer.GetDrawingText())
 svg,marker_points=decorate_boundaries(svg,mol,drawer,port_markers)
 svg,radical_points=mark_unpaired_electrons(svg,mol,drawer)
 svg,star_points=enlarge_dummy_asterisks(svg,mol,drawer)
 marker_points=list(marker_points)+radical_points+star_points
 circles=[]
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
 account=full if descriptor.get('kind')=='oxygen_electronic_state' else raw
 charge=sum(a.GetFormalCharge() for a in account.GetAtoms() if a.GetAtomicNum());radicals=sum(a.GetNumRadicalElectrons() for a in account.GetAtoms() if a.GetAtomicNum())
 electronic={'X3Sigma_g-':{'zh':'³O₂ · 基态三重态','en':'³O₂ · Ground triplet'},'a1Delta_g':{'zh':'¹O₂ · 单重态 Δ','en':'¹O₂ · Singlet Δ'},'b1Sigma_g+':{'zh':'¹O₂ · 单重态 Σ','en':'¹O₂ · Singlet Σ'}}.get(descriptor.get('term'))
 if not electronic and descriptor.get('kind')=='oxygen_electronic_state':electronic={'zh':'O₂ · 电子态待定','en':'O₂ · Electronic state pending'}
 if not electronic and descriptor.get('manifold') in ('S1/T1','S1_model','T1_model','Sn_unresolved','Tn_unresolved'):electronic={'zh':'激发态 S1/T1','en':'Excited state S1/T1'}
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

def _polymer_maps(network,token):
 if not str(token).startswith('C|'):return set()
 return {a.GetAtomMapNum() for a in molecule(network,token).GetAtoms() if a.GetAtomicNum() and a.GetAtomMapNum()}

def _final_expansion(network,path):
 found=None
 for index,edge in enumerate(path['steps']):
  if edge.get('rule_id')!='polymer.materialize_real_continuation':continue
  products=[t for t in edge.get('product_tokens',()) if str(t).startswith('C|')]
  if not products:continue
  found=(index,max(products,key=lambda t:len(_polymer_maps(network,t))))
 return found

def _materialized_repeat_maps(network,edge,window):
 """Atom maps added by one materialize step, including their hydrogens."""
 bases=[t for t in edge.get('reactant_tokens',()) if str(t).startswith('C|')]
 if not bases:return set()
 base=min(bases,key=lambda t:len(_polymer_maps(network,t)))
 return _polymer_maps(network,window)-_polymer_maps(network,base)

class _WindowDraw:
 def __init__(self,mol,descriptor):
  self.mol=mol;self.state=descriptor
 def graph(self,token):return self.mol
 def descriptor(self,token):return self.state

def _window_source(network,window,undo,keep):
 """Draw an earlier chain on the final expanded window.

 Later bond orders, charges and radicals are undone first. Atoms that belong
 neither to the real engine species nor to repeat units added by materialize
 are then removed. Those repeat units stay so the unified window length is
 preserved.
 """
 from disk_backend.src.polymer_context import PolymerContext,graph_to_mol
 desc=deepcopy(network.descriptor(window))
 ctx=PolymerContext.from_snapshot(desc['snapshot'])
 for edge in reversed(undo):
  for edit in mapped_edits(edge):
   pair=edit.get('maps') or ()
   if len(pair)!=2 or any(m not in ctx.graph for m in pair):continue
   a,b=pair;before=edit.get('before') or 0
   if before:
    data=dict(ctx.graph.get_edge_data(a,b,{}));data['order']=before;data['aromatic']=before==1.5
    data.setdefault('stereo','STEREONONE');ctx.graph.add_edge(a,b,**data)
   elif ctx.graph.has_edge(a,b):ctx.graph.remove_edge(a,b)
  for kind,field in (('charge_edits','formal_charge'),('radical_edits','radical_electrons')):
   for edit in edge.get(kind) or ():
    m=edit.get('map')
    if m in ctx.graph and 'before' in edit:ctx.graph.nodes[m][field]=edit['before']
 stray=[node for node in ctx.graph if node not in keep]
 if stray:
  ctx.graph.remove_nodes_from(stray);ctx.active.difference_update(stray)
  ctx.open_ports={key:port for key,port in ctx.open_ports.items() if port['anchor_map'] in ctx.graph}
  for external in list(ctx.instances):
   ctx.instances[external]={local:mapped for local,mapped in ctx.instances[external].items() if mapped in ctx.graph}
 desc['snapshot']=ctx.snapshot()
 return _WindowDraw(graph_to_mol(ctx,include_boundary_stubs=True),desc)

def _chemical_step(edge):
 """A drawn step is a chemical step: one that receives a chemical index.

 Chain continuation or extension, window materialization or activation,
 reservoir or species supply, and any other bookkeeping event do not.
 A bond-free representation change is bookkeeping even when the event
 omits physical_event. Inventory still follows every omitted event.
 """
 bond_change=any(edit.get('before')!=edit.get('after') for edit in (edge.get('physical_edits') or ()))
 kind=edge.get('event_kind')
 if not bond_change and (edge.get('physical_event') is False or kind in ('context_expansion','representation_change','resonance_redraw')):
  return False
 return bool(edge.get('physical_event', kind!='context_expansion'))

def view(result,trace=(),settings=None,network=None):
 from disk_backend.src.mechanism_io import _network
 from polymer_mechanism_agent.cutoff_depiction import resolved_cutoffs
 settings=settings or {}
 if network is None:network=_network(result)
 paths=[]
 for rank,path in enumerate(result.get('paths',[]),1):
  def render(t, anchors=None, show_h_maps=(), anchor_out=None, cutoffs=(), source=None):
   return draw(source or network,t,anchors or {},(),settings.get('maps',False),settings.get('mono',False),settings.get('compact',True),clean=True,show_h_maps=show_h_maps,anchor_out=anchor_out,cutoffs=cutoffs)
  drawings={}; layout={}
  def default(t,cutoffs=()):
   key=(t,tuple(cutoffs))
   if key not in drawings:
    anchors=dict(layout.get(t,{}))
    layout[t]={}
    drawings[key]=render(t,anchors,anchor_out=layout[t],cutoffs=cutoffs)
   return drawings[key]
  steps=[];inventory=Counter(result['initial_tokens']);chemical_index=0;prior=[]
  expansion=_final_expansion(network,path)
  window_maps=_polymer_maps(network,expansion[1]) if expansion else set()
  repeat_maps=_materialized_repeat_maps(network,path['steps'][expansion[0]],expansion[1]) if expansion else set()
  for index,edge in enumerate(path['steps']):
   before_cutoffs=resolved_cutoffs(result['job'],prior)
   after_cutoffs=resolved_cutoffs(result['job'],[*prior,edge])
   if not _chemical_step(edge):
    inventory.subtract(edge['reactant_tokens']);inventory.update(edge['product_tokens']);inventory=+inventory
    prior.append(edge);continue
   event_id=next((eid for eid,e in result['network']['events'].items() if digest(e)==digest(edge)),None)
   physical=True
   chemical_index+=1
   def source_for(token,undo,index=index):
    maps=_polymer_maps(network,token)
    if expansion and index<=expansion[0] and maps and maps<window_maps:
     try:return _window_source(network,expansion[1],undo,maps|repeat_maps)
     except (KeyError,TypeError,ValueError):return network
    return network
   def paint(token,undo,changed,cutoffs):
    source=source_for(token,undo)
    if source is network:
     default(token,cutoffs);anchors={}
     drawn=render(token,layout[token],changed,anchors,cutoffs) if changed else default(token,cutoffs)
     return drawn,anchors or layout.get(token,{})
    anchors={}
    return render(token,{},changed,anchors,cutoffs,source),None
   edits=mapped_edits(edge)
   changed={m for edit in edits if edit['before']!=edit['after'] for m in (edit.get('maps') or ()) if m}
   # Verified physical edit maps are the source of truth for exposed H.
   reactants=[];reactant_anchors=[]
   reactant_undo=path['steps'][index:expansion[0]] if expansion else ()
   product_undo=path['steps'][index+1:expansion[0]] if expansion else ()
   for t in edge['reactant_tokens']:
    if physical and expansion:
     drawn,anchors=paint(t,reactant_undo,changed,before_cutoffs)
     reactants.append(drawn);reactant_anchors.append(anchors or {})
     continue
    default(t,before_cutoffs)
    anchors={}
    reactants.append(render(t,layout[t],changed,anchors,cutoffs=before_cutoffs) if changed else default(t,before_cutoffs))
    reactant_anchors.append(anchors or layout[t])
   products=[]
   for t in edge['product_tokens']:
    if not physical:
     products.append(default(t,after_cutoffs));continue
    if expansion and _polymer_maps(network,t)<window_maps and index<=expansion[0]:
     drawn,out=paint(t,product_undo,changed,after_cutoffs)
     products.append(drawn)
     continue
    product_maps={a.GetAtomMapNum() for a in molecule(network,t).GetAtoms() if a.GetAtomicNum()>1}
    anchors=max(reactant_anchors,key=lambda xy:len(product_maps & set(xy)),default={})
    out={}
    products.append(render(t,anchors,changed,out,cutoffs=after_cutoffs))
    # Reuse the shared orientation when this newly generated token reacts next.
    if (t,tuple(after_cutoffs)) not in drawings:layout[t]=out
   spectators=inventory-Counter(edge['reactant_tokens'])
   inventory.subtract(edge['reactant_tokens']);inventory.update(edge['product_tokens']);inventory=+inventory
   shown_event={k:v for k,v in edge.items() if k!='energy'}
   steps.append({'index':index,'title':event_title(edge),'chemical_index':chemical_index if physical else None,'event_id':event_id,'rule':edge['rule_id'],'kind':edge.get('event_kind'),'added_kind':edge.get('added_rule_kind'),'provenance_label':edge.get('provenance_label'),'physical':physical,'photons':edge.get('photons',0),'edits':edits,'evidence':edge.get('evidence'),'reactants':reactants,'products':products,'spectators':[{'drawing':default(t,before_cutoffs),'count':n} for t,n in spectators.items()],'inventory':dict(inventory),'raw_event':shown_event})
   prior.append(edge)
  for step in steps:
   step['equation']=equation(step) if step['physical'] else None
  paths.append({'rank':rank,'id':digest(path),'photons':path.get('photons'),'target':path['target_token'],'steps':steps,'initial':[default(t,resolved_cutoffs(result['job'],[])) for t in result['initial_tokens']],'participation':path.get('condition_participation'),'endpoint':path.get('endpoint'),'dependency':path.get('target_dependency')})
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
