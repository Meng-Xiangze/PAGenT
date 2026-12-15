"""Test-only end-state probes. No route selection, model access or mechanistic scoring."""
from collections import Counter
import json
from pathlib import Path

from rdkit import Chem


def targets():
    rows = json.loads((Path(__file__).resolve().parents[1] / 'test' / 'flash_targets.json').read_text('utf-8'))
    by_case = {n: r for r in rows for n in r['cases']}
    if len(by_case) != sum(len(r['cases']) for r in rows) or set(by_case) != set(range(1, 90)):
        raise ValueError('Missing or duplicated test case')
    return by_case


def graph(molecule):
    """Restore H counts and chain continuation markers before reading functional groups."""
    m = Chem.RWMol()
    ids = {}
    for atom in molecule['atoms']:
        a = Chem.Atom(atom['element'])
        a.SetFormalCharge(atom.get('formal_charge', 0))
        a.SetNumRadicalElectrons(atom.get('unpaired_electrons', 0))
        a.SetNoImplicit(True)
        a.SetNumExplicitHs(atom.get('hydrogen', 0))
        a.SetIntProp('number', atom['number'])
        ids[atom['number']] = m.AddAtom(a)
    for edge in molecule['bonds']:
        i, j = edge['atoms']
        m.AddBond(ids[i], ids[j], Chem.BondType.values[int(edge['order'])])
    for site in molecule.get('open_sites', []):
        m.AddBond(ids[site['atom']], m.AddAtom(Chem.Atom(0)), Chem.BondType.SINGLE)
    Chem.SanitizeMol(m)
    return Chem.RemoveHs(m)


def hits(pool, pattern, chain):
    query = Chem.MolFromSmarts(pattern)
    return {tuple(sorted(mol.GetAtomWithIdx(i).GetIntProp('number') for i in match))
            for mol, open_sites in pool if open_sites or not chain
            for match in mol.GetSubstructMatches(query)}


def missing(archive, target):
    """Compare actual product motifs to the starting pool, including supplied molecules."""
    defines = [v['result'] for v in archive['journal'].values()
               if v.get('model_tool') == 'define_structure' and v['result'].get('status') == 'accepted']
    original = list(defines[-1]['pool']['molecules'])
    for item in archive['exploration_log']:
        if item['kind'] == 'supplement_pool':
            added = archive['journal'][item['call_id']]['result']['pool']['molecules']
            known = {a['number'] for m in original for a in m['atoms']}
            original += [m for m in added if not any(a['number'] in known for a in m['atoms'])]
    before, after = [[(graph(m), bool(m.get('open_sites'))) for m in group]
                     for group in (original, archive['material_pool']['molecules'])]
    failures = []
    for key in ('formed', 'chain', 'lost'):
        for pattern in target.get(key, []):
            a, b = (hits(pool, pattern, key == 'chain') for pool in (before, after))
            if not (a - b if key == 'lost' else b - a):
                failures.append(f'{key} {pattern}')
    smiles = [Counter(Chem.MolToSmiles(m) for m, _ in pool) for pool in (before, after)]
    for expected in target.get('free', []):
        name = Chem.CanonSmiles(expected)
        if smiles[1][name] <= smiles[0][name]:
            failures.append(f'net release {name}')
    if target.get('same') and smiles[1] != smiles[0]:
        failures.append('initial species restored')
    return failures
