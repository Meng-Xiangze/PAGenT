"""Compact replayable paths, bilingual reports, SVGs and unexecuted QM data."""
import sys,os,json,gzip,csv,hashlib,html,copy
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent/'workbench'))
from run_typical_acceptance import setup
setup()
from disk_backend.src.mechanism_search import source_manifest,_grow_provenance,_mol
from disk_backend.src.mechanism_io import _network,verify_result
from mechanism_api import export_result
from polymer_pathway_ui.presentation import view,search_graph
from polymer_pathway_ui.exporter import path_svg,history_svg,network_svg
from rdkit import Chem,RDLogger
RDLogger.DisableLog('rdApp.warning')
OUT=ROOT/os.environ.get('MECHANISM_ROS_RELEASE_OUT','reports/ros_academic')
PACK=OUT/'publication';PACK.mkdir(exist_ok=True)
manifest=json.loads((ROOT/'examples/ros_academic/frozen_manifest.json').read_text(encoding='utf-8'))
baseline=json.loads((OUT/'baseline/summary.json').read_text(encoding='utf-8'))
deep=json.loads((OUT/'deep/summary.json').read_text(encoding='utf-8'))
constraints=json.loads((OUT/'intermediate_constraints/summary.json').read_text(encoding='utf-8'))
assert len(baseline)==24 and len(deep)==19 and len(constraints)==6
source=source_manifest()
reports={lang:['# PAGenT ROS '+('与高分子案例集' if lang=='zh' else 'and polymer case suite'),''] for lang in ('zh','en')}
records=[];step_rows=[]

def compact(result):
    n=_network(result)
    ids=set()
    for p in result['paths']:
        cursor=p['node_id']
        while cursor is not None:
            ids.add(cursor);cursor=result['network']['mixtures'][cursor]['parent']
    if not ids:
        ids={result['initial_mixture_id']}
    nodes={k:v for k,v in result['network']['mixtures'].items() if k in ids}
    used={t for node in nodes.values() for t in node['tokens']}
    events={v['event']:result['network']['events'][v['event']] for v in nodes.values() if v.get('event')}
    result['network']={'species':{t:n.descriptor(t) for t in used},'events':events,'mixtures':nodes,
        'transitions':[{'source':v['parent'],'event':v['event'],'target':k} for k,v in nodes.items() if v.get('parent')],
        'chemical_state_groups':{k:[i for i in v if i in ids] for k,v in result['network']['chemical_state_groups'].items() if any(i in ids for i in v)}}
    result['electronic_states']={t:n.descriptor(t) for t in used}
    provenance={str(m):{'source_id':e['source_id'],'role':e['role']} for e in result['input_ledger'] for m in e['atom_maps']}
    for node in nodes.values():
        provenance=_grow_provenance(n,node['tokens'],provenance)
    result['atom_provenance']=provenance
    result['projection']={'scope':'selected actual paths and full coexisting inventories',
                          'full_search_counts_retained':True}
    result['pending']={'projection_only':True}
    result['deferred']=[];result['generation_trace']=[];result.pop('checkpoint_reference',None)
    result['representative_verification']=verify_result(result)
    return result,n


def structure(n,t):
    mol=Chem.RemoveHs(_mol(n,t),sanitize=False)
    for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(mol)


