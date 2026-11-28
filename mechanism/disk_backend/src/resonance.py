"""Bounded Lewis resonance with connectivity, charge and radical count fixed.

Electron arrangements are redistributed inside conjugated pieces: bond orders,
lone pairs, formal charges and radical sites move; atom pairs that are bonded
stay bonded. The search is memoized per piece and capped. It is bookkeeping
for identity and for site matching, not an elementary step, a rule or a photon.
"""
from collections import deque

from rdkit import Chem, rdBase

from .chemical_state import FORMAL_CHARGES, VALENCE_ELECTRONS


MAX_COMPONENT_FORMS = 24
MAX_FORMS = 48
_HETERO = frozenset(('N', 'O', 'S'))
_POLAR = frozenset(('C', 'N', 'O', 'S'))


def _bond_key(left, right):
    return (left, right) if left < right else (right, left)


def _arrays(mol):
    """Kekulé arrays. Atom order, maps and dummy atoms are unchanged."""
    copy = Chem.Mol(mol)
    try:
        with rdBase.BlockLogs():
            Chem.Kekulize(copy, clearAromaticFlags=True)
    except (ValueError, RuntimeError):
        copy = Chem.Mol(mol)
    elements = []
    charges = []
    radicals = []
    aromatic = set()
    for atom in mol.GetAtoms():
        elements.append(atom.GetSymbol() if atom.GetAtomicNum() else '*')
        if atom.GetIsAromatic():
            aromatic.add(atom.GetIdx())
    for atom in copy.GetAtoms():
        charges.append(int(atom.GetFormalCharge()))
        radicals.append(int(atom.GetNumRadicalElectrons()))
    bonds = []
    orders = {}
    neighbors = [[] for _ in elements]
    for bond in copy.GetBonds():
        left, right = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        key = _bond_key(left, right)
        order = int(bond.GetBondTypeAsDouble()) if bond.GetBondTypeAsDouble() in (1, 2, 3) else 1
        bonds.append(key)
        orders[key] = order
        neighbors[left].append(right)
        neighbors[right].append(left)
    rings = []
    try:
        for ring in Chem.GetSymmSSSR(copy):
            atoms = list(ring)
            if 4 <= len(atoms) <= 8 and len(atoms) % 2 == 0:
                rings.append(atoms)
    except (ValueError, RuntimeError):
        rings = []
    return {'mol': copy, 'elements': elements, 'charges': tuple(charges),
            'radicals': tuple(radicals), 'bonds': bonds, 'orders': orders,
            'neighbors': neighbors, 'rings': rings, 'aromatic': aromatic}


def _bond_sums(index, orders, neighbors):
    sums = [0] * len(neighbors)
    for atom, nbrs in enumerate(neighbors):
        for other in nbrs:
            sums[atom] += orders[_bond_key(atom, other)]
    return sums


def _valid(elements, charges, radicals, orders, neighbors):
    sums = _bond_sums(None, orders, neighbors)
    for index, element in enumerate(elements):
        if element in ('*', 'H'):
            if radicals[index] or charges[index]:
                return False
            continue
        if element not in VALENCE_ELECTRONS:
            return False
        charge, radical = charges[index], radicals[index]
        if charge not in FORMAL_CHARGES[element] or radical < 0 or radical > 2:
            return False
        remaining = VALENCE_ELECTRONS[element] - charge - sums[index] - radical
        if remaining < 0 or remaining % 2:
            return False
    return True


def _lone_pairs(elements, charges, radicals, orders, neighbors, index):
    element = elements[index]
    if element not in VALENCE_ELECTRONS:
        return 0
    bonded = sum(orders[_bond_key(index, other)] for other in neighbors[index])
    remaining = VALENCE_ELECTRONS[element] - charges[index] - bonded - radicals[index]
    return remaining // 2 if remaining >= 0 and remaining % 2 == 0 else 0


