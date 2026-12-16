"""Check structural endpoints against persistent pool atom numbers. No case catalog here."""
from collections import Counter
from copy import deepcopy
from rdkit import Chem


def _query(pattern):
    query = Chem.MolFromSmarts(pattern)
    if query is None or not query.GetNumAtoms():
        raise ValueError(f'Invalid endpoint SMARTS {pattern}')
    return query


def _mapped_edges(query):
    # A map marks the ends of candidate bonds, not a pool atom number.
    edges = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in query.GetBonds()
             if b.GetBeginAtom().GetAtomMapNum() and b.GetEndAtom().GetAtomMapNum()]
    if not edges:
        raise ValueError('A cleavage pattern must mark two adjacent atoms with atom maps')
    return edges


def validate(target):
    for key in ('chain', 'formed', 'cleaved'):
        for pattern in target.get(key, []):
            query = _query(pattern)
            if key == 'cleaved':
                _mapped_edges(query)
    for text in target.get('free', []):
        mol = Chem.MolFromSmiles(text)
        if mol is None or not mol.GetNumAtoms() or len(Chem.GetMolFrags(mol)) != 1 or any(
                a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
            raise ValueError(f'Expected one complete molecule in free, got {text}')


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


def _matches(mol, query, *, unique=True):
    for match in mol.GetSubstructMatches(query, uniquify=unique):
        atoms = [mol.GetAtomWithIdx(i) for i in match]
        # A chain continuation marker cannot satisfy a wildcard in a goal.
        if all(a.GetAtomicNum() for a in atoms):
            yield tuple(a.GetIntProp('number') for a in atoms)


def hits(pool, pattern, chain):
    query = _query(pattern)
    return {tuple(sorted(match)) for mol, open_sites in pool if open_sites or not chain
            for match in _matches(mol, query)}


def _cleaved(before, products, pattern):
    query = _query(pattern)
    edges = _mapped_edges(query)
    atoms = {a['number'] for m in products for a in m['atoms']}
    bonds = {frozenset(b['atoms']) for m in products for b in m['bonds']}
    for mol, _ in before:
        for match in _matches(mol, query, unique=False):
            for i, j in edges:
                pair = frozenset((match[i], match[j]))
                if pair <= atoms and pair not in bonds:
                    return True
    return False


def _inputs(state):
    """Include later supplies and revealed chain segments without copying reaction products."""
    log = iter(state.get('exploration_log', []))
    first = next((op for op in log if op['kind'] == 'step'), None)
    if not first:
        raise ValueError('A structural endpoint requires a committed reaction')
    original = deepcopy(first['pool_before']['molecules'])
    for op in log:
        if op['kind'] == 'step':
            continue
        result = state['journal'][op['call_id']]['result']
        added = result['added']
        source = next(m for m in result['pool']['molecules'] if m['mol_id'] == added['mol_id'])
        if op['kind'] == 'supplement_pool':
            original.append(deepcopy(source))
            continue
        # expand_chain replaces one open site. Transfer only the newly revealed subgraph.
        ids = set(added['atoms'])
        edges = [b for b in source['bonds'] if ids.intersection(b['atoms'])]
        anchor, = {n for b in edges for n in b['atoms'] if n not in ids}
        parent, site = next((m, site) for m in original for site in m.get('open_sites', [])
                            if site['atom'] == anchor)
        parent['open_sites'].remove(site)
        parent['open_sites'].extend(s for s in source['open_sites'] if s['atom'] in ids)
        parent['atoms'].extend(a for a in source['atoms'] if a['number'] in ids)
        parent['bonds'].extend(edges)
    return original


def missing(state, target):
    """A marked input bond must actually disappear. Changing order or charge is insufficient."""
    validate(target)
    original = _inputs(state)
    products = state['material_pool']['molecules']
    before, after = [[(graph(m), bool(m.get('open_sites'))) for m in group]
                     for group in (original, products)]
    failures = []
    for pattern in target.get('cleaved', []):
        if not _cleaved(before, products, pattern):
            failures.append(f'cleaved {pattern}')
    for key in ('formed', 'chain'):
        for pattern in target.get(key, []):
            if not hits(after, pattern, key == 'chain') - hits(before, pattern, key == 'chain'):
                failures.append(f'{key} {pattern}')
    smiles = [Counter(Chem.MolToSmiles(m) for m, _ in pool) for pool in (before, after)]
    for expected in target.get('free', []):
        name = Chem.CanonSmiles(expected)
        if smiles[1][name] <= smiles[0][name]:
            failures.append(f'net release {name}')
    if target.get('same') and smiles[1] != smiles[0]:
        failures.append('initial species restored')
    return failures
