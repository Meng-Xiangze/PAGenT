"""Offline benchmark definitions. The runtime and benchmark use the same graph checks."""
from functools import lru_cache
import json
from pathlib import Path

from rdkit import Chem

from polymer_mechanism_agent.endpoints import graph, hits, missing
from polymer_mechanism_agent.continuations import _align, junction_bond


def targets():
    rows = json.loads((Path(__file__).resolve().parents[1] / 'test' / 'flash_targets.json').read_text('utf-8'))
    by_case = {n: r for r in rows for n in r['cases']}
    if len(by_case) != sum(len(r['cases']) for r in rows) or set(by_case) != set(range(1, 90)):
        raise ValueError('Missing or duplicated test case')
    return by_case


@lru_cache(None)
def _repeat_for(smiles):
    """Optional benchmark material inputs, selected solely by the unreacted segment."""
    fragment = Chem.MolFromSmiles(smiles)
    elements = {a.GetAtomicNum() for a in fragment.GetAtoms()}
    matches = []
    path = Path(__file__).resolve().parents[1] / 'test' / 'flash_repeats.smi'
    for line in path.read_text(encoding='utf-8').splitlines():
        unit = Chem.MolFromSmiles(line)
        if (unit.GetNumAtoms() > fragment.GetNumAtoms()
                or {a.GetAtomicNum() for a in unit.GetAtoms()} != elements):
            continue
        try:
            _align(fragment, line)
        except ValueError:
            continue
        matches.append(line)
    return matches[0] if len(matches) == 1 else None


def quoted_target(target, source):
    """Scripted fixtures use the complete question. They do not test intent parsing."""
    return {field: source if field == 'same' else [
        {'quote': source, ('smiles' if field in ('free', 'present') else 'pattern'): value} for value in items]
        for field, items in target.items()} if target is not None else {'open': dict(quote=source, reason='No fixture target.')}


def repeat_inputs(molecules):
    declarations = []
    for i, mol in enumerate(molecules, 1):
        if len(mol.get('open_sites', [])) != 2:
            continue
        repeat = _repeat_for(Chem.MolToSmiles(graph(mol, labelled=True)))
        if repeat:
            declarations.append({'component': i, 'smiles': repeat, 'junction': junction_bond(Chem.MolFromSmiles(repeat))})
    return declarations
