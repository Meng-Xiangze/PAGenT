"""Check structural endpoints against persistent pool atom numbers. No case catalog here."""
from collections import Counter
import json
import re
from copy import deepcopy
from rdkit import Chem


def _parse_smarts(pattern):
    # RDKit also accepts a molecule name after SMARTS. Never validate just a prefix.
    text = pattern.strip()
    return None if any(c.isspace() or c == '\0' for c in text) else Chem.MolFromSmarts(text)


def _query(pattern, *, merge_hs=True):
    if isinstance(pattern, dict):
        return _ring(pattern['path'], pattern['ring_size'])
    query = _parse_smarts(pattern)
    if query is None or not query.GetNumAtoms() or len(Chem.GetMolFrags(query)) != 1:
        raise ValueError(f'Invalid endpoint SMARTS {pattern}')
    # Stored graphs collapse ordinary bound hydrogens. Merge only unlabelled
    # query hydrogens too, preserving mapped cleavage sites and isotopes.
    if merge_hs and query.GetNumAtoms() > 1 and any(a.GetAtomicNum() == 1 for a in query.GetAtoms()):
        query = Chem.MergeQueryHs(query, mergeUnmappedOnly=True, mergeIsotopes=False)
    return query


def compile_pattern(pattern):
    """Compile 1-based local vertices once, before locking the ordinary SMARTS."""
    if not isinstance(pattern, dict) or 'atoms' not in pattern:
        return pattern
    q = Chem.RWMol()
    for token in pattern['atoms']:
        atom = Chem.AtomFromSmarts(token)
        if atom is None or '@' in token or '$' in token or any(c.isspace() for c in token):
            raise ValueError('Use one atom SMARTS per vertex. Use a SMARTS string for stereo or recursion.')
        q.AddAtom(atom)
    for edge in sorted(pattern['bonds']):
        match = re.fullmatch(r'([1-9]\d*)([-=#:~])([1-9]\d*)', edge)
        if not match:
            raise ValueError(f'Invalid edge {edge}')
        u, v = int(match[1])-1, int(match[3])-1
        if max(u, v) >= q.GetNumAtoms() or u == v or q.GetBondBetweenAtoms(u, v):
            raise ValueError(f'Unknown, repeated or self edge {edge}')
        index = q.AddBond(u, v, Chem.BondType.SINGLE)
        q.ReplaceBond(index-1, Chem.BondFromSmarts(match[2]))
    if len(Chem.GetMolFrags(q)) != 1:
        raise ValueError('Use one connected motif')
    return Chem.MolToSmarts(q)


def inspect_pattern(pattern):
    """Positions refer to the serialized query, including its branches."""
    text = compile_pattern(pattern)
    query = _query(text, merge_hs=False)
    _check_atom_counts(query)
    return dict(status='returned', pattern=text,
                atoms=[a.GetSmarts() for a in query.GetAtoms()],
                bonds=[[b.GetBeginAtomIdx()+1, b.GetSmarts(), b.GetEndAtomIdx()+1]
                       for b in query.GetBonds()])


def _ring(path, size):
    """Close a required path with unconstrained edges. All atoms must share this cycle."""
    q = _parse_smarts(path)
    if not q or not 1 <= q.GetNumAtoms() <= size or not 3 <= size <= 128:
        raise ValueError('Expected a nonempty path fitting the requested ring size (3–128)')
    n = q.GetNumAtoms()
    if q.GetNumBonds() != n - 1 or any(not q.GetBondBetweenAtoms(i, i + 1) for i in range(n - 1)):
        raise ValueError('The ring path must be contiguous, unbranched and unclosed')
    ring = Chem.RWMol(q)
    any_bond = Chem.BondFromSmarts('~')
    for i in range(n, size):
        ring.AddAtom(Chem.AtomFromSmarts('*'))
    for i in range(n - 1, size):
        idx = ring.AddBond(i, (i + 1) % size)
        ring.ReplaceBond(idx - 1, any_bond)
    Chem.FastFindRings(ring)
    return ring.GetMol()


def _mapped_edges(query):
    # A map marks the ends of candidate bonds, not a pool atom number.
    edges = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in query.GetBonds()
             if b.GetBeginAtom().GetAtomMapNum() and b.GetEndAtom().GetAtomMapNum()]
    if not edges:
        raise ValueError('A cleavage pattern must mark two adjacent atoms with atom maps')
    return edges


