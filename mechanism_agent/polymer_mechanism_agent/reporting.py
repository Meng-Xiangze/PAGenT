"""Bilingual pathway text projected from replayed events, never inferred atom roles."""
import json
from pathlib import Path

def bond_change_equation(event, atoms, language='zh'):
 """Render recorded physical bond edits using atom-map labels."""
 zh=language!='en';maps=event.get('source_atom_maps') or [];changes=[]
 before_bonds=[];after_bonds=[]
 def number(value):
  return f'{value:g}' if isinstance(value,(int,float)) else str(value)
 def atom_label(mapping):
  return f"{atoms.get(mapping,'X')}_{{{mapping}}}"
 def bond_label(a,b,order):
  symbol={1:'-',2:'=',3:r'\equiv ',1.5:':'}.get(order)
  if symbol is None:symbol=r'\overset{'+number(order)+r'}{-}'
  return atom_label(a)+symbol+atom_label(b)
 for edit in event.get('physical_edits',[]):
  a,b=(maps[index] for index in edit['atoms'])
  before,after=edit['before'],edit['after'];bond=f'${atom_label(a)}—{atom_label(b)}$'
  if before==after:continue
  if before>0:before_bonds.append(bond_label(a,b,before))
  if after>0:after_bonds.append(bond_label(a,b,after))
  if before>0 and after==0:
   changes.append(('断开 ' if zh else 'Break ')+bond+f' ({number(before)} → 0)')
  elif before==0 and after>0:
   changes.append(('形成 ' if zh else 'Form ')+bond+f' (0 → {number(after)})')
  elif before!=after:
   changes.append(bond+(' 键级 ' if zh else ' bond order ')+f'{number(before)} → {number(after)}')
 if not changes:return ''
 equation=r'$\{'+r',\;'.join(before_bonds)+r'\}\;\longrightarrow\;\{'+r',\;'.join(after_bonds)+r'\}$'
 return equation+'\n\n'+('；' if zh else '; ').join(changes)


def bond_change_report(result, *, event_id=None, atom_maps=None, rule_id=None,
                       limit=12, language='zh'):
 """Display distinct recorded events, optionally selected by ID, atoms or rule."""
 from .session import load_kernel
 load_kernel()
 from pagent_engine.mechanism_io import _network
 from pagent_engine.chemical_state import parse_molecule
 network=_network(result)
 events=[(key,event) for key,event in result['network']['events'].items()
         if event.get('physical_event',True) is not False]
 if isinstance(event_id,str) and event_id.isdecimal():event_id=int(event_id)
 selected=[]
 for index,(key,event) in enumerate(events,1):
  if event_id is not None and event_id not in (key,index):continue
  if rule_id and rule_id not in (event.get('rule_id'),event.get('family')):continue
  maps=event.get('source_atom_maps') or []
  changed={maps[i] for edit in event.get('physical_edits',[]) for i in edit['atoms']}
  if atom_maps and not set(atom_maps).issubset(changed):continue
  selected.append((index,event))
 if event_id is None and not atom_maps and not rule_id:
  families={}
  for index,event in selected:
   families.setdefault(event.get('family') or event.get('rule_id'),[]).append((index,event))
  selected=[]
  while len(selected)<limit and any(families.values()):
   for family in families.values():
    if family and len(selected)<limit:selected.append(family.pop(0))
 else:selected=selected[:limit]
 zh=language!='en';lines=[]
 from pagent_engine.rule_object import load_library
 entries=load_library()['entries']
 for index,event in selected:
  atoms={}
  for token in event.get('reactant_tokens',[]):
   mol=network.graph(token)
   if isinstance(mol,str):mol=parse_molecule(mol,add_hs=False)
   for atom in mol.GetAtoms():atoms[atom.GetAtomMapNum()]=atom.GetSymbol()
  equation=bond_change_equation(event,atoms,language)
  family=event.get('family') or event.get('rule_id','')
  from pagent_engine.rule_object import find_rule
  entry=find_rule(event.get('rule_id') or '') or find_rule(family) or {}
  label=((entry.get('display') or {}).get(language) or {}).get('name') or family
  if not equation:equation='未记录成键或断键。' if zh else 'No bond change recorded.'
  lines.append((f'事件 {index}' if zh else f'Event {index}')+' · '+label+'\n\n'+equation)
 return '\n\n'.join(lines) if lines else ('没有找到符合条件的事件。' if zh else 'No matching event was found.')


