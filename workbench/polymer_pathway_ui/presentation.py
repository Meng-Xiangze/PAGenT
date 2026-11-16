"""Mapped 2D drawings and path/state views, independent of chemistry records."""
from copy import deepcopy
import html,json,re
from collections import Counter
from .common import digest,rows

def mapped_edits(edge):
 maps=edge.get('source_atom_maps',[])
 return [{**edit,'maps':[maps[i] if 0<=i<len(maps) else None for i in edit['atoms']]} for edit in edge.get('physical_edits',[])]

def molecule(network,token,focus=()):
 from rdkit import Chem
 raw=network.graph(token);mol=Chem.Mol(raw) if isinstance(raw,Chem.Mol) else Chem.MolFromSmiles(raw)
 rw=Chem.RWMol(mol)
 for atom in reversed(list(mol.GetAtoms())):
  if atom.GetAtomicNum()==1 and atom.GetDegree()==1 and atom.GetFormalCharge()==0 and atom.GetNumRadicalElectrons()==0 and not atom.GetIsotope() and atom.GetAtomMapNum() not in focus:rw.RemoveAtom(atom.GetIdx())
 return rw.GetMol()

def draw(network,token,anchors,focus=(),maps=False,mono=False,compact=True):
 from rdkit import Chem
 from rdkit.Chem import rdDepictor
 from rdkit.Chem.Draw import rdMolDraw2D
 from rdkit.Geometry import Point2D
 mol=molecule(network,token,focus)
 # Compact mode changes 2D scale only. Never hide a real side group as a
 # continuation marker; only true open ports receive exterior labels.
 coords={a.GetIdx():Point2D(*anchors[a.GetAtomMapNum()]) for a in mol.GetAtoms() if a.GetAtomMapNum() in anchors}
 rdDepictor.Compute2DCoords(mol,coordMap=coords,canonOrient=not bool(coords))
 descriptor=network.descriptor(token);snapshot=descriptor.get('snapshot') or {}
 ports=snapshot.get('open_ports',[])
 infinite=str(snapshot.get('provider_id','')).startswith('repeat-chain-v1') or snapshot.get('metadata',{}).get('model')=='repeat_smiles'
 drawer=rdMolDraw2D.MolDraw2DSVG(680,235,noFreetype=True);opt=drawer.drawOptions();opt.clearBackground=False;opt.bondLineWidth=1.5;opt.fixedBondLength=25 if compact else 34;opt.minFontSize=11;opt.maxFontSize=16
 opt.useBWAtomPalette()
 labels=[]
 for a in mol.GetAtoms():
  if a.GetAtomicNum()==0:
   neighbors=[n.GetAtomMapNum() for n in a.GetNeighbors()]
   port=next((p for p in ports if p.get('anchor_map') in neighbors),{})
   label='X'+digest(port['external_id'])[:4] if port.get('external_id') else 'P'+str(neighbors[0] if neighbors else a.GetIdx())
   opt.atomLabels[a.GetIdx()]=label;labels.append({'label':label,'anchor_maps':neighbors,'ports':ports})
  if maps and a.GetAtomMapNum():opt.atomLabels[a.GetIdx()]=(opt.atomLabels[a.GetIdx()] if a.GetIdx() in opt.atomLabels else a.GetSymbol())+':'+str(a.GetAtomMapNum())
  a.SetAtomMapNum(a.GetAtomMapNum())
 # Remove default map numbers from atom labels, retain a separate clickable overlay.
 if not maps:
  for a in mol.GetAtoms():a.SetAtomMapNum(0)
 selected=[a.GetIdx() for a in molecule(network,token,focus).GetAtoms() if a.GetAtomMapNum() in focus]
 selected=[i for i in selected if i<mol.GetNumAtoms()]
 drawer.DrawMolecule(mol,highlightAtoms=selected,highlightAtomColors={i:((.7,.7,.7) if mono else (.72,.87,.84)) for i in selected})
 drawer.FinishDrawing();svg=drawer.GetDrawingText();raw=molecule(network,token,focus)
 circles=[]
 for atom in mol.GetAtoms():
  if atom.GetAtomicNum()==0:
   p=drawer.GetDrawCoords(atom.GetIdx());direction=-1 if p.x<340 else 1
   x=p.x+direction*33
   symbol='∞' if infinite else '↔'
   circles.append(f'<g class="infinite-continuation"><path d="M{p.x+direction*14:.1f} {p.y:.1f} L{x:.1f} {p.y:.1f}" stroke="#698675" stroke-width="1.2" stroke-dasharray="3 3"/><text x="{x+direction*7:.1f}" y="{p.y+5:.1f}" text-anchor="middle" font-size="19" fill="#456859">{symbol}</text><title>Real external polymer continuation; no artificial cap</title></g>')
 for atom in raw.GetAtoms():
  m=atom.GetAtomMapNum()
  if m:
   point=drawer.GetDrawCoords(atom.GetIdx());circles.append(f'<circle class="map-hit map-{m}" data-map="{m}" cx="{point.x:.2f}" cy="{point.y:.2f}" r="9" fill="transparent" stroke="transparent"><title>#{m}</title></circle>')
 svg=svg.replace('</svg>',''.join(circles)+'</svg>')
 return {'token':token,'svg':svg,'polymer':bool(snapshot.get('open_ports')),'infinite':infinite and bool(ports),'continuation':bool(snapshot),'connections':labels,'open_ports':ports,'descriptor_kind':descriptor.get('kind'),'map_ids':[a.GetAtomMapNum() for a in raw.GetAtoms() if a.GetAtomMapNum()]}

