"""Declared repeats. Only real atoms in the working pool can be used in a reaction."""
from collections import Counter
import json

from rdkit import Chem
from pagent_engine.polymer_context import periodic_links


class ContextLimit(ValueError):
    """A local endpoint requested too many neighbouring atoms to certify safely."""


MAX_CONTEXT_ATOMS = 4096
ORIGIN = (0, 0, 0)


def _ports(mol):
    return [a for a in mol.GetAtoms() if not a.GetAtomicNum()]


def _anchor(stub):
    return stub.GetNeighbors()[0].GetIdx()


def _site(port):
    return 's' + str(port.GetAtomMapNum())


def junction_bond(unit):
    """The inter-copy edge joins the two port owners, without merging any atoms."""
    if unit is None or len(_ports(unit)) != 2 or any(p.GetDegree() != 1 for p in _ports(unit)):
        raise ValueError('Expected a repeat with two terminal ports')
    return '-'.join(p.GetNeighbors()[0].GetSymbol() for p in _ports(unit))


def _oriented(unit, left):
    """Save an outward-facing repeat with entry 1 and exit 2."""
    mol = Chem.Mol(unit)
    for port in _ports(mol):
        port.SetAtomMapNum(1 if port.GetIdx() == left else 2)
    return Chem.MolToSmiles(mol)


def _join(mol, pairs):
    """Zip paired stubs in place of their neighbours, preserving RDKit stereo parity."""
    for port in _ports(mol):
        port.SetAtomMapNum(0)
    for label, (i, j) in enumerate(pairs, 1):
        for idx in (i, j):
            mol.GetAtomWithIdx(idx).SetAtomMapNum(label)
    return zip_marked(mol)


def zip_marked(mol):
    """Zip paired dummy labels, translating E/Z neighbours through simultaneous joins."""
    # RDKit can retain stale stereo indices when both neighbours of a C=C
    # are replaced in one molzip. Recover the original frame by atom identity,
    # not by interpreting '/' flags from independently written fragments.
    frames = []
    for bond in mol.GetBonds():
        refs = tuple(bond.GetStereoAtoms())
        if len(refs) == 2 and bond.GetStereo():
            frames.append((bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(), refs, bond.GetStereo()))
    if frames:
        pairs = {}
        for a in mol.GetAtoms():
            a.SetIntProp('_zip_index', a.GetIdx())
            if not a.GetAtomicNum() and a.GetAtomMapNum():
                pairs.setdefault(a.GetAtomMapNum(), []).append(a)
        replaced = {p.GetIdx(): _anchor(q) for pair in pairs.values() if len(pair) == 2
                    for p, q in (pair, pair[::-1])}
        for bond in mol.GetBonds():
            if bond.GetBondDir() in (Chem.BondDir.ENDUPRIGHT, Chem.BondDir.ENDDOWNRIGHT):
                bond.SetBondDir(Chem.BondDir.NONE)
    result = Chem.molzip(mol)
    Chem.SanitizeMol(result)
    if frames:
        ids = {}
        for a in result.GetAtoms():
            ids[a.GetIntProp('_zip_index')] = a.GetIdx()
            a.ClearProp('_zip_index')
        for i, j, refs, stereo in frames:
            bond = result.GetBondBetweenAtoms(ids[i], ids[j])
            if bond.GetBeginAtomIdx() != ids[i]:
                refs = refs[::-1]
            bond.SetStereoAtoms(*(ids[replaced.get(x, x)] for x in refs))
            bond.SetStereo(stereo)
        Chem.SetDoubleBondNeighborDirections(result)
    return result


def _tile(smiles, count):
    unit = Chem.MolFromSmiles(smiles)
    if unit is None or len(Chem.GetMolFrags(unit)) != 1 or len(_ports(unit)) != 2:
        raise ValueError('A linear repeat is one connected SMILES with two continuation ports')
    start, end = sorted(_ports(unit), key=lambda a: a.GetAtomMapNum())
    if any(p.GetDegree() != 1 or p.GetBonds()[0].GetBondTypeAsDouble() != 1 for p in (start, end)):
        raise ValueError('Repeat ports must have one single bond')
    size = unit.GetNumAtoms()
    chain = Chem.RWMol()
    for _ in range(count):
        chain.InsertMol(unit)
    joins = [((i - 1) * size + end.GetIdx(), i * size + start.GetIdx()) for i in range(1, count)]
    # _next_unit indexes the core by period and expects the outer ports last.
    chain.GetAtomWithIdx(start.GetIdx()).SetBoolProp('head', True)
    mol = _join(chain, joins)
    real = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum()]
    ports = sorted(_ports(mol), key=lambda a: not a.HasProp('head'))
    return Chem.RenumberAtoms(mol, real + [p.GetIdx() for p in ports])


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


