"""Optional electronic rearrangement attached to one rule step.

The model may name, for the products of the rule it just submitted, new bond
orders between atoms that are already bonded and new positions of unpaired
electrons and formal charges. This is not a reaction rule and is not in the
rule library. The engine does not enumerate or choose a rearrangement. It
only checks the one the model wrote:

* only bonds that exist in the rule product, order 1..3 before and after
  (no sigma bond formed or broken), no hydrogen, no atom added or removed;
* only atoms of the molecules the rule changed;
* per changed molecule: total charge unchanged; unpaired electrons unchanged
  or fewer by an even number. Where an electron pair ends up (a bond, a lone
  pair, a radical pair) is settled atom by atom below, so a lone pair may
  become a pi bond (C+-OH to C=OH+) or a carbocation and a carbanion of one
  molecule may close a C=C;
* per atom with unchanged charge: bond-order sum + unpaired electrons unchanged;
* per atom whose charge changes (by at most 1): its non-bonding electrons,
  outer electrons - charge - bond-order sum - unpaired, stay a non-negative
  even number and change by at most one pair. This is lone-pair bookkeeping,
  not an octet check.

Pool bonds are integer Kekule orders, so an aromatic ring is already written
as alternating single and double bonds; aromaticity is perceived again only
when a molecule is drawn.
"""

from __future__ import annotations

from rdkit import Chem

_KEYS = ('bonds', 'atoms')
_ATOM_KEYS = ('atom', 'unpaired_electrons', 'formal_charge')


def _problem(code, field, actual, expected, message):
    return {'code': code, 'field': 'electron_rearrangement' + (('.' + field) if field else ''),
            'actual': actual, 'expected': expected, 'message': message}


def requested(value):
    """True when the model wrote a rearrangement that is not empty."""
    if value in (None, {}, []):
        return False
    if isinstance(value, dict) and not value.get('bonds') and not value.get('atoms') and set(value) <= set(_KEYS):
        return False
    return True