def view(result,trace=(),settings=None):
 from disk_backend.src.mechanism_io import _network
 from rdkit.Chem import rdDepictor
 settings=settings or {};network=_network(result);paths=[]
 for rank,path in enumerate(result.get('paths',[]),1):
  all_tokens=list(dict.fromkeys(result['initial_tokens']+[t for e in path['steps'] for t in e['reactant_tokens']+e['product_tokens']]))
  focus={m for e in path['steps'] for edit in mapped_edits(e) for m in edit['maps'] if m}
  anchors={}
  # Use the largest real window as a common 2D reference, never cap it.
  for token in sorted(all_tokens,key=lambda t:molecule(network,t,focus).GetNumAtoms(),reverse=True):
   mol=molecule(network,token,focus);rdDepictor.Compute2DCoords(mol,canonOrient=True)
   conf=mol.GetConformer()
   for atom in mol.GetAtoms():
    m=atom.GetAtomMapNum();p=conf.GetAtomPosition(atom.GetIdx())
    if m and m not in anchors:anchors[m]=(p.x,p.y)
  drawings={t:draw(network,t,anchors,focus,settings.get('maps',False),settings.get('mono',False),settings.get('compact',True)) for t in all_tokens}
  steps=[];inventory=Counter(result['initial_tokens']);cumulative=0.
  for index,edge in enumerate(path['steps']):
   event_id=next((eid for eid,e in result['network']['events'].items() if digest(e)==digest(edge)),None)
   energy=edge.get('energy') or {};value=energy.get('dH_state_aware_kJ_mol')
   physical=edge.get('physical_event',edge.get('event_kind')!='context_expansion')
   if physical:cumulative=cumulative+value if cumulative is not None and value is not None else None
   inventory.subtract(edge['reactant_tokens']);inventory.update(edge['product_tokens']);inventory=+inventory
   steps.append({'index':index,'event_id':event_id,'rule':edge['rule_id'],'kind':edge.get('event_kind'),'physical':physical,'photons':edge.get('photons',0),'energy':energy,'cumulative_energy':cumulative,'edits':mapped_edits(edge),'evidence':edge.get('evidence'),'reactants':[drawings[t] for t in edge['reactant_tokens']],'products':[drawings[t] for t in edge['product_tokens']],'inventory':dict(inventory),'raw_event':edge})
  paths.append({'rank':rank,'id':digest(path),'photons':path.get('photons'),'target':path['target_token'],'steps':steps,'initial':[drawings[t] for t in result['initial_tokens']],'participation':path.get('condition_participation'),'endpoint':path.get('endpoint'),'dependency':path.get('target_dependency')})
 return {'paths':paths,'job':result['job'],'expanded':result['expanded'],'stop_reason':result['stop_reason'],'history':result.get('history',[]),'trace':list(trace),'truncation':result.get('truncation_diagnostics'),'input_ledger':result['input_ledger'],'network':search_graph(result),'source_sha256':result['source_sha256']}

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
