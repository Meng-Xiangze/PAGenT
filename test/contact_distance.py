"""Reproduce a same-fragment distance check in a published reactant. No mechanism or DFT calls."""
import argparse
import json
from pathlib import Path
from statistics import median

from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdMolTransforms


def distances(reactants, first, second):
    """Measure converged conformers without guessing caps for open polymer ports."""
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
    if len(Chem.GetMolFrags(mol)) != 1 or any(not a.GetAtomicNum() for a in mol.GetAtoms()):
        raise ValueError('Only one finite species can be measured without choosing a cap')
    mol = Chem.AddHs(mol)
    if not AllChem.MMFFHasAllMoleculeParams(mol):
        raise ValueError('Missing MMFF parameters')
    options = AllChem.ETKDGv3()
    options.randomSeed, options.numThreads = 1234, 1
    conformers = AllChem.EmbedMultipleConfs(mol, 32, options)
    if not len(conformers):
        raise ValueError('No conformers embedded')
    fits = AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=1, maxIters=500, mmffVariant='MMFF94s')
    values = [rdMolTransforms.GetBondLength(mol.GetConformer(i), ids[first], ids[second])
              for i, (flag, _) in zip(conformers, fits, strict=True) if flag == 0]
    if not values:
        raise ValueError('No converged MMFF94s conformers')
    return len(conformers), values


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
    embedded, values = distances(step['view']['before'], *args.atoms)
    print('RDKit', rdBase.rdkitVersion, 'ETKDGv3 seed 1234', embedded, 'of 32 embedded')
    print('MMFF94s', len(values), 'converged. Min, median, max in angstrom',
          *(round(n, 4) for n in (min(values), median(values), max(values))))
    print('Sampled reactant geometries only. No transition state or energy barrier evaluated.')
