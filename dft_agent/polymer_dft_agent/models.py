"""Common mapped inventories, explicit caps, conformers and direct encounter guesses."""
from copy import deepcopy
from collections import Counter
from .store import digest,read

def graph_from_state(sp):
 import networkx as nx
 g=nx.Graph()
 for a in sp['atoms']:g.add_node(a['map'],element=a['element'],isotope=a.get('isotope',0),formal_charge=a.get('formal_charge',0),radical_electrons=a.get('formal_radicals',0))
 for b in sp['bonds']:g.add_edge(*b['maps'],order=b['order'])
 return g

def rdkit_model(g,caps,boundary):
 from rdkit import Chem
 from rdkit.Chem import AllChem
 maps=sorted(g);rw=Chem.RWMol();idx={}
 for m in maps:
  a=g.nodes[m]
  if a.get('chirality','CHI_UNSPECIFIED')!='CHI_UNSPECIFIED':raise ValueError('Mapped stereochemical conformer preparation requires review; not silently discarded')
  atom=Chem.Atom(a['element']);atom.SetAtomMapNum(m);atom.SetNoImplicit(True);atom.SetIsotope(a.get('isotope',0));atom.SetFormalCharge(a.get('formal_charge',0));atom.SetNumRadicalElectrons(a.get('radical_electrons',0));idx[m]=rw.AddAtom(atom)
 for a,b,x in g.edges(data=True):rw.AddBond(idx[a],idx[b],{1:Chem.BondType.SINGLE,1.5:Chem.BondType.AROMATIC,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[x['order']])
 mol=rw.GetMol();Chem.SanitizeMol(mol)
 params=AllChem.ETKDGv3();params.randomSeed=271828;params.pruneRmsThresh=-1
 ids=AllChem.EmbedMultipleConfs(mol,numConfs=3,params=params);confs=[]
 for cid in ids:
  if not AllChem.UFFHasAllMoleculeParams(mol):raise ValueError('UFF coverage missing; explicit conformer preparation required')
  ff=AllChem.UFFGetMoleculeForceField(mol,confId=cid);code=ff.Minimize(maxIts=400)
  confs.append({'coordinates':mol.GetConformer(cid).GetPositions().tolist(),'uff_energy_kcal_mol':float(ff.CalcEnergy()),'uff_converged':code==0})
 if len(confs)!=3:raise ValueError('Three-conformer preparation incomplete')
 best=min(confs,key=lambda c:c['uff_energy_kcal_mol']);rad=sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms())
 if rad>2:raise ValueError('More than two formal unpaired electrons in a connected species')
 model={'maps':maps,'atoms':[[g.nodes[m]['element'],*xyz] for m,xyz in zip(maps,best['coordinates'])],'bonds':[[a,b,x['order']] for a,b,x in g.edges(data=True)],'isotopes':[g.nodes[m].get('isotope',0) for m in maps],'charge':sum(a.GetFormalCharge() for a in mol.GetAtoms()),'spin':rad if rad<=1 else None,'spin_pending':rad>1,'formal_radicals':rad,'conformers':confs,'caps':[c for c in caps if c['map'] in g],'boundary_sha256':boundary,'mapped_smiles':Chem.MolToSmiles(mol),'constraints':None}
 return model