def _components(data):
    elements, orders, neighbors = data['elements'], data['orders'], data['neighbors']
    charges, radicals = data['charges'], data['radicals']
    mobile = set()
    for index, element in enumerate(elements):
        if element in ('*', 'H'):
            continue
        if charges[index] or radicals[index] or index in data['aromatic']:
            mobile.add(index)
        if any(orders[_bond_key(index, other)] >= 2 for other in neighbors[index]):
            mobile.add(index)
    for ring in data['rings']:
        if any(atom in mobile for atom in ring):
            mobile.update(atom for atom in ring if elements[atom] not in ('*', 'H'))
    changed = True
    while changed:
        changed = False
        for index in list(mobile):
            for other in neighbors[index]:
                if other in mobile or elements[other] not in _HETERO:
                    continue
                if _lone_pairs(elements, charges, radicals, orders, neighbors, other):
                    mobile.add(other)
                    changed = True
    seen, pieces = set(), []
    for start in sorted(mobile):
        if start in seen:
            continue
        queue, group = deque([start]), []
        seen.add(start)
        while queue:
            atom = queue.popleft()
            group.append(atom)
            for other in neighbors[atom]:
                if other in mobile and other not in seen:
                    seen.add(other)
                    queue.append(other)
        pieces.append(group)
    return pieces


def _state_key(orders, charges, radicals, bonds):
    return (tuple(orders[_bond_key(*bond)] for bond in bonds), charges, radicals)