def _check_atom_counts(query):
    """Reject a provably inconsistent lower bound before committing an endpoint.

    Products collapse bound hydrogens. In simple RDKit conjuncts D counts drawn
    neighbours and X also counts H. Never interpret alternatives as simultaneous.
    """
    for atom in query.GetAtoms():
        text = atom.GetSmarts()
        if not 3 <= atom.GetAtomicNum() <= 10 or any(c in text for c in ',!$;{}'):
            continue
        if any(n.GetAtomicNum() == 1 for n in atom.GetNeighbors()):
            continue
        terms = {k:int(v) for k,v in re.findall(r'&([DHX])(\d+)\b', text)}
        degree = max(atom.GetDegree(), terms.get('D', 0))
        connections = degree + terms.get('H', 0)
        pi = sum({'=':1, '#':2}.get(b.GetSmarts(), 0) for b in atom.GetBonds())
        if degree > terms.get('D', degree) or connections > terms.get('X', connections):
            raise ValueError(f'{text} contradicts the neighbours and hydrogens required by the query')
        minimum = max(connections, terms.get('X', 0)) + pi
        if minimum > 4:
            raise ValueError(f'{text} requires bond order sum >= {minimum}, beyond the octet. '
                             'D counts explicit neighbours, X includes hydrogens.')


def validate(target):
    from .structure_definition import _parse_written_smiles
    for key in ('chain', 'formed', 'cleaved'):
        for pattern in target.get(key, []):
            query = _query(pattern)
            _check_atom_counts(query)
            if isinstance(pattern, dict):
                for source in pattern['from_groups']:
                    _query(source)
            if key == 'cleaved':
                _mapped_edges(query)
    for text in [*target.get('free', []), *target.get('present', [])]:
        mol = _parse_written_smiles(text, keep_hs=False)
        if mol is None or not mol.GetNumAtoms() or len(Chem.GetMolFrags(mol)) != 1 or any(
                a.GetAtomicNum() == 0 for a in mol.GetAtoms()):
            raise ValueError(f'Expected one complete molecule, got {text}')


def _odd(order):
    return sum(x > y for i, x in enumerate(order) for y in order[i+1:]) % 2


def graph(molecule, *, labelled=False, keep_hs=False):
    """Restore H counts and chain continuation markers before reading functional groups."""
    from pagent_engine.material_pool import double_frames
    m = Chem.RWMol()
    ids, slots = {}, {}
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
        stub = Chem.Atom(0)
        if 'stereo_slot' in site:
            stub.SetIntProp('stereo_slot', site['stereo_slot'])
            slots[site['atom'], site['stereo_slot']] = m.GetNumAtoms()
        if labelled:
            stub.SetAtomMapNum(int(site['site'][1:]))
        if 'sample_port' in site:
            stub.SetProp('boundary', 'sample:' + site['sample_port'])
            stub.SetProp('cell', json.dumps([site['node']]))
        if 'boundary' in site:
            stub.SetProp('boundary', site['boundary'])
        if 'cell' in site:
            stub.SetProp('cell', json.dumps(site['cell']))
        m.AddBond(ids[site['atom']], m.AddAtom(stub), Chem.BondType.SINGLE)
    for atom in molecule['atoms']:
        if 'tetrahedral' in atom:
            center = m.GetAtomWithIdx(ids[atom['number']])
            refs = atom['tetrahedral']
            order = [refs.index(n.GetIntProp('number' if n.GetAtomicNum() else 'stereo_slot'))
                     for n in center.GetNeighbors()]
            if len(order) != len(refs):
                raise ValueError('Incomplete tetrahedral ligand frame')
            center.SetChiralTag(Chem.ChiralType.CHI_TETRAHEDRAL_CCW)
            if _odd(order):
                center.InvertChirality()
    Chem.SanitizeMol(m)
    for i, j, a, b, same in double_frames(molecule):
        bond = m.GetBondBetweenAtoms(ids[i], ids[j])
        refs = [ids[a] if a > 0 else slots[i, a], ids[b] if b > 0 else slots[j, b]]
        if bond.GetBeginAtomIdx() != ids[i]:
            refs.reverse()
        bond.SetStereoAtoms(*refs)
        bond.SetStereo(Chem.BondStereo.STEREOCIS if same else Chem.BondStereo.STEREOTRANS)
    Chem.SetDoubleBondNeighborDirections(m)
    Chem.AssignStereochemistry(m, cleanIt=True, force=True)
    return m.GetMol() if keep_hs else Chem.RemoveHs(m)


