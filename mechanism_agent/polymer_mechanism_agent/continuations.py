"""Declared repeats. Only real atoms in the working pool can be used in a reaction."""
from rdkit import Chem
from disk_backend.src.polymer_context import periodic_links


class ContextLimit(ValueError):
    """A local endpoint requested too many neighbouring atoms to certify safely."""


MAX_CONTEXT_ATOMS = 4096


def _ports(mol):
    return [a for a in mol.GetAtoms() if not a.GetAtomicNum()]


def _anchor(stub):
    return stub.GetNeighbors()[0].GetIdx()


def _site(port):
    return 's' + str(port.GetAtomMapNum())


def _oriented(unit, left):
    """Save an outward-facing repeat with entry 1 and exit 2."""
    mol = Chem.Mol(unit)
    for port in _ports(mol):
        port.SetAtomMapNum(1 if port.GetIdx() == left else 2)
    return Chem.MolToSmiles(mol)


def _tile(smiles, count):
    unit = Chem.MolFromSmiles(smiles)
    if unit is None or len(Chem.GetMolFrags(unit)) != 1 or len(_ports(unit)) != 2:
        raise ValueError('A linear repeat is one connected SMILES with two continuation ports')
    start, end = sorted(_ports(unit), key=lambda a: a.GetAtomMapNum())
    if any(p.GetDegree() != 1 or p.GetBonds()[0].GetBondTypeAsDouble() != 1 for p in (start, end)):
        raise ValueError('Repeat ports must have one single bond')
    core = Chem.RWMol(unit)
    real = [a.GetIdx() for a in unit.GetAtoms() if a.GetAtomicNum()]
    head, tail = real.index(_anchor(start)), real.index(_anchor(end))
    for p in sorted((start.GetIdx(), end.GetIdx()), reverse=True):
        core.RemoveAtom(p)
    width = len(real)
    chain = Chem.RWMol()
    for i in range(count):
        chain.InsertMol(core)
        if i:
            chain.AddBond((i - 1) * width + tail, i * width + head, Chem.BondType.SINGLE)
    for n in (head, (count - 1) * width + tail):
        chain.AddBond(n, chain.AddAtom(Chem.Atom(0)), Chem.BondType.SINGLE)
    Chem.SanitizeMol(chain)
    return chain


def _next_unit(chain, inside, outside, width):
    """Cut the same boundary one period farther out. The written window may overlap two cells."""
    for shift in (width, -width):
        i, j = inside + shift, outside + shift
        if min(i, j) < 0 or max(i, j) >= chain.GetNumAtoms() - 2:
            continue
        bonds = [chain.GetBondBetweenAtoms(a, b).GetIdx() for a, b in [(inside, outside), (i, j)]]
        split = Chem.FragmentOnBonds(chain, bonds, dummyLabels=[(1, 1), (2, 2)])
        maps = []
        parts = Chem.GetMolFrags(split, asMols=True, fragsMolAtomMapping=maps)
        for part, indices in zip(parts, maps):
            if outside not in indices or part.GetNumAtoms() != width + 2:
                continue
            if sorted(p.GetIsotope() for p in _ports(part)) != [1, 2]:
                continue
            for port in _ports(part):
                port.SetAtomMapNum(port.GetIsotope())
                port.SetIsotope(0)
            return Chem.MolToSmiles(part)
    return None


def _state(atom):
    return (atom.GetDegree(), atom.GetTotalNumHs(), atom.GetFormalCharge(), atom.GetNumRadicalElectrons())