def _electronic_site(atom):
    return atom.GetFormalCharge() or atom.GetNumRadicalElectrons()


def _state(atom, local):
    if local:
        return (atom.GetDegree(),)
    return (atom.GetDegree(), atom.GetTotalNumHs(), atom.GetFormalCharge(), atom.GetNumRadicalElectrons())


def _local_backbone(query):
    """Keep the cuts and side groups exact, allowing bond order changes strictly inside a local window."""
    graph = Chem.RWMol(query)
    path = Chem.GetShortestPath(query, *(p.GetIdx() for p in _ports(query)))[2:-2]
    for i, j in zip(path, path[1:]):
        bond = query.GetBondBetweenAtoms(i, j)
        if not bond.IsInRing() and not bond.GetStereo() and bond.GetBondTypeAsDouble() in (1, 2, 3):
            graph.ReplaceBond(bond.GetIdx(), Chem.BondFromSmarts('-,=,#'))
    return graph


def _spine(window):
    """Locate candidate cuts by the path between the ports, without copying pendant groups."""
    path = Chem.GetShortestPath(window, *(p.GetIdx() for p in _ports(window)))
    edges = [window.GetBondBetweenAtoms(i, j).GetIdx() for i, j in zip(path, path[1:])]
    index = {}
    query = Chem.RWMol(Chem.PathToSubmol(window, edges, atomMap=index))
    for i in path:
        a = window.GetAtomWithIdx(i)
        if a.GetAtomicNum():
            ring = 'R' if a.IsInRing() else '!R'
            query.ReplaceAtom(index[i], Chem.AtomFromSmarts(f'[#{a.GetAtomicNum()};{ring}]'))
    return _local_backbone(query), [index[path[0]], index[path[-1]]]


def _contains_parent(window, chain, cuts):
    """Require the full parent between those cuts, including rings and original substituents."""
    bonds = [chain.GetBondBetweenAtoms(i, j).GetIdx() for i, j in cuts]
    split = Chem.FragmentOnBonds(chain, bonds, dummyLabels=[(1, 1), (2, 2)])
    labelled = Chem.Mol(window)
    for n, p in enumerate(_ports(labelled), 1):
        p.SetIsotope(n)
    for part in Chem.GetMolFrags(split, asMols=True):
        if sorted(p.GetIsotope() for p in _ports(part)) == [1, 2]:
            return labelled.HasSubstructMatch(_local_backbone(part), useChirality=True)
    return False


def _terminal_tail(window, unit, flank=None):
    """Align one complete period at a cut. Only the exposed side will be copied."""
    # The exposed edge can be out of phase with the written repeat. Inspect
    # equivalent cuts of one parent period, never the unknown terminal cap.
    width = unit.GetNumAtoms() - 2
    chain = _tile(Chem.MolToSmiles(unit), 5)
    port = _ports(window)[0]
    if flank:
        # Match this port and the inner end of its backbone, never a side
        # branch or the other port. Isotopes are local labels on a copy.
        window = Chem.Mol(window)
        port = window.GetAtomWithIdx(flank[0])
        port.SetIsotope(1)
        window.GetAtomWithIdx(flank[-1]).SetIsotope(2)
    owner = window.GetAtomWithIdx(_anchor(port))
    choices = set()
    for i in range(2 * width, 3 * width):
        atom = chain.GetAtomWithIdx(i)
        if atom.GetAtomicNum() != owner.GetAtomicNum() or atom.IsInRing() != owner.IsInRing():
            continue
        for bond in atom.GetBonds():
            if bond.IsInRing() or bond.GetBondTypeAsDouble() != 1:
                continue
            j = bond.GetOtherAtomIdx(i)
            inward = _next_unit(chain, j, i, width)
            if inward:
                probe = Chem.RWMol(Chem.MolFromSmiles(inward))
                near, far = sorted(_ports(probe), key=_site)
                if flank:
                    near.SetIsotope(1)
                    far.GetNeighbors()[0].SetIsotope(2)
                if far.GetNeighbors()[0].GetChiralTag() or any(
                        far.GetIdx() in b.GetStereoAtoms() for b in probe.GetBonds()):
                    probe.ReplaceAtom(far.GetIdx(), Chem.AtomFromSmarts('*'))
                else:
                    probe.RemoveAtom(far.GetIdx())
                if window.HasSubstructMatch(probe, useChirality=True):
                    choices.add(_next_unit(chain, i, j, width))
    if len(choices) != 1 or None in choices:
        raise ValueError('Each open cut needs a unique matching parent period')
    return choices.pop()


