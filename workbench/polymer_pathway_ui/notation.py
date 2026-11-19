"""Condensed structural equations derived from recorded graphs, not guessed mechanisms."""
from collections import Counter
from rdkit import Chem


def condensed(mol, full, port_info):
 """An atom-explicit condensed formula with branches and paired ring labels."""
 original={a.GetAtomMapNum():a for a in full.GetAtoms() if a.GetAtomMapNum()}
 # Equation hydrogens are condensed even when drawn explicitly for a transfer.
 rw=Chem.RWMol(mol)
 for a in reversed(list(mol.GetAtoms())):
  if a.GetAtomicNum()==1 and a.GetDegree()==1 and a.GetNeighbors()[0].GetAtomicNum()!=1 and not a.GetIsotope() and not a.GetFormalCharge() and not a.GetNumRadicalElectrons():rw.RemoveAtom(a.GetIdx())
 mol=rw.GetMol()
 bonds={1:(r'{ - }\allowbreak ','–'),2:('=','='),3:(r'\equiv ','≡'),1.5:(':',':')}
 def bond(a,b):return bonds.get(float(mol.GetBondBetweenAtoms(a,b).GetBondTypeAsDouble()),('{ - }','–'))
 def atom(i):
  a=mol.GetAtomWithIdx(i)
  if a.GetAtomicNum()==0:
   if a.HasProp('_omitted_chain_label'):
    return (r'\cdots','…')
   anchor=next((n.GetAtomMapNum() for n in a.GetNeighbors()),None);info=port_info.get(anchor,{})
   return (r'\cdots','⋯') if info.get('infinite') else (r'\mathrm{'+info.get('label','J')+'}',info.get('label','J'))
  raw=original.get(a.GetAtomMapNum(),a)
  h=raw.GetTotalNumHs()+sum(n.GetAtomicNum()==1 and not n.GetIsotope() for n in raw.GetNeighbors()) if a.GetAtomicNum()!=1 else 0
  symbol=a.GetSymbol();latex=r'\mathrm{'+symbol+('H' if h else '')+'}';plain=symbol+('H'+(str(h) if h>1 else '') if h else '')
  if h>1:latex+='_{'+str(h)+'}'
  if a.GetIsotope():latex='{}^{'+str(a.GetIsotope())+'}'+latex;plain='['+str(a.GetIsotope())+']'+plain
  charge=a.GetFormalCharge();rad=a.GetNumRadicalElectrons();suffix=(r'\bullet '*rad).strip()
  plain+='•'*rad
  if charge:
   suffix+=(' ' if suffix else '')+(str(abs(charge)) if abs(charge)>1 else '')+('+' if charge>0 else '-')
   plain+='^'+(str(abs(charge)) if abs(charge)>1 else '')+('+' if charge>0 else '−')
  if suffix:latex+='^{'+suffix+'}'
  return latex,plain
 formulas=[]
 for component in Chem.GetMolFrags(mol):
  ports=[i for i in component if mol.GetAtomWithIdx(i).GetAtomicNum()==0]
  if len(ports)>=2:main=list(Chem.GetShortestPath(mol,ports[0],ports[-1]));root=main[0]
  elif ports:
   root=ports[0];ends=[i for i in component if mol.GetAtomWithIdx(i).GetNumRadicalElectrons()] or list(component);main=max((list(Chem.GetShortestPath(mol,root,i)) for i in ends if i!=root),key=len,default=[root])
  else:
   # Prefer a terminal alkene carbon, yielding familiar CH2=C(...) notation.
   alkene=[i for i in component if mol.GetAtomWithIdx(i).GetAtomicNum()==6 and mol.GetAtomWithIdx(i).GetDegree()==1 and any(b.GetBondTypeAsDouble()==2 for b in mol.GetAtomWithIdx(i).GetBonds())]
   if alkene:root=alkene[0];main=max((list(Chem.GetShortestPath(mol,root,i)) for i in component if i!=root),key=len,default=[root])
   else:main=max((list(Chem.GetShortestPath(mol,a,b)) for a in component for b in component if a!=b),key=len,default=[component[0]]);root=main[0]
  next_main=dict(zip(main,main[1:]));seen=set();children={};tree=set()
  def visit(i):
   seen.add(i);children[i]=[]
   neighbors=sorted((a.GetIdx() for a in mol.GetAtomWithIdx(i).GetNeighbors()),key=lambda j:(j!=next_main.get(i),j))
   for j in neighbors:
    if j not in seen:children[i].append(j);tree.add(frozenset((i,j)));visit(j)
  visit(root);rings={i:[] for i in component};ring_number=0
  for b in mol.GetBonds():
   a,c=b.GetBeginAtomIdx(),b.GetEndAtomIdx()
   if a in rings and c in rings and frozenset((a,c)) not in tree:
    ring_number+=1;mark=(r'{}^{\langle '+str(ring_number)+r'\rangle}','⟨'+str(ring_number)+'⟩');rings[a].append(mark);rings[c].append(mark)
  def depth(i):return 1+max((depth(j) for j in children[i]),default=0)
  def render(i):
   la,pl=atom(i)
   for x,y in rings[i]:la+=x;pl+=y
   follow=next_main.get(i)
   if follow not in children[i]:follow=None if i==main[-1] else max(children[i],key=depth,default=None)
   for j in children[i]:
    if j==follow:continue
    x,y=render(j);bl,bp=bond(i,j)
    if mol.GetBondBetweenAtoms(i,j).GetBondTypeAsDouble()==1:bl=bp=''
    la+=r'\left('+bl+x+r'\right)';pl+='('+bp+y+')'
   if follow is not None:
    x,y=render(follow);bl,bp=bond(i,follow)
    if mol.GetAtomWithIdx(follow).HasProp('_omitted_chain_label'):bl=bl.replace(r'\allowbreak ','')
    la+=bl+x;pl+=bp+y
   return la,pl
  formulas.append(render(root))
 if len(formulas)==1:return {'latex':formulas[0][0],'text':formulas[0][1]}
 return {'latex':r'\left\{'+r'\ ;\ '.join(x for x,y in formulas)+r'\right\}','text':'{ '+' ; '.join(y for x,y in formulas)+' }'}