def _indices(mol, query, *, unique=True):
    # RDKit silently returns a prefix by default. Partial sets cannot establish a net change.
    from .continuations import ContextLimit, MAX_CONTEXT_ATOMS
    # Allow at least one match per oriented bond, even on long explicit chains.
    limit = max(MAX_CONTEXT_ATOMS, 2 * mol.GetNumBonds())
    matches = mol.GetSubstructMatches(query, uniquify=unique, useChirality=True, maxMatches=limit + 1)
    if len(matches) > limit:
        raise ContextLimit
    return matches


def _matches(mol, query, *, unique=True):
    for match in _indices(mol, query, unique=unique):
        atoms = [mol.GetAtomWithIdx(i) for i in match]
        # A chain continuation marker cannot satisfy a wildcard in a goal.
        if all(a.GetAtomicNum() for a in atoms):
            yield tuple(a.GetIntProp('number') for a in atoms)


def input_cleavages(pool, patterns, sample=None):
    """Locate one original motif per clause. Only the final check counts distinct lost bonds."""
    from .continuations import ContextLimit, contextual
    # Stop at the first embedding with no port stubs, including for wildcard queries.
    params = Chem.SubstructMatchParameters()
    params.useChirality = True
    params.setExtraFinalCheck(lambda mol, ids: all(mol.GetAtomWithIdx(j).GetAtomicNum() for j in ids))

    def found(view, query, with_h):
        # A carbon H may receive its pool number only when it moves. Never assign one here.
        return any(mol.HasSubstructMatch(query, params)
                   or (with_h and Chem.AddHs(mol).HasSubstructMatch(query, params))
                   for mol, _ in view)

    units = pool.get('repeat_units', [])
    nodes = pool.get('sample', {}).get('nodes', [])
    sites = [p for m in pool['molecules'] for p in m.get('open_sites', [])]
    # Unspecified segments and distant residues of a heterogeneous sample are unknown.
    incomplete = any('boundary' not in p for p in sites)
    bases, views = {}, {}
    missing, unresolved = [], []
    for i, pattern in enumerate(patterns, 1):
        query = _query(pattern)
        with_h = any(a.GetAtomicNum() == 1 for a in query.GetAtoms())
        size = query.GetNumAtoms()
        if with_h not in bases:
            bases[with_h] = [(graph(m, keep_hs=with_h), bool(m.get('open_sites'))) for m in pool['molecules']]
        base = bases[with_h]
        if found(base, query, with_h):
            continue
        if units or sample:
            if (size, with_h) not in views:
                try:
                    views[size, with_h] = contextual(base, units, size, sample, nodes, cover_repeat=True)
                except ContextLimit:
                    unresolved.append(i)
                    continue
            if found(views[size, with_h], query, with_h):
                continue
        # A ring in a network or a recursive constraint can extend beyond the
        # motif. Explicit degree can depend on how many H atoms acquire IDs.
        tests = ''.join(x.DescribeQuery() for x in (*query.GetAtoms(), *query.GetBonds()))
        if (incomplete or (sites and 'RecursiveStructure' in tests)
                or ('Ring' in tests and any('connections' in u for u in units))
                or (with_h and 'AtomExplicitDegree' in tests)):
            unresolved.append(i)
        else:
            missing.append(i)
    return missing, unresolved


def same_requirements(draft, target, quotes):
    """A rejected input opens only its unmatched patterns, never their count or source."""
    if not target or quotes != draft['quotes']:
        return False
    candidate = deepcopy(target)
    for i in draft['missing']:
        if i > len(candidate.get('cleaved', [])):
            return False
        candidate['cleaved'][i-1] = draft['target']['cleaved'][i-1]
    return candidate == draft['target']