def _enumerate_piece(data, atoms, *, limit):
    """All arrangements reachable inside one conjugated piece."""
    elements = data['elements']
    neighbors = data['neighbors']
    bonds = data['bonds']
    atom_set = set(atoms)
    piece_bonds = [bond for bond in bonds if bond[0] in atom_set and bond[1] in atom_set]
    rings = [ring for ring in data['rings'] if all(atom in atom_set for atom in ring)]
    start_orders = dict(data['orders'])
    origin_charges = data['charges']
    origin_charge_count = _charged_atoms(origin_charges)
    start = _state_key(start_orders, origin_charges, data['radicals'], bonds)
    found = {start: start_orders}
    queue = deque([start])

    def push(orders, charges, radicals):
        if not _valid(elements, charges, radicals, orders, neighbors):
            return
        if _both_charges_on_nitro_oxygens(elements, charges, neighbors):
            return
        if _neutral_acyl_oxygen_radical(elements, charges, radicals, orders, neighbors):
            return
        key = _state_key(orders, charges, radicals, bonds)
        if key in found:
            return
        if len(found) >= limit:
            return
        found[key] = orders
        # A drawing that separates charge beyond the input is recorded once.
        # Expanding it walks the new charges around the piece and crowds out
        # the radical and charge-migration forms the rules actually match.
        if _charged_atoms(charges) <= origin_charge_count:
            queue.append(key)

    while queue:
        key = queue.popleft()
        orders = dict(found[key])
        _bond_tuple, charges, radicals = key
        if len(found) >= limit:
            break
        charge_list = list(charges)
        radical_list = list(radicals)
        sums = _bond_sums(None, orders, neighbors)
        for left in atoms:
            for middle in neighbors[left]:
                if middle not in atom_set:
                    continue
                left_bond = _bond_key(left, middle)
                if orders[left_bond] != 1:
                    continue
                for right in neighbors[middle]:
                    if right == left or right not in atom_set:
                        continue
                    right_bond = _bond_key(middle, right)
                    if orders[right_bond] < 2:
                        continue
                    # p-radical shift: A•–B=C → A=B–C•. The source is sigma-bonded
                    # and the destination does not already hold another pi bond.
                    if (radical_list[left] >= 1 and radical_list[right] == 0
                            and all(orders[_bond_key(left, other)] <= 1 for other in neighbors[left])
                            and all(orders[_bond_key(right, other)] <= 1 or other == middle
                                    for other in neighbors[right])):
                        nxt = dict(orders)
                        nxt[left_bond] += 1
                        nxt[right_bond] -= 1
                        moved = list(radical_list)
                        moved[left] -= 1
                        moved[right] += 1
                        push(nxt, charges, tuple(moved))
                    # Lone pair on the left end, or an existing cation there.
                    if radical_list[left] or radical_list[right] or radical_list[middle]:
                        continue
                    remaining = (VALENCE_ELECTRONS.get(elements[left], 0) - charge_list[left]
                                 - sums[left] - radical_list[left])
                    # A neutral carbon lone pair is not pushed into the ring.
                    # Heteroatoms (amide nitrogen, carbonyl-adjacent oxygen) may
                    # donate; an atom that already carries the charge always may.
                    donor_ok = charge_list[left] < 0 or elements[left] in _HETERO
                    if (donor_ok and remaining >= 2
                            and charge_list[left] + 1 in FORMAL_CHARGES.get(elements[left], ())
                            and charge_list[right] - 1 in FORMAL_CHARGES.get(elements[right], ())):
                        nxt = dict(orders)
                        nxt[left_bond] += 1
                        nxt[right_bond] -= 1
                        moved = list(charge_list)
                        moved[left] += 1
                        moved[right] -= 1
                        push(nxt, tuple(moved), radicals)
                    if (charge_list[left] > 0
                            and charge_list[left] - 1 in FORMAL_CHARGES.get(elements[left], ())
                            and charge_list[right] + 1 in FORMAL_CHARGES.get(elements[right], ())):
                        nxt = dict(orders)
                        nxt[left_bond] += 1
                        nxt[right_bond] -= 1
                        moved = list(charge_list)
                        moved[left] -= 1
                        moved[right] += 1
                        push(nxt, tuple(moved), radicals)
        for left, right in piece_bonds:
            order = orders[_bond_key(left, right)]
            if radical_list[left] or radical_list[right]:
                # Acyl-like hop: the radical atom already shares a pi bond with
                # a heteroatom that still has a lone pair. Vinyl C=C is not that case.
                for source, dest in ((left, right), (right, left)):
                    if (radical_list[source] >= 1 and radical_list[dest] == 0 and order >= 2
                            and elements[dest] in _HETERO and order < 3):
                        remaining = (VALENCE_ELECTRONS.get(elements[dest], 0) - charge_list[dest]
                                     - sums[dest] - radical_list[dest])
                        if remaining < 2:
                            continue
                        nxt = dict(orders)
                        nxt[_bond_key(left, right)] = order + 1
                        moved = list(radical_list)
                        moved[source] -= 1
                        moved[dest] += 1
                        push(nxt, charges, tuple(moved))
                continue
            pair = {elements[left], elements[right]}
            if not pair <= _POLAR or not (pair & _HETERO) or order < 2:
                continue
            for positive, negative in ((left, right), (right, left)):
                if elements[negative] not in _HETERO:
                    continue
                if (charge_list[positive] + 1 not in FORMAL_CHARGES.get(elements[positive], ())
                        or charge_list[negative] - 1 not in FORMAL_CHARGES.get(elements[negative], ())):
                    continue
                nxt = dict(orders)
                nxt[_bond_key(left, right)] = order - 1
                moved = list(charge_list)
                moved[positive] += 1
                moved[negative] -= 1
                push(nxt, tuple(moved), radicals)
        for ring in rings:
            sequence = []
            ok = True
            for index, atom in enumerate(ring):
                nxt = ring[(index + 1) % len(ring)]
                order = orders.get(_bond_key(atom, nxt))
                if order not in (1, 2):
                    ok = False
                    break
                sequence.append(order)
            if not ok or len(set(sequence)) != 2:
                continue
            if any(sequence[i] == sequence[(i + 1) % len(sequence)] for i in range(len(sequence))):
                continue
            nxt = dict(orders)
            for index, atom in enumerate(ring):
                other = ring[(index + 1) % len(ring)]
                nxt[_bond_key(atom, other)] = 3 - sequence[index]
            push(nxt, charges, radicals)
    truncated = len(found) >= limit and bool(queue)
    return found, truncated


def _vector(mol):
    return (tuple(atom.GetFormalCharge() for atom in mol.GetAtoms()),
            tuple(atom.GetNumRadicalElectrons() for atom in mol.GetAtoms()))


