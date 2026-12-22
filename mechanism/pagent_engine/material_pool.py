"""Current material pool, continuation ports and persistent atom identities.

The pool is one complete state. Atom numbers are identity and never change once
assigned. Each connected structure is one molecule instance with its own mol_id.
mol_id is not identity. After a reaction, each resulting piece of the reacting
molecules receives a new mol_id. Open connection sites are not atoms. Overall
electronic state belongs to the molecule. Hydrogen info on an atom is not a
numbered hydrogen; a numbered hydrogen is an atom of element H.

This module does not decide whether a supplement is an allowed supply, and it
does not decide whether a reaction is chemically legal. Those checks belong to
the already-set supply rules and to verification. This module only stores the
pool and applies the three operations. Every operation returns the complete
pool. On failure the pool is unchanged and every reason is returned.
"""
from copy import deepcopy
import re

SITE_RE = re.compile(r'^s([1-9][0-9]*)$')
MOL_RE = re.compile(r'^mol_([1-9][0-9]*)$')


def _problem(code, field, value, expected, message):
    return {'code': code, 'field': field, 'value': value,
            'expected': expected, 'message': message}


def _site_n(site):
    match = SITE_RE.fullmatch(site or '')
    return int(match.group(1)) if match else None


def _mol_n(mol_id):
    match = MOL_RE.fullmatch(mol_id or '')
    return int(match.group(1)) if match else None


def _remap_frame(atom, number):
    if 'tetrahedral' in atom:
        atom['tetrahedral'] = list(map(number, atom['tetrahedral']))
    if 'double_stereo' in atom:
        frame = atom['double_stereo']
        atom['double_stereo'] = dict(other=number(frame['other']), ligand=number(frame['ligand']),
                                     side=frame['side'])


def _number_ligands(atoms, numbers):
    for atom in atoms:
        _remap_frame(atom, lambda n: numbers[n] if n >= 0 else n)


def fill_port(atom, slot, neighbour):
    """A port becomes a real ligand at exactly the same position in the local frame."""
    if slot is not None:
        _remap_frame(atom, lambda n: neighbour if n == slot else n)


def double_frames(molecule):
    """Yield both endpoints, their reference ligands, and their relative side."""
    frames = {a['number']:a['double_stereo'] for a in molecule['atoms'] if 'double_stereo' in a}
    doubles = {frozenset(b['atoms']) for b in molecule['bonds'] if b['order'] == 2}
    for i, a in frames.items():
        j = a['other']
        if j not in frames or frames[j]['other'] != i:
            raise ValueError('Incomplete double-bond stereo frame')
        if i < j and frozenset((i, j)) in doubles:
            b = frames[j]
            yield i, j, a['ligand'], b['ligand'], a['side'] == b['side']


def _sort_atoms(atoms):
    return sorted(atoms, key=lambda atom: atom['number'])


def _sort_bonds(bonds):
    out = []
    for bond in bonds:
        a, b = bond['atoms']
        item = dict(bond)
        item['atoms'] = [a, b] if a < b else [b, a]
        out.append(item)
    return sorted(out, key=lambda bond: tuple(bond['atoms']))


def _sort_sites(sites):
    return sorted(sites, key=lambda site: (_site_n(site['site']) or 0, site['atom']))


def _components(numbers, bonds):
    parent = {n: n for n in numbers}

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in bonds:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    groups = {}
    for n in numbers:
        groups.setdefault(find(n), []).append(n)
    return sorted(groups.values(), key=lambda nums: min(nums))


