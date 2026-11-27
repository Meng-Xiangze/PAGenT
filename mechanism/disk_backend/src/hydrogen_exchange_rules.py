"""Double hydrogen shift, and the Alder-ene single hydrogen shift.

Exactly two explicit hydrogens move in a double shift. After those two new
H–acceptor contacts are added to the covalent graph, the step is kept only
when one simple cycle has exactly six atoms and contains both migrating
hydrogens. A bond between two of those atoms that is not an edge of that
cycle is a chord, so the walk is not this step. Side chains and rings that
use an atom outside the six are ignored. Five-, seven- and eight-atom cycles
are not this step. At most two connected components may lie on the cycle, so
there is at most one partner molecule. The partner may be regenerated or
consumed. The product must still pass the caller's valence check, including
at most two formal radical centres on one connected species. Closed-shell
reactants and an unchanged partner skeleton are not required.

The heavy-atom change that accompanies the two hydrogen moves is local to
the acceptor fragment: a pi bond forms or shifts, or a leaving group departs.
A carbon–carbon bond does not break. The product is not an alkyne, a ketene,
or an allene. Carbon dioxide from carbonic acid is kept: that carbon's pi
bonds are both to oxygen.

A separate four-centre single hydrogen shift moves one hydroxyl hydrogen onto
a neutral oxygen or nitrogen substituent of the same tetrahedral carbon, breaks
that carbon–heteroatom bond, and makes the carbonyl. It is not a double shift.

An H–H bond is formed only for a 1,4-cyclohexadiene in a six-membered ring.
That substrate is emitted once, under the named H2-loss family, with the
legacy identifier kept as an alias. An acyclic fragment is not emitted as H2
loss. Two carbon donors are that H–H case only. A carbon acceptor must
already be an end of a nonaromatic pi bond. Aromatic carbons are not acceptors.

The Alder ene is a separate single hydrogen shift: an allylic C–H moves to
one end of a C=C, C=O or C=N, and the other end forms one new heavy-atom
bond. It is not a double hydrogen shift and it is not the withdrawn
concerted singlet-oxygen ene.

This is a graph heuristic. Barriers are not copied from the model studies.
"""

from collections import deque

from .thermal_pi_rules import exocyclic_carbonyl_gains_ring_hydrogen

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
    'scope': ('One double hydrogen shift through one six-atom cycle with no chord. '
              'The partner, if present, may be regenerated or consumed. Each '
              'hydrogen moves from its donor to its acceptor and the acceptor '
              'fragment rearranges locally. Acyclic H2 loss, a cumulene or alkyne '
              'product, and cycles of any other size are not emitted.'),
}

_ENE_EVIDENCE = {
    'grade': 'model_quantum_chemistry',
    'doi': ['10.1021/ja00257a008', '10.1021/jp064588t'],
    'scope': ('One allylic C–H moves to one end of a C=C, C=O or C=N while '
              'the other end forms one new heavy-atom bond. Concerted '
              'singlet-oxygen ene addition is not this step.'),
}

_LEAVING_GROUPS = {'O', 'N', 'S', 'F', 'Cl', 'Br', 'I'}