def _align(window, repeat, entry=None, *, declared=False):
    """Match only the input structure, never the requested product or a reaction rule."""
    unit = Chem.MolFromSmiles(repeat)
    if (not unit or len(Chem.GetMolFrags(unit)) != 1 or len(_ports(unit)) != 2
            or unit.GetNumAtoms() < 3 or any(p.GetDegree() != 1 or p.GetBonds()[0].GetBondTypeAsDouble() != 1
                                               for p in _ports(unit))):
        raise ValueError('Expected one linear repeat with two ports')
    for a in unit.GetAtoms():
        if a.GetAtomicNum():
            a.SetAtomMapNum(0)
    if declared and len(_ports(window)) == 1:
        return (_terminal_tail(window, unit),)
    repeat = Chem.MolToSmiles(unit, canonical=False)
    width = unit.GetNumAtoms() - 2
    # Only an explicit parent can differ from the active window. Inference and
    # later user-supplied expansions still have to match the whole segment.
    if declared:
        span = len(Chem.GetShortestPath(unit, *(p.GetIdx() for p in _ports(unit)))) - 2
        spine = Chem.GetShortestPath(window, *(p.GetIdx() for p in _ports(window)))
        # Two disjoint periods can determine their own continuations across
        # a nonperiodic insert. Reactive cuts still need the joint alignment.
        if len(spine) - 2 > 2 * span and not any(
                _electronic_site(window.GetAtomWithIdx(i)) for i in (spine[1], spine[-2])):
            return tuple(_terminal_tail(window, unit, side[:span + 1])
                         for side in (spine, spine[::-1]))
        query, port_ids = _spine(window)
        count = query.GetNumAtoms() // span
    else:
        query = Chem.RWMol(window)
        port_ids = [p.GetIdx() for p in _ports(window)]
        count = window.GetNumAtoms() // width
    chain = _tile(repeat, count + 5)
    for i in port_ids:
        query.ReplaceAtom(i, Chem.AtomFromSmarts('*'))
    ports = [query.GetAtomWithIdx(i) for i in port_ids]
    # The specified reference supplies the *neighbours*, not the state of the
    # active site. Match its element and heavy-atom skeleton. Expansion itself
    # must still reproduce the declared electronic state exactly.
    local = {a.GetIdx() for a in window.GetAtoms() if not declared and entry is None and _electronic_site(a)}
    for i in local:
        query.ReplaceAtom(i, Chem.AtomFromSmarts(f'[#{window.GetAtomWithIdx(i).GetAtomicNum()}]'))
    choices = set()
    # A short symmetric fragment can have more than one possible continuation.
    seen = set()
    limit = max(MAX_CONTEXT_ATOMS, 2 * chain.GetNumBonds())
    matches = chain.GetSubstructMatches(query, uniquify=False, useChirality=True, maxMatches=limit + 1)
    if len(matches) > limit:
        raise ValueError('Too many repeat alignments to certify a unique continuation')
    for match in matches:
        if entry is not None and match[entry] != chain.GetNumAtoms() - 2:
            continue
        if entry is not None and any(chain.GetAtomWithIdx(match[i]).GetChiralTag() and not a.GetChiralTag()
                                     for i, a in enumerate(window.GetAtoms()) if a.GetAtomicNum()):
            continue
        if not declared and any(
                _state(a, i in local) != _state(chain.GetAtomWithIdx(match[i]), i in local)
                for i, a in enumerate(window.GetAtoms()) if a.GetAtomicNum()):
            continue
        cuts = [(match[_anchor(p)], match[p.GetIdx()]) for p in ports if p.GetIdx() != entry]
        if any(j >= chain.GetNumAtoms() - 2 for _, j in cuts):
            continue
        phase = tuple((i % width, j - i) for i, j in cuts)
        if phase in seen:
            continue
        sides = []
        for inside, outside in cuts:
            side = _next_unit(chain, inside, outside, width)
            if not side:
                break
            sides.append(side)
        else:
            seen.add(phase)
            if declared and not _contains_parent(window, chain, cuts):
                continue
            choices.add(tuple(sides))
            if len(choices) > 1:
                raise ValueError('Ambiguous repeat phase. A longer input segment is needed.')
    if not choices:
        raise ValueError('Written chain and repeat do not have matching connectivity or stereochemistry')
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
    from .structure_definition import _parse_written_smiles
    for spec in declarations:
        index = int(spec['component']) - 1
        if not 0 <= index < len(pool.molecules):
            raise ValueError('Repeat component outside the input pool')
        mol = pool.molecules[index]
        sites = mol['open_sites']
        if not sites or any('boundary' in p for p in sites):
            raise ValueError('A repeat declaration needs a component with unassigned ports')
        cell = graph(mol, labelled=True, keep_hs='connections' in spec)
        ports = _ports(cell)
        key = str(len(pool.repeat_units) + 1)
        unit = dict(id=key, smiles=spec.get('smiles') or Chem.MolToSmiles(cell, canonical='connections' not in spec))
        parent = _parse_written_smiles(spec['smiles'], keep_hs=False) if 'smiles' in spec else cell
        if parent is None or len(Chem.GetMolFrags(parent)) != 1:
            raise ValueError('Expected one connected parent repeat SMILES')
        # Open ports do not contribute atoms or receive implicit caps.
        actual = Counter(a.GetSymbol() for a in Chem.AddHs(parent).GetAtoms() if a.GetAtomicNum())
        for element, count in spec.get('expected_counts', {}).items():
            if actual[element] != count:
                raise ValueError(f'Parent period contains {actual[element]} {element}, declared {count}')
        unit['element_counts'] = dict(sorted(actual.items()))
        if 'connections' in spec:
            if 'smiles' in spec:
                raise ValueError('A periodic network uses the written cell and its own port labels')
            _links(cell, spec['connections'])
            unit['connections'] = spec['connections']
            unit['cells'] = [list(ORIGIN)]
            for p in sites:
                p['cell'] = list(ORIGIN)
        else:
            if len(ports) == 1 and 'smiles' not in spec:
                raise ValueError('A terminal window needs the two-port parent repeat SMILES')
            if len(ports) > 2:
                raise ValueError('A network cell needs explicit reciprocal port connections')
            if 'smiles' not in spec and any(_electronic_site(a) for a in cell.GetAtoms()):
                raise ValueError('A charged or open-shell window needs an explicit reference repeat SMILES')
            # A window may include both sides of a shared linker. Check the
            # chosen parent cut, never the two ends of such a window.
            bond = junction_bond(parent)
            expected = spec.get('junction')
            if expected not in (bond, '-'.join(reversed(bond.split('-')))):
                raise ValueError(f'The repeat joins copies by {bond}, declared junction {expected}')
            unit['junction'] = bond
            tails = (_align(cell, spec['smiles'], declared=True) if 'smiles' in spec else
                     [_oriented(cell, p.GetIdx()) for p in reversed(ports)])
            unit['tails'] = {_site(p): tail for p, tail in zip(ports, tails)}
        for p in sites:
            p['boundary'] = key + ':' + p['site']
        pool.repeat_units.append(unit)


