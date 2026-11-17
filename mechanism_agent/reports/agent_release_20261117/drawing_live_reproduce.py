"""Reproducible live agent acceptance. Each invocation uses one fresh fixture."""
import argparse, hashlib, json, platform, re, sys, time, uuid
from copy import deepcopy
from pathlib import Path

SCRIPT_DIR=Path(__file__).resolve().parent
ROOT=next(p for p in Path(__file__).resolve().parents
          if (p/'outputs'/'mechanism_agent').is_dir() and (p/'outputs'/'mechanism_kernel').is_dir())
sys.path[:0]=[str(ROOT/'outputs'/'mechanism_agent'),str(ROOT/'outputs'/'mechanism_kernel'),str(ROOT/'outputs'/'workbench')]

import rdkit
from rdkit import Chem
from rdkit.Chem import rdDepictor
from polymer_mechanism_agent.connection import public_settings
from polymer_mechanism_agent.drawing import prepare_document, reject_proposal, save_drawing, stage_assistance
from polymer_mechanism_agent.session import ask, confirm_material
from polymer_mechanism_agent.store import read, write
from polymer_pathway_ui.server import public_messages

RUNTIME_SOURCES=[ROOT/'outputs'/'mechanism_agent'/'polymer_mechanism_agent'/name for name in
         ('session.py','prompts.py','provider.py','drawing.py','drawing_tools.py','reporting.py','store.py','connection.py')]
RUNTIME_SOURCES += [ROOT/'outputs'/'mechanism_kernel'/'disk_backend'/'src'/name for name in ('chemical_state.py','polymer_context.py')]
RUNTIME_SOURCES += [Path(__file__).resolve()]
WEB_SOURCES=[ROOT/'outputs'/'workbench'/'polymer_pathway_ui'/name for name in ('server.py','worker.py','common.py')]
SOURCES=RUNTIME_SOURCES+WEB_SOURCES

CASES={
 'methyl_zh_1':{'kind':'methyl','lang':'zh','input':'请在当前画布上重新画一段甲基丙烯酸甲酯（MMA）和苯乙烯严格交替的线性无限共聚物链，展示各含一个单体单元的周期结构，并明确续链连接。'},
 'methyl_zh_2':{'kind':'methyl','lang':'zh','input':'把眼前的甲基自由基起点替换成 MMA 与苯乙烯严格交替排列的线性无限共聚物；画出包含两种单体的一个重复周期。'},
 'methyl_en_1':{'kind':'methyl','lang':'en','input':'Replace the current methyl-radical sketch with an infinitely extended linear copolymer that strictly alternates methyl methacrylate (MMA) and styrene. Draw one period containing one unit of each.'},
 'blank_en_1':{'kind':'blank','lang':'en','input':'On the empty canvas, draw an infinitely extended linear copolymer with strictly alternating methyl methacrylate (MMA) and styrene. Show a period containing one unit of each and its continuation connections.'},
 'blank_zh_1':{'kind':'blank','lang':'zh','input':'在空白画布画出甲基丙烯酸甲酯和苯乙烯严格交替的线性无限共聚物，画一个包含两种单体的重复周期。'},
 'blank_zh_2':{'kind':'blank','lang':'zh','input':'请从空白开始画一段 MMA 和苯乙烯严格交替的线性无限链，标出一个周期如何连接相邻周期。'},
 'ordinary_zh_1':{'kind':'ordinary','lang':'zh','input':'这个现有结构有几个碳原子？简单解释它们如何连接。'},
 'ordinary_zh_2':{'kind':'ordinary','lang':'zh','input':'请解释图中的分子：每个碳原子连接多少个氢？'},
 'ordinary_en_1':{'kind':'ordinary','lang':'en','input':'What molecule is shown, and how are its carbon atoms connected?'},
 'follow_zh_1':{'kind':'follow','lang':'zh','input':'把这幅乙烷图的一端改成羟基，形成乙醇，保留另一端及原有连接。','followup':'刚才建议的结构表示什么？请说明原子如何连接，不要修改它。'},
 'follow_zh_2':{'kind':'follow','lang':'zh','input':'请在现有乙烷的末端加上羟基，把它画成乙醇。','followup':'能解释一下刚建议的结构是什么吗？只解释，不要更动画布。'},
 'follow_en_1':{'kind':'follow','lang':'en','input':'Add a hydroxyl group at the end of this ethane drawing to form ethanol.','followup':'What does the proposed structure represent? Explain its connectivity without changing it.'},
}


def source_hashes():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES}


