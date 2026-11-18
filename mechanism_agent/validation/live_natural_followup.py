"""Continue the saved incomplete-request case once, retaining its first outcome."""
import argparse
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'mechanism_agent'),str(ROOT/'mechanism')]
from rdkit import Chem
from polymer_mechanism_agent.session import ask
from polymer_mechanism_agent.store import read,write


def identity(smiles):
    molecule=Chem.MolFromSmiles(smiles or '')
    if molecule is None:return None
    for atom in molecule.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule),isomericSmiles=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--session',required=True,type=Path)
    args=parser.parse_args()
    folder=args.session.resolve();receipt_file=folder/'natural-followup-public.json'
    if receipt_file.exists():raise ValueError('The continuation was already recorded')
    before=read(folder/'session.json')
    if before.get('job_path') or before.get('result_path'):raise ValueError('Expected the original unanswered case without a search')
    used=before['api_calls']
    if used>=6:raise ValueError('The six-request scenario limit was reached')
    reply='Find one pathway to MMA by pyrolysis in the dark without oxygen.'
    response=ask(reply,folder,max_api_calls=6-used,language='en',require_task_review=True)
    state=read(folder/'session.json');job=read(state['job_path']) if state.get('job_path') else {}
    result=read(state['result_path']) if state.get('result_path') else {}
    journal=list(state.get('journal',{}).values())
    search_calls=[x for x in journal if x.get('tool')=='search_paths' and not (x.get('result') or {}).get('error')]
    checks={'original_question_visible':bool(before.get('report')),
            'no_search_before_answer':not before.get('job_path') and not before.get('result_path'),
            'pmma_retained':identity(job.get('polymer_definition',{}).get('repeat_smiles',''))==identity('[*:1]CC(C)(C(=O)OC)[*:2]'),
            'mma_target':identity(job.get('target',{}).get('smiles',''))==identity('C=C(C)C(=O)OC'),
            'dark_and_no_oxygen':job.get('conditions',{}).get('max_photons')==0 and not job.get('reactants'),
            'one_search':len(search_calls)==1,
            'path_found':bool(result.get('paths')),
            'replay_passed':state.get('inspection',{}).get('verification',{}).get('status')=='passed',
            'within_six_requests':state['api_calls']<=6}
    receipt={'schema':'pagent-natural-followup-v1','original_prompt':'I want to study PMMA.',
             'original_status':before.get('status'),'original_question':before.get('report'),
             'original_structured_question':bool(before.get('question')),'original_api_calls':used,
             'followup':reply,'final_status':response.get('status'),'total_api_calls':state['api_calls'],
             'tools':[{'name':x.get('tool'),'status':x.get('status'),'error':bool((x.get('result') or {}).get('error'))} for x in journal],
             'path_count':len(result.get('paths',[])),'stop_reason':result.get('stop_reason'),
             'checks':checks,'continued':all(checks.values())}
    write(receipt_file,receipt)
    print(json.dumps(receipt,ensure_ascii=True))
    return 0 if receipt['continued'] else 1


if __name__=='__main__':raise SystemExit(main())