_FOUR_FAMILY = 'four-centre hydrogen shift'
_FOUR_RULE_ID = 'concerted.four_centre_hydrogen_shift'
_FOUR_EVIDENCE = {
    'grade': 'structural_template',
    'doi': [],
    'scope': ('One hydrogen moves from a hydroxyl oxygen to a neutral oxygen or '
              'nitrogen substituent of the same tetrahedral carbon. The '
              'carbon–heteroatom bond breaks and that hydroxyl becomes the '
              'carbonyl. This is a four-centre single hydrogen shift, not a '
              'six-atom double hydrogen shift. Barrier and conformation are pending.'),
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
        return None
    neighbors = info['neighbors']
    if any(state[rule.ix(d1, other)] != 1 for other in neighbors[d1]):
        return None
    if any(state[rule.ix(d2, other)] != 1 for other in neighbors[d2]):
        return None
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
                    return ring
    return None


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


def _induced_six(rule, state, cycle):
    """True when the six atoms have no chord.

    Cycle edges are the reactant bonds and the new hydrogen–acceptor contacts
    along the walk. Another bond between two of those atoms is a shortcut, so
    the walk is two smaller cycles rather than one six-membered cycle. A side
    chain or a ring that uses an atom outside these six does not count.
    """
    order = {atom: index for index, atom in enumerate(cycle)}
    for index, left in enumerate(cycle):
        for right in cycle[index + 1:]:
            span = min((order[right] - order[left]) % 6, (order[left] - order[right]) % 6)
            if span <= 1:
                continue
            if state[rule.ix(left, right)]:
                return False
    return True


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


def _loses_heteroatom_bond(rule, state, target, carbon):
    """True when this carbon loses a leaving group or a heteroatom pi bond."""
    for other, element in enumerate(rule.elements):
        if element not in _LEAVING_GROUPS:
            continue
        if target[rule.ix(carbon, other)] < state[rule.ix(carbon, other)]:
            return True
    return False


def _local_acceptor_rearrangement(rule, state, target, h1, d1, h2, d2, a1, a2):
    """Keep the bond changes the six-atom hydrogen moves actually describe.

    Each migrating hydrogen leaves its donor and bonds to its acceptor. A
    bond may fall to zero only when it is one of those hydrogen contacts or
    it touches a heteroatom leaving group. A new carbon–carbon pi bond is
    kept only when one of its carbons loses that leaving group or a
    heteroatom pi bond in the same step. Carbon–carbon scission, a new
    cumulene, including a ketene C=C=O, and an alkyne are not this step.
    """
    hydrogen_bonds = {
        tuple(sorted((h1, d1))),
        tuple(sorted((h1, a1))),
        tuple(sorted((h2, d2))),
        tuple(sorted((h2, a2))),
    }
    changed = set()
    carbon_pi_before = [set() for _ in rule.elements]
    carbon_pi_after = [set() for _ in rule.elements]
    for (left, right), before, after in zip(rule.pairs, state, target):
        elements = {rule.elements[left], rule.elements[right]}
        key = tuple(sorted((left, right)))
        if before != after:
            changed.add(key)
            if 'H' in elements and key not in hydrogen_bonds:
                return False
            if after == 0 and before and 'H' not in elements and not (elements & _LEAVING_GROUPS):
                return False
        if after >= 3 and elements != {'N'}:
            return False
        # Pi partners of a carbon include C=O and C=N, so C=C=O is a cumulene.
        if before >= 2:
            if rule.elements[left] == 'C':
                carbon_pi_before[left].add(right)
            if rule.elements[right] == 'C':
                carbon_pi_before[right].add(left)
        if after >= 2:
            if rule.elements[left] == 'C':
                carbon_pi_after[left].add(right)
            if rule.elements[right] == 'C':
                carbon_pi_after[right].add(left)
        if rule.elements[left] == 'C' and rule.elements[right] == 'C' and after >= 3:
            return False
    if hydrogen_bonds - changed:
        return False
    for index, element in enumerate(rule.elements):
        if element != 'C':
            continue
        # O=C=O is the carbonic-acid product and is kept. A carbon with two pi
        # bonds, one of them to carbon, is a ketene or an allene.
        after_pi = carbon_pi_after[index]
        if (len(after_pi) >= 2 and after_pi != carbon_pi_before[index]
                and any(rule.elements[partner] == 'C' for partner in after_pi)):
            return False
    for (left, right), before, after in zip(rule.pairs, state, target):
        if (rule.elements[left] == rule.elements[right] == 'C' and before == 1 and after == 2
                and not (_loses_heteroatom_bond(rule, state, target, left)
                         or _loses_heteroatom_bond(rule, state, target, right))):
            return False
    return True


def _pi_acceptors(rule, state, info, aromatic):
    """Nonaromatic C=C, C=O and C=N bonds. Dioxygen is not an acceptor."""
    neighbors = info['neighbors']
    found = []
    for left in range(rule.n):
        left_element = rule.elements[left]
        if left_element not in ('C', 'N', 'O'):
            continue
        for right in neighbors[left]:
            if right < left:
                continue
            right_element = rule.elements[right]
            if right_element not in ('C', 'N', 'O') or state[rule.ix(left, right)] != 2:
                continue
            pair = {left_element, right_element}
            if pair not in ({'C'}, {'C', 'O'}, {'C', 'N'}):
                continue
            if (left_element == 'C' and left in aromatic) or (right_element == 'C' and right in aromatic):
                continue
            found.append((left, right))
    return found


def _alder_ene(rule, state, info):
    """Allylic C–H to one end of C=C, C=O or C=N, plus one new heavy bond."""
    if info is None or 'components' not in info:
        return
    neighbors = info['neighbors']
    aromatic = _aromatic_carbons(rule)
    acceptors = _pi_acceptors(rule, state, info, aromatic)
    if not acceptors:
        return
    seen = set()
    for hydrogen in _terminal_hydrogens(rule, state, info):
        donor = neighbors[hydrogen][0]
        if rule.elements[donor] != 'C' or donor in aromatic:
            continue
        if any(state[rule.ix(donor, other)] != 1 for other in neighbors[donor]):
            continue
        if any(info['r'][atom] or info['q'][atom] for atom in (hydrogen, donor)):
            continue
        attachments = []
        for bonded in neighbors[donor]:
            if rule.elements[bonded] != 'C' or bonded in aromatic or state[rule.ix(donor, bonded)] != 1:
                continue
            for distal in neighbors[bonded]:
                if distal == donor or rule.elements[distal] != 'C' or distal in aromatic:
                    continue
                if state[rule.ix(bonded, distal)] != 2:
                    continue
                if any(info['r'][atom] or info['q'][atom] for atom in (bonded, distal)):
                    continue
                attachments.append((bonded, distal))
        for bonded, distal in attachments:
            for left, right in acceptors:
                if {left, right} & {hydrogen, donor, bonded, distal}:
                    continue
                if rule.elements[left] == 'C' and rule.elements[right] == 'C':
                    orientations = ((left, right), (right, left))
                else:
                    carbon = left if rule.elements[left] == 'C' else right
                    heteroatom = right if carbon == left else left
                    orientations = ((carbon, heteroatom),)
                for heavy, acceptor in orientations:
                    if any(info['r'][atom] or info['q'][atom] for atom in (heavy, acceptor)):
                        continue
                    involved = (hydrogen, donor, bonded, distal, heavy, acceptor)
                    if len(set(involved)) != 6:
                        continue
                    if state[rule.ix(heavy, distal)] or state[rule.ix(acceptor, hydrogen)]:
                        continue
                    owners = {_component_index(info['components'], atom) for atom in involved}
                    if None in owners or len(owners) > 2:
                        continue
                    target = list(state)
                    legal = True
                    for first, second, delta in (
                            (donor, hydrogen, -1), (acceptor, hydrogen, 1),
                            (donor, bonded, 1), (bonded, distal, -1),
                            (heavy, acceptor, -1), (heavy, distal, 1)):
                        slot = rule.ix(first, second)
                        target[slot] += delta
                        if target[slot] < 0 or target[slot] > 3:
                            legal = False
                            break
                    if not legal:
                        continue
                    target = tuple(target)
                    new = rule.info(target)
                    if new is None or new['key'] == info['key']:
                        continue
                    edits = [{'atoms': list(rule.pairs[index]), 'before': state[index], 'after': target[index]}
                             for index in range(len(state)) if state[index] != target[index]]
                    signature = tuple((tuple(edit['atoms']), edit['before'], edit['after']) for edit in edits)
                    if signature in seen:
                        continue
                    seen.add(signature)
                    yield target, new, {
                        'family': 'alder ene',
                        'rule_id': 'concerted.alder_ene',
                        'event_kind': 'chemical',
                        'channel': 'elementary_candidate',
                        'photons': 0,
                        'event_operations': ['hydrogen_transfer', 'bond_formation', 'bond_order_change'],
                        'physical_edits': edits,
                        'resonance_edits': [],
                        'edits': edits,
                        'spin_validated': False,
                        'geometry_unverified': True,
                        'elementary_status': 'Alder-ene single hydrogen shift; barrier and conformation pending',
                        'evidence': dict(_ENE_EVIDENCE),
                        'hydrogen_shift': 'single',
                    }


def _four_centre_hydrogen_shifts(rule, state, info):
    """One hydroxyl hydrogen moves onto O or N on the same tetrahedral carbon.

    The carbon–heteroatom bond breaks and the donor oxygen becomes the carbonyl.
    The bond changes move that one hydrogen. A two-hydrogen relay through the
    other hydroxyl is not used.
    """
    neighbors = info['neighbors']
    seen = set()
    for carbon, element in enumerate(rule.elements):
        if (element != 'C' or info['r'][carbon] or info['q'][carbon]
                or len(neighbors[carbon]) != 4):
            continue
        if any(state[rule.ix(carbon, other)] != 1 for other in neighbors[carbon]):
            continue
        donors = []
        for oxygen in neighbors[carbon]:
            if rule.elements[oxygen] != 'O' or info['r'][oxygen] or info['q'][oxygen]:
                continue
            hydrogens = [atom for atom in neighbors[oxygen]
                         if rule.elements[atom] == 'H' and state[rule.ix(oxygen, atom)] == 1
                         and not info['r'][atom] and not info['q'][atom]]
            if len(neighbors[oxygen]) == 2 and len(hydrogens) == 1:
                donors.append((oxygen, hydrogens[0]))
        for oxygen, hydrogen in donors:
            for leave in neighbors[carbon]:
                if leave == oxygen or rule.elements[leave] not in ('O', 'N'):
                    continue
                if (info['r'][leave] or info['q'][leave]
                        or state[rule.ix(carbon, leave)] != 1
                        or state[rule.ix(hydrogen, leave)]):
                    continue
                target = list(state)
                for first, second, delta in (
                        (oxygen, hydrogen, -1), (leave, hydrogen, 1),
                        (carbon, oxygen, 1), (carbon, leave, -1)):
                    slot = rule.ix(first, second)
                    target[slot] += delta
                    if target[slot] < 0 or target[slot] > 3:
                        target = None
                        break
                if target is None:
                    continue
                target = tuple(target)
                new = rule.info(target)
                if new is None or new['key'] == info['key'] or any(new['r']) or any(new['q']):
                    continue
                edits = [{'atoms': list(rule.pairs[index]), 'before': state[index], 'after': target[index]}
                         for index in range(len(state)) if state[index] != target[index]]
                signature = tuple((tuple(edit['atoms']), edit['before'], edit['after']) for edit in edits)
                if signature in seen:
                    continue
                seen.add(signature)
                yield target, new, {
                    'family': _FOUR_FAMILY,
                    'rule_id': _FOUR_RULE_ID,
                    'event_kind': 'chemical',
                    'channel': 'elementary_candidate',
                    'photons': 0,
                    'event_operations': ['hydrogen_transfer', 'bond_cleavage', 'bond_order_change'],
                    'physical_edits': edits,
                    'resonance_edits': [],
                    'edits': edits,
                    'spin_validated': False,
                    'geometry_unverified': True,
                    'elementary_status': ('four-centre single hydrogen shift with concerted '
                                          'carbon–heteroatom cleavage; barrier and conformation pending'),
                    'evidence': dict(_FOUR_EVIDENCE),
                    'hydrogen_shift': 'single',
                }


def generate(rule, state, info):
    """Yield double hydrogen shifts, the four-centre collapse, and Alder ene."""
    if info is None or 'components' not in info:
        return
    yield from _alder_ene(rule, state, info)
    yield from _four_centre_hydrogen_shifts(rule, state, info)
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
            ring = _is_14_cyclohexadiene_pair(rule, state, info, d1, d2)
            hh = ring is not None
            # Two carbon donors are the 1,4-cyclohexadiene H–H loss only.
            # Every other carbon–hydrogen pair on a chain is a different
            # rearrangement and is left to the named single-shift rules.
            if rule.elements[d1] == 'C' and rule.elements[d2] == 'C' and not hh:
                continue
            pool = set() if hh else _acceptor_pool(rule, info, d1, d2)
            for path, a1, a2 in _closing_cycles(
                    neighbors, rule, state, info, h1, d1, h2, d2, pool, hh):
                if not _induced_six(rule, state, path):
                    continue
                if len({_component_index(info['components'], atom) for atom in path
                        if _component_index(info['components'], atom) is not None}) > 2:
                    continue
                target = _alternation(rule, state, path, h1, d1, h2, d2, a1, a2)
                if target is None:
                    continue
                new = rule.info(target)
                if new is None or new['key'] == info['key']:
                    continue
                if not hh and not _local_acceptor_rearrangement(
                        rule, state, target, h1, d1, h2, d2, a1, a2):
                    continue
                if exocyclic_carbonyl_gains_ring_hydrogen(rule, state, target):
                    continue
                edits = [{'atoms': list(rule.pairs[k]), 'before': state[k], 'after': target[k]}
                         for k in range(len(state)) if state[k] != target[k]]
                signature = tuple((tuple(edit['atoms']), edit['before'], edit['after']) for edit in edits)
                if signature in seen:
                    continue
                seen.add(signature)
                if hh:
                    parent = all(rule.elements[neighbor] == 'H' or neighbor in ring
                                 for atom in ring for neighbor in neighbors[atom])
                    payload = {
                        'family': 'thermal 1,4 molecular H2 elimination',
                        'rule_id': 'concerted.double_hydrogen_shift',
                        'rule_aliases': [
                            'legacy.thermal_1,4_molecular_H2_elimination',
                            'concerted.thermal_1,4_molecular_H2_elimination',
                        ],
                        'activation_family': 'six_membered_diene_aromatizing_H2_loss',
                        'activation_reference_match': 'parent' if parent else 'substituted',
                        'source_ring_size': 6,
                        'geometry': 'concerted model; conformation and substituent effects pending',
                        'elementary_status': ('1,4-cyclohexadiene H–H loss through the six-atom '
                                              'double hydrogen shift; legacy identifier kept as an alias'),
                    }
                else:
                    payload = {
                        'family': FAMILY,
                        'rule_id': 'concerted.double_hydrogen_shift',
                        'elementary_status': 'six-atom double hydrogen shift; barrier and conformation pending',
                    }
                yield target, new, {
                    **payload,
                    'event_kind': 'chemical',
                    'channel': 'elementary_candidate',
                    'photons': 0,
                    'event_operations': ['hydrogen_transfer', 'bond_order_change'],
                    'physical_edits': edits,
                    'resonance_edits': [],
                    'edits': edits,
                    'spin_validated': False,
                    'geometry_unverified': True,
                    'evidence': dict(_EVIDENCE),
                    'hydrogen_shift': 'double',
                }