def shape_problems(value):
    """Problems with how the rearrangement is written. Does not look at the pool."""
    if not requested(value):
        return []
    if not isinstance(value, dict):
        return [_problem('rearrangement_not_an_object', '', value,
                         '{"bonds": [...], "atoms": [...]}',
                         'electron_rearrangement is one object with bonds and atoms lists.')]
    problems = []
    for key in value:
        if key not in _KEYS:
            problems.append(_problem('rearrangement_unknown_field', key, value[key], 'bonds or atoms',
                                     f'{key} is not part of an electron rearrangement. Only bonds and atoms.'))
    bonds = value.get('bonds') or []
    atoms = value.get('atoms') or []
    if not isinstance(bonds, list):
        problems.append(_problem('rearrangement_bonds_invalid', 'bonds', bonds, 'a list',
                                 'bonds is a list of {"atoms": [x, y], "order": k}.'))
        bonds = []
    if not isinstance(atoms, list):
        problems.append(_problem('rearrangement_atoms_invalid', 'atoms', atoms, 'a list',
                                 'atoms is a list of {"atom": n, "unpaired_electrons": k, "formal_charge": q}.'))
        atoms = []
    seen = {}
    for i, item in enumerate(bonds):
        where = f'bonds[{i}]'
        ends = (item or {}).get('atoms') if isinstance(item, dict) else None
        order = (item or {}).get('order') if isinstance(item, dict) else None
        if isinstance(item, dict):
            for key in item:
                if key not in ('atoms', 'order'):
                    problems.append(_problem('rearrangement_unknown_field', f'{where}.{key}', item[key],
                                             'atoms and order', f'{key} is not part of a bond entry.'))
        if not (isinstance(ends, list) and len(ends) == 2 and all(type(x) is int and x >= 1 for x in ends)
                and ends[0] != ends[1]):
            problems.append(_problem('rearrangement_bond_atoms_invalid', where, ends,
                                     'two different pool atom numbers',
                                     'Each bond entry names two different atom numbers of the rule product.'))
            continue
        if type(order) is not int or not 1 <= order <= 3:
            code = 'rearrangement_breaks_sigma' if order == 0 else 'rearrangement_bond_order_invalid'
            problems.append(_problem(code, where, order, 'an integer bond order 1, 2 or 3',
                                     'A rearrangement keeps every bond. It only changes a bond order between 1 and 3. '
                                     'Breaking a sigma bond is a reaction step under a rule.'))
            continue
        pair = tuple(sorted(ends))
        if pair in seen and seen[pair] != order:
            problems.append(_problem('rearrangement_conflict', where, list(pair), 'one order per bond',
                                     f'Bond {pair[0]}-{pair[1]} is given two different orders.'))
        seen[pair] = order
    patches = {}
    for i, item in enumerate(atoms):
        where = f'atoms[{i}]'
        if not isinstance(item, dict):
            problems.append(_problem('rearrangement_atom_invalid', where, item,
                                     '{"atom": n, "unpaired_electrons": k, "formal_charge": q}',
                                     'Each atom entry is an object.'))
            continue
        n = item.get('atom')
        if type(n) is not int or n < 1:
            problems.append(_problem('rearrangement_atom_invalid', f'{where}.atom', n, 'a pool atom number',
                                     'Each atom entry names one atom number of the rule product.'))
            continue
        for key in item:
            if key in ('hydrogen', 'element'):
                problems.append(_problem('rearrangement_moves_hydrogen' if key == 'hydrogen' else 'rearrangement_changes_atom',
                                         f'{where}.{key}', item[key], 'unpaired_electrons and/or formal_charge only',
                                         'A rearrangement does not move hydrogen or change an atom. '
                                         'Moving a hydrogen is a reaction step under a rule.'))
            elif key not in _ATOM_KEYS:
                problems.append(_problem('rearrangement_unknown_field', f'{where}.{key}', item[key],
                                         'atom, unpaired_electrons, formal_charge', f'{key} is not part of an atom entry.'))
        patch = {}
        if 'unpaired_electrons' in item:
            value_u = item['unpaired_electrons']
            if type(value_u) is not int or value_u < 0:
                problems.append(_problem('rearrangement_atom_invalid', f'{where}.unpaired_electrons', value_u,
                                         'a non-negative integer', 'unpaired_electrons is a non-negative integer.'))
            else:
                patch['unpaired_electrons'] = value_u
        if 'formal_charge' in item:
            value_q = item['formal_charge']
            if type(value_q) is not int:
                problems.append(_problem('rearrangement_atom_invalid', f'{where}.formal_charge', value_q,
                                         'an integer', 'formal_charge is an integer.'))
            else:
                patch['formal_charge'] = value_q
        if not any(key in item for key in ('unpaired_electrons', 'formal_charge')):
            problems.append(_problem('rearrangement_atom_empty', where, item,
                                     'unpaired_electrons and/or formal_charge',
                                     f'The entry for atom {n} sets nothing.'))
        for key, val in patch.items():
            if key in patches.get(n, {}) and patches[n][key] != val:
                problems.append(_problem('rearrangement_conflict', where, n, f'one {key} per atom',
                                         f'Atom {n} is given two different {key} values.'))
        patches.setdefault(n, {}).update(patch)
    return problems


def _normalized(value):
    bonds = {}
    for item in value.get('bonds') or []:
        a, b = item['atoms']
        bonds[(a, b) if a < b else (b, a)] = item['order']
    atoms = {}
    for item in value.get('atoms') or []:
        patch = atoms.setdefault(item['atom'], {})
        for key in ('unpaired_electrons', 'formal_charge'):
            if key in item:
                patch[key] = item[key]
    return bonds, atoms


def _outer(element):
    return Chem.GetPeriodicTable().GetNOuterElecs(Chem.GetPeriodicTable().GetAtomicNumber(element))


def _canonical_drawings(molecules, bonds, atoms):
    """Strip exact alternate drawings of free O2. Never assign a spin term by redrawing."""
    from disk_backend.src.material_pool import _is_neutral_o2
    drawings = []
    for mol in molecules:
        if not _is_neutral_o2(mol) or mol.get('electronic_state') not in ('unknown', 'triplet', 'X3Sigma_g-'):
            continue
        pair = tuple(sorted(a['number'] for a in mol['atoms']))
        if bonds.get(pair) == 1 and all(atoms.get(n, {}).get('unpaired_electrons') == 1
                                        and not atoms[n].get('formal_charge') for n in pair):
            del bonds[pair]
            for n in pair:
                del atoms[n]
            drawings.append(dict(atoms=list(pair), electronic_state=mol['electronic_state']))
    return drawings


