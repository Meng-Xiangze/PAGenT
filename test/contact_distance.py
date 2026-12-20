"""Reproduce a same-fragment distance check in a published reactant. No mechanism or DFT calls."""
import argparse
import json
import sys
from pathlib import Path
from statistics import median

from rdkit import Chem, rdBase
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root/'mechanism_agent')]
from polymer_mechanism_agent.fragments import ATTEMPTS, SEED, SCOPE, sample


def distances(reactants, first, second):
    """Measure the usable conformers without guessing caps for open polymer ports."""
    if first < 1 or second < 1 or first == second:
        raise ValueError('Select two distinct positive atom numbers')
    params = Chem.SmilesParserParams()
    params.removeHs = params.parseName = params.allowCXSMILES = False
    for raw in reactants:
        mol = Chem.MolFromSmiles(raw, params)
        if mol is None:
            raise ValueError('Invalid mapped reactant')
        ids = {a.GetAtomMapNum(): a.GetIdx() for a in mol.GetAtoms()}
        if first in ids and second in ids:
            break
    else:
        raise ValueError('Both atoms must be mapped in one reactant before this step')
    ensemble = sample(mol)
    return ensemble, [d for d, _ in ensemble.distances(ids[first], ids[second])]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('step', type=int)
    parser.add_argument('atoms', type=int, nargs=2)
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding='utf8'))
    step = next((s for s in record['path']['steps'] if s['step'] == args.step), None)
    if not step or not step.get('view'):
        parser.error('Missing step or starting structures')
    ensemble, values = distances(step['view']['before'], *args.atoms)
    print('RDKit', rdBase.rdkitVersion, ensemble.method, 'seed', SEED)
    print(ensemble.mol.GetNumConformers(), 'of', ATTEMPTS, 'embedded.',
          f'{ensemble.converged} converged.' if ensemble.force_field else 'No force-field convergence evaluated.')
    print(len(values), 'usable. Min, median, max in angstrom',
          *(round(n, 4) for n in (min(values), median(values), max(values))))
    print(SCOPE)