def build_models(p,window_index=None):
 import networkx as nx
 # Use a genuine saved context, never an invented repeat unit or unrelated molecule.
 snaps=p['context_candidates'];snapshot=None
 if snaps:
  if window_index is None:raise ValueError('Polymer requires explicit saved common-window selection through build_models(window_index)')
  snapshot=snaps[window_index]
  required={e['map'] for event in p['events'].values() for kind in ('radical_edits','charge_edits') for e in event['request']['source_event'].get(kind,[])}
  required|={event['request']['source_event']['source_atom_maps'][i] for event in p['events'].values() for e in event['request']['source_event'].get('physical_edits',[]) for i in e['atoms']}
  if not required<={n['map'] for n in snapshot['nodes']}:raise ValueError('Saved context does not cover reaction centers; further real-context materialization required')
 g=nx.Graph()
 for token,count in p['paths'][0]['inventories'][0].items():
  if count!=1:raise ValueError('Repeated mapped token instances need explicit distinct atom mappings')
  sp=p['species'][token]
  if not sp.get('boundary_context'):
   added=graph_from_state(sp)
   if set(g)&set(added):raise ValueError('Duplicate material atom maps')
   g=nx.compose(g,added)
 if snapshot:
  for n in snapshot['nodes']:g.add_node(n['map'],**deepcopy(n['attrs']))
  for b in snapshot.get('bonds',[]):
   if isinstance(b,dict):g.add_edge(b['a'],b['b'],**b.get('attrs',{'order':b.get('order',1)}))
   else:g.add_edge(b[0],b[1],**b[2])
 # Reverse the earliest recorded chemical value at each site to recover the common initial state.
 originals={}
 for path in p['paths']:
  seen=set()
  for eid in path['events']:
   e=p['events'][eid]['request']['source_event']
   if e.get('event_kind')=='context_expansion':continue
   for edit in e.get('physical_edits',[]):
    a,b=[e['source_atom_maps'][i] for i in edit['atoms']];k=('bond',*sorted((a,b)))
    if k not in seen:
     if k in originals and originals[k]!=edit['before']:raise ValueError('Incompatible common initial bond state')
     originals[k]=edit['before'];seen.add(k)
   for field,attr in [('charge_edits','formal_charge'),('radical_edits','radical_electrons')]:
    for edit in e.get(field,[]):
     k=(attr,edit['map'])
     if k not in seen:
      if k in originals and originals[k]!=edit['before']:raise ValueError('Incompatible initial electronic representation')
      originals[k]=edit['before'];seen.add(k)
 for k,v in originals.items():
  if k[0]=='bond':
   if g.has_edge(k[1],k[2]):g.remove_edge(k[1],k[2])
   if v:g.add_edge(k[1],k[2],order=v)
  else:g.nodes[k[1]][k[0]]=v
 caps=[]
 for port in (snapshot or {}).get('open_ports',[]):
  if port.get('bond_order',1)!=1:raise ValueError('Non-single boundary requires explicit cap design')
  m=max([*g,900000])+1;a=port['anchor_map'];g.add_node(m,element='H',isotope=0,formal_charge=0,radical_electrons=0,artificial_cap=True);g.add_edge(a,m,order=1)
  caps.append({'map':m,'anchor_map':a,'port':port,'role':'artificial QM cap'})
 boundary=digest({'snapshot':snapshot,'caps':caps});p['comparison_window']={'snapshot':snapshot,'caps':caps,'digest':boundary,'source':'saved genuine context; no new materialization performed'}
 initial_signature=sorted((m,a['element'],a.get('isotope',0)) for m,a in g.nodes(data=True));initial_charge=sum(a.get('formal_charge',0) for _,a in g.nodes(data=True))
 for path in p['paths']:
  current=deepcopy(g);path['model_inventories']=[]
  for step in range(len(path['events'])+1):
   inventory=[]
   for comp in nx.connected_components(current):
    sub=current.subgraph(comp);key='m_'+digest({'nodes':sorted((m,dict(a)) for m,a in sub.nodes(data=True)),'edges':sorted((min(a,b),max(a,b),x['order']) for a,b,x in sub.edges(data=True)),'boundary':boundary})[:20]
    if key not in p['models']:p['models'][key]=rdkit_model(sub,caps,boundary)
    inventory.append(key)
   path['model_inventories'].append(inventory)
   if step==len(path['events']):break
   ev=p['events'][path['events'][step]];e=ev['request']['source_event']
   if e.get('photons',0) or any(word in str(e.get('event_kind','')).lower() for word in ('excitation','intersystem','internal_conversion')):
    ev['assessment']='pending_excited_state';path['blocked_after_step']=step;break
   if e.get('event_kind')=='context_expansion':continue
   protected={c['map'] for c in caps}
   for edit in e.get('physical_edits',[]):
    a,b=[e['source_atom_maps'][i] for i in edit['atoms']]
    if {a,b}&protected:raise ValueError('Artificial cap is a reaction center')
    if current.get_edge_data(a,b,{}).get('order',0)!=edit['before']:raise ValueError('Bond replay mismatch')
    if current.has_edge(a,b):current.remove_edge(a,b)
    if edit['after']:current.add_edge(a,b,order=edit['after'])
   for field,attr in [('charge_edits','formal_charge'),('radical_edits','radical_electrons')]:
    for edit in e.get(field,[]):
     if current.nodes[edit['map']].get(attr,0)!=edit['before']:raise ValueError('Electronic replay mismatch')
     current.nodes[edit['map']][attr]=edit['after']
   if sorted((m,a['element'],a.get('isotope',0)) for m,a in current.nodes(data=True))!=initial_signature:raise ValueError('Atom/isotope inventory mismatch')
   if sum(a.get('formal_charge',0) for _,a in current.nodes(data=True))!=initial_charge:raise ValueError('Total charge mismatch')
 return {'models':len(p['models']),'window':boundary,'note':'Finite-window and electronic-state adequacy remain subject to review.'}