def local_formula(drawing,focus,labels):
 """Collapse only unchanged backbone tails; retain centres and full side groups.

 This is a display projection. The mapped source molecule and inventory remain
 untouched; the projection records every omitted atom and its attachment.
 """
 params=Chem.SmilesParserParams();params.removeHs=False
 full=Chem.MolFromSmiles(drawing['mapped_smiles'],params)
 full.UpdatePropertyCache(strict=False);Chem.GetSymmSSSR(full)
 if not drawing['polymer']:return {**drawing['condensed'],'omitted':[],'retained_maps':drawing['map_ids']}
 rw=Chem.RWMol(full)
 for a in reversed(list(full.GetAtoms())):
  if a.GetAtomicNum()==1 and a.GetDegree()==1 and a.GetNeighbors()[0].GetAtomicNum()!=1 and not a.GetIsotope() and not a.GetFormalCharge() and not a.GetNumRadicalElectrons():rw.RemoveAtom(a.GetIdx())
 mol=rw.GetMol();mol.UpdatePropertyCache(strict=False);Chem.GetSymmSSSR(mol)
 ports=[a.GetIdx() for a in mol.GetAtoms() if not a.GetAtomicNum()]
 centre={a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() and (a.GetAtomMapNum() in focus or a.GetNumRadicalElectrons() or a.GetFormalCharge() or a.GetIsotope())}
 if not centre or not ports:return {**drawing['condensed'],'omitted':[],'retained_maps':drawing['map_ids']}
 def path(a,b):return [a] if a==b else list(Chem.GetShortestPath(mol,a,b))
 backbone=set()
 if len(ports)>1:
  for i,a in enumerate(ports):
   for b in ports[i+1:]:backbone.update(path(a,b))
 else:
  for c in centre:backbone.update(path(ports[0],c))
 keep=set(centre)
 for a in centre:
  for b in centre:keep.update(path(a,b))
 # A pendant reaction centre retains its real attachment to the backbone.
 for c in centre-backbone:
  routes=[path(c,b) for b in backbone if mol.GetAtomWithIdx(b).GetAtomicNum()]
  routes=[r for r in routes if r]
  if routes:keep.update(min(routes,key=len))
 # Preserve complete rings and complete side groups at retained chain atoms.
 changed=True
 while changed:
  old=set(keep)
  for ring in mol.GetRingInfo().AtomRings():
   if set(ring)&keep:keep.update(ring)
  for i in list(keep):
   for a in mol.GetAtomWithIdx(i).GetNeighbors():
    j=a.GetIdx()
    if a.GetAtomicNum() and (j not in backbone or mol.GetBondBetweenAtoms(i,j).GetBondTypeAsDouble()!=1):keep.add(j)
  changed=keep!=old
 keep={i for i in keep if mol.GetAtomWithIdx(i).GetAtomicNum()}
 outside=set(range(mol.GetNumAtoms()))-keep;components=[]
 while outside:
  pending=[min(outside)];component=set()
  while pending:
   i=pending.pop()
   if i not in outside:continue
   outside.remove(i);component.add(i);pending.extend(a.GetIdx() for a in mol.GetAtomWithIdx(i).GetNeighbors() if a.GetIdx() in outside)
  components.append(component)
 projected=Chem.RWMol();indices={}
 for i in sorted(keep):indices[i]=projected.AddAtom(Chem.Atom(mol.GetAtomWithIdx(i)))
 for bond in mol.GetBonds():
  a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
  if a in keep and b in keep:projected.AddBond(indices[a],indices[b],bond.GetBondType())
 omitted=[]
 for component in components:
  cuts=[(a.GetIdx(),n.GetIdx(),mol.GetBondBetweenAtoms(a.GetIdx(),n.GetIdx())) for i in component for a in [mol.GetAtomWithIdx(i)] for n in a.GetNeighbors() if n.GetIdx() in keep]
  if not cuts:continue
  maps={mol.GetAtomWithIdx(i).GetAtomMapNum() for i in component if mol.GetAtomWithIdx(i).GetAtomicNum()}
  maps.update(a.GetAtomMapNum() for a in full.GetAtoms() if a.GetAtomicNum()==1 and any(n.GetAtomMapNum() in maps for n in a.GetNeighbors()));maps=sorted(maps)
  exteriors=sorted(c['label'] for c in drawing['connections'] if any(mol.GetAtomWithIdx(i).GetAtomicNum()==0 and any(n.GetAtomMapNum() in c['anchor_maps'] for n in mol.GetAtomWithIdx(i).GetNeighbors()) for i in component))
  key=(tuple(maps),tuple(exteriors));label=labels.setdefault(key,'P'+str(len(labels)+1))
  attachments=[]
  for external,inside,bond in cuts:
   dummy=Chem.Atom(0);dummy.SetProp('_omitted_chain_label',label);j=projected.AddAtom(dummy);projected.AddBond(indices[inside],j,bond.GetBondType());attachments.append(mol.GetAtomWithIdx(inside).GetAtomMapNum())
  omitted.append({'label':label,'atom_maps':maps,'attachment_maps':attachments,'exterior_labels':exteriors})
 result=projected.GetMol();result.UpdatePropertyCache(strict=False);Chem.GetSymmSSSR(result)
 retained={mol.GetAtomWithIdx(i).GetAtomMapNum() for i in keep}
 retained.update(a.GetAtomMapNum() for a in full.GetAtoms() if a.GetAtomicNum()==1 and any(n.GetAtomMapNum() in retained for n in a.GetNeighbors()))
 return {**condensed(result,full,{}),'omitted':omitted,'retained_maps':sorted(retained)}