class MaterialPool:
    """The current material pool."""

    def __init__(self):
        self.established = False
        self.max_atom_number = 0
        self.next_mol_number = 1
        self.molecules = []
        self.repeat_units = []
        self.sample = None

    def copy(self):
        return deepcopy(self)

    def _restore(self, previous):
        self.established = previous.established
        self.max_atom_number = previous.max_atom_number
        self.next_mol_number = previous.next_mol_number
        self.molecules = previous.molecules
        self.repeat_units = previous.repeat_units
        self.sample = previous.sample

    def complete(self):
        """The complete pool returned to the model. Not paged."""
        molecules = []
        for mol in self.molecules:
            row = {
                'mol_id': mol['mol_id'],
                'atoms': [dict(a) for a in _sort_atoms(mol['atoms'])],
                'bonds': [dict(b) for b in _sort_bonds(mol['bonds'])],
                'open_sites': [dict(s) for s in _sort_sites(mol['open_sites'])],
            }
            if mol.get('electronic_state') not in (None, '') and _is_neutral_o2(mol):
                row['electronic_state'] = mol['electronic_state']
            if mol.get('structure_attributes'):
                row['structure_attributes'] = dict(mol['structure_attributes'])
            if mol.get('atom_origin'):
                row['atom_origin'] = {str(n): dict(v) for n, v in sorted(mol['atom_origin'].items())}
            molecules.append(row)
        molecules.sort(key=lambda row: _mol_n(row['mol_id']) or 0)
        return {
            'established': self.established,
            'molecule_count': len(molecules),
            'max_assigned_atom_number': self.max_atom_number,
            'next_molecule_number': self.next_mol_number,
            'molecules': molecules,
            **({'repeat_units': deepcopy(self.repeat_units)} if self.repeat_units else {}),
            **({'sample': deepcopy(self.sample)} if self.sample else {}),
        }

    def _molecule(self, mol_id):
        for mol in self.molecules:
            if mol['mol_id'] == mol_id:
                return mol
        return None

    def _atom_index(self):
        index = {}
        for mol in self.molecules:
            for atom in mol['atoms']:
                index[atom['number']] = (mol, atom)
        return index

    def _new_mol_id(self):
        mol_id = f"mol_{self.next_mol_number}"
        self.next_mol_number += 1
        return mol_id

    def _allocate_atoms(self, atoms):
        """New atoms receive M+1, M+2, ... in list order. Existing numbers stay."""
        numbered = []
        n = self.max_atom_number
        for atom in atoms:
            n += 1
            item = dict(atom)
            item.pop('number', None)
            item['number'] = n
            numbered.append(item)
        self.max_atom_number = n
        return numbered

    @staticmethod
    def _atom_problems(atom, field):
        problems = []
        if not isinstance(atom, dict):
            return [_problem('atom_not_an_object', field, atom,
                             'element, formal_charge, unpaired_electrons, hydrogen',
                             'Each atom must be an object.')]
        element = atom.get('element')
        if not isinstance(element, str) or not element:
            problems.append(_problem('atom_element_missing', field, element, 'a chemical element symbol',
                                     'Each atom needs an element symbol.'))
        spec = (
            ('formal_charge', 'an integer formal charge', True),
            ('unpaired_electrons', 'a non-negative integer count of unpaired electrons', False),
            ('hydrogen', 'a non-negative integer hydrogen count on this atom; a numbered H is a separate atom', False),
        )
        for key, expected, allow_negative in spec:
            value = atom.get(key)
            if type(value) is not int:
                problems.append(_problem(f'atom_{key}_invalid', field, value, expected,
                                         f'Each atom needs {expected}.'))
            elif value < 0 and not allow_negative:
                problems.append(_problem(f'atom_{key}_negative', field, value, expected,
                                         f'{key} cannot be negative.'))
        return problems

    @staticmethod
    def _bond_and_site_problems(n, bonds, open_sites, field, *, require_connected):
        problems = []
        built_bonds = []
        seen_pairs = set()
        for i, bond in enumerate(bonds or []):
            where = f'{field}.bonds[{i}]'
            ends = (bond or {}).get('atoms')
            order = (bond or {}).get('order')
            if not (isinstance(ends, (list, tuple)) and len(ends) == 2 and
                    all(type(x) is int for x in ends)):
                problems.append(_problem('bond_atoms_invalid', where, ends,
                                         'two 0-based indexes into the added atoms',
                                         'Each bond names its two atoms as indexes into the added atom list.'))
                continue
            a, b = ends
            if a == b or not (0 <= a < n and 0 <= b < n):
                problems.append(_problem('bond_atoms_out_of_range', where, ends,
                                         f'two different indexes from 0 to {n - 1}',
                                         'A bond must join two different added atoms.'))
                continue
            if type(order) is not int or order < 1:
                problems.append(_problem('bond_order_invalid', where, order,
                                         'an integer bond order of at least 1',
                                         'Each bond needs an integer bond order of at least 1.'))
                continue
            pair = (a, b) if a < b else (b, a)
            if pair in seen_pairs:
                problems.append(_problem('bond_duplicated', where, ends,
                                         'at most one bond between two atoms',
                                         'Two added atoms already have a bond.'))
                continue
            seen_pairs.add(pair)
            built_bonds.append({'atoms': [a, b], 'order': order})
        built_sites = []
        seen_sites = set()
        for i, site in enumerate(open_sites or []):
            where = f'{field}.open_sites[{i}]'
            label = (site or {}).get('site')
            atom = (site or {}).get('atom')
            sn = None
            if label in (None, ''):
                sn = None
            else:
                sn = _site_n(label) if isinstance(label, str) else None
                if sn is None:
                    problems.append(_problem('open_site_label_invalid', where, label,
                                             'sN with N a positive integer, or omit site to number it',
                                             'An open site is sN, and N is a positive integer. It is not an atom number.'))
                elif label in seen_sites:
                    problems.append(_problem('open_site_duplicated', where, label,
                                             'a site number not already used on this molecule',
                                             f'Site {label} is listed twice.'))
                    continue
                else:
                    seen_sites.add(label)
            if type(atom) is not int or not (0 <= atom < n):
                problems.append(_problem('open_site_atom_invalid', where, atom,
                                         f'an index from 0 to {n - 1} of a real added atom',
                                         'An open site must attach to one real atom of the added structure.'))
                continue
            if label not in (None, '') and sn is None:
                continue
            built_sites.append({'site': None if label in (None, '') else f's{sn}',
                                'n': sn, 'atom': atom, 'stereo_slot': site.get('stereo_slot')})
        if require_connected and n:
            pairs = [tuple(bond['atoms']) for bond in built_bonds]
            if len(_components(list(range(n)), pairs)) != 1:
                problems.append(_problem('species_not_connected', field, None,
                                         'one connected structure',
                                         'An independent species must be one connected structure. '
                                         'Disconnected pieces are separate species and are added one at a time.'))
        return problems, built_bonds, built_sites

    def _assign_sites(self, mol, sites, index_to_number):
        """Keep written sN when free. Otherwise continue from the molecule's existing sites. Never reuse a closed number."""
        problems = []
        taken = set(mol['used_site_numbers'])
        next_n = max(taken, default=0) + 1
        added = []
        for site in sites:
            sn = site['n']
            if sn is None:
                sn = next_n
            elif sn in taken:
                problems.append(_problem('open_site_number_used', 'open_sites', site['site'],
                                         'a site number not already used on this molecule, including closed sites of this molecule',
                                         f"{site['site']} is already used on this molecule. "
                                         'Omit the site label to let the pool assign the next number, or use a free sN.'))
                continue
            taken.add(sn)
            next_n = max(next_n, sn + 1)
            added.append({'site': f's{sn}', 'atom': index_to_number[site['atom']]})
            if site['stereo_slot'] is not None:
                added[-1]['stereo_slot'] = site['stereo_slot']
        return problems, added

    def _require_established(self):
        if self.established:
            return []
        return [_problem('pool_not_established', 'pool', False, 'the material pool already established',
                         'The material pool has not been established. Establish it once. n is unchanged.')]

    def establish(self, species):
        """Establish the pool once. Each item is one connected species.

        If every atom already has a positive number, those numbers are kept when
        they are unique across the pool. Otherwise the pool assigns 1, 2, ... in
        order. Written sN are kept when unique on that molecule; omitted sites
        continue from that molecule. On failure the pool stays not established.
        """
        previous = self.copy()
        if self.established:
            return [_problem('pool_already_established', 'pool', True,
                             'establish the pool only once',
                             'The material pool has already been established. It can be established only once. '
                             'Use supplement or expansion afterwards.')], previous.complete()
        if not species:
            return [_problem('pool_has_no_species', 'species', species, 'at least one connected species',
                             'Establishing the pool needs at least one connected species.')], self.complete()
        problems = []
        given = []
        for i, item in enumerate(species):
            atoms = list((item or {}).get('atoms') or [])
            numbers = [atom.get('number') if isinstance(atom, dict) else None for atom in atoms]
            has_any = any(type(n) is int and n >= 1 for n in numbers)
            has_all = bool(numbers) and all(type(n) is int and n >= 1 for n in numbers)
            if has_any and not has_all:
                problems.append(_problem('atom_numbers_partial', f'species[{i}].atoms', numbers,
                                         'either every atom already has a unique positive number, or none of them does',
                                         'When establishing, either every atom already has its number, or the pool assigns every number.'))
            given.append(numbers if has_all else None)
        if problems:
            return problems, self.complete()
        keep_numbers = all(row is not None for row in given)
        used = set()
        if keep_numbers:
            for i, numbers in enumerate(given):
                if len(numbers) != len(set(numbers)):
                    problems.append(_problem('atom_number_duplicated', f'species[{i}].atoms', numbers,
                                             'unique positive atom numbers',
                                             'Written atom numbers on this species are not unique.'))
                clash = [n for n in numbers if n in used]
                if clash:
                    problems.append(_problem('atom_number_reused', f'species[{i}].atoms', clash,
                                             'atom numbers not used elsewhere in this pool',
                                             'These written atom numbers are already used by another species.'))
                used.update(numbers)
        built = []
        for i, item in enumerate(species):
            field = f'species[{i}]'
            atoms = list(item.get('atoms') or [])
            if not atoms:
                problems.append(_problem('species_has_no_atoms', field, atoms, 'at least one atom',
                                         'Each species needs at least one atom.'))
                continue
            for j, atom in enumerate(atoms):
                problems.extend(self._atom_problems(atom, f'{field}.atoms[{j}]'))
            extra, bonds, sites = self._bond_and_site_problems(
                len(atoms), item.get('bonds'), item.get('open_sites'), field, require_connected=True)
            problems.extend(extra)
            if extra or any(self._atom_problems(atom, '') for atom in atoms):
                continue
            if keep_numbers:
                numbered = []
                for atom, number in zip(atoms, given[i]):
                    row = dict(atom)
                    row['number'] = number
                    numbered.append(row)
            else:
                numbered = self._allocate_atoms(atoms)
            index_to_number = {j: atom['number'] for j, atom in enumerate(numbered)}
            _number_ligands(numbered, index_to_number)
            mol = {
                'mol_id': self._new_mol_id(),
                'atoms': numbered,
                'bonds': [{'atoms': [index_to_number[bond['atoms'][0]], index_to_number[bond['atoms'][1]]],
                           'order': bond['order']}
                          for bond in bonds],
                'open_sites': [],
                'used_site_numbers': set(),
                'electronic_state': item.get('electronic_state'),
                'structure_attributes': dict(item.get('structure_attributes') or {}),
                'atom_origin': {int(k): dict(v) for k, v in (item.get('atom_origin') or {}).items()},
            }
            site_problems, real_sites = self._assign_sites(mol, sites, index_to_number)
            problems.extend(site_problems)
            mol['open_sites'] = real_sites
            mol['used_site_numbers'] = {_site_n(site['site']) for site in real_sites}
            if not _is_neutral_o2(mol):
                mol['electronic_state'] = None
            built.append(mol)
        if problems:
            self._restore(previous)
            return problems, self.complete()
        if keep_numbers:
            self.max_atom_number = max(used)
        self.molecules = built
        self.established = True
        return [], self.complete()

    def supplement(self, atoms, bonds=None, open_sites=None, electronic_state=None,
                   structure_attributes=None, atom_origin=None):
        """Add one independent connected species. New mol_id. New atoms from M+1 in list order.

        Existing molecules and atom numbers are unchanged. Not a chemical reaction.
        """
        previous = self.copy()
        problems = self._require_established()
        atoms = list(atoms or [])
        if not atoms:
            problems.append(_problem('species_has_no_atoms', 'atoms', atoms, 'at least one atom',
                                     'An independent species needs at least one atom.'))
        for i, atom in enumerate(atoms):
            problems.extend(self._atom_problems(atom, f'atoms[{i}]'))
        extra, built_bonds, built_sites = self._bond_and_site_problems(
            len(atoms), bonds, open_sites, 'species', require_connected=True)
        problems.extend(extra)
        if problems:
            return problems, previous.complete(), None
        numbered = self._allocate_atoms(atoms)
        index_to_number = {i: atom['number'] for i, atom in enumerate(numbered)}
        _number_ligands(numbered, index_to_number)
        mol = {
            'mol_id': self._new_mol_id(),
            'atoms': numbered,
            'bonds': [{'atoms': [index_to_number[bond['atoms'][0]], index_to_number[bond['atoms'][1]]],
                       'order': bond['order']}
                      for bond in built_bonds],
            'open_sites': [],
            'used_site_numbers': set(),
            'electronic_state': electronic_state,
            'structure_attributes': dict(structure_attributes or {}),
            'atom_origin': {index_to_number[int(i)]: dict(v) for i, v in (atom_origin or {}).items()},
        }
        site_problems, real_sites = self._assign_sites(mol, built_sites, index_to_number)
        if site_problems:
            self._restore(previous)
            return site_problems, self.complete(), None
        mol['open_sites'] = real_sites
        mol['used_site_numbers'] = {_site_n(site['site']) for site in real_sites}
        if not _is_neutral_o2(mol):
            mol['electronic_state'] = None
        self.molecules.append(mol)
        added = {'mol_id': mol['mol_id'],
                 'atoms': [atom['number'] for atom in numbered],
                 'open_sites': [site['site'] for site in real_sites]}
        return [], self.complete(), added

    def expand(self, mol_id, attachments, atoms, bonds=None, new_open_sites=None,
               electronic_state=None, structure_attributes=None, atom_origin=None):
        """Expand one molecule at one or more of its open sites. Keep that mol_id.

        attachments: [{site, atom, order?, mol_id?}] where atom indexes the added
        atoms. A connected addition may close sites on several fragments of the
        same material. They join the selected molecule, with its existing site
        numbers preserved. New atoms receive M+1 in list order.
        New open sites continue from this molecule's existing site numbers.
        Written sN is kept only when that number was never used on this molecule.
        Existing atom numbers are unchanged. Not a chemical reaction.
        """
        previous = self.copy()
        problems = self._require_established()
        mol = self._molecule(mol_id) if not problems else None
        if not problems and mol is None:
            problems.append(_problem('molecule_not_in_pool', 'mol_id', mol_id,
                                     'the mol_id of a molecule currently in the pool',
                                     f'{mol_id} is not a molecule in the current pool. Read the mol_id from the complete pool.'))
        atoms = list(atoms or [])
        if not atoms:
            problems.append(_problem('expansion_has_no_atoms', 'atoms', atoms, 'at least one added atom',
                                     'Expansion adds at least one atom.'))
        for i, atom in enumerate(atoms):
            problems.extend(self._atom_problems(atom, f'atoms[{i}]'))
        owners = {(a or {}).get('mol_id', mol_id) for a in attachments or []}
        extra, built_bonds, built_sites = self._bond_and_site_problems(
            len(atoms), bonds, new_open_sites, 'added', require_connected=len(owners) > 1)
        problems.extend(extra)
        if not attachments:
            problems.append(_problem('expansion_has_no_sites', 'attachments', attachments,
                                     'at least one open site of that molecule',
                                     'Expansion names at least one open site of the molecule and the added atom each site connects to.'))
        if owners and mol_id not in owners:
            problems.append(_problem('expansion_has_no_sites', 'attachments', mol_id,
                                     'a site on the selected molecule', 'The selected molecule must participate.'))
        fragments = [m for m in self.molecules if m['mol_id'] in owners]
        open_by_site = {(m['mol_id'], s['site']): s for m in fragments for s in m['open_sites']}
        attach_ok = []
        seen = set()
        n_added = len(atoms)
        for i, item in enumerate(attachments or []):
            where = f'attachments[{i}]'
            site = (item or {}).get('site')
            atom = (item or {}).get('atom')
            order = (item or {}).get('order', 1)
            ok = True
            owner = (item or {}).get('mol_id', mol_id)
            address = owner, site
            if address not in open_by_site:
                available = sorted(s for mid, s in open_by_site if mid == owner)
                problems.append(_problem('open_site_not_open', where, site, available,
                                         f'{site} is not an open site of {owner} in the current pool.'))
                ok = False
            elif address in seen:
                problems.append(_problem('open_site_expanded_twice', where, site,
                                         'each open site at most once in this expansion',
                                         f'{site} is named twice in this expansion.'))
                ok = False
            else:
                seen.add(address)
            if type(atom) is not int or not (0 <= atom < n_added):
                problems.append(_problem('attachment_atom_invalid', where, atom,
                                         f'an index from 0 to {max(n_added - 1, 0)} of an added atom',
                                         'Each attachment names the added atom the open site connects to.'))
                ok = False
            if type(order) is not int or order < 1:
                problems.append(_problem('attachment_order_invalid', where, order,
                                         'an integer bond order of at least 1',
                                         'The bond from the open site\'s real atom to the added atom needs a bond order of at least 1.'))
                ok = False
            if ok:
                attach_ok.append({'address': address, 'atom': atom, 'order': order, 'slot': item.get('stereo_slot')})
        if not problems:
            attached = set()
            pairs = [tuple(b['atoms']) for b in built_bonds]
            pending = list(range(n_added))
            # Grow from atoms that an open site connects to, across added bonds.
            frontier = [item['atom'] for item in attach_ok]
            attached.update(frontier)
            changed = True
            while changed:
                changed = False
                for a, b in pairs:
                    if a in attached and b not in attached:
                        attached.add(b)
                        changed = True
                    elif b in attached and a not in attached:
                        attached.add(a)
                        changed = True
            missing = sorted(set(pending) - attached)
            if missing:
                problems.append(_problem('expansion_atom_not_connected', 'atoms', missing,
                                         'every added atom connected to the molecule through the named sites and the added bonds',
                                         'These added atoms would not be connected to the molecule after this expansion.'))
        if problems:
            return problems, previous.complete(), None
        numbered = self._allocate_atoms(atoms)
        index_to_number = {i: atom['number'] for i, atom in enumerate(numbered)}
        _number_ligands(numbered, index_to_number)
        existing = {a['number']: a for m in fragments for a in m['atoms']}
        mol['atoms'].extend(numbered)
        for bond in built_bonds:
            a, b = bond['atoms']
            mol['bonds'].append({'atoms': [index_to_number[a], index_to_number[b]], 'order': bond['order']})
        closed = []
        for item in attach_ok:
            site = open_by_site[item['address']]
            incoming = numbered[item['atom']]
            fill_port(existing[site['atom']], site.get('stereo_slot'), incoming['number'])
            fill_port(incoming, item['slot'], site['atom'])
            mol['bonds'].append({'atoms': [site['atom'], incoming['number']], 'order': item['order']})
            if item['address'][0] == mol_id:
                closed.append(site['site'])
        mol['open_sites'] = [s for s in mol['open_sites'] if s['site'] not in closed]
        # The new piece can reconnect fragments split by an earlier chemical edit.
        # Keep the old atom numbers and the stable boundary on every surviving site.
        merged = []
        for other in fragments:
            if other is mol:
                continue
            mid = other['mol_id']
            merged.append(mid)
            mol['atoms'].extend(other['atoms'])
            mol['bonds'].extend(other['bonds'])
            mol['atom_origin'].update(other['atom_origin'])
            for site in other['open_sites']:
                if (mid, site['site']) not in seen:
                    sn = max(mol['used_site_numbers'], default=0) + 1
                    mol['used_site_numbers'].add(sn)
                    mol['open_sites'].append({**site, 'site': f's{sn}'})
        if merged:
            self.molecules = [m for m in self.molecules if m['mol_id'] not in merged]
        site_problems, added_sites = self._assign_sites(mol, built_sites, index_to_number)
        if site_problems:
            self._restore(previous)
            return site_problems, self.complete(), None
        mol['open_sites'].extend(added_sites)
        mol['used_site_numbers'].update(_site_n(site['site']) for site in added_sites)
        if electronic_state is not None:
            mol['electronic_state'] = electronic_state if _is_neutral_o2(mol) else None
        if structure_attributes:
            mol.setdefault('structure_attributes', {}).update(structure_attributes)
        if atom_origin:
            for i, value in atom_origin.items():
                mol.setdefault('atom_origin', {})[index_to_number[int(i)]] = dict(value)
        added = {'mol_id': mol_id, 'closed_sites': closed,
                 'atoms': [atom['number'] for atom in numbered],
                 'open_sites': [site['site'] for site in added_sites]}
        if merged:
            added['merged_mol_ids'] = merged
        return [], self.complete(), added

    def apply_reaction(self, bond_changes=None, atom_changes=None, new_atoms=None, state_changes=None, *, vertical=False):
        """Apply accepted chemical edits. Atom numbers of existing atoms never change.

        state_changes is the one electronic-state channel, and it is only for O2:
        [{'atom': n, 'electronic_state': term}] sets the electronic state of the
        neutral O2 molecule that holds atom n after the reaction. That is either
        an O2 already in the pool that the reaction does not edit, or an O2 that
        the same reaction forms. The state belongs to that molecule. An atom that
        is not in a neutral O2 after the reaction is rejected.

        new_atoms are added by this pool as M+1, M+2, ... in the order given.
        Each is bonded to named atoms already in the pool. The caller does not
        assign those new numbers.

        Molecules that do not participate keep their mol_id and their open sites.
        Each connected piece of the participating molecules, in order of its
        smallest atom number, receives the next new mol_id. Open sites that remain
        on a new piece are numbered s1, s2, ... by the atom they attach to. The
        electronic state of a new piece is not guessed. This does not check the
        reaction against the rule library.
        """
        previous = self.copy()
        problems = self._require_established()
        index = self._atom_index()
        touched = set()
        pair_changes = {}
        for i, change in enumerate(bond_changes or []):
            where = f'bond_changes[{i}]'
            ends = (change or {}).get('atoms')
            order = (change or {}).get('order')
            if not (isinstance(ends, (list, tuple)) and len(ends) == 2 and
                    all(type(x) is int for x in ends) and ends[0] != ends[1]):
                problems.append(_problem('bond_change_atoms_invalid', where, ends,
                                         'two different atom numbers currently in the pool',
                                         'Each bond change names two different atoms by their numbers in the current pool.'))
                continue
            a, b = ends
            for n in (a, b):
                if n not in index:
                    problems.append(_problem('atom_not_in_pool', where, n,
                                             'an atom number currently in the pool',
                                             f'Atom {n} is not in the current pool. Read atom numbers from the complete pool.'))
                else:
                    touched.add(n)
            if type(order) is not int or order < 0:
                problems.append(_problem('bond_change_order_invalid', where, order,
                                         'an integer bond order of at least 1, or 0 to remove the bond',
                                         'A bond change needs a bond order of at least 1, or 0 to remove the bond.'))
                continue
            pair = (a, b) if a < b else (b, a)
            if pair in pair_changes and pair_changes[pair] != order:
                problems.append(_problem('bond_change_conflict', where, list(pair),
                                         'one order for each pair of atoms',
                                         f'Atoms {pair[0]} and {pair[1]} are given two different bond orders in this reaction.'))
            pair_changes[pair] = order
        atom_patches = {}
        for i, change in enumerate(atom_changes or []):
            where = f'atom_changes[{i}]'
            n = (change or {}).get('atom')
            if type(n) is not int or n not in index:
                problems.append(_problem('atom_not_in_pool', where, n,
                                         'an atom number currently in the pool',
                                         f'Atom {n} is not in the current pool. Read atom numbers from the complete pool.'))
                continue
            touched.add(n)
            patch = {}
            for key in ('formal_charge', 'unpaired_electrons', 'hydrogen'):
                if key not in (change or {}):
                    continue
                value = change[key]
                if type(value) is not int or (key != 'formal_charge' and value < 0):
                    problems.append(_problem(f'atom_{key}_invalid', where, value,
                                             'an integer, and not negative except for formal charge',
                                             f'{key} must be an integer.'))
                else:
                    patch[key] = value
            if not patch:
                problems.append(_problem('atom_change_empty', where, change,
                                         'formal_charge, unpaired_electrons and/or hydrogen',
                                         'An atom change must set at least one of formal charge, unpaired electrons, or hydrogen info.'))
                continue
            if n in atom_patches:
                for key, value in patch.items():
                    if key in atom_patches[n] and atom_patches[n][key] != value:
                        problems.append(_problem('atom_change_conflict', where, n,
                                                 'one value for each property of an atom',
                                                 f'Atom {n} is given two different {key} values in this reaction.'))
            atom_patches.setdefault(n, {}).update(patch)
        added = []
        for i, spec in enumerate(new_atoms or []):
            where = f'new_atoms[{i}]'
            element = (spec or {}).get('element')
            if not isinstance(element, str) or not element or element == '*':
                problems.append(_problem('new_atom_element_invalid', where, element,
                                         'a real element',
                                         'A new atom must be a real element. An open site is not an atom.'))
                continue
            patch = {'element': element, 'formal_charge': 0, 'unpaired_electrons': 0, 'hydrogen': 0}
            for key in ('formal_charge', 'unpaired_electrons', 'hydrogen'):
                if key not in (spec or {}):
                    continue
                value = spec[key]
                if type(value) is not int or (key != 'formal_charge' and value < 0):
                    problems.append(_problem(f'new_atom_{key}_invalid', where, value,
                                             'an integer, and not negative except for formal charge',
                                             f'{key} must be an integer.'))
                else:
                    patch[key] = value
            links = []
            for j, link in enumerate((spec or {}).get('bonded_to') or []):
                n = (link or {}).get('atom')
                order = (link or {}).get('order')
                earlier = (link or {}).get('new_atom')
                if n is None and type(earlier) is int and 0 <= earlier < i and type(order) is int and order >= 1:
                    # A bond to an earlier new atom of this same reaction, as in H2.
                    links.append((('new', earlier), order))
                    continue
                if type(n) is not int:
                    problems.append(_problem('new_atom_bond_invalid', f'{where}.bonded_to[{j}]', link,
                                             'an atom number currently in the pool, and an integer bond order of at least 1',
                                             'Each new atom names the pool atoms it is bonded to.'))
                    continue
                if n not in index:
                    problems.append(_problem('atom_not_in_pool', f'{where}.bonded_to[{j}]', n,
                                             'an atom number currently in the pool',
                                             f'Atom {n} is not in the current pool. Read atom numbers from the complete pool.'))
                else:
                    touched.add(n)
                if type(order) is not int or order < 1:
                    problems.append(_problem('new_atom_bond_order_invalid', f'{where}.bonded_to[{j}]', order,
                                             'an integer bond order of at least 1',
                                             'A new atom is added with a bond order of at least 1.'))
                    continue
                links.append((n, order))
            if not links and not (spec or {}).get('free') and not any((later or {}).get('new_atom') == i
                                     for other in (new_atoms or [])[i + 1:]
                                     for later in ((other or {}).get('bonded_to') or [])):
                problems.append(_problem('new_atom_not_bonded', where, spec,
                                         'bonded_to naming at least one pool atom',
                                         'A new atom must be bonded to an atom already in the pool.'))
            added.append((patch, links))
        edited = set(touched)
        state_of_mol = {}
        state_of_atom = {}
        for i, change in enumerate(state_changes or []):
            where = f'state_changes[{i}]'
            n = (change or {}).get('atom')
            value = (change or {}).get('electronic_state')
            if type(n) is not int or n not in index:
                problems.append(_problem('atom_not_in_pool', where, n,
                                         'an atom number currently in the pool',
                                         f'Atom {n} is not in the current pool. Read atom numbers from the complete pool.'))
                continue
            mol = index[n][0]
            if not isinstance(value, str) or not value:
                problems.append(_problem('state_change_value_invalid', where, value,
                                         'the name of an electronic state',
                                         'A state change names the electronic state the O2 molecule is in after the step.'))
                continue
            if any(a['number'] in edited for a in mol['atoms']):
                # The reaction edits this molecule: the state goes to the O2 it forms.
                state_of_atom[n] = (where, value)
                continue
            if not _is_neutral_o2(mol):
                problems.append(_problem('state_change_not_o2', where, n,
                                         'an atom of a neutral O2 molecule',
                                         f'Atom {n} is not in a neutral O2 molecule. Only O2 takes an electronic-state change.'))
                continue
            state_of_mol[mol['mol_id']] = value
            touched.add(n)
        if not (bond_changes or atom_changes or new_atoms or state_changes):
            problems.append(_problem('reaction_has_no_changes', 'arguments', None,
                                     'at least one bond change, atom change, or new atom',
                                     'A chemical reaction must change a bond, a formal charge, a radical, or hydrogen info.'))
        if problems:
            return problems, previous.complete(), None
        participating = []
        seen_mol = set()
        for n in sorted(touched):
            mol = index[n][0]
            if mol['mol_id'] not in seen_mol:
                seen_mol.add(mol['mol_id'])
                participating.append(mol)
        consumed = [mol['mol_id'] for mol in participating]
        atoms_by_number = {}
        bonds_by_pair = {}
        sites_by_atom = {}
        origins = {}
        for mol in participating:
            for atom in mol['atoms']:
                atoms_by_number[atom['number']] = dict(atom)
            for bond in mol['bonds']:
                a, b = bond['atoms']
                pair = (a, b) if a < b else (b, a)
                bonds_by_pair[pair] = bond['order']
            for site in mol['open_sites']:
                sites_by_atom.setdefault(site['atom'], []).append(site)
            origins.update(mol.get('atom_origin') or {})
        # The primitives specify no stereochemical outcome at a reacting centre.
        # Keep every unaffected local frame, including those on split fragments.
        # The vertical Lewis projection keeps the original nuclear frame.
        # A suspended E/Z assignment is only read while the bond is double.
        for n in (() if vertical else touched):
            atoms_by_number[n].pop('tetrahedral', None)
            frame = atoms_by_number[n].pop('double_stereo', None)
            if frame:
                atoms_by_number[frame['other']].pop('double_stereo', None)
        assigned_new = []
        for k, (patch, links) in enumerate(added):
            number = self.max_atom_number + 1
            if new_atoms[k].get('origin'):
                origins[number] = dict(new_atoms[k]['origin'])
            self.max_atom_number = number
            atoms_by_number[number] = {'number': number, **patch}
            assigned_new.append(number)
            for n, order in links:
                if isinstance(n, tuple):
                    n = assigned_new[n[1]]
                pair = (n, number) if n < number else (number, n)
                bonds_by_pair[pair] = order
        for n, patch in atom_patches.items():
            atoms_by_number[n].update(patch)
        for pair, order in pair_changes.items():
            if order == 0:
                bonds_by_pair.pop(pair, None)
            else:
                bonds_by_pair[pair] = order
        pieces = _components(list(atoms_by_number), list(bonds_by_pair))
        new_molecules = []
        assigned = []
        for nums in pieces:
            belong = set(nums)
            kept_sites = []
            for n in sorted(nums):
                kept_sites.extend(sites_by_atom.get(n, []))
            open_sites = [{**site, 'site': f's{i}'}
                          for i, site in enumerate(kept_sites, start=1)]
            mol_id = self._new_mol_id()
            kept_state = next((state_of_mol[m['mol_id']] for m in participating
                               if m['mol_id'] in state_of_mol
                               and {a['number'] for a in m['atoms']} == belong), None)
            formed_state = [state_of_atom[n] for n in sorted(nums) if n in state_of_atom]
            if formed_state:
                piece = {'atoms': [atoms_by_number[n] for n in sorted(nums)],
                         'bonds': [{'atoms': [a, b], 'order': order}
                                   for (a, b), order in bonds_by_pair.items() if a in belong and b in belong],
                         'open_sites': kept_sites}
                if not _is_neutral_o2(piece):
                    for where, _ in formed_state:
                        problems.append(_problem('state_change_not_o2', where, min(belong & set(state_of_atom)),
                                                 'an atom of a neutral O2 molecule after the reaction',
                                                 'This atom is not in a neutral O2 molecule after the reaction. Only O2 takes an electronic-state change.'))
                    continue
                kept_state = formed_state[0][1]
            new_molecules.append({
                'mol_id': mol_id,
                'atoms': [atoms_by_number[n] for n in sorted(nums)],
                'bonds': [{'atoms': [a, b], 'order': order}
                          for (a, b), order in sorted(bonds_by_pair.items())
                          if a in belong and b in belong],
                'open_sites': open_sites,
                'used_site_numbers': {_site_n(site['site']) for site in open_sites},
                'electronic_state': kept_state,
                'structure_attributes': {},
                'atom_origin': {n: origins[n] for n in nums if n in origins},
            })
            assigned.append({'mol_id': mol_id, 'atoms': sorted(nums),
                             'from_open_sites': [{'was': site['site'] if 'site' in site else None,
                                                  'atom': site['atom'],
                                                  'now': f's{i}'}
                                                 for i, site in enumerate(kept_sites, start=1)],
                             'open_sites': [site['site'] for site in open_sites],
                             'new_atoms': [n for n in assigned_new if n in belong]})
        if problems:
            self._restore(previous)
            return problems, previous.complete(), None
        other = [mol for mol in self.molecules if mol['mol_id'] not in seen_mol]
        self.molecules = other + new_molecules
        replaced = {'consumed_mol_ids': consumed, 'new_molecules': assigned}
        return [], self.complete(), replaced