def draw_fixture(smiles):
    mol=Chem.MolFromSmiles(smiles);rdDepictor.Compute2DCoords(mol);conf=mol.GetConformer();atoms=[]
    for i,a in enumerate(mol.GetAtoms()):
        p=conf.GetAtomPosition(i);manual=a.GetNoImplicit() and a.GetSymbol()!='*'
        atoms.append({'id':'a'+str(i+1),'element':a.GetSymbol(),'x':450+p.x*40,'y':250-p.y*40,
                      'charge':a.GetFormalCharge(),'radical':a.GetNumRadicalElectrons(),'isotope':a.GetIsotope(),
                      'hydrogen_mode':'manual' if manual else 'auto','hydrogens':a.GetNumExplicitHs() if manual else 0})
    return {'version':'pagent-drawing-v1','name':'Ethane' if smiles=='CC' else 'Methyl radical',
            'mode':'finite','notes':'','atoms':atoms,'bonds':[{'a':'a'+str(b.GetBeginAtomIdx()+1),
            'b':'a'+str(b.GetEndAtomIdx()+1),'order':b.GetBondTypeAsDouble()} for b in mol.GetBonds()],
            'connections':[],'molfile':Chem.MolToMolBlock(mol,kekulize=False)}


def blank():
    return {'version':'pagent-drawing-v1','name':'','mode':'unspecified','notes':'','atoms':[],'bonds':[],'connections':[]}


def canonical(smiles):
    mol=Chem.MolFromSmiles(smiles)
    if mol is None:raise ValueError('Invalid fixture or returned SMILES')
    for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(mol),isomericSmiles=False)


ALTERNATING={canonical(s) for s in (
    '[*:1]CC(C)(C(=O)OC)CC(c1ccccc1)[*:2]',
    '[*:1]CC(C)(C(=O)OC)C(c1ccccc1)C[*:2]',
    '[*:1]C(C)(C(=O)OC)CCC(c1ccccc1)[*:2]',
    '[*:1]C(C)(C(=O)OC)CC(c1ccccc1)C[*:2]')}


def initial_state(case,folder):
    s={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],
       'question':None,'status':'ready','limits':{'max_api_calls':6},'language':case['lang']}
    if case['kind'] in ('methyl','ordinary','follow'):
        doc=draw_fixture('[CH3]' if case['kind']=='methyl' else 'CC')
        save_drawing(s,doc);confirm_material(s,s['material_draft']['structure_sha256'],source='synthetic_fixture')
        write(folder/'baseline_job.json',{'synthetic_fixture':'unchanged'})
        write(folder/'baseline_result.json',{'synthetic_fixture':'unchanged'})
        s.update(job_path=str(folder/'baseline_job.json'),result_path=str(folder/'baseline_result.json'),
                 search_directory=str(folder),intent={'synthetic_fixture':'unchanged'})
    else:doc=blank()
    if case['kind'] in ('methyl','blank','follow'):stage_assistance(s,doc)
    write(folder/'session.json',s)
    return deepcopy(s),doc


def baseline(s):
    return {key:deepcopy(s.get(key)) for key in ('drawing_document','material_draft','job_path','result_path','search_directory','intent')}


def tools_since(s,before=None):
    before=set((before or {}).get('journal',{}))
    return [{'tool':v.get('tool'),'status':v.get('status'),'error':(v.get('result') or {}).get('error'),
             'read_only':(v.get('result') or {}).get('read_only'),
             'drawing_kind':(v.get('arguments') or {}).get('kind') if v.get('tool')=='propose_drawing_edit' else None,
             'unit_references':deepcopy((v.get('arguments') or {}).get('units')) if v.get('tool')=='propose_drawing_edit' and (v.get('arguments') or {}).get('kind')=='assemble' else None}
            for k,v in s.get('journal',{}).items() if k not in before]


def only_read_only_inspections(s,before=None):
    return all(t['status']=='complete' and not t['error'] and
               (t['tool']=='catalog' or (t['tool']=='inspect_structure' and t['read_only'] is True))
               for t in tools_since(s,before))


def output_text(s):
    return next((m.get('content','') for m in reversed(s.get('messages',[]))
                 if m.get('role')=='assistant' and m.get('content')),'')


def polymer_checks(proposal):
    if not proposal:return {'proposal_exists':False}
    doc=proposal['document'];draft=prepare_document(doc);atoms=doc['atoms']
    signature=canonical(draft['mapped_smiles'])
    return {'proposal_exists':True,'periodic':doc['mode']=='periodic',
            'one_pair':len(doc['connections'])==1,'fully_connected_ports':not draft['pending'],
            'carbon_13':sum(a['element']=='C' for a in atoms)==13,
            'oxygen_2':sum(a['element']=='O' for a in atoms)==2,
            'ports_2':sum(a['element']=='*' for a in atoms)==2,
            'closed_shell':all(a.get('radical',0)==0 and a.get('charge',0)==0 for a in atoms),
            'alternating_graph':signature in ALTERNATING,'canonical_smiles':signature}