def matching_model_summary(review, result_sha256, rank):
 """Read saved model prose only when its provenance names this result and rank."""
 if not isinstance(review,dict):return None
 summary=review.get('model_summary')
 language=review.get('summary_language')
 selected=review.get('selected_ranks')
 if (isinstance(summary,str) and summary.strip() and language in ('zh','en') and
     review.get('result_sha256')==result_sha256 and isinstance(selected,list) and rank in selected):
  return summary,language
 return None


def pathway_report(result, ranks, language='zh', *, assessment=''):
 from .session import load_kernel,present_report
 from polymer_pathway_ui.presentation import event_title
 assessment=present_report(assessment,language)
 zh=language!='en';paths=result.get('paths') or [];shown=[rank for rank in ranks if 1<=rank<=len(paths)]
 if not shown:
  message=('本次搜索未找到路径。' if zh else 'No pathway was found in this search.') if not paths else ('没有选中可报告的路径。' if zh else 'No pathway was selected.')
  return message+('\n\n'+assessment.strip() if assessment.strip() else '')
 load_kernel()
 from pagent_engine.mechanism_io import _network
 from pagent_engine.chemical_state import parse_molecule
 network=_network(result)
 from pagent_engine.rule_object import load_library
 entries=load_library()['entries']
 lines=[f'选出 {len(shown)} 条路径。' if zh else ('Selected 1 pathway.' if len(shown)==1 else f'Selected {len(shown)} pathways.')]
 for rank in shown:
  path=result['paths'][rank-1];physical=[e for e in path['steps'] if e.get('physical_event',True)]
  target=result['job'].get('target',{})
  title=('链上目标结构：' if zh else 'Target on chain: ') if target.get('scope')=='polymer_fragment' else ('目标产物：' if zh else 'Target product: ')
  lines.extend(['',('路径' if zh else 'Path ')+str(rank),title+f"`{target.get('smarts') or target.get('smiles','')}`",''])
  for number,event in enumerate(physical,1):
   atoms={}
   for token in event.get('reactant_tokens',[]):
    mol=network.graph(token)
    if isinstance(mol,str):mol=parse_molecule(mol,add_hs=False)
    for atom in mol.GetAtoms():atoms[atom.GetAtomMapNum()]=atom.GetSymbol()
   def atom_label(mapping):return f"{atoms.get(mapping,'X')}_{{{mapping}}}"
   equation=bond_change_equation(event,atoms,language)
   changes=[equation] if equation else []
   for key,title in (('radical_edits',('形式未配对电子数' if zh else 'formal unpaired-electron count')),('charge_edits',('形式电荷' if zh else 'formal charge'))):
    for edit in event.get(key,[]):
     mapping=edit.get('map',event['source_atom_maps'][edit['atom']])
     changes.append(f"${atom_label(mapping)}$ {title} {edit['before']} → {edit['after']}")
   from pagent_engine.rule_object import find_rule
   family=event.get('family',event['rule_id']);entry=find_rule(event['rule_id']) or find_rule(family) or {}
   label=((entry.get('display') or {}).get(language) or {}).get('name') or event_title(event).get(language) or family
   body=('；' if zh else '; ').join(part.strip() for part in changes if part and part.strip())
   # A blank line keeps each step its own paragraph. An event with no bond
   # change still has a name, and does not get an empty colon.
   lines.extend(['', f'{number}. **{label}**'+((('：' if zh else ': ')+body+('。' if zh else '.')) if body else '')])
  photons=path.get('photons',sum(e.get('photons',0) for e in physical))
  lines.extend(['',('吸光次数：' if zh else 'Photon absorptions: ')+str(photons)+('。' if zh else '.')])
  reagents={}
  for item in path.get('condition_participation',{}).get('target_dependency',[]):
   form=item['initial_smiles']
   reacted=item.get('participated_in_chemical_edits') or item.get('photon_absorption_event_indices') or item.get('energy_transfer_event_indices')
   reagents[form]=bool(reacted or reagents.get(form))
  for used,caption in [(True,'参与目标形成' if zh else 'Participated in target formation'),(False,'未参与目标形成' if zh else 'Did not participate in target formation')]:
   names=[f"`{name}`" for name,active in reagents.items() if active==used]
   if names:lines.append(caption+' · '+', '.join(names))
 assumptions=[item for item in (result.get('job') or {}).get('assumptions') or [] if isinstance(item,str) and item.strip()]
 if assumptions:lines.extend(['',('假定条件：' if zh else 'Assumed conditions: ')+('；' if zh else '; ').join(assumptions)])
 lines.extend(['', '原子下标对应结构图中的映射编号。' if zh else 'Atom subscripts match the map numbers in the structure diagram.'])
 if assessment.strip():lines.extend(['','**解读**' if zh else '**Interpretation**','',assessment.strip()])
 return '\n'.join(lines)