def _apply(mol, orders, charges, radicals):
    """Rebuild one drawing. RDKit's valence table rejects some engine-legal atoms
    (an oxygen radical on a triple bond). Those drawings are kept unsanitized so
    the radical count stays on the atom; callers that need a SMILES use only the
    drawings that survive sanitization unchanged.
    """
    rw = Chem.RWMol(mol)
    for bond in list(rw.GetBonds()):
        key = _bond_key(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx())
        if key not in orders:
            continue
        rw.GetBondBetweenAtoms(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()).SetBondType(
            {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}[orders[key]])
    for index, atom in enumerate(rw.GetAtoms()):
        if not atom.GetAtomicNum():
            continue
        atom.SetFormalCharge(charges[index])
        atom.SetNumRadicalElectrons(radicals[index])
        atom.SetNoImplicit(True)
    result = rw.GetMol()
    wanted = (tuple(charges), tuple(radicals))
    try:
        candidate = Chem.Mol(result)
        with rdBase.BlockLogs():
            Chem.SanitizeMol(candidate)
        if _vector(candidate) == wanted:
            return candidate
    except (ValueError, RuntimeError):
        pass
    return result


def _charged_atoms(charges):
    return sum(bool(charge) for charge in charges)


def _both_charges_on_nitro_oxygens(elements, charges, neighbors):
    """N with O+ and O−, and no charge on nitrogen. The N+/O− drawings stay."""
    for index, element in enumerate(elements):
        if element != 'N' or charges[index]:
            continue
        oxygens = [other for other in neighbors[index]
                   if elements[other] == 'O' and len(neighbors[other]) == 1]
        if len(oxygens) < 2:
            continue
        if any(charges[oxygen] > 0 for oxygen in oxygens) and any(charges[oxygen] < 0 for oxygen in oxygens):
            return True
    return False


def _neutral_acyl_oxygen_radical(elements, charges, radicals, orders, neighbors):
    """RC≡O• with the radical on oxygen. Decarbonylation uses [C−]#[O+] directly."""
    for index, element in enumerate(elements):
        if element != 'O' or radicals[index] != 1 or charges[index] or len(neighbors[index]) != 1:
            continue
        carbon = neighbors[index][0]
        if (elements[carbon] == 'C' and not charges[carbon] and not radicals[carbon]
                and orders.get(_bond_key(index, carbon)) == 3):
            return True
    return False