def _shift(position, delta):
    return tuple(a + b for a, b in zip(position, delta))


def _occupied(unit):
    # Stored networks from before explicit expansion only contain their seed cell.
    return {tuple(pos) for pos in unit.get('cells', [ORIGIN])}


def attach_unit(pool, mol_id, piece, mates, outward):
    """One real-pool transaction for either a periodic cell or a sampled residue."""
    attachments, joins, pending = [], [], []
    for port in piece['open_sites']:
        label = port['site']
        if label in outward:
            pending.append(port)
        else:
            owner, site = mates[label]
            attachments.append(dict(mol_id=owner, site=site['site'], atom=port['atom'],
                                    stereo_slot=port.get('stereo_slot')))
            joins.append(dict(site, mol_id=owner, port=label))
    problems, _, added = pool.expand(mol_id, attachments, piece['atoms'], bonds=piece['bonds'],
                                    new_open_sites=[dict(p, site=None) for p in pending])
    if problems:
        raise ValueError(problems[0]['message'])
    sites = {s['site']: s for s in pool._molecule(mol_id)['open_sites']}
    for local, port in zip(added['open_sites'], pending):
        sites[local].update(outward[port['site']])
    for join, link in zip(joins, attachments):
        if 'stereo_slot' in join:
            join['neighbour'] = added['atoms'][link['atom']]
    added['joins'] = joins
    return added