def recheck_inputs(state):
    """Include later supplies and revealed neighbours, excluding every reaction edit."""
    pool = state['material_pool']
    if any(op['kind'] == 'step' for op in state['exploration_log']):
        original = _inputs(state)
        _number_moved_h(original, pool['molecules'])
        pool = dict(pool, molecules=original)
    missing, pending = input_cleavages(pool, state['endpoint']['cleaved'], state.get('material_sample'))
    return dict(missing=missing, unresolved=pending)


def hits(pool, pattern, chain):
    query = _query(pattern)
    return {tuple(sorted(match)) for mol, open_sites in pool if open_sites or not chain
            for match in _matches(mol, query)}


def _with_origins(matches, original, sources):
    """Each requested reactant group contributes to the very same product match."""
    for source in sources:
        ids = {n for group in hits(original, source, False) for n in group if n > 0}
        matches = {m for m in matches if not ids.isdisjoint(m)}
    return matches


def _cleavage(before, products, query, claimed):
    """The surrounding group may cross a boundary. Both ends of the lost bond must be real."""
    edges = _mapped_edges(query)
    atoms = {a['number'] for m in products for a in m['atoms']}
    bonds = {frozenset(b['atoms']) for m in products for b in m['bonds']}

    def broken(mapping):
        for i, j in edges:
            if i in mapping and j in mapping:
                pair = tuple(sorted((mapping[i], mapping[j])))
                if atoms.issuperset(pair) and frozenset(pair) not in bonds:
                    yield pair

    # Keep alternative real witnesses: symmetry or multiple cuts can put the
    # first embedding on a different branch from the requested product.
    options = {}
    for mol, _ in before:
        for match in _matches(mol, query, unique=False):
            for pair in broken(dict(enumerate(match))):
                options[pair] = options.get(pair, False) or min(match) > 0
    for pair in sorted(options, key=lambda p: not options[p]):
        if pair not in claimed:
            return ('local' if options[pair] else 'across_units'), list(pair), options
    if any(pair not in claimed for ids, match in _partial_hits(before, query)
           for pair in broken(dict(zip(ids, match)))):
        return 'unresolved', None, {}
    return 'missing', None, {}


def _inputs(state):
    """Include later supplies and revealed chain segments without copying reaction products."""
    from pagent_engine.material_pool import fill_port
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
        # Copy only revealed atoms and their edges into the pre-reaction graph.
        # All joined ports of a network belong to one original input even when
        # the current reaction has split them across several fragments.
        ids = set(added['atoms'])
        edges = [b for b in source['bonds'] if ids.intersection(b['atoms'])]
        joins = added.get('joins')
        if not joins:
            anchor, = {n for b in edges for n in b['atoms'] if n not in ids}
            joins = [dict(atom=anchor, boundary=added.get('boundary'))]
        parent = next(m for m in original if any(s['atom'] == joins[0]['atom'] for s in m.get('open_sites', [])))
        for join in joins:
            site = next(s for s in parent['open_sites'] if s['atom'] == join['atom']
                        and s.get('boundary') == join.get('boundary')
                        and s.get('sample_port') == join.get('sample_port'))
            if 'stereo_slot' in site:
                atom = next(a for a in parent['atoms'] if a['number'] == site['atom'])
                other = join.get('neighbour') or next(n for b in edges if site['atom'] in b['atoms']
                                                      for n in b['atoms'] if n in ids)
                fill_port(atom, site['stereo_slot'], other)
            parent['open_sites'].remove(site)
        parent['open_sites'].extend(s for s in source['open_sites'] if s['atom'] in ids)
        parent['atoms'].extend(deepcopy(a) for a in source['atoms'] if a['number'] in ids)
        parent['bonds'].extend(edges)
    return original


def _partial_hits(pool, query):
    """A new visible part of a goal ends at an unresolved port. Never count this as a match."""
    found = set()
    if not any(sites and any(not a.GetAtomicNum() for a in mol.GetAtoms()) for mol, sites in pool):
        return found
    single = Chem.MolFromSmiles('CC').GetBondWithIdx(0)
    for bond in query.GetBonds():
        if bond.IsInRing() or not bond.Match(single):
            continue
        cut = Chem.RWMol(query)
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        cut.RemoveBond(i, j)
        mapping = []
        parts = Chem.GetMolFrags(cut, asMols=True, sanitizeFrags=False, fragsMolAtomMapping=mapping)
        for part, ids in zip(parts, mapping):
            end = i if i in ids else j
            if end not in ids:
                continue
            # The visible end must actually be bonded to the open marker.
            probe = Chem.RWMol(part)
            probe.AddBond(ids.index(end), probe.AddAtom(Chem.AtomFromSmarts('[#0]')), Chem.BondType.SINGLE)
            for mol, sites in pool:
                if not sites:
                    continue
                for match in _indices(mol, probe):
                    atoms = [mol.GetAtomWithIdx(k) for k in match[:-1]]
                    if all(a.GetAtomicNum() for a in atoms):
                        numbers = tuple(a.GetIntProp('number') for a in atoms)
                        if any(n > 0 for n in numbers):
                            found.add((tuple(ids), numbers))
    return found