def ts_guess(p,event_id,model_ids,placements,spin):
 """Explicit per-fragment rigid placements and mapped atom corrections, not a scan."""
 from scipy.spatial.transform import Rotation
 import numpy as np
 if len(model_ids)!=len(placements):raise ValueError('One placement per actual fragment')
 models=[p['models'][m] for m in model_ids]
 if len(models)>1 and (len(models)!=2 or any(m['spin']!=1 or m['charge']!=0 for m in models) or spin!=0):raise ValueError('Current fragment-opposing-spin seed supports two neutral doublets coupled to Ms=0 only; other states pending')
 combined=deepcopy(models[0]);combined.update(atoms=[],maps=[],bonds=[],isotopes=[],caps=[],fragments=[],spin=spin,spin_pending=False,uks=True)
 for model,place in zip(models,placements):
  xyz=np.array([a[1:] for a in model['atoms']]);xyz=Rotation.from_rotvec(place['rotation_vector']).apply(xyz)+np.array(place['translation']);start=len(combined['maps']);combined['fragments'].append(list(range(start,start+len(xyz))))
  combined['atoms'] += [[a[0],*r] for a,r in zip(model['atoms'],xyz.tolist())];combined['maps']+=model['maps'];combined['bonds']+=model['bonds'];combined['isotopes']+=model['isotopes'];combined['caps']+=model['caps']
 combined['charge']=sum(m['charge'] for m in models);combined['formal_radicals']=sum(m['formal_radicals'] for m in models)
 if len(models)==1:combined.pop('fragments',None)
 if len(set(combined['maps']))!=len(combined['maps']):raise ValueError('Duplicate atom maps in TS assembly')
 key='ts_'+digest(combined)[:20];combined['target_id']='ts_event_'+event_id;p['models'][key]=combined;p['events'][event_id]['ts_model']=key
 return {'model_id':key,'status':'candidate_guess','not_validated':True}


def descent_guess(root,p,event_id,frequency_task,side,direction,displacement):
 """Bidirectional displacement, not IRC; compare against explicit mapped endpoints."""
 import numpy as np
 from pathlib import Path
 if side not in ('reactants','products') or direction not in (-1,1) or not 0<displacement<=0.3:raise ValueError('Invalid descent request')
 event=p['events'][event_id];task=p['tasks'][frequency_task]
 if task['state']!='COMPLETED' or task['operation']!='frequency' or task['model_id']!=event['ts_model']:raise ValueError('Requires this event TS frequency')
 result=task['result'];indices=result['imaginary_mode_indices']
 if len(indices)!=1:raise ValueError('Requires exactly one relevant candidate mode')
 ts=p['models'][event['ts_model']];actual=set(ts['maps']);target_models=None
 for path in p['paths']:
  if event_id in path['events']:
   i=path['events'].index(event_id)+(side=='products')
   if i<len(path.get('model_inventories',[])):
    chosen=[p['models'][m] for m in path['model_inventories'][i] if set(p['models'][m]['maps'])<=actual]
    if {m for model in chosen for m in model['maps']}==actual:target_models=chosen;break
 if target_models is None:raise ValueError('TS maps do not match complete target endpoint components')
 xyz=np.array(result['coordinates']);mode=np.array(result['normal_modes'][indices[0]]);mode/=max(np.linalg.norm(mode,axis=1));xyz+=direction*displacement*mode
 model=deepcopy(ts);model['atoms']=[[a[0],*r] for a,r in zip(ts['atoms'],xyz.tolist())];model['bonds']=[b for m in target_models for b in m['bonds']];model['spin']=ts['spin'];model['descent_side']=side;model['source_frequency_task']=frequency_task;model['target_id']='descent_'+event_id+'_'+side;model['formal_radicals']=sum(m['formal_radicals'] for m in target_models)
 if model['formal_radicals']==0:model.pop('fragments',None)
 mid='m_'+digest(model)[:20];p['models'][mid]=model
 return {'model_id':mid,'connection_method':'displaced mode then optimize; not IRC','expected_side':side}