def expand_periodic(pool, mol_id, source, unit, segment=None, insert=None):
    """Reveal the same next unit used by the read-only endpoint view."""
    from .structure_definition import _parse_written_smiles, smiles_to_one_species
    label = source['boundary'].split(':')[1]
    if 'connections' not in unit:
        if insert is not None:
            raise ValueError('The oriented linear repeat already specifies its insertion port')
        piece, problems = smiles_to_one_species(unit['tails'][label])
        if problems:
            raise ValueError(problems[0]['message'])
        return attach_unit(pool, mol_id, piece, {'s1': (mol_id, source)},
                           {'s2': {'boundary': source['boundary']}})

    key = unit['id']
    cell = Chem.MolFromSmiles(unit['smiles'])
    links = _links(cell, unit['connections'])
    entry, delta = links[label]
    dest = _shift(source.get('cell', ORIGIN), delta)
    occupied = _occupied(unit)
    if dest in occupied:
        raise ValueError('This network cell has already been revealed')
    if segment is not None:
        supplied = _parse_written_smiles(segment, keep_hs=False)
        if not supplied or Chem.MolToSmiles(supplied) != Chem.MolToSmiles(cell):
            raise ValueError('The segment differs from the declared network cell and its labelled ports')
    if insert is not None and insert != entry:
        raise ValueError('The insertion port conflicts with the declared reciprocal port')

    # Read the pristine cell, even if the original atoms have reacted or separated.
    piece, problems = smiles_to_one_species(unit['smiles'])
    if problems:
        raise ValueError(problems[0]['message'])
    opened = {(tuple(s.get('cell', ORIGIN)), s['boundary']): (m['mol_id'], s)
              for m in pool.molecules for s in m['open_sites'] if 'boundary' in s}
    mates, outward = {}, {}
    for port in piece['open_sites']:
        label = port['site']
        other, shift = links[label]
        neighbour = _shift(dest, shift)
        if neighbour not in occupied:
            outward[label] = dict(boundary=key + ':' + label, cell=list(dest))
            continue
        mate = opened.get((neighbour, key + ':' + other))
        if not mate:
            raise ValueError('Missing reciprocal site on an existing network cell')
        mates[label] = mate
    if 'cells' not in unit:
        # Bring a pre-expansion archive forward only on a successful edit.
        unit['cells'] = [list(ORIGIN)]
        for mol in pool.molecules:
            for site in mol['open_sites']:
                if site.get('boundary', '').startswith(key + ':'):
                    site['cell'] = list(ORIGIN)
    added = attach_unit(pool, mol_id, piece, mates, outward)
    unit['cells'].append(list(dest))
    added.update(unit_id=key, cell=list(dest))
    return added


def advance(pool, source, unit, segment, insert, added):
    """Move the boundary of a declared linear chain."""
    label = source['boundary'].split(':')[1]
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