def _number_moved_h(original, products):
    """In the query copy only, give a displaced carbon H its eventual pool ID."""
    indexed = {a['number']: (m, a) for m in original for a in m['atoms']}
    for mol in products:
        for n, origin in mol.get('atom_origin', {}).items():
            if 'hydrogen_on' not in origin or int(n) in indexed:
                continue
            group, atom = indexed[origin['hydrogen_on']]
            if not atom['hydrogen']:
                raise ValueError('Hydrogen origin is inconsistent with the starting pool')
            atom['hydrogen'] -= 1
            if 'tetrahedral' in atom:
                atom['tetrahedral'].append(int(n))
            group['atoms'].append(dict(number=int(n), element='H'))
            group['bonds'].append(dict(atoms=[atom['number'], int(n)], order=1))


def _views(original, products, displayed, *, keep_hs=False):
    """A fully revealed ring has no stubs. Track its actual inter-residue bonds."""
    owner = {n: unit['id'] for unit in displayed for n in unit['atoms']}
    links = {frozenset((a, b)) for mol in original for bond in mol['bonds']
             for a, b in [bond['atoms']] if a in owner and b in owner and owner[a] != owner[b]}

    def on_chain(mol):
        return bool(mol.get('open_sites')) or any(frozenset(b['atoms']) in links for b in mol['bonds'])

    if keep_hs:
        _number_moved_h(original, products)
    return [[(graph(m, keep_hs=keep_hs), on_chain(m)) for m in group] for group in (original, products)]


def _quoted_chain(quote, pattern):
    """Read one fully written neutral fragment. Never infer a product from the pool."""
    # Both cuts and every hydrogen must be explicit. No abbreviations, ring
    # digits, unspecified valence, mixtures or choice between multiple formulae.
    text = quote.translate(str.maketrans('–—−₀₁₂₃₄', '---01234'))
    parts = re.findall(r'(?<![A-Za-z0-9)])-([A-Z][A-Za-z0-9()=#-]*)-(?![A-Za-z0-9(])', text)
    atom = r'((?!H(?![a-z]))[A-Z][a-z]?)(H[1-4]?)?'
    if len(parts) != 1 or not re.fullmatch(r'(?:' + atom + r'|[()=#-])+', parts[0]):
        raise ValueError('Expected one complete chain fragment between two explicit cuts')
    literal = re.sub(atom, r'[\1\2]', parts[0])
    mol = Chem.MolFromSmiles('*' + literal + '*')
    if not mol or mol.GetNumAtoms() < 3 or any(a.GetNumRadicalElectrons() for a in mol.GetAtoms()):
        raise ValueError('Incomplete valence in the quoted chain')
    # Only ordinary neutral motifs can be transcribed this way. No loss of
    # charge, ring, stereochemical, wildcard or logical SMARTS constraints.
    if not re.fullmatch(r'(?:[A-Z][a-z]?|\[[A-Z][a-z]?(?:H[0-4]?)?\]|[()=#-])+', pattern):
        raise ValueError('The original motif has additional constraints')
    old = _query(pattern)
    if {a.GetAtomicNum() for a in old.GetAtoms()} != {a.GetAtomicNum() for a in mol.GetAtoms() if a.GetAtomicNum()}:
        raise ValueError('Different elements in the original motif')
    return re.sub(r'\[([A-Z][a-z]?)(H[1-4]?)?\]',
                  lambda m: '[' + m[1] + ';' + (m[2] or 'H0') + ';+0]', literal)