for suite,rows in [('baseline',baseline),('deep',deep),('intermediate_constraints',constraints)]:
    for row in rows:
        name=row.get('label',row.get('id'))
        infile=OUT/suite/(name+'.result.json.gz')
        rec={'id':name,'suite':suite,'status':row.get('status','passed' if row.get('passed') else 'failed'),
             'seconds':row.get('seconds',row.get('elapsed_seconds')),
             'stop_reason':row.get('stop',row.get('stop_reason'))}
        for lang in reports:
            elapsed = f"{rec['seconds']:.3f} s" if rec['seconds'] is not None else 'not available'
            reports[lang]+=['## '+name,'',f"{rec['status']} · {elapsed} · {rec['stop_reason']}",'']
        if not infile.exists():
            rec['export_status']='no_result';records.append(rec);continue
        with gzip.open(infile,'rt',encoding='utf-8') as f:full=json.load(f)
        assert full['source_sha256']==source,name
        if suite=='baseline':
            rec['full_network_verification']=verify_result(full)
        # Preserve full real search history as recorded; absent times remain absent.
        (PACK/(name+'.history.json')).write_text(json.dumps(full.get('history',[]),ensure_ascii=False,indent=2),encoding='utf-8')
        full_view=None
        # A pruned path is explicitly distinguished from the full search network.
        full_graph={'mixtures':full['network']['mixtures'],'events':full['network']['events'],
                    'transitions':full['network']['transitions']}
        with gzip.open(PACK/(name+'.search-network.json.gz'),'wt',encoding='utf-8') as f:json.dump(full_graph,f,ensure_ascii=False)
        graph=search_graph(full)
        for lang in reports:
            (PACK/(name+'.network.'+lang+'.svg')).write_text(network_svg(graph,lang),encoding='utf-8')
            (PACK/(name+'.history.'+lang+'.svg')).write_text(history_svg([],lang,history=full.get('history',[])),encoding='utf-8')
        result,n=compact(full)
        rec['verification']=result['representative_verification']
        rec['path_count']=len(result['paths'])
        with gzip.open(PACK/(name+'.result.json.gz'),'wt',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,separators=(',',':'))
        qmfile=PACK/(name+'.qm.json')
        export_result(result,qmfile,kind='qm')
        qm=json.loads(qmfile.read_text(encoding='utf-8'))
        qm['path_order']=[{'path_id':p['node_id'],'target_token':p['target_token'],
                          'event_ids':[k for e in p['steps'] for k,v in result['network']['events'].items() if v==e],
                          'final_inventory':dict(Counter(p['final_tokens']))} for p in result['paths']]
        qm['initial_inventory']=dict(Counter(result['initial_tokens']))
        qm['task']=result['job']
        qmfile.write_text(json.dumps(qm,ensure_ascii=False,indent=2),encoding='utf-8')
        for lang in reports:
            reports[lang]+=['```json',json.dumps(result['job'],ensure_ascii=False,indent=2),'```','']
        for rank,p in enumerate(result['paths'],1):
            for i,e in enumerate(p['steps'],1):
                energy=e.get('energy',{})
                lhs=' + '.join(structure(n,t) for t in e['reactant_tokens'])
                rhs=' + '.join(structure(n,t) for t in e['product_tokens'])
                step_rows.append({'case':name,'path':rank,'step':i,'rule':e.get('rule_id'),
                    'family':e['family'],'reactants':lhs,'products':rhs,'photons':e.get('photons',0),
                    'dH_bond_kJ_mol':energy.get('dH_bond_kJ_mol'),
                    'energy_status':energy.get('state_energy_status'),
                    'classification':e.get('process_classification','representation' if e.get('event_kind')=='context_expansion' else 'elementary_candidate'),
                    'evidence':json.dumps(e.get('evidence',{}),ensure_ascii=False)})
                for lang in reports:
                    reports[lang]+=[f"### {rank}.{i} {e['family']}",'','```text',lhs,'→ '+rhs,'```',
                        ('吸光次数：' if lang=='zh' else 'Photons: ')+str(e.get('photons',0)),
                        ('平均键能粗估：' if lang=='zh' else 'Average-bond-energy estimate: ')+str(energy.get('dH_bond_kJ_mol'))+' kJ/mol',
                        e.get('elementary_status',''),
                        json.dumps(e.get('evidence',{}),ensure_ascii=False),'']
            for lang in reports:
                reports[lang]+=[('最终完整物料库存：' if lang=='zh' else 'Complete final inventory:'),'```text',
                    ' + '.join(structure(n,t) for t in p['final_tokens']),'```','',
                    ('实际条件参与：' if lang=='zh' else 'Actual condition participation:'),
                    '```json',json.dumps(p.get('condition_participation'),ensure_ascii=False,indent=2),'```','']
        if result['paths']:
            try:
                v=view(result)
                for lang in reports:
                    (PACK/(name+'.'+lang+'.svg')).write_text(path_svg(v['paths'][0],lang),encoding='utf-8')
                (PACK/(name+'.layout.json')).write_text(json.dumps(v,ensure_ascii=False),encoding='utf-8')
                rec['figure']='exported'
            except Exception as exc:
                rec['figure']='error';rec['figure_error']=repr(exc)
        else:
            rec['figure']='no_path'
        records.append(rec)
        print(name,rec['status'],rec.get('figure'),flush=True)

for lang,lines in reports.items():
    intro = ('开放链口*表示真实续链，不是封端；结构与库存保留映射原文。能量只在表格记录，图中不标能量。'
             if lang=='zh' else 'Open ports * denote real continuations, not caps. Mapped structures and inventories are preserved. Energies are tabulated, not drawn on mechanism figures.')
    lines.insert(2,intro)
    (OUT/('PATHS.'+lang+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    body=[];fenced=False
    for line in lines:
        if line.startswith('```'):
            body.append('</code></pre>' if fenced else '<pre><code>');fenced=not fenced
        elif fenced:
            body.append(html.escape(line)+'\n')
        elif line.startswith('#'):
            level=len(line)-len(line.lstrip('#'))
            body.append(f'<h{level}>'+html.escape(line[level:].strip())+f'</h{level}>')
        elif line:
            body.append('<p>'+html.escape(line)+'</p>')
    (OUT/('PATHS.'+lang+'.html')).write_text('<!doctype html><meta charset="utf-8"><title>PAGenT ROS</title><style>body{max-width:1100px;margin:40px auto;padding:20px;font:16px/1.6 sans-serif;color:#243634}h2{margin-top:60px;border-top:1px solid #ddd;padding-top:24px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f7f8f5;padding:16px}</style>'+''.join(body),encoding='utf-8')
with (OUT/'steps.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(step_rows[0]) if step_rows else ['case','path','step']);w.writeheader();w.writerows(step_rows)
(OUT/'exports.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'source_manifest.json').write_text(json.dumps(source,indent=2),encoding='utf-8')
print('EXPORT COMPLETE',len(records),Counter(r.get('figure') for r in records))
if any(r.get('figure')=='error' or r.get('verification',{}).get('status') not in (None,'passed') or r.get('full_network_verification',{}).get('status') not in (None,'passed') for r in records):
    raise SystemExit(1)
