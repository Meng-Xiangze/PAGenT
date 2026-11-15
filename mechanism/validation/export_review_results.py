"""Export compact, independently replayed paths from the one bounded sweep."""
import gzip,hashlib,json,os,platform,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'validation'))
from run_typical_acceptance import setup,inverse_roundtrip
setup()
from disk_backend.src.mechanism_search import _restore,_make_network,_export,_grow_provenance,_mol,source_manifest
from disk_backend.src.mechanism_io import verify_result
from rdkit import Chem,rdBase
SOURCE=ROOT/os.environ.get('MECHANISM_SWEEP_OUT','outputs/academic_review_sweep')
OUT=ROOT/'reports/academic_review';REPS=OUT/'representatives';REPS.mkdir(parents=True,exist_ok=True)
rows=json.loads((SOURCE/'summary.json').read_text(encoding='utf-8'))
manifest=json.loads((SOURCE/'frozen_run_manifest.json').read_text(encoding='utf-8'))
assert len(rows)==24 and len({x['case'] for x in rows})==22
assert manifest['source_sha256']==source_manifest()
manifest['runtime']={'python':platform.python_version(),'rdkit':rdBase.rdkitVersion,'platform':platform.platform()}
manifest['created_utc']=datetime.now(timezone.utc).isoformat()
for e in manifest['entries']:e['source_input']='examples/current_typical_sweep/'+e['job_file']
(OUT/'frozen_run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
records=[];evidence={};detail=['# 当前冻结版本：24个模型的实际代表路径','',
'22组，PBAT AA/AT/TT分列。所有任务仅运行一次；每案原120秒预算，整轮一小时上限。参考中间体不加入初始物料；未运行DFT。',
'通过指任务端点与图/物料回放通过，不是势能面、主导机理或速率确认。结构中的*仅显示真实续链口，不是封端。',
'平均键能单位kJ/mol；0保留；None/待定不得作零。扩窗能量不适用。具体映射、续链上下文与完整共存物料在代表JSON中。','']
def display(network,token):
 mol=Chem.RemoveHs(_mol(network,token),sanitize=False)
 for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
 return Chem.MolToSmiles(mol)

for raw in rows:
 row={k:v for k,v in raw.items() if k!='source_input'};row['source_input']='examples/current_typical_sweep/'+row['job_file']
 label=row['label'];checks=[];flags=list(row.get('suspicious_steps',[]));events=0;physical=0;photons=None
 detail+=['## '+label,'',f"状态：{row['status']}；{row.get('seconds',0):.3f}秒；停止：{row.get('stop')}。",'']
 if row['status']=='passed':
  checkpoint=SOURCE/(label+'.checkpoint.json.gz');session=_restore(checkpoint)
  assert session['source_sha256']==source_manifest()
  network=_make_network(session['job']);network.descriptors.update(session['descriptors']);network.restore_runtime_state(session['network_runtime_state'])
  path=session['paths'][0];assert not inverse_roundtrip(path)
  result=_export(session,network,include_checkpoint=False)
  ids=set();cursor=path['node_id']
  while cursor is not None:
   assert cursor not in ids
   ids.add(cursor);cursor=session['nodes'][cursor]['parent']
  mixtures={k:session['nodes'][k] for k in ids}
  used={t for node in mixtures.values() for t in node['tokens']}
  result['paths']=[path]
  result['network']={'species':{t:network.descriptor(t) for t in used},
   'events':{v['event']:session['events'][v['event']] for v in mixtures.values() if v['event']},
   'mixtures':mixtures,'transitions':[{'source':v['parent'],'event':v['event'],'target':k} for k,v in mixtures.items() if v['parent'] is not None],
   'chemical_state_groups':{k:[i for i in v if i in ids] for k,v in session['state_groups'].items() if any(i in ids for i in v)}}
  result['electronic_states']={t:network.descriptor(t) for t in used}
  provenance={str(m):{'source_id':e['source_id'],'role':e['role']} for e in session['ledger'] for m in e['atom_maps']}
  for node in mixtures.values():provenance=_grow_provenance(network,node['tokens'],provenance)
  result['atom_provenance']=provenance;result['pending']={'projection_only':True};result['generation_trace']=[];result['deferred']=[];result.pop('checkpoint_reference',None)
  result['projection']={'scope':'one actual path and complete coexisting mixtures','source_checkpoint_sha256':hashlib.sha256(checkpoint.read_bytes()).hexdigest(),'search_statistics':'full bounded search; this network is pruned'}
  check=verify_result(result);checks.append(check);result['representative_verification']=check
  (REPS/(label+'.result.json.gz')).write_bytes(gzip.compress(json.dumps(result,ensure_ascii=False,separators=(',',':')).encode('utf-8'),mtime=0))
  events=len(path['steps']);physical=sum(e.get('event_kind') in ('chemical_reaction','bond_reaction','hydrogen_transfer') for e in path['steps']);photons=path['photons']
  off=set(path['target_dependency'].get('side_branch_event_indices',[]))
  for i,e in enumerate(path['steps']):
   if i in off and e.get('event_kind')!='context_expansion':flags.append({'step':i+1,'family':e['family'],'reason':'outside target feature dependency; not proof it is removable'})
   if e.get('evidence',{}).get('grade')=='pending':flags.append({'step':i+1,'family':e['family'],'reason':'explicitly pending rule evidence','evidence':e.get('evidence')})
   if e['family']=='HCl elimination':flags.append({'step':i+1,'family':e['family'],'reason':'concerted graph template; substrate-specific transition state pending'})
   assert not any(x.get('before') and x.get('after',0)>x['before'] for x in e.get('radical_edits',[]))
   energy=e.get('energy',{});f=lambda v:'待定' if v is None else f'{v:+g}'
   desc=lambda ts:' + '.join(display(network,t) for t in ts)
   # Keep every actual event, including representation-only operations.
   detail += [f"### {i+1}. {e['family']} [{e.get('event_kind')}]",'',
    f"吸光{e.get('photons',0)}次；形式ΔH={f(energy.get('dH_bond_kJ_mol'))}；态相关={f(energy.get('dH_state_aware_kJ_mol'))}。",'```text',desc(e['reactant_tokens']),'→ '+desc(e['product_tokens']),'```','']
   key=(e.get('rule_id',''),json.dumps(e.get('evidence',{}),sort_keys=True,ensure_ascii=False))
   if key not in evidence:evidence[key]={'rule_id':key[0],'family':e['family'],'evidence':e.get('evidence',{}),'elementary_status':e.get('elementary_status'),'models':[]}
   if label not in evidence[key]['models']:evidence[key]['models'].append(label)
  detail += ['最终全部共存物：','```text',desc(path['final_tokens']),'```','']
 row.update(representative_verification=checks,review_flags=flags,total_events=events,chemical_events=physical,photons=photons,
  representative=('representatives/'+label+'.result.json.gz') if checks else None)
 records.append(row)
 detail += ['审阅标记：'+('；'.join(f"第{x['step']}步：{x['reason']}" for x in flags) if flags else '无额外特定标记；各结构模板仍不等于本体系势能面确认。'),'']
summary={'schema_version':'academic-review-v1','counts':dict(Counter(x['status'] for x in records)),
 'groups':22,'models':24,'events_verified':sum(x['total_events'] for x in records),'chemical_events':sum(x['chemical_events'] for x in records),
 'summed_worker_seconds':sum(x.get('seconds',0) for x in records),'flagged_models':sum(bool(x['review_flags']) for x in records),
 'scope':'fixed-budget graph/endpoint candidate validation; not quantum-chemical validation','no_DFT':True,'cases':records,'source_sha256':source_manifest()}
(OUT/'coverage.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'rule_evidence.json').write_text(json.dumps(list(evidence.values()),ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'典型路径与能量.md').write_text('\n'.join(detail)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k not in ('cases','source_sha256')},ensure_ascii=False))