def refine(target, changes, source, missing, quotes=None):
    """Resolve edits against the original clauses, then edit only a private copy."""
    result = deepcopy(target)
    edits = changes if isinstance(changes, list) else [changes]
    seen = set()
    for change in edits:
        field, pattern, quote = change['field'], change['pattern'], change['quote'].strip()
        if (not quote or quote not in source or field not in ('chain', 'formed')
                or f'{field} {pattern}' not in missing):
            raise ValueError('Expected a quoted requirement and an unmet motif of this path')
        bound = (quotes or {}).get(field, [])
        indices = [i for i, p in enumerate(target.get(field, [])) if p == pattern
                   and change.get('index', i+1) == i+1]
        if not indices:
            raise ValueError('Pattern does not match the original requirement at this index')
        for i in indices:
            group = bound[i] if i < len(bound) else ''
            clauses = [s.strip() for s in (group if isinstance(group, list) else [group])]
            if not any(quote in s or s in quote for s in clauses):
                raise ValueError('Quote does not match this requirement. Specify the field index.')
            literal = change['property'] == 'quoted_chain'
            key = (field, i, change.get('atom'), change['property'])
            if key in seen or any(k[:2] == key[:2] and (literal or k[3] == 'quoted_chain') for k in seen):
                raise ValueError('Conflicting edits on one requirement')
            seen.add(key)
            if literal:
                if field != 'chain' or quote not in clauses:
                    raise ValueError('Expected the exact original clause for this chain motif')
                result[field][i] = _quoted_chain(quote, pattern)
            else:
                result[field][i] = _constrain(result[field][i], change)
    return result


def _constrain(pattern, change):
    from rdkit.Chem import rdqueries
    query = _query(pattern, merge_hs=False)
    i = change['atom'] - 1
    if not 0 <= i < query.GetNumAtoms() or not query.GetAtomWithIdx(i).GetAtomicNum():
        raise ValueError('Expected the position of an element in the original SMARTS')
    if change['property'] == 'hydrogens' and change['value'] < 0:
        raise ValueError('Expected a nonnegative hydrogen count')
    predicate = {'hydrogens': rdqueries.HCountEqualsQueryAtom,
                 'charge': rdqueries.FormalChargeEqualsQueryAtom}[change['property']]
    query.GetAtomWithIdx(i).ExpandQuery(predicate(change['value']))
    return Chem.MolToSmarts(query)


def _species(mol):
    """Canonical pool graph without a recursive SMILES traversal of a long chain."""
    ranks = Chem.CanonicalRankAtoms(mol)
    atoms = sorted((ranks[a.GetIdx()], a.GetAtomicNum(), a.GetFormalCharge(), a.GetNumRadicalElectrons(),
                    a.GetTotalNumHs(), a.GetIsAromatic()) for a in mol.GetAtoms())
    bonds = sorted((*sorted((ranks[b.GetBeginAtomIdx()], ranks[b.GetEndAtomIdx()])), b.GetBondType(), b.GetStereo())
                   for b in mol.GetBonds())
    # Express handedness in canonical neighbour order, independent of pool IDs.
    frames = sorted((ranks[a.GetIdx()], int(a.GetChiralTag() == Chem.ChiralType.CHI_TETRAHEDRAL_CW)
                     ^ _odd([ranks[n.GetIdx()] for n in a.GetNeighbors()]))
                    for a in mol.GetAtoms() if a.GetChiralTag())
    return tuple(atoms), tuple(bonds), tuple(frames)