def _nearby(real, size, cell_at, links_at):
    """Read by bond radius. Position is a lattice coordinate or a fixed sample node."""
    from functools import lru_cache

    @lru_cache(None)
    def anchors(cell):
        return {_site(p): _anchor(p) for p in _ports(cell)}

    frontier = {(pos, i) for pos in real for i in anchors(cell_at(pos)).values()}
    seen = set(frontier)
    cells = set(real)
    count = 0
    for _ in range(max(1, size - 1)):
        following = set()
        for pos, i in frontier:
            cell = cell_at(pos)
            if pos not in real:
                following.update((pos, a.GetIdx()) for a in cell.GetAtomWithIdx(i).GetNeighbors()
                                 if a.GetAtomicNum())
            for port, (dest, entry) in links_at(pos).items():
                if dest in real or anchors(cell)[port] != i:
                    continue
                other = cell_at(dest)
                if dest not in cells:
                    count += other.GetNumAtoms()
                    if count > MAX_CONTEXT_ATOMS:
                        raise ContextLimit
                    cells.add(dest)
                following.add((dest, anchors(other)[entry]))
        frontier = following - seen
        if not frontier:
            break
        seen.update(frontier)
    for pos in sorted(cells - real):
        mates = {p: link for p, link in links_at(pos).items() if link[0] in cells}
        yield pos, cell_at(pos), mates


def _network(unit, size):
    cell = Chem.MolFromSmiles(unit['smiles'])
    links = _links(cell, unit['connections'])

    def at(pos):
        return {p: (_shift(pos, delta), q) for p, (q, delta) in links.items()}

    return _nearby(_occupied(unit), size, lambda pos: cell, at)


def _sample(sample, displayed, size):
    from .endpoints import graph
    from .structure_definition import smiles_to_one_species
    cells = []
    for t in sample['types']:
        piece, problems = smiles_to_one_species(t['smiles'])
        if problems:
            raise ValueError(problems[0]['message'])
        for i, atom in enumerate(piece['atoms']):
            atom['number'] = i
        cells.append(graph(piece, labelled=True))

    def cell_at(pos):
        return cells[sample['nodes'][pos[0]]['kind']]

    def links_at(pos):
        return {p: ((link[0],), link[1]) for p, link in sample['nodes'][pos[0]]['links'].items() if link}

    return _nearby({(n['id'],) for n in displayed}, size, cell_at, links_at)


def contextual(pool, units, size, sample=None, displayed=(), *, cover_repeat=False):
    """Read-only neighbours with stable negative IDs. No virtual atom enters the chemical pool."""
    if not units and not sample:
        return pool
    combined = Chem.RWMol()
    ports = {}
    for mol, chain in pool:
        if chain:
            base = combined.GetNumAtoms()
            combined.InsertMol(mol)
            for p in _ports(mol):
                if p.HasProp('boundary'):
                    key, label = p.GetProp('boundary').split(':')
                    pos = tuple(json.loads(p.GetProp('cell'))) if p.HasProp('cell') else ORIGIN
                    ports[key, pos, label] = base + p.GetIdx()
    joins = set()
    serial = 0
    groups = [(u['id'], _network(u, size) if 'connections' in u else _linear(u, size, cover_repeat))
              for u in units]
    if sample:
        groups.append(('sample', _sample(sample, displayed, size)))
    for key, copies in groups:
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
    combined = _join(combined, ((ports[a], ports[b]) for a, b in sorted(joins)))
    other = [(m, False) for m, chain in pool if not chain]
    return other + [(m, True) for m in Chem.GetMolFrags(combined, asMols=True)]


def _linear(unit, size, cover_repeat=False):
    for i, (label, tail) in enumerate(sorted(unit['tails'].items()), 1):
        mol = Chem.MolFromSmiles(tail)
        a, b = _ports(mol)
        span = len(Chem.GetShortestPath(mol, a.GetIdx(), b.GetIdx())) - 2
        count = max(1, (size - 1 + span - 1) // span)
        # A modified starting window may lack a motif spanning two pristine repeats.
        if cover_repeat:
            count += 1
        if count * (mol.GetNumAtoms() - 2) > MAX_CONTEXT_ATOMS:
            raise ContextLimit
        chain = _tile(tail, count)
        for n, p in enumerate(_ports(chain), 1):
            p.SetAtomMapNum(n)
        yield (i, 0, 0), chain, {'s1': (ORIGIN, label)}