def equation(step):
 labels={};focus={m for e in step['edits'] for m in e['maps'] if m}
 for d in step['reactants']+step['products']:
  m=Chem.MolFromSmiles(d['mapped_smiles'])
  focus.update(a.GetAtomMapNum() for a in m.GetAtoms() if a.GetNumRadicalElectrons() or a.GetFormalCharge() or a.GetIsotope())
 projected={d['token']:local_formula(d,focus,labels) for d in step['reactants']+step['products']}
 def entries(drawings,key):
  counts=Counter(d['token'] for d in drawings)
  return [(str(count)+' ' if count>1 else '')+projected[token][key] for token,count in counts.items()]
 def side(drawings,key):
  return ' + '.join(entries(drawings,key))
 left=side(step['reactants'],'latex');right=side(step['products'],'latex')
 params=Chem.SmilesParserParams();params.removeHs=False
 symbols={}
 for drawing in step['reactants']+step['products']:
  mol=Chem.MolFromSmiles(drawing['mapped_smiles'],params)
  if mol is None:continue
  for atom in mol.GetAtoms():
   if atom.GetAtomMapNum() and atom.GetSymbol()!='*':
    symbols.setdefault(atom.GetAtomMapNum(),atom.GetSymbol())
 zh=[];en=[]
 for edit in step['edits']:
  names=[symbols.get(m) for m in edit['maps']]
  if not names or any(name is None for name in names):continue
  pair='—'.join(names);before=edit['before'];after=edit['after']
  if after==0:zh.append('断开 '+pair+' 键');en.append('break '+pair+' bond')
  elif before==0:zh.append('形成 '+pair+' 键');en.append('form '+pair+' bond')
  else:
   bond_names={1:'单键',2:'双键',3:'三键'}
   zh.append(pair+' '+bond_names.get(before,str(before))+'变为'+bond_names.get(after,str(after)));en.append(pair+' bond order '+str(before)+' → '+str(after))
 if step['photons']:
  zh.insert(0,'吸收 '+str(step['photons'])+' 个光子');en.insert(0,'absorb '+str(step['photons'])+' photon(s)')
 radical_products=[d for d in step['products'] if d['radical_count']]
 if not any(d['radical_count'] for d in step['reactants']) and len(radical_products)==2 and all(d['radical_count']==1 for d in radical_products):
  zh.append('生成两个单自由基'+('链段' if all(d['polymer'] for d in radical_products) else '组分'));en.append('generate two monoradical '+('polymer fragments' if all(d['polymer'] for d in radical_products) else 'components'))
 label=((str(step['photons']) if step['photons']>1 else '')+r'h\nu') if step['photons'] else ''
 arrow=r'\overset{'+label+r'}{\downarrow}' if label else r'\downarrow'
 lines=[*({'side':'reactant','latex':x,'text':y,'plus':i>0} for i,(x,y) in enumerate(zip(entries(step['reactants'],'latex'),entries(step['reactants'],'text')))),{'side':'arrow','latex':arrow,'text':'↓'},*({'side':'product','latex':x,'text':y,'plus':i>0} for i,(x,y) in enumerate(zip(entries(step['products'],'latex'),entries(step['products'],'text'))))]
 latex=r'\begin{gathered}'+r' \\ '.join(('{}+ ' if row.get('plus') else '')+row['latex'] for row in lines)+r'\end{gathered}'
 return {'latex':latex,'lines':lines,'text':'\n'.join(('+ ' if row.get('plus') else '')+row['text'] for row in lines),'projection':projected,'description':{'zh':'；'.join(zh)+'。' if zh else step['title']['zh']+'。','en':'; '.join(en)+'.' if en else step['title']['en']+'.'},'legend':{'zh':'省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。','en':'Ellipses abbreviate unchanged polymer segments; connectivity follows the structure diagram. Reaction centres, relevant side groups, radicals and charges remain explicit.'}}
