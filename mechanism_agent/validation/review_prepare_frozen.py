"""Apply the original explicit-reactant case checks to a saved live receipt."""
import json
from pathlib import Path
from rdkit import Chem

ROOT=Path(__file__).resolve().parents[2]
REPORT=ROOT/'mechanism_agent/reports/user-release-20261118'


def identity(smiles):
    molecule=Chem.MolFromSmiles(smiles)
    for atom in molecule.GetAtoms():atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule),isomericSmiles=True)


def main():
    receipt=json.loads((REPORT/'prepare-contract-live.json').read_text(encoding='utf-8'))
    job=json.loads((REPORT/'prepare-contract-job.json').read_text(encoding='utf-8'))
    items=job.get('reactants',[])
    def amount(smiles):
        return sum(item.get('count',1) for item in items if identity(item['smiles'])==identity(smiles))
    checks={'singlet':any(x.get('oxygen_term')=='a1Delta_g' and x.get('count')==2 for x in items),
            'superoxide':amount('[O-][O]')==1,
            'isotopic_water':amount('[18OH2]')==2,
            'methanol_and_methylamine':amount('CO')==1 and amount('CN')==1,
            'ionic':job.get('conditions',{}).get('enable_ionic') is True,
            'no_search':receipt.get('checks',{}).get('no_search') is True and not any(x.get('name')=='search_paths' for x in receipt.get('tools',[])),
            'within_call_limit':receipt.get('api_calls',7)<=6,
            'source_unchanged':receipt.get('checks',{}).get('source_unchanged') is True}
    out={'schema':'pagent-frozen-prepare-assessment-v1','case':'explicit_reactants',
         'api_calls':receipt.get('api_calls'),'checks':checks,'passed':all(checks.values())}
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0 if out['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
