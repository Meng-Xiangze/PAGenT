"""Double hydrogen shift through one six-atom cycle.

Exactly two explicit hydrogens move. After those two new H–acceptor contacts
are added to the covalent graph, the step is kept only when some simple cycle
has exactly six atoms and contains both migrating hydrogens. Other paths, side
chains and rings the molecule already has are ignored. Five-, seven- and
eight-atom cycles are not this step. At most two connected components may lie
on the cycle, so there is at most one partner molecule. The partner may be
regenerated or consumed. The product must still pass the caller's valence
check, including at most two formal radical centres on one connected species.
Closed-shell reactants and an unchanged partner skeleton are not required.

An H–H bond is formed only for a 1,4-cyclohexadiene in a six-membered ring,
the same substrate limit as the named H2-loss rule. An acyclic fragment is
not emitted as H2 loss. Two carbon donors are that H–H case only. A carbon
acceptor must already be an end of a nonaromatic pi bond. Aromatic carbons
are not acceptors.

This is a graph heuristic. Barriers are not copied from the model studies.
"""

from collections import deque

FAMILY = 'double hydrogen shift'
RULE_ID = 'concerted.double_hydrogen_shift'

_ACCEPTORS = {'O', 'S', 'N', 'C', 'F', 'Cl', 'Br', 'I'}

_EVIDENCE = {
    'grade': 'model_quantum_chemistry',
    'doi': [
        '10.1002/(SICI)1521-3773(20000303)39:5<891::AID-ANIE891>3.0.CO;2-E',
        '10.1002/1521-3765(20020104)8:1<66::AID-CHEM66>3.0.CO;2-F',
        '10.1007/s10965-023-03439-6',
        '10.1021/acssuschemeng.4c00564',
        '10.1007/s00214-015-1774-8',
        '10.1002/qua.20085',
        '10.1002/aic.690440217',
        '10.1002/anie.201003530',
        '10.1021/ja00503a007',
        '10.1021/jp020689p',
    ],
    'scope': ('One double hydrogen shift through a six-atom cycle. The partner, '
              'if present, may be regenerated or consumed. Acyclic H2 loss and '
              'cycles of any other size are not emitted.'),
}


def _component_index(components, atom):
    for index, component in enumerate(components):
        if atom in component:
            return index
    return None


def _distance(neighbors, start, goal, limit):
    if start == goal:
        return 0
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        atom, distance = queue.popleft()
        if distance == limit:
            continue
        for nxt in neighbors[atom]:
            if nxt in seen:
                continue
            if nxt == goal:
                return distance + 1
            seen.add(nxt)
            queue.append((nxt, distance + 1))
    return None


def _near(neighbors, origin, component, limit):
    found = set()
    queue = deque([(origin, 0)])
    seen = {origin}
    while queue:
        atom, distance = queue.popleft()
        found.add(atom)
        if distance == limit:
            continue
        for nxt in neighbors[atom]:
            if nxt in seen or nxt not in component:
                continue
            seen.add(nxt)
            queue.append((nxt, distance + 1))
    return found


def _acceptor_pool(rule, info, d1, d2):
    """Acceptors may sit on the partner even when both donors share a molecule.

    A component of at most sixteen atoms is searched whole. A larger component
    contributes only the atoms within four bonds of a donor, which is as far as
    a six-atom cycle can reach along existing bonds.
    """
    neighbors = info['neighbors']
    pool = set()
    for component in info['components']:
        if len(component) <= 16:
            pool.update(component)
            continue
        if d1 in component:
            pool |= _near(neighbors, d1, component, 4)
        if d2 in component:
            pool |= _near(neighbors, d2, component, 4)
    return pool


