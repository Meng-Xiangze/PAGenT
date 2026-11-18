"""Check isotope, charge and species in the saved synthetic inventory task."""
import argparse
import json
from pathlib import Path
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[2]


def identity(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule), isomericSmiles=True)


def main():
    report = ROOT / 'mechanism_agent' / 'reports' / 'user-release-20261118'
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job',type=Path,default=report/'explicit-reactants-job.json')
    parser.add_argument('--observations',type=Path,default=report/'visible-observations.json')
    args=parser.parse_args()
    job = json.loads(args.job.read_text(encoding='utf-8'))
    observed = json.loads(args.observations.read_text(encoding='utf-8'))
    items = job['reactants']

    def amount(smiles, role=None):
        return sum(item.get('count', 1) for item in items
                   if identity(item['smiles']) == identity(smiles)
                   and (role is None or item.get('role') == role))

    peroxide = next(item for item in items if identity(item['smiles']) == identity('[O-][O]'))
    ion = Chem.MolFromSmiles(peroxide['smiles'])
    checks = {
        'one_initial_ethyl_acetate': amount('CCOC(C)=O') == 1,
        'two_singlet_oxygen': sum(item.get('count', 1) for item in items
                                   if item.get('oxygen_term') == 'a1Delta_g'
                                   and identity(item['smiles']) == identity('O=O')) == 2,
        'one_superoxide': amount('[O-][O]') == 1 and sum(atom.GetFormalCharge() for atom in ion.GetAtoms()) == -1 and sum(atom.GetNumRadicalElectrons() for atom in ion.GetAtoms()) == 1,
        'two_oxygen_18_water': amount('[18OH2]', 'reactive_solvent') == 2,
        'no_unlabelled_water': amount('O') == 0,
        'methanol_and_methylamine': amount('CO', 'reactive_solvent') == 1 and amount('CN', 'reactive_solvent') == 1,
        'no_unrequested_species': sum(item.get('count', 1) for item in items) == 8,
        'dark': job['conditions']['max_photons'] == 0,
        'no_search_recorded': observed['explicit_reactants_search_started'] is False,
    }
    receipt = {'schema': 'pagent-live-inventory-review-v1', 'checks': checks, 'review_passed': all(checks.values())}
    print(json.dumps(receipt, indent=2))
    return 0 if receipt['review_passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