def ethanol_checks(proposal):
    if not proposal:return {'proposal_exists':False}
    d=prepare_document(proposal['document'])
    return {'proposal_exists':True,'ethanol_graph':canonical(d['mapped_smiles'])==canonical('CCO'),
            'finite':proposal['document']['mode']=='finite',
            'closed_shell':all(a.get('radical',0)==0 and a.get('charge',0)==0 for a in proposal['document']['atoms'])}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--case',required=True,choices=sorted(CASES))
    parser.add_argument('--output-dir',help='Private directory for this synthetic session and report under work/')
    args=parser.parse_args()
    output=Path(args.output_dir).resolve() if args.output_dir else (SCRIPT_DIR if SCRIPT_DIR.parent.name=='work'
        else ROOT/'work'/('agent_release_reproduction_'+uuid.uuid4().hex[:8]))
    if output!=ROOT/'work' and ROOT/'work' not in output.parents:
        raise ValueError('Live session output must remain under the project work directory')
    output.mkdir(parents=True,exist_ok=True)
    case=CASES[args.case];folder=output/(args.case+'_'+uuid.uuid4().hex[:8]);folder.mkdir()
    config=public_settings();settings={k:config.get(k) for k in ('base_url','api_format','model','thinking','reasoning_effort')}
    expected={'max_total_api_calls':6,'baseline_unchanged':True,
              'details':{'ordinary':'one API call, no side effects; read-only inspection is allowed',
                         'methyl':'periodic alternating MMA/styrene, C13 O2, two connected ports, closed shell',
                         'blank':'periodic alternating MMA/styrene, C13 O2, two connected ports, closed shell',
                         'follow':'ethanol proposal; question answers without changing it; rejection restores working drawing'}[case['kind']]}
    snapshot_hashes={}
    for source in SOURCES:
        relative=source.relative_to(ROOT);data=source.read_bytes();target=folder/'source_snapshot'/relative
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        snapshot_hashes[str(relative)]=hashlib.sha256(data).hexdigest()
    manifest={'case':args.case,'fixture':case,'expected':expected,'settings':settings,
              'runtime':{'python':platform.python_version(),'rdkit':rdkit.__version__},
              'source_sha256':snapshot_hashes,'started_unix':time.time()}
    write(folder/'manifest.json',manifest)
    report={'case':args.case,'folder':str(folder),'status':'error','checks':{},'turns':[]}
    try:
        if settings!={'base_url':'https://api.deepseek.com','api_format':'chat','model':'deepseek-flash','thinking':True,'reasoning_effort':'max'}:
            raise ValueError('Saved model settings differ from requested live configuration')
        if source_hashes()!=snapshot_hashes:
            raise RuntimeError('A recorded source changed before the live run started')
        initial,working=initial_state(case,folder);base=baseline(initial)
        first=ask(case['input'],folder,max_api_calls=6,language=case['lang'])
        s=read(folder/'session.json')
        first_answer=first.get('report','') if first.get('status')=='reported' else ''
        report['turns'].append({'input':case['input'],'status':first.get('status'),'api_calls':s['api_calls'],
                                'tools':tools_since(s),'answer':first_answer})
        report['checks']['baseline_unchanged']=baseline(s)==base
        report['checks']['fixture_files_unchanged']=(not (folder/'baseline_result.json').exists() or
                (read(folder/'baseline_result.json')=={'synthetic_fixture':'unchanged'} and read(folder/'baseline_job.json')=={'synthetic_fixture':'unchanged'}))
        if case['kind']=='ordinary':
            evidence=({'ordinary_zh_1':r'2|两|二','ordinary_zh_2':r'3|三',
                       'ordinary_en_1':r'ethane|c.?2.?h.?6|c₂h₆'}[args.case])
            report['checks'].update(one_api=s['api_calls']==1,no_tool_side_effects=only_read_only_inspections(s),
                                    answered=first.get('status')=='reported' and bool(first_answer.strip()),
                                    answer_contains_expected_evidence=bool(re.search(evidence,first_answer,re.IGNORECASE)),
                                    confirmed_state_not_contradicted=not bool(re.search(
                                        r'drawing_summary|material_draft|structure_pending|task_digest|未确认|未被确认|未经确认|not\s+(?:yet\s+)?confirmed|unconfirmed',
                                        first_answer,re.IGNORECASE)))
        elif case['kind'] in ('methyl','blank'):
            report['checks'].update(polymer_checks(s.get('drawing_proposal')))
        else:
            proposal=deepcopy(s.get('drawing_proposal'))
            report['checks'].update(ethanol_checks(proposal))
            report['checks']['named_target_independently_validated']=any(
                v.get('tool')=='propose_drawing_edit' and (v.get('result') or {}).get('status')=='drawing_proposed'
                and (v.get('arguments') or {}).get('expected_smiles')
                and canonical(v['arguments']['expected_smiles'])==canonical('CCO')
                for v in s.get('journal',{}).values())
            if proposal and s['api_calls']<6:
                before=deepcopy(s);stage_assistance(s,proposal['document']);s['limits']['max_api_calls']=6-s['api_calls'];write(folder/'session.json',s)
                second=ask(case['followup'],folder,language=case['lang']);s=read(folder/'session.json')
                answer=second.get('report','') if second.get('status')=='reported' else ''
                report['turns'].append({'input':case['followup'],'status':second.get('status'),'api_calls':s['api_calls'],
                                        'tools':tools_since(s,before),'answer':answer})
                report['checks'].update(followup_answered=second.get('status')=='reported' and bool(answer.strip()),
                    followup_identifies_ethanol=bool(re.search(r'乙醇|酒精|ethanol|ethyl alcohol|\bCCO\b|C.?2.?H.?6.?O|C₂H₆O|CH.?3.?CH.?2.?OH|C.?2.?H.?5.?OH',answer,re.IGNORECASE)),
                    followup_no_tool_side_effects=only_read_only_inspections(s,before),proposal_unchanged=s.get('drawing_proposal')==proposal,
                    baseline_unchanged_after_followup=baseline(s)==base)
                if s.get('drawing_proposal')==proposal:
                    rejected=reject_proposal(s,proposal['proposal_sha256']);write(folder/'session.json',s)
                    report['checks']['reject_restores_working']=rejected['document']==working and s.get('drawing_working_document')==working
                    report['checks']['baseline_unchanged_after_reject']=baseline(s)==base
                else:report['checks']['reject_restores_working']=False
            else:report['checks']['followup_possible']=False
        report['checks']['within_six_api_calls']=s['api_calls']<=6
        visible={m['content'] for m in public_messages(s) if m.get('role')=='assistant'}
        report['checks']['reported_answers_are_public']=all(not turn['answer'] or turn['answer'] in visible for turn in report['turns'])
        receipts=[(entry.get('result') or {}).get('proposal',{}).get('explanation')
                  for entry in s.get('journal',{}).values() if entry.get('tool')=='propose_drawing_edit']
        report['checks']['proposal_receipts_are_public']=all(not receipt or receipt in visible for receipt in receipts)
        hidden=[m.get('content') for m in s.get('messages',[]) if m.get('role')=='assistant' and m.get('tool_calls') and m.get('content')]
        report['checks']['tool_call_content_not_public']=all(content not in visible for content in hidden)
        after=source_hashes()
        report['checks']['source_unchanged_during_case']=all(after[str(p.relative_to(ROOT))]==snapshot_hashes[str(p.relative_to(ROOT))] for p in RUNTIME_SOURCES)
        report['web_sources_unchanged_during_case']=all(after[str(p.relative_to(ROOT))]==snapshot_hashes[str(p.relative_to(ROOT))] for p in WEB_SOURCES)
        report['checks']['all_recorded_sources_unchanged_during_case']=after==snapshot_hashes
        report['checks']['successful_receipt']=first.get('status')==('reported' if case['kind']=='ordinary' else 'drawing_proposed')
        flags={k:v for k,v in report['checks'].items() if isinstance(v,bool)}
        report['status']='passed' if flags and all(flags.values()) else 'failed'
    except Exception as exc:
        report['error']=str(exc)
    all_tools=[item for turn in report['turns'] for item in turn['tools']]
    error_count=sum(bool(item.get('error')) for item in all_tools)
    report['tool_metrics']={'calls':len(all_tools),'errors':error_count,
                            'error_rate':error_count/len(all_tools) if all_tools else 0}
    report['finished_unix']=time.time();report['source_sha256_after']=source_hashes();write(folder/'report.json',report)
    print(json.dumps({'case':args.case,'status':report['status'],'checks':report['checks'],'turns':report['turns'],
                      'report':str(folder/'report.json')},ensure_ascii=True),flush=True)
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':raise SystemExit(main())