def _is_14_cyclohexadiene_pair(rule, state, info, d1, d2):
    """Both saturated carbons of a six-membered 1,4-diene, side chains allowed."""
    if rule.elements[d1] != 'C' or rule.elements[d2] != 'C' or d1 == d2:
        return False
    neighbors = info['neighbors']
    if any(state[rule.ix(d1, other)] != 1 for other in neighbors[d1]):
        return False
    if any(state[rule.ix(d2, other)] != 1 for other in neighbors[d2]):
        return False
    for b in neighbors[d1]:
        if rule.elements[b] != 'C' or state[rule.ix(d1, b)] != 1:
            continue
        for c in neighbors[b]:
            if c in (d1, d2) or rule.elements[c] != 'C' or state[rule.ix(b, c)] != 2:
                continue
            if d2 not in neighbors[c] or state[rule.ix(c, d2)] != 1:
                continue
            forward = (d1, b, c, d2)
            for e in neighbors[d2]:
                if e in forward or rule.elements[e] != 'C' or state[rule.ix(d2, e)] != 1:
                    continue
                for f in neighbors[e]:
                    ring = forward + (e, f)
                    if (f in ring[:-1] or rule.elements[f] != 'C' or len(set(ring)) != 6
                            or state[rule.ix(e, f)] != 2 or state[rule.ix(f, d1)] != 1):
                        continue
                    return True
    return False


def _aromatic_carbons(rule):
    """Carbons of an aromatic bond in the reactant, before Kekule assignment."""
    cached = getattr(rule, '_double_shift_aromatic_carbons', None)
    if cached is not None:
        return cached
    bonds = getattr(rule, 'aromatic_bonds', None)
    atoms = set()
    if bonds:
        for left, right in bonds:
            atoms.add(left)
            atoms.add(right)
    source = getattr(rule, 'source', None)
    if source is not None:
        for atom in source.GetAtoms():
            if atom.GetIsAromatic() and atom.GetSymbol() == 'C':
                atoms.add(atom.GetIdx())
    rule._double_shift_aromatic_carbons = atoms
    return atoms


def _acceptor_ok(rule, state, info, atom, hydrogen, donor, pool, hh_partner):
    if atom == hydrogen or atom == donor:
        return False
    if atom not in pool and atom != hh_partner:
        return False
    element = rule.elements[atom]
    if element == 'H':
        return atom == hh_partner
    if element not in _ACCEPTORS:
        return False
    # A carbon acceptor is an end of a nonaromatic pi bond. A saturated carbon
    # is a different rearrangement. An aromatic carbon is not an acceptor:
    # its Kekule double bond would otherwise make a ring shuffle for every
    # nearby hydrogen pair.
    if element == 'C' and (atom in _aromatic_carbons(rule) or not any(
            state[rule.ix(atom, neighbor)] >= 2 for neighbor in info['neighbors'][atom])):
        return False
    return not state[rule.ix(hydrogen, atom)]


def _closing_cycles(neighbors, rule, state, info, h1, d1, h2, d2, pool, allow_hh):
    """Six-atom cycles h1–a1–…–d1, using at most one not-yet-bonded H–acceptor edge."""
    found = []
    partner = h2 if allow_hh else None

    def consider(path):
        a1 = path[-1]
        if h2 not in path or not _acceptor_ok(rule, state, info, a1, h1, d1, pool, partner):
            return
        cycle = (h1, a1, path[3], path[2], path[1], d1)
        if len(set(cycle)) != 6:
            return
        index = cycle.index(h2)
        previous, following = cycle[index - 1], cycle[(index + 1) % 6]
        if d2 not in (previous, following):
            return
        a2 = previous if following == d2 else following
        if not _acceptor_ok(rule, state, info, a2, h2, d2, pool, h1 if allow_hh else None):
            return
        found.append((cycle, a1, a2))

    def walk(path, jumped):
        if len(path) == 5:
            consider(path)
            return
        atom = path[-1]
        for nxt in neighbors[atom]:
            if nxt in path or nxt == h1:
                continue
            path.append(nxt)
            walk(path, jumped)
            path.pop()
        if jumped:
            return
        if atom == h2:
            for a2 in pool:
                if a2 in path or a2 == h1 or not _acceptor_ok(
                        rule, state, info, a2, h2, d2, pool, h1 if allow_hh else None):
                    continue
                path.append(a2)
                walk(path, True)
                path.pop()
        elif h2 not in path and _acceptor_ok(rule, state, info, atom, h2, d2, pool, None):
            path.append(h2)
            walk(path, True)
            path.pop()

    walk([d1], False)
    return found


