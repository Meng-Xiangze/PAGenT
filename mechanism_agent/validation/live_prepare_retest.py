"""Run the frozen explicit-reactant prepare request once in an isolated session."""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
import traceback
from pathlib import Path

from rdkit import Chem

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'mechanism_agent'),str(ROOT/'mechanism')]
from polymer_mechanism_agent.connection import public_settings
from polymer_mechanism_agent.drawing import stage_assistance
from polymer_mechanism_agent.session import ask
from polymer_mechanism_agent.store import read,write


def identity(smiles):
    molecule=Chem.MolFromSmiles(smiles)
    for atom in molecule.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule),isomericSmiles=True)


def sources():
    files=sorted((ROOT/'mechanism_agent/polymer_mechanism_agent').glob('*.py'))
    files+=sorted((ROOT/'mechanism/disk_backend/src').glob('*.py'))
    files += [ROOT/'mechanism_agent/validation/live_acceptance.py',Path(__file__).resolve()]
    return {str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();folder=args.output.resolve();folder.mkdir(parents=True,exist_ok=False)
    spec=importlib.util.spec_from_file_location('pagent_frozen_cases',ROOT/'mechanism_agent/validation/live_acceptance.py')
    cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
    case=cases.CASES['explicit_reactants'];drawing=cases.document('CCOC(C)=O')
    settings=public_settings()
    if settings['model']!='deepseek-flash':raise ValueError('Expected the saved deepseek-flash configuration')
    before=sources()
    write(folder/'manifest.json',{'case':case,'drawing':drawing,'max_api_calls':6,
          'settings':{key:settings[key] for key in ('model','api_format','thinking','reasoning_effort')},
          'source_sha256':before,'started_unix':time.time()})
    state={'schema':'mechanism-generation-session-v1','api_calls':0,'journal':{},'messages':[],
           'question':None,'status':'ready','limits':{'max_api_calls':6},'language':case['lang']}
    stage_assistance(state,drawing);write(folder/'session.json',state)
    started=time.monotonic();out={'case':'explicit_reactants','passed':False,'checks':{}}
    try:
        response=ask(case['text'],folder,max_api_calls=6,language=case['lang'],require_task_review=True)
        state=read(folder/'session.json');job=read(state['job_path']) if state.get('job_path') else {}
        items=job.get('reactants',[])
        def amount(smiles,role=None):
            return sum(item.get('count',1) for item in items if identity(item['smiles'])==identity(smiles)
                       and (role is None or item.get('role')==role))
        checks={'task_prepared':bool(state.get('job_path')),
                'no_search':not state.get('result_path') and not any(x.get('tool')=='search_paths' for x in state.get('journal',{}).values()),
                'singlet_oxygen':sum(x.get('count',1) for x in items if x.get('oxygen_term')=='a1Delta_g' and identity(x['smiles'])==identity('O=O'))==2,
                'superoxide':amount('[O-][O]')==1,
                'oxygen_18_water':amount('[18OH2]','reactive_solvent')==2,
                'methanol_and_methylamine':amount('CO','reactive_solvent')==1 and amount('CN','reactive_solvent')==1,
                'ionic':job.get('conditions',{}).get('enable_ionic') is True,
                'no_unrequested_species':sum(x.get('count',1) for x in items)==8,
                'within_six_requests':state['api_calls']<=6,
                'source_unchanged':before==sources()}
        out.update(status=response.get('status'),api_calls=state['api_calls'],checks=checks,
                   tools=[{'name':x.get('tool'),'arguments':x.get('arguments'),
                           'error':(x.get('result') or {}).get('error')} for x in state.get('journal',{}).values()],
                   passed=all(checks.values()))
        if job:write(folder/'public-job.json',job)
    except Exception as exc:
        (folder/'private-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
        out['error_type']=type(exc).__name__;out['api_calls']=read(folder/'session.json',{}).get('api_calls',0)
    out['seconds']=round(time.monotonic()-started,3)
    write(folder/'public-receipt.json',out)
    print(json.dumps(out,ensure_ascii=True))
    return 0 if out['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
