"""Bilingual pathway text projected from replayed events, never inferred atom roles."""
import json
from pathlib import Path

def pathway_report(result, ranks, language='zh'):
 zh=language!='en';paths=result.get('paths') or [];shown=[rank for rank in ranks if 1<=rank<=len(paths)]
 if not shown:return ('本次搜索未找到路径。' if zh else 'No pathway was found in this search.') if not paths else ('没有选中可报告的路径。' if zh else 'No pathway is selected in this report.')
 from disk_backend.src.mechanism_io import _network
 network=_network(result)
 library=Path(__file__).resolve().parents[2]/'workbench/polymer_pathway_ui/rule_library.json'
 entries=json.loads(library.read_text('utf-8')).get('entries',[]) if library.exists() else []
 lines=[('已找到并核对以下候选路径。' if zh else 'The following candidate pathways were found and replayed.')+' '+(f'共 {len(paths)} 条。' if zh else f'{len(paths)} path(s).')]
 for rank in shown:
  path=result['paths'][rank-1];physical=[e for e in path['steps'] if e.get('physical_event',True)]
  lines.extend(['',('路径' if zh else 'Path ')+str(rank),('目标产物：' if zh else 'Target product: ')+f"`{result['job'].get('target',{}).get('smiles','')}`",''])
  for number,event in enumerate(physical,1):
   atoms={}
   for token in event.get('reactant_tokens',[]):
    mol=network.graph(token)
    for atom in mol.GetAtoms():atoms[atom.GetAtomMapNum()]=atom.GetSymbol()
   def atom_label(mapping):return f"{atoms.get(mapping,'X')}_{{{mapping}}}"
   changes=[]
   for edit in event.get('physical_edits',[]):
    a,b=(event['source_atom_maps'][i] for i in edit['atoms']);bond=f'${atom_label(a)}—{atom_label(b)}$'
    if edit['after']==0:changes.append(('断开 ' if zh else 'Break ')+bond)
    elif edit['before']==0:changes.append(('形成 ' if zh else 'Form ')+bond)
    else:changes.append(bond+(' 键级 ' if zh else ' bond order ')+f"{edit['before']} → {edit['after']}")
   for key,title in (('radical_edits',('形式未配对电子数' if zh else 'formal unpaired-electron count')),('charge_edits',('形式电荷' if zh else 'formal charge'))):
    for edit in event.get(key,[]):
     mapping=edit.get('map',event['source_atom_maps'][edit['atom']])
     changes.append(f"${atom_label(mapping)}$ {title} {edit['before']} → {edit['after']}")
   family=event.get('family',event['rule_id']);entry=next((r for r in entries if family in r.get('aliases',[]) or event['rule_id']==r.get('id')), {})
   label=entry.get('human',{}).get(language,{}).get('name',family)
   lines.append(f'{number}. **{label}**：'+('；' if zh else '; ').join(changes)+('。' if zh else '.'))
  photons=path.get('photons',sum(e.get('photons',0) for e in physical))
  lines.extend(['',('吸光次数：' if zh else 'Photon absorptions: ')+str(photons)+('。' if zh else '.'),('原子下标对应结构图中的映射编号。续链展开和共振重绘不计为化学步骤。' if zh else 'Atom subscripts correspond to structure-map numbers. Continuation expansion and resonance redraws are not chemical steps.')])
 return '\n'.join(lines)

def task_report(job,language='zh'):
 from rdkit import Chem
 zh=language!='en';c=job['conditions'];search=job['search'];constraints=job.get('constraints',{})
 def structure(r):
  mol=Chem.MolFromSmiles(r['smiles'])
  for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
  neutral_o2=mol.GetNumAtoms()==2 and all(atom.GetAtomicNum()==8 and atom.GetFormalCharge()==0 for atom in mol.GetAtoms())
  smiles=Chem.MolToSmiles(Chem.RemoveHs(mol));term=({'a1Delta_g':'¹O₂ (a¹Δg)','X3Sigma_g-':'³O₂ (X³Σg⁻)','b1Sigma_g+':'¹O₂ (b¹Σg⁺)','unknown':('O₂，电子态待定' if zh else 'O₂, state unassigned')}.get(r.get('oxygen_term')) if neutral_o2 else None)
  return term or '`'+smiles+'`'
 lines=[('研究任务已准备，尚未搜索。' if zh else 'The research task is prepared; search has not started.'),'',
  ('目标：' if zh else 'Target: ')+str((job.get('target') or {}).get('smiles') or ('无目标网络展开' if zh else 'Untargeted network')),
  ('普通热反应：' if zh else 'Thermal channels: ')+(('允许' if zh else 'allowed') if c.get('allow_thermal') else ('关闭' if zh else 'disabled')),
  ('允许吸光次数上限：' if zh else 'Photon absorption limit: ')+str(c.get('max_photons',0)),
  ('搜索深度上限：' if zh else 'Search depth limit: ')+str(search['depth']),
  ('搜索时间上限：' if zh else 'Search time limit: ')+(str(search['time_budget_seconds'])+' s' if search.get('time_budget_seconds') is not None else ('未设置' if zh else 'None')) ]
 lines.append(('显式物料：' if zh else 'Explicit inventory: ')+('；' if zh else '; ').join(f"{r['count']} × {structure(r)}" for r in job.get('reactants',[])) if job.get('reactants') else ('无额外试剂。' if zh else 'No additional reactants.'))
 for key,caption in (('via',('无序必经结构：' if zh else 'Unordered required structures: ')),('ordered',('有序必经结构：' if zh else 'Ordered required structures: '))):
  if constraints.get(key):lines.append(caption+' → '.join('`'+(x if isinstance(x,str) else x['smiles'])+'`' for x in constraints[key]))
 return '\n\n'.join(lines)