def _align(window, repeat, entry=None):
    """Match only the input structure, never the requested product or a reaction rule."""
    unit = Chem.MolFromSmiles(repeat)
    if not unit or len(_ports(unit)) != 2 or unit.GetNumAtoms() < 3:
        raise ValueError('Expected one linear repeat with two ports')
    for a in unit.GetAtoms():
        if a.GetAtomicNum():
            a.SetAtomMapNum(0)
    repeat = Chem.MolToSmiles(unit, canonical=False)
    width = unit.GetNumAtoms() - 2
    chain = _tile(repeat, window.GetNumAtoms() // width + 5)
    query = Chem.RWMol(window)
    ports = _ports(window)
    for port in ports:
        query.ReplaceAtom(port.GetIdx(), Chem.AtomFromSmarts('*'))
    choices = set()
    # A short symmetric fragment can have more than one possible continuation.
    for match in chain.GetSubstructMatches(query, uniquify=False):
        if entry is not None and match[entry] != chain.GetNumAtoms() - 2:
            continue
        if any(_state(a) != _state(chain.GetAtomWithIdx(match[a.GetIdx()]))
               for a in window.GetAtoms() if a.GetAtomicNum()):
            continue
        sides = []
        for p in ports:
            if p.GetIdx() == entry:
                continue
            inside, outside = match[_anchor(p)], match[p.GetIdx()]
            if outside >= chain.GetNumAtoms() - 2:
                break
            side = _next_unit(chain, inside, outside, width)
            if not side:
                break
            sides.append(side)
        else:
            choices.add(tuple(sides))
            if len(choices) > 1:
                raise ValueError('Ambiguous repeat phase. A longer input segment is needed.')
    if not choices:
        raise ValueError('Written chain and repeat do not have matching connectivity')
    return choices.pop()


def _links(cell, connections):
    ports = {_site(p): {'order': 1} for p in _ports(cell)}
    links = periodic_links(ports, connections)
    seen = set()
    owners = {_site(p): _anchor(p) for p in _ports(cell)}
    for p, (q, offset) in links.items():
        edge = (owners[p], owners[q], offset)
        if edge in seen:
            raise ValueError('Two port connections would duplicate the same bond')
        seen.add(edge)
    return links


def register(pool, declarations):
    """A component is periodic only when declared. Boundary IDs survive splitting and merging."""
    from .endpoints import graph
    for spec in declarations:
        index = int(spec['component']) - 1
        if not 0 <= index < len(pool.molecules):
            raise ValueError('Repeat component outside the input pool')
        mol = pool.molecules[index]
        sites = mol['open_sites']
        if not sites or any('boundary' in p for p in sites):
            raise ValueError('A repeat declaration needs a component with unassigned ports')
        cell = graph(mol, labelled=True)
        ports = _ports(cell)
        key = str(len(pool.repeat_units) + 1)
        unit = dict(id=key, smiles=spec.get('smiles') or Chem.MolToSmiles(cell))
        if 'connections' in spec:
            if 'smiles' in spec:
                raise ValueError('A periodic network uses the written cell and its own port labels')
            _links(cell, spec['connections'])
            unit['connections'] = spec['connections']
        else:
            if len(ports) != 2:
                raise ValueError('A network cell needs explicit reciprocal port connections')
            tails = (_align(cell, spec['smiles']) if 'smiles' in spec else
                     [_oriented(cell, p.GetIdx()) for p in reversed(ports)])
            unit['tails'] = {_site(p): tail for p, tail in zip(ports, tails)}
        for p in sites:
            p['boundary'] = key + ':' + p['site']
        pool.repeat_units.append(unit)


def advance(pool, source, segment, insert, added):
    """Move a known boundary when the user explicitly reveals more of the chain."""
    from .endpoints import graph
    key, label = source['boundary'].split(':')
    unit = next(u for u in pool.repeat_units if u['id'] == key)
    if 'connections' in unit:
        raise ValueError('Expanding one port cannot preserve all links of a periodic network cell')
    window = Chem.MolFromSmiles(segment)
    if len(_ports(window)) != 2:
        raise ValueError('A declared linear chain must keep its outward continuation')
    entry = next(p.GetIdx() for p in _ports(window) if _site(p) == insert)
    tail, = _align(window, unit['tails'][label], entry)
    mol = next(m for m in pool.molecules if m['mol_id'] == added['mol_id'])
    end = next(p for p in mol['open_sites'] if p['site'] == added['open_sites'][0])
    end['boundary'] = source['boundary']
    unit['tails'][label] = tail
    added['boundary'] = source['boundary']


def _network(unit, size):
    """Visit each reachable cell once, up to the bond radius of a local query."""
    cell = Chem.MolFromSmiles(unit['smiles'])
    links = _links(cell, unit['connections'])
    zero = (0, 0, 0)
    # Walk by bonds, not whole cells. A large cell may put its opposite port far
    # beyond the requested group. An atom is identified by its cell and local index.
    owners = {_site(p): _anchor(p) for p in _ports(cell)}
    edges = {a.GetIdx(): [(zero, b.GetIdx()) for b in a.GetNeighbors() if b.GetAtomicNum()]
             for a in cell.GetAtoms() if a.GetAtomicNum()}
    for p, (q, delta) in links.items():
        edges[owners[p]].append((delta, owners[q]))
    frontier = {(zero, i) for i in owners.values()}
    visited = set(frontier)
    cells = {zero}
    for _ in range(max(1, size - 1)):
        following = set()
        for offset, i in frontier:
            for delta, j in edges[i]:
                dest = tuple(x + y for x, y in zip(offset, delta))
                if dest == zero or (dest, j) in visited:
                    continue
                cells.add(dest)
                if (len(cells) - 1) * cell.GetNumAtoms() > MAX_CONTEXT_ATOMS:
                    raise ContextLimit
                visited.add((dest, j))
                following.add((dest, j))
        frontier = following
    for offset in sorted(cells - {zero}):
        mates = {}
        for p, (q, delta) in links.items():
            dest = tuple(a + b for a, b in zip(offset, delta))
            if dest in cells:
                mates[p] = (dest, q)
        yield offset, cell, mates


def contextual(pool, units, size):
    """Read-only neighbours with stable negative IDs. No virtual atom enters the chemical pool."""
    if not units:
        return pool
    combined = Chem.RWMol()
    origin = (0, 0, 0)
    ports = {}
    for mol, chain in pool:
        if chain:
            base = combined.GetNumAtoms()
            combined.InsertMol(mol)
            for p in _ports(mol):
                if p.HasProp('boundary'):
                    key, label = p.GetProp('boundary').split(':')
                    ports[key, origin, label] = base + p.GetIdx()
    joins = set()
    serial = 0
    for unit in units:
        key = unit['id']
        if 'connections' in unit:
            copies = _network(unit, size)
        else:
            copies = _linear(unit, size)
        for offset, cell, mates in copies:
            base = combined.GetNumAtoms()
            combined.InsertMol(cell)
            for a in cell.GetAtoms():
                new = combined.GetAtomWithIdx(base + a.GetIdx())
                if a.GetAtomicNum():
                    serial -= 1
                    new.SetIntProp('number', serial)
                else:
                    label = _site(a)
                    new.SetAtomMapNum(0)
                    here = (key, offset, label)
                    ports[here] = new.GetIdx()
                    if label in mates:
                        joins.add(tuple(sorted((here, (key, *mates[label])))))
    closed = set()
    for a, b in sorted(joins):
        i, j = ports[a], ports[b]
        combined.AddBond(_anchor(combined.GetAtomWithIdx(i)), _anchor(combined.GetAtomWithIdx(j)),
                         Chem.BondType.SINGLE)
        closed.update((i, j))
    for i in sorted(closed, reverse=True):
        combined.RemoveAtom(i)
    Chem.SanitizeMol(combined)
    other = [(m, False) for m, chain in pool if not chain]
    return other + [(m, True) for m in Chem.GetMolFrags(combined, asMols=True)]


def _linear(unit, size):
    for i, (label, tail) in enumerate(sorted(unit['tails'].items()), 1):
        mol = Chem.MolFromSmiles(tail)
        a, b = _ports(mol)
        span = len(Chem.GetShortestPath(mol, a.GetIdx(), b.GetIdx())) - 2
        count = max(1, (size - 1 + span - 1) // span)
        if count * (mol.GetNumAtoms() - 2) > MAX_CONTEXT_ATOMS:
            raise ContextLimit
        chain = _tile(tail, count)
        for n, p in enumerate(_ports(chain), 1):
            p.SetAtomMapNum(n)
        yield (i, 0, 0), chain, {'s1': ((0, 0, 0), label)}