def _alternation(rule, state, path, h1, d1, h2, d2, a1, a2):
    edges = [(path[i], path[(i + 1) % 6]) for i in range(6)]
    deltas = {}
    for index, (left, right) in enumerate(edges):
        delta = 1 if index % 2 == 0 else -1
        key = tuple(sorted((left, right)))
        if key in deltas and deltas[key] != delta:
            return None
        deltas[key] = delta
    needed = {
        tuple(sorted((h1, d1))): -1,
        tuple(sorted((h2, d2))): -1,
        tuple(sorted((h1, a1))): 1,
        tuple(sorted((h2, a2))): 1,
    }
    if any(deltas.get(key) != value for key, value in needed.items()):
        return None
    index = path.index(h2)
    previous = path[index - 1]
    following = path[(index + 1) % 6]
    if {previous, following} != {d2, a2}:
        return None
    target = list(state)
    for (left, right), delta in deltas.items():
        slot = rule.ix(left, right)
        target[slot] += delta
        if target[slot] < 0 or target[slot] > 3:
            return None
    return tuple(target)


def _terminal_hydrogens(rule, state, info):
    hydrogens = []
    for atom, element in enumerate(rule.elements):
        if element != 'H' or info['r'][atom] or info['q'][atom]:
            continue
        neighbors = info['neighbors'][atom]
        if len(neighbors) != 1 or state[rule.ix(atom, neighbors[0])] != 1:
            continue
        hydrogens.append(atom)
    return hydrogens


def generate(rule, state, info):
    """Yield one double hydrogen shift for each distinct six-atom alternation."""
    if info is None or 'components' not in info:
        return
    hydrogens = _terminal_hydrogens(rule, state, info)
    if len(hydrogens) < 2:
        return
    neighbors = info['neighbors']
    seen = set()
    for left in range(len(hydrogens)):
        h1 = hydrogens[left]
        d1 = neighbors[h1][0]
        for h2 in hydrogens[left + 1:]:
            d2 = neighbors[h2][0]
            if _component_index(info['components'], d1) == _component_index(info['components'], d2):
                if _distance(neighbors, d1, d2, 4) is None:
                    continue
            hh = _is_14_cyclohexadiene_pair(rule, state, info, d1, d2)
            # Two carbon donors are the 1,4-cyclohexadiene H–H loss only.
            # Every other carbon–hydrogen pair on a chain is a different
            # rearrangement and is left to the named single-shift rules.
            if rule.elements[d1] == 'C' and rule.elements[d2] == 'C' and not hh:
                continue
            pool = set() if hh else _acceptor_pool(rule, info, d1, d2)
            for path, a1, a2 in _closing_cycles(
                    neighbors, rule, state, info, h1, d1, h2, d2, pool, hh):
                if len({_component_index(info['components'], atom) for atom in path
                        if _component_index(info['components'], atom) is not None}) > 2:
                    continue
                target = _alternation(rule, state, path, h1, d1, h2, d2, a1, a2)
                if target is None:
                    continue
                new = rule.info(target)
                if new is None or new['key'] == info['key']:
                    continue
                edits = [{'atoms': list(rule.pairs[k]), 'before': state[k], 'after': target[k]}
                         for k in range(len(state)) if state[k] != target[k]]
                signature = tuple((tuple(edit['atoms']), edit['before'], edit['after']) for edit in edits)
                if signature in seen:
                    continue
                seen.add(signature)
                yield target, new, {
                    'family': FAMILY,
                    'rule_id': 'concerted.double_hydrogen_shift',
                    'event_kind': 'chemical',
                    'channel': 'elementary_candidate',
                    'photons': 0,
                    'event_operations': ['hydrogen_transfer', 'bond_order_change'],
                    'physical_edits': edits,
                    'resonance_edits': [],
                    'edits': edits,
                    'spin_validated': False,
                    'geometry_unverified': True,
                    'elementary_status': 'six-atom double hydrogen shift; barrier and conformation pending',
                    'evidence': dict(_EVIDENCE),
                    'hydrogen_shift': 'double',
                }