def enumerate_resonance(mol, *, max_forms=MAX_FORMS, component_limit=MAX_COMPONENT_FORMS,
                        matching=False, charge_separation=True):
    """Return resonance drawings of ``mol`` in input atom order.

    ``matching`` keeps arrangements that move an existing radical or an
    existing formal charge. New charge separation, such as a neutral carbonyl
    written C+–O−, stays in the identity set and is not a site-matching form.
    Spectator Kekulé rings are held at one representative so a distant phenyl
    does not crowd out the reactive piece.
    """
    if max_forms < 1 or component_limit < 1:
        raise ValueError('Resonance limits must be positive')
    data = _arrays(mol)
    pieces = _components(data)
    piece_forms = []
    truncated = False
    for atoms in pieces:
        found, hit = _enumerate_piece(data, atoms, limit=component_limit)
        truncated = truncated or hit
        piece_forms.append((atoms, found))
    if not piece_forms:
        return {'forms': [Chem.Mol(mol)], 'truncated': False, 'count': 1}

    def materialize(orders, charges, radicals):
        built = _apply(data['mol'], orders, charges, radicals)
        return built

    base_orders = dict(data['orders'])
    base_key = _state_key(base_orders, data['charges'], data['radicals'], data['bonds'])
    representatives = []
    reactive = []
    for atoms, found in piece_forms:
        keys = list(found)
        def score(key, atoms=atoms):
            orders = found[key]
            _bonds, charges, radicals = key
            aromatic = 0
            for ring in data['rings']:
                if not all(atom in atoms for atom in ring):
                    continue
                doubles = sum(1 for index, atom in enumerate(ring)
                              if orders[_bond_key(atom, ring[(index + 1) % len(ring)])] == 2)
                if doubles == len(ring) // 2 and len(ring) == 6 and doubles == 3:
                    aromatic += 1
            return (_charged_atoms(charges), -aromatic, key[0])
        representative = min(keys, key=score)
        representatives.append(found[representative])
        def usable(key):
            _bonds, charges, radicals = key
            if _charged_atoms(charges) > _charged_atoms(data['charges']):
                return False
            same_charge = charges == data['charges']
            same_radical = radicals == data['radicals']
            return (not same_radical and same_charge) or (not same_charge and same_radical)
        chosen = [key for key in keys if usable(key)]
        if base_key in found and base_key not in chosen:
            chosen.insert(0, base_key)
        if not chosen or (len(chosen) == 1 and chosen[0] == base_key and not matching):
            continue
        if matching and not any(usable(key) for key in keys):
            continue
        reactive.append((atoms, found, chosen if matching else keys))

    # Identity uses every piece's arrangements one piece at a time, plus the
    # input, and keeps the global cap. Matching varies every reactive piece
    # together when that product fits, so an acyl drawing and a phenoxy drawing
    # are visible at the same time.
    selected = []
    seen = set()
    limit = [max_forms]

    def accept(orders, charges, radicals):
        key = _state_key(orders, charges, radicals, data['bonds'])
        if key in seen:
            return
        if len(selected) >= limit[0]:
            return
        seen.add(key)
        selected.append((orders, charges, radicals))

    accept(base_orders, data['charges'], data['radicals'])
    if matching:
        groups = reactive
        product = 1
        for _atoms, _found, chosen in groups:
            product *= max(1, len(chosen))
        # A piece stores bond orders for the whole molecule. Copy only that
        # piece, or a later piece's input drawing overwrites an earlier one.
        def take(orders, charges, radicals, atoms, found, key):
            atom_set = set(atoms)
            for bond, order in found[key].items():
                if bond[0] in atom_set and bond[1] in atom_set:
                    orders[bond] = order
            for index in atoms:
                charges[index] = key[1][index]
                radicals[index] = key[2][index]
        if groups and product <= max_forms:
            cursor = [[]]
            for atoms, found, chosen in groups:
                cursor = [partial + [(atoms, found, key)] for partial in cursor for key in chosen]
            for combo in cursor:
                orders = dict(base_orders)
                charges = list(data['charges'])
                radicals = list(data['radicals'])
                for atoms, found, key in combo:
                    take(orders, charges, radicals, atoms, found, key)
                accept(orders, tuple(charges), tuple(radicals))
        else:
            # Vary one piece at a time. Radical and charge migrations of every
            # piece are kept before the cap fills, so a later phenoxy is not
            # dropped because an earlier ring was enumerated first.
            moved_groups, charged_groups, other_groups = [], [], []
            for atoms, found, chosen in groups:
                moved = [key for key in chosen if key[2] != data['radicals']]
                charged = [key for key in chosen if key[2] == data['radicals'] and key[1] != data['charges']]
                others = [key for key in chosen if key not in moved and key not in charged]
                if moved:
                    moved_groups.append((atoms, found, moved))
                if charged:
                    charged_groups.append((atoms, found, charged))
                if others:
                    other_groups.append((atoms, found, others))
            needed = 1 + sum(len(keys) for _atoms, _found, keys in moved_groups + charged_groups)
            limit[0] = min(MAX_FORMS, max(max_forms, needed))

            def drain(groups):
                for atoms, found, keys in groups:
                    for key in keys:
                        before = len(selected)
                        orders = dict(base_orders)
                        charges = list(data['charges'])
                        radicals = list(data['radicals'])
                        take(orders, charges, radicals, atoms, found, key)
                        accept(orders, tuple(charges), tuple(radicals))
                        if len(selected) == before and len(selected) >= limit[0]:
                            return
            drain(moved_groups)
            drain(charged_groups)
            drain(other_groups)
    else:
        identity = []
        for _atoms, found in piece_forms:
            for key in found:
                identity.append((found, key))
        identity.sort(key=lambda item: (_charged_atoms(item[1][1]), item[1][0]))
        for found, key in identity:
            if not charge_separation and _charged_atoms(key[1]) > _charged_atoms(data['charges']):
                continue
            before = len(selected)
            orders = dict(base_orders)
            orders.update(found[key])
            accept(orders, key[1], key[2])
            if len(selected) == before and len(selected) >= limit[0]:
                truncated = True
                break
    forms = []
    for orders, charges, radicals in selected:
        built = materialize(orders, charges, radicals)
        if built is not None:
            forms.append(built)
    if not forms:
        forms = [Chem.Mol(mol)]
    return {'forms': forms, 'truncated': truncated, 'count': len(forms)}