def check(raw_pool, raw_replaced, value):
    """Check the rearrangement against the rule product.

    raw_pool is the pool after the rule alone; raw_replaced is its replaced
    record. Returns (problems, bond_orders, atom_patches, changes). Every
    problem found is returned at once.
    """
    bonds_req, atoms_req = _normalized(value)
    product_ids = [row['mol_id'] for row in (raw_replaced or {}).get('new_molecules') or []]
    molecules = {mol['mol_id']: mol for mol in raw_pool.molecules if mol['mol_id'] in product_ids}
    where = {}
    for mol_id, mol in molecules.items():
        for atom in mol['atoms']:
            where[atom['number']] = mol_id
    all_atoms = {atom['number'] for mol in raw_pool.molecules for atom in mol['atoms']}
    problems = []
    for n in sorted(set(atoms_req) | {x for pair in bonds_req for x in pair}):
        if n not in where:
            problems.append(_problem(
                'rearrangement_outside_product', 'atoms', n,
                'an atom of a molecule this rule changed: ' + ', '.join(str(x) for x in sorted(where)),
                (f'Atom {n} is not in a molecule this rule changed. A rearrangement only touches the products of this step.'
                 if n in all_atoms else f'Atom {n} is not in the pool.')))
    if problems:
        return problems, {}, {}, None
    order = {}
    for mol in molecules.values():
        for bond in mol['bonds']:
            a, b = bond['atoms']
            order[(a, b) if a < b else (b, a)] = int(bond['order'])
    for pair, new in bonds_req.items():
        if where[pair[0]] != where[pair[1]] or pair not in order:
            problems.append(_problem(
                'rearrangement_forms_sigma', 'bonds', list(pair), 'a bond that exists in the rule product',
                f'Atoms {pair[0]} and {pair[1]} are not bonded in the rule product. '
                'A rearrangement does not form a bond. Forming a sigma bond is a reaction step under a rule.'))
    if problems:
        return problems, {}, {}, None
    atom_of = {atom['number']: atom for mol in molecules.values() for atom in mol['atoms']}
    sites = {}
    for mol in molecules.values():
        for site in mol.get('open_sites') or []:
            sites[site['atom']] = sites.get(site['atom'], 0) + 1

    def bond_sum(n, orders):
        return sum(v for (a, b), v in orders.items() if n in (a, b))

    drawings = _canonical_drawings(molecules.values(), bonds_req, atoms_req)
    new_order = dict(order)
    new_order.update(bonds_req)
    changed_bonds = [pair for pair, v in bonds_req.items() if order[pair] != v]
    changed_atoms = set()
    for n, patch in atoms_req.items():
        atom = atom_of[n]
        if any(int(atom.get(k) or 0) != v for k, v in patch.items()):
            changed_atoms.add(n)
    for pair in changed_bonds:
        changed_atoms.update(pair)
    if not drawings and not changed_bonds and not any(
            int(atom_of[n].get(k) or 0) != v for n, p in atoms_req.items() for k, v in p.items()):
        problems.append(_problem('rearrangement_changes_nothing', '', value,
                                 'at least one bond order, unpaired electron or charge different from the rule product',
                                 'This rearrangement is the same as the rule product. Omit it.'))
        return problems, {}, {}, None

    rows = []
    for n in sorted(changed_atoms):
        atom = atom_of[n]
        q0 = int(atom.get('formal_charge') or 0)
        u0 = int(atom.get('unpaired_electrons') or 0)
        q1 = atoms_req.get(n, {}).get('formal_charge', q0)
        u1 = atoms_req.get(n, {}).get('unpaired_electrons', u0)
        extra = int(atom.get('hydrogen') or 0) + sites.get(n, 0)
        s0 = bond_sum(n, order) + extra
        s1 = bond_sum(n, new_order) + extra
        outer = _outer(atom['element'])
        l0 = outer - q0 - s0 - u0
        l1 = outer - q1 - s1 - u1
        rows.append({'atom': n, 'element': atom['element'],
                     'bond_order_sum': [s0, s1], 'unpaired_electrons': [u0, u1],
                     'formal_charge': [q0, q1], 'nonbonding_electrons': [l0, l1]})
        if q0 == q1:
            if (s1 + u1) != (s0 + u0):
                problems.append(_problem(
                    'rearrangement_atom_not_conserved', f'atoms.{n}',
                    {'bond_order_sum': [s0, s1], 'unpaired_electrons': [u0, u1]},
                    'bond-order sum + unpaired electrons unchanged on an atom whose charge does not change',
                    f'On atom {n} the bond-order sum goes {s0} -> {s1} and unpaired electrons {u0} -> {u1}; '
                    f'their sum changes from {s0 + u0} to {s1 + u1}.'))
        else:
            if abs(q1 - q0) > 1 or l1 < 0 or l1 % 2 or abs(l1 - l0) > 2:
                problems.append(_problem(
                    'rearrangement_atom_not_conserved', f'atoms.{n}',
                    {'formal_charge': [q0, q1], 'bond_order_sum': [s0, s1], 'unpaired_electrons': [u0, u1],
                     'nonbonding_electrons': [l0, l1]},
                    'charge changes by at most 1; non-bonding electrons stay a non-negative even number and change by at most one pair',
                    f'On atom {n} the charge goes {q0} -> {q1}; its non-bonding electrons '
                    f'(outer electrons - charge - bond-order sum - unpaired) go {l0} -> {l1}.'))
    for mol_id, mol in molecules.items():
        members = {atom['number'] for atom in mol['atoms']}
        q0 = sum(int(a.get('formal_charge') or 0) for a in mol['atoms'])
        u0 = sum(int(a.get('unpaired_electrons') or 0) for a in mol['atoms'])
        q1 = sum(atoms_req.get(a['number'], {}).get('formal_charge', int(a.get('formal_charge') or 0)) for a in mol['atoms'])
        u1 = sum(atoms_req.get(a['number'], {}).get('unpaired_electrons', int(a.get('unpaired_electrons') or 0)) for a in mol['atoms'])
        if q0 != q1:
            problems.append(_problem(
                'rearrangement_charge_not_conserved', mol_id, {'before': q0, 'after': q1},
                'the same total charge on this molecule',
                f'The total charge of {mol_id} goes {q0} -> {q1}. A rearrangement moves charge; it does not create it.'))
        du = u1 - u0
        if du > 0 or du % 2:
            problems.append(_problem(
                'rearrangement_radical_count', mol_id,
                {'unpaired_electrons': [u0, u1]},
                'unpaired electrons unchanged, or fewer by an even number (they pair up)',
                f'On {mol_id} unpaired electrons go {u0} -> {u1}. '
                'Unpaired electrons can move or pair up two at a time; they cannot appear.'))
    if problems:
        return problems, {}, {}, None
    changes = {
        'bonds': [{'atoms': list(pair), 'order': [order[pair], bonds_req[pair]]} for pair in sorted(changed_bonds)],
        'atoms': rows,
        **({'notation_only': drawings} if drawings else {}),
    }
    return [], {pair: bonds_req[pair] for pair in changed_bonds}, atoms_req, changes


def merge(edits, bond_orders, atom_patches):
    """One edit list on the original pool: the rule edits, then the rearrangement on top."""
    bonds = {}
    for item in edits['bond_changes']:
        a, b = item['atoms']
        bonds[(a, b) if a < b else (b, a)] = item['order']
    bonds.update(bond_orders)
    bond_changes = [{'atoms': list(pair), 'order': v} for pair, v in sorted(bonds.items())]
    atoms = {}
    for item in edits['atom_changes']:
        atoms[item['atom']] = {k: v for k, v in item.items() if k != 'atom'}
    for n, patch in atom_patches.items():
        atoms.setdefault(n, {}).update(patch)
    atom_changes = [{'atom': n, **patch} for n, patch in sorted(atoms.items()) if patch]
    return {'bond_changes': bond_changes, 'atom_changes': atom_changes, 'new_atoms': edits['new_atoms'],
            'state_changes': edits.get('state_changes') or []}
