"""Reproduce seven live research checks or export a safe summary of existing runs.

Live cases use the configured model and can incur charges. Raw sessions, traces,
checkpoints and errors stay under the workspace's work/ directory. Published
summaries deliberately exclude model settings, request/response payloads and keys.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback
import uuid
from datetime import datetime,timezone
from pathlib import Path

CASES=('inventory','constraints','missing','pmma','stop_model','stop_search','stop_tool')
AGENT_FILES=('session.py','prompts.py','provider.py','drawing.py','drawing_tools.py','store.py','search_policy.py','reporting.py')


def find_layout(start:Path):
    for root in (start.resolve().parent,*start.resolve().parents):
        for base,kind,kernel in ((root,'repository','mechanism'),(root/'outputs','outputs','mechanism_kernel')):
            agent,mechanism,workbench=base/'mechanism_agent',base/kernel,base/'workbench'
            if (agent/'polymer_mechanism_agent').is_dir() and (mechanism/'disk_backend').is_dir() and (workbench/'polymer_pathway_ui').is_dir():
                return {'root':root,'agent':agent,'kernel':mechanism,'workbench':workbench,'kind':kind}
    raise RuntimeError('Expected mechanism_agent, mechanism and workbench in a repository or under outputs/')


def sha(path:Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path:Path,default=None):
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else default


def write_json(path:Path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def agent_hashes(layout):
    folder=layout['agent']/'polymer_mechanism_agent'
    return {name:sha(folder/name) for name in AGENT_FILES if (folder/name).is_file()}


def clean_excerpt(value,limit=240):
    """Only a short user-facing answer; never serialize provider records."""
    if not isinstance(value,str) or not value:return None
    truncated=len(value)>limit
    value=value[:limit]
    value=re.sub(r'https?://\S+','[URL]',value,flags=re.I)
    value=re.sub(r'\b(?:sk-[A-Za-z0-9_-]{8,}|Bearer\s+\S+)','[redacted]',value,flags=re.I)
    value=re.sub(r'(?i)\b(?:api[_ -]?key|authorization|token|password)\s*[:=]\s*\S+','[redacted]',value)
    value=re.sub(r'\b[A-Za-z]:[\\/][^\s`]+','[local path]',value)
    return value+('…' if truncated else '')


def safe_tool_error(error):
    if not error:return None
    text=str(error)
    if 'timer_enabled' in text and 'Additional properties are not allowed' in text:
        return 'Rejected unsupported timer_enabled argument.'
    if 'Inspect the current saved paths before reviewing them' in text:
        return 'Rejected review before inspecting the saved paths.'
    if 'Invalid SMILES or unsupported valence: C#O' in text:
        return 'Rejected invalid carbon monoxide SMILES C#O.'
    if 'A new search requires the actual user search request and the current task digest' in text:
        return 'Rejected search authorization because its quotation did not match the actual user request.'
    return 'Tool error recorded; full details remain in private work.'


def public_case(folder:Path,summary:dict,layout):
    session=read_json(folder/'session.json',{})
    journals=[{'tool':v.get('tool'),'status':v.get('status'),'error':bool((v.get('result') or {}).get('error')),
               'error_summary':safe_tool_error((v.get('result') or {}).get('error'))}
              for v in session.get('journal',{}).values()]
    result_files=list((folder/'searches').glob('*/result.json'))
    checkpoints=list((folder/'searches').glob('*/checkpoint.json.gz'))
    result=read_json(result_files[0],{}) if result_files else {}
    paths=result.get('paths',[])
    selected=paths[0] if paths else None
    verification=summary.get('verification') or (session.get('inspection') or {}).get('verification') or {}
    # Use exactly the server's user-visible projection, never review.raw_report.
    sys.path[:0]=[str(layout['workbench']),str(layout['agent']),str(layout['kernel'])]
    from polymer_pathway_ui.server import public_messages
    visible=[m['content'] for m in public_messages(session) if m.get('role')=='assistant']
    out={k:summary.get(k) for k in ('id','status','api_calls','interrupted_api_calls','interrupted_checkpoint','resumed_from_checkpoint','reused','source_unchanged','kernel_source_unchanged','search_started','path_count','error_type') if k in summary}
    out['status']=summary.get('status') or session.get('status')
    out['tool_error_count']=sum(item['error'] for item in journals)
    if not summary.get('passed') and out['status']=='api_limit_reached':
        out['case_failure']='API call limit reached before a final review was saved.'
    if isinstance(summary.get('interrupted_progress'),dict):out['interrupted_progress']={k:summary['interrupted_progress'][k] for k in ('expanded','events','frontier','elapsed_seconds') if k in summary['interrupted_progress']}
    out['automated_assertions_passed']=bool(summary.get('passed'))
    out.update(elapsed_seconds=round(summary.get('elapsed_seconds',0),3),tool_status= journals,
               structured_question_recorded=bool(summary.get('question') or session.get('question') or session.get('answered_questions')),
               user_visible_assistant_excerpt=clean_excerpt(visible[-1] if visible else None),
               visible_excerpt_source='server.public_messages:last_assistant' if visible else None,
               verification={k:verification[k] for k in ('status','events_verified','transitions_verified','paths_replayed','no_DFT','scope') if k in verification})
    if summary.get('question'):out['question_excerpt']=clean_excerpt(summary['question'])
    if 'conditions' in summary:out['conditions']={k:v for k,v in summary['conditions'].items() if k in ('policy','max_photons','allow_thermal','enable_ionic')}
    if 'reactants' in summary:out['reactants']=[{k:item[k] for k in ('smiles','count','role','oxygen_term') if k in item} for item in summary['reactants']]
    if 'constraints' in summary:out['constraints']=summary['constraints']
    if selected:
        out['selected_path']={'rank':1,'photons':selected.get('photons'),
            'steps':[{k:e.get(k) for k in ('rule_id','family','physical_event','event_kind','photons')} for e in selected.get('steps',[])],
            'target_token':selected.get('target_token'),'expanded_states':result.get('expanded'),'stop_reason':result.get('stop_reason'),
            'result_file_sha256':sha(result_files[0])}
    if checkpoints:out['checkpoint']={'exists':True,'size_bytes':checkpoints[0].stat().st_size,'sha256':sha(checkpoints[0])}
    interrupted=folder/'interrupted.checkpoint.json.gz'
    if not interrupted.exists():interrupted=folder/'interrupted-checkpoint.json.gz'
    if interrupted.exists() and checkpoints:
        with gzip.open(interrupted,'rt',encoding='utf-8') as f: before=json.load(f)['session']
        with gzip.open(checkpoints[0],'rt',encoding='utf-8') as f: after=json.load(f)['session']
        comparison={}
        for key in ('nodes','events','expanded_ids'):
            old,new=set(before[key]),set(after[key])
            comparison[key]={'before':len(old),'after':len(new),'retained':len(old&new)}
        old={json.dumps(x,sort_keys=True,separators=(',',':')) for x in before['transitions']}
        new={json.dumps(x,sort_keys=True,separators=(',',':')) for x in after['transitions']}
        comparison['transitions']={'before':len(old),'after':len(new),'retained':len(old&new),
                                   'before_unique':len(old)==len(before['transitions']),
                                   'after_unique':len(new)==len(after['transitions'])}
        out['checkpoint_comparison']=comparison
        out['interrupted_checkpoint']={'size_bytes':interrupted.stat().st_size,'sha256':sha(interrupted)}
    return out


def public_existing(run_root:Path,layout):
    cases=[];agent_manifests=[];server_manifests=[];worker_manifests=[];kernel_manifests=[]
    for case in CASES:
        folder=run_root/case;summary=read_json(folder/'summary.json');manifest=read_json(folder/'manifest.json')
        if not summary or not manifest:raise ValueError('Missing recorded case: '+case)
        cases.append(public_case(folder,summary,layout))
        source={k.replace('\\','/').split('/')[-1]:v for k,v in manifest['source'].items()}
        server_manifests.append(source.pop('server.py',None));worker_manifests.append(source.pop('worker.py',None));agent_manifests.append(source)
        for p in (folder/'searches').glob('*/result.json'):
            kernel_manifests.append(read_json(p,{})['source_sha256'])
    if not all(x==agent_manifests[0] for x in agent_manifests):raise ValueError('Recorded agent source manifests differ across cases')
    if not all(x==server_manifests[0] for x in server_manifests):raise ValueError('Recorded server source manifests differ across cases')
    if not all(x==worker_manifests[0] for x in worker_manifests):raise ValueError('Recorded worker source manifests differ across cases')
    if not kernel_manifests or not all(x==kernel_manifests[0] for x in kernel_manifests):raise ValueError('Recorded search source manifests differ')
    kernel=kernel_manifests[0];canonical=json.dumps(kernel,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
    current_kernel=layout['kernel']/'disk_backend'/'src'
    for case in cases:case['independent_semantic_review']='not_assessed_by_this_script'
    current_agent=agent_hashes(layout)
    return {'schema':'research-live-acceptance-v1','exported_at_utc':datetime.now(timezone.utc).isoformat(),'case_count':len(cases),'automated_assertions_passed_count':sum(x['automated_assertions_passed'] for x in cases),
            'review_scope':'Recorded checks are automated; the separately recorded independent semantic review is not an automated pass.',
            'total_api_calls':sum(x.get('api_calls',0) for x in cases),
            'recorded_agent_source_sha256':agent_manifests[0],
            'recorded_agent_manifests_identical':True,'agent_matches_current':all(current_agent.get(k)==v for k,v in agent_manifests[0].items()),
            'agent_extra_files_at_export':sorted(set(current_agent)-set(agent_manifests[0])),
            'recorded_server_source_sha256':server_manifests[0],
            'server_matches_current':server_manifests[0]==sha(layout['workbench']/'polymer_pathway_ui'/'server.py') if server_manifests[0] else None,
            'recorded_worker_source_sha256':worker_manifests[0],
            'worker_matches_current':worker_manifests[0]==sha(layout['workbench']/'polymer_pathway_ui'/'worker.py') if worker_manifests[0] else None,
            'kernel_source_sha256':kernel,'kernel_manifest_canonical_sha256':hashlib.sha256(canonical).hexdigest(),
            'kernel_search_manifests_identical':True,
            'public_projection_source_sha256_at_export':sha(layout['workbench']/'polymer_pathway_ui'/'server.py'),
            'kernel_matches_current':all((current_kernel/k).is_file() and sha(current_kernel/k)==v for k,v in kernel.items()),
            'source_unchanged_each_case':all(x.get('source_unchanged') is True for x in cases),'cases':cases}


def run_live(case:str,folder:Path,layout):
    sys.path[:0]=[str(layout['agent']),str(layout['kernel']),str(layout['workbench'])]
    os.chdir(layout['root'])
    from rdkit import Chem
    from polymer_mechanism_agent import session
    from polymer_mechanism_agent.store import read,write
    from polymer_mechanism_agent.drawing import propose_edit_request,adopt_proposal,save_drawing
    from polymer_mechanism_agent.provider import progress_sink,ModelStopped
    from disk_backend.src.mechanism_search import source_manifest

    folder.mkdir(parents=True,exist_ok=False)
    events=[];stop=threading.Event();stage={'interrupt':case in ('stop_model','stop_tool','stop_search')}
    before=agent_hashes(layout);server_before=sha(layout['workbench']/'polymer_pathway_ui'/'server.py');worker_before=sha(layout['workbench']/'polymer_pathway_ui'/'worker.py');kernel_before=source_manifest();started=time.time()
    summary={'id':case,'passed':False,'errors':[]}
    write_json(folder/'manifest.json',{'source':{**before,'server.py':server_before,'worker.py':worker_before},'kernel_source_sha256':kernel_before,'max_api_calls':6,'case':case})

    def progress(event):
        events.append({'time':time.time(),**event})
        if stage['interrupt'] and case=='stop_model' and event['kind'] in ('model_reasoning','model_reply_preparing','model_text','model_tool_preparing'):stop.set()
        if stage['interrupt'] and case=='stop_tool' and event['kind']=='tool_end' and event.get('tool')=='propose_drawing_edit':
            stop.set();raise ModelStopped('Injected stop after the durable receipt')

    def seed(smiles=None):
        s={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],
           'limits':{'max_api_calls':6},'language':'zh','question':None,'status':'ready'}
        if smiles:
            result=propose_edit_request(s,{'kind':'replace','mapped_smiles':smiles,'mode':'finite','explanation':'Test starting structure'})
            adopt_proposal(s,result['proposal']['proposal_sha256'],s['drawing_working_document'])
            save_drawing(s,s['drawing_working_document'])
            session.confirm_material(s,s['material_draft']['structure_sha256'],source='test_structure_button')
        write(folder/'session.json',s)

    def ask(text,lang='zh'):
        remaining=6-read(folder/'session.json')['api_calls']
        if remaining<=0:raise AssertionError('Case API budget exhausted')
        return session.ask(text,folder,language=lang,max_api_calls=remaining,require_task_review=True,stop_requested=stop.is_set)

    def canonical(smiles):return Chem.MolToSmiles(Chem.MolFromSmiles(smiles))
    token=progress_sink.set(progress)
    try:
        seed('CCOC(C)=O' if case in ('inventory','constraints') else None)
        if case=='pmma':
            r=ask('研究PMMA无光无氧热解生成MMA的机理，找一条路径。');s=read(folder/'session.json')
            assert s.get('result_path');data=read(s['result_path'])
            assert data['paths'] and data['job']['conditions']['max_photons']==0 and not data['job']['reactants']
            assert not data['job']['constraints']['via'] and not data['job']['constraints']['ordered']
            assert s.get('inspection',{}).get('verification',{}).get('status')=='passed' and s.get('review')
            summary.update(status=r['status'],path_count=len(data['paths']),report=s['review']['report'],verification=s['inspection']['verification'])
        elif case=='missing':
            r=ask('I want to study the mechanism of PMMA.','en');s=read(folder/'session.json')
            assert r['status']=='waiting_user' and s.get('question') and not s.get('job_path')
            summary['question']=s['question']['question']
            r=ask('Dark, oxygen-free pyrolysis to MMA. Find one pathway.','en');s=read(folder/'session.json')
            assert s.get('result_path') and s.get('review');data=read(s['result_path'])
            assert s.get('inspection',{}).get('verification',{}).get('status')=='passed'
            assert data['paths'] and data['job']['conditions']['max_photons']==0 and not data['job']['reactants']
            summary.update(status=r['status'],path_count=len(data['paths']),report=s['review']['report'],verification=s['inspection']['verification'])
        elif case=='inventory':
            r=ask('只准备任务，不搜索：用当前已确认的结构研究CO2生成路径。无光、允许普通基态热反应。额外明确提供2个单线态氧分子、1个超氧阴离子自由基；2个氧18标记的水、1个甲醇和1个甲胺均作为参与反应的溶剂。找一条，不指定中间体。')
            s=read(folder/'session.json');assert r['status']=='reported' and s.get('job_path') and not s.get('result_path');job=read(s['job_path']);items=job['reactants']
            for smiles,count in {'O=O':2,'[O-][O]':1,'[18OH2]':2,'CO':1,'CN':1}.items():
                found=[x for x in items if canonical(x['smiles'])==canonical(smiles)];assert len(found)==1 and found[0]['count']==count
            assert next(x for x in items if canonical(x['smiles'])=='O=O')['oxygen_term']=='a1Delta_g'
            assert not next(x for x in items if canonical(x['smiles'])==canonical('[O-][O]')).get('oxygen_term')
            assert all(x.get('role') in ('reactant','oxidant','solvent','reactive_solvent','explicit_reagent','catalyst') for x in items)
            assert all(next(x for x in items if canonical(x['smiles'])==canonical(smiles))['role']=='reactive_solvent' for smiles in ('[18OH2]','CO','CN'))
            assert job['conditions']['max_photons']==0 and job['conditions']['enable_ionic']
            from disk_backend.src.mechanism_search import _make_network,_source_roles
            network=_make_network(job);tokens,_ledger=_source_roles(job,network)
            assert any(network.descriptor(t).get('term')=='a1Delta_g' for t in tokens)
            summary.update(status=r['status'],reactants=items,conditions=job['conditions'],search_started=False)
        elif case=='constraints':
            r=ask('Prepare only; do not search yet. Use the confirmed structure to find CO2 under dark oxygen-free thermal conditions. Require ethanol as an unordered intermediate, and formaldehyde followed by carbon monoxide in that order. Do not add any other mandatory intermediates.','en')
            s=read(folder/'session.json');assert s.get('job_path') and not s.get('result_path');assert r['status']=='reported' and not s.get('question');job=read(s['job_path'])
            def smiles(values):return [canonical(x if isinstance(x,str) else x['smiles']) for x in values]
            assert smiles(job['constraints']['via'])==[canonical('CCO')]
            assert smiles(job['constraints']['ordered'])==[canonical('C=O'),canonical('[C-]#[O+]')]
            summary.update(status=r['status'],constraints=job['constraints'],reactants=job['reactants'],search_started=False)
        elif case in ('stop_model','stop_tool'):
            r=ask('绘制乙醇完整分子，先给结构草稿，不搜索。');assert r['status']=='paused'
            old=read(folder/'session.json');summary['interrupted_api_calls']=old['api_calls'];stage['interrupt']=False;stop.clear()
            r=ask('');s=read(folder/'session.json');assert r['status']=='drawing_proposed' and s['drawing_proposal']['actual_structure']['canonical_smiles']=='CCO'
            assert len([v for v in s['journal'].values() if v.get('tool')=='propose_drawing_edit' and not v.get('result',{}).get('error')])==1
            if case=='stop_tool':assert s['api_calls']==old['api_calls']
            summary.update(status=r['status'],reused=r.get('reused',False),search_started=bool(s.get('result_path')))
        elif case=='stop_search':
            api=session.load_kernel();original=api.run_task
            def run_with_stop(*args,**kwargs):
                def observe(data):
                    write(folder/'progress.json',data)
                    if stage['interrupt'] and data.get('expanded',0)>=1:stop.set()
                return original(*args,**kwargs,progress_callback=observe,stop_requested=stop.is_set)
            api.run_task=run_with_stop
            try:r=ask('研究PMMA无光无氧热解生成MMA的机理，找一条路径。')
            finally:api.run_task=original
            assert r['status']=='paused';s=read(folder/'session.json');checkpoint=Path(s['search_directory'])/'checkpoint.json.gz';assert checkpoint.exists()
            interrupted=read(folder/'progress.json');assert interrupted.get('expanded',0)>=1
            summary['interrupted_progress']={k:interrupted.get(k) for k in ('expanded','events','frontier')}
            summary['interrupted_checkpoint']={'size_bytes':checkpoint.stat().st_size,'sha256':sha(checkpoint)}
            (folder/'interrupted-checkpoint.json.gz').write_bytes(checkpoint.read_bytes())
            write(folder/'interrupted_session.json',s);write(folder/'interrupted_progress.json',interrupted)
            stage['interrupt']=False;stop.clear();summary['interrupted_api_calls']=s['api_calls']
            result=session.execute(folder,s,'search_paths',{},'resume_saved_search');assert result['path_count']>=1
            assert result.get('continued_from_checkpoint') and Path(result['continued_from_checkpoint']).resolve()==checkpoint.resolve()
            write(folder/'resume_receipt.json',result)
            summary['resumed_from_checkpoint']=True;write(folder/'session.json',s)
            r=ask('');s=read(folder/'session.json');assert s.get('review')
            assert s.get('inspection',{}).get('verification',{}).get('status')=='passed'
            summary.update(status=r['status'],path_count=s['search_summary']['path_count'],verification=s['inspection']['verification'],report=s['review']['report'])
        else:raise ValueError('Unknown case')
        s=read(folder/'session.json');assert s['api_calls']<=6
        summary.update(passed=True,api_calls=s['api_calls'])
    except Exception as exc:
        (folder/'private_error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        summary.update(error_type=type(exc).__name__,api_calls=read(folder/'session.json',{}).get('api_calls',0))
    finally:
        progress_sink.reset(token);write_json(folder/'events.json',events)
        summary.update(elapsed_seconds=time.time()-started,source_unchanged=before==agent_hashes(layout) and server_before==sha(layout['workbench']/'polymer_pathway_ui'/'server.py') and worker_before==sha(layout['workbench']/'polymer_pathway_ui'/'worker.py'),kernel_source_unchanged=kernel_before==source_manifest())
        if not summary['source_unchanged'] or not summary['kernel_source_unchanged']:summary['passed']=False
        write_json(folder/'summary.json',summary)
    public=public_case(folder,summary,layout)
    public['agent_source_sha256']=before
    public['server_source_sha256']=server_before
    public['worker_source_sha256']=worker_before
    canonical=json.dumps(kernel_before,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
    public['kernel_manifest_canonical_sha256']=hashlib.sha256(canonical).hexdigest()
    return public


def main():
    if not __debug__:raise RuntimeError('Run without Python optimization: acceptance assertions must remain enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--list',action='store_true',help='Show cases and detected layout without calling a model')
    group.add_argument('--case',choices=(*CASES,'all'),help='Run one case or all seven using the configured real model')
    group.add_argument('--summarize-existing',type=Path,help='Export only safe fields from existing private case folders; no model call')
    parser.add_argument('--run-id',default=None,help='Fresh private run directory name')
    parser.add_argument('--summary-file',type=Path,help='Optional destination for sanitized JSON')
    args=parser.parse_args();summary_target=args.summary_file.resolve() if args.summary_file else None;layout=find_layout(Path(__file__))
    if args.list:
        print(json.dumps({'layout':layout['kind'],'cases':CASES,'model_called':False},ensure_ascii=False));return 0
    if args.summarize_existing:
        public=public_existing(args.summarize_existing.resolve(),layout)
    else:
        run_id=args.run_id or uuid.uuid4().hex[:12]
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,60}',run_id):raise ValueError('Invalid run-id')
        run_root=layout['root']/'work'/'agent_release_research_replay'/run_id
        if run_root.exists():raise ValueError('Run already exists; choose a fresh run-id')
        selected=CASES if args.case=='all' else (args.case,)
        results=[run_live(case,run_root/case,layout) for case in selected]
        public={'schema':'research-live-reproduction-v1','case_count':len(results),'automated_assertions_passed_count':sum(x['automated_assertions_passed'] for x in results),
                'review_scope':'Automated assertions only; independently review the generated scientific narration.',
                'reproducer_sha256':sha(Path(__file__).resolve()),'total_api_calls':sum(x.get('api_calls',0) for x in results),'cases':results}
        write_json(run_root/'public-summary.json',public)
    if summary_target:write_json(summary_target,public)
    print(json.dumps({'case_count':public['case_count'],'automated_assertions_passed_count':public['automated_assertions_passed_count'],'total_api_calls':public['total_api_calls']},ensure_ascii=True))
    return 0 if public['automated_assertions_passed_count']==public['case_count'] else 1


if __name__=='__main__':
    sys.exit(main())