def misses_event_focus(rule, atoms):
    """True when this event does not touch the atoms that differ on this drawing.

    ``event_focus`` None means the representative drawing: every event is built.
    An empty focus means the drawing is the same as that representative.
    """
    focus = getattr(rule, 'event_focus', None)
    if focus is None:
        return False
    return all(atom not in focus for atom in atoms)


def alternate_drawing_focus(rule, state, forms):
    """Atoms an alternate resonance drawing must touch before an event is rebuilt.

    The representative drawing maps to None. Any other drawing maps to the
    atoms whose bond order, radical count or formal charge differs from it.
    An event that misses those atoms repeats one already built on the
    representative, so the caller skips the product identity work.
    """
    forms = tuple(forms)
    if not forms:
        return {}
    representative = state if state in forms else forms[0]
    base = rule.raw(representative)
    changed = set()
    if base is not None:
        for form in forms:
            if form == representative:
                continue
            other = rule.raw(form)
            if other is None:
                continue
            for index, (before, after) in enumerate(zip(base['r'], other['r'])):
                if before != after:
                    changed.add(index)
            for index, (before, after) in enumerate(zip(base['q'], other['q'])):
                if before != after:
                    changed.add(index)
            for index, (before, after) in enumerate(zip(representative, form)):
                if before != after:
                    left, right = rule.pairs[index]
                    changed.add(left)
                    changed.add(right)
    focus = frozenset(changed)
    return {form: (None if form == representative else focus) for form in forms}


def matching_forms(mol, *, max_forms=16):
    """Arrangements rules may match. The input drawing is always first."""
    return enumerate_resonance(mol, max_forms=max_forms, matching=True)


def bond_order_states(mol, pairs, *, max_forms=48):
    """Bond-order tuples of the drawings rules match, in ``pairs`` order.

    Charge separation beyond the input is omitted. Spectator pieces are varied
    one at a time, so distant rings do not multiply.
    """
    data = enumerate_resonance(mol, max_forms=max_forms, charge_separation=False)
    states, seen = [], set()
    for form in data['forms']:
        copy = Chem.Mol(form)
        try:
            with rdBase.BlockLogs():
                Chem.Kekulize(copy, clearAromaticFlags=True)
        except (ValueError, RuntimeError):
            copy = form
        form = copy
        orders = []
        ok = True
        for left, right in pairs:
            bond = form.GetBondBetweenAtoms(left, right)
            if bond is None:
                orders.append(0)
                continue
            order = bond.GetBondTypeAsDouble()
            if order not in (1, 2, 3):
                ok = False
                break
            orders.append(int(order))
        state = tuple(orders)
        if ok and state not in seen:
            seen.add(state)
            states.append(state)
    return states, data['truncated']


def drawing_for(mol, selector):
    """One drawing of ``mol``. ``selector`` is an index or a SMILES, or None.

    None returns the input drawing. The choice is bookkeeping: connectivity,
    total charge and the radical count stay those of ``mol``.
    """
    data = enumerate_resonance(mol, max_forms=32, charge_separation=False)
    forms = data['forms']
    if selector is None:
        return forms[0]
    if isinstance(selector, bool):
        return None
    if isinstance(selector, int):
        if selector < 0 or selector >= len(forms):
            return None
        return forms[selector]
    text = str(selector).strip()
    if not text:
        return None
    for form in forms:
        with rdBase.BlockLogs():
            mapped = Chem.MolToSmiles(form)
            copy = Chem.Mol(form)
            for atom in copy.GetAtoms():
                atom.SetAtomMapNum(0)
            plain = Chem.MolToSmiles(copy)
        if text in (mapped, plain):
            return form
    return None


def representative_index(forms):
    """Deterministic drawing: fewest charged atoms, then canonical SMILES."""
    def score(index):
        mol = forms[index]
        charged = sum(bool(atom.GetFormalCharge()) for atom in mol.GetAtoms())
        with rdBase.BlockLogs():
            smiles = Chem.MolToSmiles(mol, canonical=True)
        return (charged, smiles, index)
    return min(range(len(forms)), key=score)