def illumination_label(conditions, language='en'):
 """Describe the exposure. A missing condition is distinct from darkness."""
 zh=language=='zh'
 if 'max_photons' not in conditions:
  return '未指定光照' if zh else 'Unspecified'
 limit=conditions['max_photons']
 if limit is None:
  return '光照' if zh else 'Open illumination'
 if limit==0:
  return '无光' if zh else 'Dark'
 return f'最多 {limit} 个光子' if zh else f'Up to {limit} photon'+('s' if limit!=1 else '')


def task_report(job,language='zh'):
 from rdkit import Chem
 zh=language!='en';c=job['conditions'];search=job['search'];constraints=job.get('constraints',{})
 def structure(r):
  mol=Chem.MolFromSmiles(r['smiles'])
  for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
  neutral_o2=mol.GetNumAtoms()==2 and all(atom.GetAtomicNum()==8 and atom.GetFormalCharge()==0 for atom in mol.GetAtoms())
  smiles=Chem.MolToSmiles(Chem.RemoveHs(mol));term=({'a1Delta_g':'¹O₂ (a¹Δg)','X3Sigma_g-':'³O₂ (X³Σg⁻)','b1Sigma_g+':'¹O₂ (b¹Σg⁺)','unknown':('O₂，电子态待定' if zh else 'O₂, state unassigned')}.get(r.get('oxygen_term')) if neutral_o2 else None)
  return term or '`'+smiles+'`'
 target=job.get('target') or {}
 def one_target(spec):
  name=spec.get('name') or spec.get('formula') or spec.get('smiles') or spec.get('smarts') or ''
  if spec.get('mode')=='formed':
   return name+(('（途中出现即可）' if zh else ' (only has to appear along the way)'))
  if spec.get('mode')=='final':
   return name+(('（结束时仍在）' if zh else ' (still present at the end)'))
  return name
 if job.get('targets'):
  named='；'.join(one_target(spec) for spec in job['targets']) if zh else '; '.join(one_target(spec) for spec in job['targets'])
 else:
  named=target.get('name') or target.get('formula') or target.get('smiles') or target.get('smarts') or ('无目标网络展开' if zh else 'Untargeted network')
 lines=[('研究任务已准备，尚未搜索。' if zh else 'The research task is prepared; search has not started.'),'',
  ('目标：' if zh else 'Target: ')+str(named),
  ('普通热反应：' if zh else 'Thermal channels: ')+(('允许' if zh else 'allowed') if c.get('allow_thermal') else ('关闭' if zh else 'disabled')),
  ('光照：' if zh else 'Light: ')+illumination_label(c,language),
  ('搜索深度上限：' if zh else 'Search depth limit: ')+str(search['depth']),
  ('搜索时间上限：' if zh else 'Search time limit: ')+(str(search['time_budget_seconds'])+' s' if search.get('time_budget_seconds') is not None else ('未设置' if zh else 'None')) ]
 if c.get('oxygen_reservoir'):
  label=c['oxygen_reservoir']['oxygen_term']
  lines.append(('氧气：按需供给（' if zh else 'Oxygen: available on demand (')+str(label)+('）' if zh else ')'))
 lines.append(('显式物料：' if zh else 'Explicit inventory: ')+('；' if zh else '; ').join(f"{r['count']} × {structure(r)}" for r in job.get('reactants',[])) if job.get('reactants') else ('无额外试剂。' if zh else 'No additional reactants.'))
 for key,caption in (('via',('无序必经结构：' if zh else 'Unordered required structures: ')),('ordered',('有序必经结构：' if zh else 'Ordered required structures: '))):
  if constraints.get(key):lines.append(caption+' → '.join('`'+(x if isinstance(x,str) else x.get('name') or x.get('smiles') or x.get('smarts') or '')+'`' for x in constraints[key]))
 assumptions=[item for item in job.get('assumptions') or [] if isinstance(item,str) and item.strip()]
 if assumptions:lines.append(('假定条件：' if zh else 'Assumed conditions: ')+('；' if zh else '; ').join(assumptions))
 return '\n\n'.join(lines)