def _is_neutral_o2(mol, *, diradical=False):
    atoms = mol.get('atoms') or []
    bonds = mol.get('bonds') or []
    return (len(atoms) == 2 and all(a.get('element') == 'O' and not a.get('formal_charge')
                                    and a.get('unpaired_electrons', 0) == int(diradical)
                                    and not a.get('hydrogen') for a in atoms)
            and len(bonds) == 1 and bonds[0].get('order') == (1 if diradical else 2)
            and not mol.get('open_sites'))


def pool_from_complete(view):
    """Rebuild a pool from a complete-pool view. Closed site numbers are not in that view."""
    return pool_from_store(view)


def pool_to_store(pool):
    """JSON-safe full state, including closed site numbers. Not the model receipt."""
    stored = pool.complete()
    stored['used_site_numbers'] = {
        mol['mol_id']: sorted(mol['used_site_numbers']) for mol in pool.molecules
    }
    return stored


def pool_from_store(view):
    """Rebuild the pool from pool_to_store, or from a complete-pool view."""
    pool = MaterialPool()
    if not view or not view.get('established'):
        return pool
    pool.established = True
    pool.max_atom_number = int(view.get('max_assigned_atom_number') or 0)
    pool.next_mol_number = int(view.get('next_molecule_number') or 1)
    pool.repeat_units = deepcopy(view.get('repeat_units', []))
    pool.sample = deepcopy(view.get('sample'))
    used_by_mol = view.get('used_site_numbers') or {}
    for row in view.get('molecules') or []:
        if row['mol_id'] in used_by_mol:
            used = set(used_by_mol[row['mol_id']])
        elif isinstance(row.get('used_site_numbers'), (list, set, tuple)):
            used = set(row['used_site_numbers'])
        else:
            used = {_site_n(s['site']) for s in row.get('open_sites') or []}
        pool.molecules.append({
            'mol_id': row['mol_id'],
            'atoms': [dict(a) for a in row.get('atoms') or []],
            'bonds': [dict(b) for b in row.get('bonds') or []],
            'open_sites': [dict(s) for s in row.get('open_sites') or []],
            'used_site_numbers': used,
            'electronic_state': row.get('electronic_state'),
            'structure_attributes': dict(row.get('structure_attributes') or {}),
            'atom_origin': {int(k): dict(v) for k, v in (row.get('atom_origin') or {}).items()},
        })
    return pool


def pool_on(s):
    """The material pool recorded on the session. Always a MaterialPool, possibly not established."""
    value = (s or {}).get('material_pool')
    if isinstance(value, MaterialPool):
        return value
    return pool_from_store(value)