def assess(state, target, *, witnesses=None):
    """Keep material balance and bond identity in the real pool. Extend only the local view."""
    from .continuations import ContextLimit, contextual
    validate(target)
    original = _inputs(state)
    products = state['material_pool']['molecules']
    units = state['material_pool'].get('repeat_units', [])
    sample = state.get('material_sample')
    displayed = state['material_pool'].get('sample', {}).get('nodes', [])
    before, after = _views(original, products, displayed)
    pools = {False: (before, after)}
    views = {}
    failures, unknown, across, limited = [], [], [], []
    checks = []
    # Repeated requirements of one type need distinct occurrences. Different
    # properties may describe the same atoms (e.g. location and bond change).
    claims = {}
    for key in ('cleaved', 'formed', 'chain'):
        for index, pattern in enumerate(target.get(key, []), 1):
            row = dict(field=key, index=index, matched=False)
            checks.append(row)
            used = claims.setdefault((key, json.dumps(pattern, sort_keys=True)), set())
            sources = pattern['from_groups'] if isinstance(pattern, dict) else []
            label = (f"{key} ring({pattern['ring_size']}) {pattern['path']}"
                     if isinstance(pattern, dict) else f'{key} {pattern}')
            if sources:
                label += ' from ' + ', '.join(sources)
            query = _query(pattern)
            size = max([query.GetNumAtoms()] + [_query(src).GetNumAtoms() for src in sources])
            try:
                # An explicit H that survives _query needs its original pool ID.
                # Keep ordinary SMARTS degree tests and species counts H-collapsed.
                with_h = any(a.GetAtomicNum() == 1 for a in query.GetAtoms())
                if with_h not in pools:
                    pools[with_h] = _views(original, products, displayed, keep_hs=True)
                if (size, with_h) not in views:
                    views[size, with_h] = tuple(contextual(side, units, size, sample, displayed)
                                                for side in pools[with_h])
                prior, final = views[size, with_h]
                if key == 'cleaved':
                    result, pair, options = _cleavage(prior, products, query, used)
                    if pair:
                        used.add(tuple(pair))
                        if witnesses is not None:
                            witnesses['cuts'].append((row, pattern, options, label))
                        row.update(matched=True, broken_bond=pair, across_units=result == 'across_units')
                    if result != 'local':
                        {'missing': failures, 'unresolved': unknown, 'across_units': across}[result].append(label)
                    continue
                chain = key == 'chain'
                delta = hits(final, pattern, chain) - hits(prior, pattern, chain)
                delta = _with_origins(delta, prior, sources)
                # One deterministic witness. Virtual neighbours have no pool atom ID.
                witness = min((m for m in delta if max(m) > 0 and m not in used), key=lambda m: (min(m) <= 0, m), default=None)
                if witness:
                    used.add(witness)
                    if witnesses is not None:
                        witnesses['products'].update(n for match in delta for n in match if n > 0)
                    row.update(matched=True, atoms=[n for n in witness if n > 0])
                    if min(witness) <= 0:
                        row['across_units'] = True
                        across.append(label)
                elif _partial_hits(final, query) - _partial_hits(prior, query):
                    unknown.append(label)
                else:
                    failures.append(label)
            except ContextLimit:
                limited.append(label)
                unknown.append(label)
    species = {key: [Chem.MolFromSmiles(text) for text in target.get(key, [])]
               for key in ('free', 'present')}
    if any(species.values()):
        sizes = {m.GetNumAtoms() for group in species.values() for m in group}
        def instances(pool):
            found = {}
            for m, _ in pool:
                if m.GetNumAtoms() in sizes:
                    ids = tuple(sorted(a.GetIntProp('number') for a in m.GetAtoms() if a.HasProp('number')))
                    found.setdefault(Chem.MolToSmiles(m), set()).add(ids)
            return found
        initial, final = instances(before), instances(after)
        for key, group in species.items():
            needed = Counter()
            for index, name in enumerate(map(Chem.MolToSmiles, group), 1):
                prior, current = initial.get(name, set()), final.get(name, set())
                start, end = len(prior), len(current)
                needed[name] += 1
                ok = end - (start if key == 'free' else 0) >= needed[name]
                checks.append(dict(field=key, index=index, matched=ok, species=name, before=start, after=end))
                if ok and key == 'free':
                    new = sorted(current - prior)
                    checks[-1]['atoms'] = list(new[needed[name]-1])
                    if witnesses is not None:
                        witnesses['products'].update(n for ids in new for n in ids)
                if not ok:
                    failures.append(('net release ' if key == 'free' else 'present ') + name)
    if target.get('same'):
        initial, final = (Counter((_species(m), raw.get('electronic_state'))
                                  for (m, _), raw in zip(pool, records, strict=True))
                          for pool, records in ((before, original), (after, products)))
        checks.append(dict(field='same', index=1, matched=initial == final,
                           before=initial.total(), after=final.total()))
        if initial != final:
            failures.append('initial species restored')
    result = {'missing': failures, 'unresolved': unknown, 'across_units': across, 'checks': checks}
    if limited:
        result['limited'] = limited
    return result


def missing(state, target):
    check = assess(state, target)
    return check['missing'] + check['unresolved']
