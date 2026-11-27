"""Addition of X–Y across a pi bond, and the reverse 1,2-elimination.

X–Y is read from the atoms, not from a list of formulas. The heavy end is
fluorine, chlorine, bromine, iodine, oxygen (water, alcohol, thiol analogue),
nitrogen (ammonia or an amine), or the carbon of H–C≡N. A carboxylic OH is
included when it adds to C=O, C=N or C≡N, or when it leaves a tetrahedral
carbon to form that pi bond. Loss of a carboxylic acid from an alkoxy carbon
with a beta hydrogen is the six-centre ester pyrolysis already enumerated
elsewhere, so that substrate is not emitted again here.

The neutral four-centre step runs only when gas-phase or neat pyrolysis is
declared on the rule. The ionic steps run only from the ionic generators, and
only when the acid, base or X–Y fragment is already in the supplied mixture.
C–F heterolysis is not this family and is not emitted.

Maccoll, Chem. Rev. 1969, 69, 33 (10.1021/cr60257a002) reviews four-centre
elimination of hydrogen halides. Moc, Simmie and Curran, J. Mol. Struct. 2009,
928, 149 (10.1016/j.molstruc.2009.03.026) and Kalra and coworkers, J. Phys.
Chem. A 2004, 108, 11554 (10.1021/jp046020v) locate the four-centre loss of
water. Wang and coworkers, Fuel 2026, 405, 136459
(10.1016/j.fuel.2025.136459) find 1,2-HF elimination for a PVDF model.
Tran, Milner and Janik, ACS Catal. 2022, 12, 13193
(10.1021/acscatal.2c03978) map the acid-catalysed E1 dehydration of t-butanol.
"""
from rdkit import Chem

FAMILY = 'X-Y pi addition/elimination'
CONCERTED_ELIMINATION = 'concerted.pi_xy_elimination'
CONCERTED_ADDITION = 'concerted.pi_xy_addition'
CONCERTED_CYCLIZATION = 'concerted.pi_xy_cyclization'
IONIC_NITRILE_PROTONATION = 'ionic.pi_xy_nitrile_protonation'
IONIC_PROTONATION = 'ionic.pi_xy_protonation'
IONIC_CAPTURE = 'ionic.pi_xy_capture'
IONIC_DEPARTURE = 'ionic.pi_xy_departure'
IONIC_DEPROTONATION = 'ionic.pi_xy_deprotonation'

_PI = {frozenset(pair) for pair in (('C', 'C'), ('C', 'O'), ('C', 'N'), ('C', 'S'))}
_TRIPLE = {frozenset(('C', 'C')), frozenset(('C', 'N'))}
_HALOGENS = {'F', 'Cl', 'Br', 'I'}
_HALIDE_CAPTURE = {'Cl', 'Br', 'I'}

_CONCERTED_EVIDENCE = {
    'grade': 'literature',
    'doi': [
        '10.1021/cr60257a002',
        '10.1016/j.molstruc.2009.03.026',
        '10.1021/jp046020v',
        '10.1016/j.fuel.2025.136459',
    ],
    'scope': ('Neutral four-centre addition of H–Y across a nonaromatic pi bond, '
              'and the reverse 1,2-elimination. Y is a halogen, the oxygen of water, '
              'an alcohol or a thiol, the nitrogen of ammonia or an amine, or the '
              'carbon of HCN. A carboxylic acid uses the same step at C=O, C=N or '
              'C≡N. Emitted only when gas-phase pyrolysis is declared. '
              'C–F heterolysis is not emitted.'),
}
_IONIC_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1021/acscatal.2c03978', '10.1021/cr60257a002'],
    'scope': ('Acid-catalysed E1 steps for the same X–Y pair: protonation of C=C or '
              'C≡C by a cationic acid, hydrogen halide or carboxylic acid that is '
              'already present; capture of that X–Y (or Cl−, Br−, I−) by a carbenium '
              'ion; departure of a protonated O, N or S leaving group; and '
              'deprotonation of a carbon next to the carbenium by a base that is '
              'already present. Fluoride is not captured and C–F is not heterolysed.'),
}


def _aromatic_atoms(rule):
    atoms = set()
    for bond in getattr(rule, 'aromatic_bonds', ()) or ():
        atoms.add(bond[0])
        atoms.add(bond[1])
    source = getattr(rule, 'source', None)
    if source is not None:
        for atom in source.GetAtoms():
            if atom.GetIsAromatic():
                atoms.add(atom.GetIdx())
    return atoms


def _owner(info, atom):
    for index, component in enumerate(info['components']):
        if atom in component:
            return index
    return None


def _pair(rule, left, right):
    return frozenset((rule.elements[left], rule.elements[right]))


def _periphery_single(rule, state, info, atom, partner):
    for neighbor in info['neighbors'][atom]:
        if neighbor == partner:
            continue
        if state[rule.ix(atom, neighbor)] != 1:
            return False
    return True


def _closed(info, *atoms):
    return not any(info['r'][atom] or info['q'][atom] for atom in atoms)


def _carboxylic_oxygen(rule, state, info, oxygen, ignore):
    if rule.elements[oxygen] != 'O':
        return False
    for neighbor in info['neighbors'][oxygen]:
        if neighbor == ignore or rule.elements[neighbor] != 'C':
            continue
        for other in info['neighbors'][neighbor]:
            if (other != oxygen and rule.elements[other] == 'O'
                    and state[rule.ix(neighbor, other)] == 2):
                return True
    return False


def _bound_leaving_group(rule, state, info, heavy, attached):
    """Heavy end of X–Y while it is still single-bonded to the pi atom."""
    if not _closed(info, heavy) or state[rule.ix(heavy, attached)] != 1:
        return False
    element = rule.elements[heavy]
    others = [atom for atom in info['neighbors'][heavy] if atom != attached]
    if element in _HALOGENS:
        return not others
    if element in ('O', 'S'):
        return (len(others) == 1 and state[rule.ix(heavy, others[0])] == 1
                and rule.elements[others[0]] in ('H', 'C'))
    if element == 'N':
        return (len(info['neighbors'][heavy]) == 3 and others
                and all(state[rule.ix(heavy, atom)] == 1 and rule.elements[atom] in ('H', 'C')
                        for atom in others))
    if element == 'C':
        return (len(others) == 1 and rule.elements[others[0]] == 'N'
                and state[rule.ix(heavy, others[0])] == 3)
    return False


def _free_addend(rule, state, info, heavy, hydrogen):
    """H–Y bond in a separate neutral molecule."""
    if (rule.elements[hydrogen] != 'H' or state[rule.ix(heavy, hydrogen)] != 1
            or not _closed(info, heavy, hydrogen)):
        return False
    element = rule.elements[heavy]
    others = [atom for atom in info['neighbors'][heavy] if atom != hydrogen]
    if element in _HALOGENS:
        return not others
    if element in ('O', 'S'):
        if len(others) != 1 or state[rule.ix(heavy, others[0])] != 1:
            return False
        return rule.elements[others[0]] in ('H', 'C')
    if element == 'N':
        return (all(state[rule.ix(heavy, atom)] == 1 and rule.elements[atom] in ('H', 'C')
                    for atom in info['neighbors'][heavy])
                and any(rule.elements[atom] == 'H' for atom in info['neighbors'][heavy]))
    if element == 'C':
        return (len(others) == 1 and rule.elements[others[0]] == 'N'
                and state[rule.ix(heavy, others[0])] == 3)
    return False


def _cumulene(rule, state):
    multiple = {}
    for (left, right), order in zip(rule.pairs, state):
        if order < 2:
            continue
        multiple.setdefault(left, []).append((right, order))
        multiple.setdefault(right, []).append((left, order))
    for atom, bonds in multiple.items():
        if len(bonds) < 2:
            continue
        if (rule.elements[atom] == 'C' and len(bonds) == 2
                and all(order == 2 and rule.elements[other] == 'O' for other, order in bonds)):
            continue
        return True
    return False


def _edit(rule, state, info, deltas):
    target = list(state)
    for left, right, delta in deltas:
        slot = rule.ix(left, right)
        target[slot] += delta
        if target[slot] < 0 or target[slot] > 3:
            return None
    target = tuple(target)
    if _cumulene(rule, target):
        return None
    new = rule.info(target)
    if new is None or new['key'] == info['key']:
        return None
    return target, new


def _edge(rule, state, target, *, rule_id, operations, status):
    edits = [{'atoms': list(rule.pairs[index]), 'before': state[index], 'after': target[index]}
             for index in range(len(state)) if state[index] != target[index]]
    return {'family': FAMILY, 'rule_id': rule_id, 'event_kind': 'chemical',
            'channel': 'association' if 'bond_formation' in operations else 'dissociation',
            'photons': 0, 'event_operations': operations,
            'physical_edits': edits, 'resonance_edits': [], 'edits': edits,
            'spin_validated': False, 'geometry_unverified': True,
            'hydrogen_shift': 'single', 'elementary_status': status,
            'evidence': dict(_CONCERTED_EVIDENCE)}


def _eliminations(rule, state, info, aromatic):
    if len(info['components']) != 1:
        return
    neighbors = info['neighbors']
    seen = set()
    for hydrogen in range(rule.n):
        if rule.elements[hydrogen] != 'H' or len(neighbors[hydrogen]) != 1:
            continue
        donor = neighbors[hydrogen][0]
        if (donor in aromatic or rule.elements[donor] not in ('C', 'O', 'N', 'S')
                or state[rule.ix(donor, hydrogen)] != 1 or not _closed(info, donor, hydrogen)):
            continue
        for pi in neighbors[donor]:
            if pi in (hydrogen,) or pi in aromatic:
                continue
            order = state[rule.ix(donor, pi)]
            pair = _pair(rule, donor, pi)
            if pair not in _PI or order not in (1, 2):
                continue
            if order == 2 and pair not in _TRIPLE:
                continue
            if not _periphery_single(rule, state, info, donor, pi):
                continue
            if not _periphery_single(rule, state, info, pi, donor):
                continue
            if not _closed(info, pi):
                continue
            for heavy in neighbors[pi]:
                if heavy in (donor, hydrogen) or not _bound_leaving_group(rule, state, info, heavy, pi):
                    continue
                if (_carboxylic_oxygen(rule, state, info, heavy, pi)
                        and rule.elements[donor] == 'C'):
                    continue
                if state[rule.ix(heavy, hydrogen)]:
                    continue
                edited = _edit(rule, state, info, (
                    (pi, heavy, -1), (donor, hydrogen, -1),
                    (donor, pi, 1), (heavy, hydrogen, 1)))
                if edited is None:
                    continue
                target, new = edited
                if _owner(new, heavy) is None or _owner(new, heavy) == _owner(new, pi):
                    continue
                payload = _edge(rule, state, target, rule_id=CONCERTED_ELIMINATION,
                    operations=['hydrogen_transfer', 'bond_cleavage', 'bond_formation', 'bond_order_change'],
                    status='gas-phase four-centre X–Y elimination; declared pyrolysis only')
                signature = tuple((tuple(edit['atoms']), edit['before'], edit['after'])
                                  for edit in payload['physical_edits'])
                if signature in seen:
                    continue
                seen.add(signature)
                yield target, new, payload


def _additions(rule, state, info, aromatic):
    if len(info['components']) != 2:
        return
    neighbors = info['neighbors']
    seen = set()
    pi_bonds = []
    for (left, right), order in zip(rule.pairs, state):
        if order not in (2, 3) or left in aromatic or right in aromatic:
            continue
        pair = _pair(rule, left, right)
        if pair not in _PI:
            continue
        if order == 3 and pair not in _TRIPLE:
            continue
        if not _closed(info, left, right):
            continue
        if not _periphery_single(rule, state, info, left, right):
            continue
        if not _periphery_single(rule, state, info, right, left):
            continue
        pi_bonds.append((left, right, order))
    addends = []
    for heavy in range(rule.n):
        for hydrogen in neighbors[heavy]:
            if rule.elements[hydrogen] != 'H':
                continue
            if _free_addend(rule, state, info, heavy, hydrogen):
                addends.append((heavy, hydrogen))
    for left, right, _order in pi_bonds:
        ends = rule.elements[left], rule.elements[right]
        if ends[0] == 'C' and ends[1] == 'C':
            orientations = ((left, right), (right, left))
        elif 'C' in ends:
            carbon = left if ends[0] == 'C' else right
            hetero = right if carbon is left else left
            orientations = ((hetero, carbon),)
        else:
            continue
        pi_owner = _owner(info, left)
        for heavy, hydrogen in addends:
            if _owner(info, heavy) == pi_owner:
                continue
            carboxylic = _carboxylic_oxygen(rule, state, info, heavy, hydrogen)
            for hydrogen_end, heavy_end in orientations:
                if carboxylic and rule.elements[hydrogen_end] == 'C' and rule.elements[heavy_end] == 'C':
                    continue
                if state[rule.ix(hydrogen_end, hydrogen)] or state[rule.ix(heavy_end, heavy)]:
                    continue
                edited = _edit(rule, state, info, (
                    (left, right, -1), (heavy, hydrogen, -1),
                    (hydrogen_end, hydrogen, 1), (heavy_end, heavy, 1)))
                if edited is None:
                    continue
                target, new = edited
                payload = _edge(rule, state, target, rule_id=CONCERTED_ADDITION,
                    operations=['hydrogen_transfer', 'bond_cleavage', 'bond_formation', 'bond_order_change'],
                    status='gas-phase four-centre X–Y addition; X–Y is consumed from the mixture; declared pyrolysis only')
                signature = tuple((tuple(edit['atoms']), edit['before'], edit['after'])
                                  for edit in payload['physical_edits'])
                if signature in seen:
                    continue
                seen.add(signature)
                yield target, new, payload


_CYCLIZATION_EVIDENCE = {
    'grade': 'literature',
    'doi': ['10.1021/acs.iecr.8b01162', '10.1002/app.40834'],
    'scope': ('Intramolecular addition of an O–H or N–H already in the molecule across '
              'C≡N or C=N, closing a five- or six-membered ring. Three- and four-membered '
              'rings are not emitted. Fu, Liu and coworkers map this cyclization for '
              'polyacrylonitrile and poly(acrylonitrile-co-itaconic acid), including '
              'a carboxylic acid attacking the nitrile carbon of the adjacent unit. '
              'No extra reagent is introduced.'),
}


def nitrile_cyclization_candidates(rule, state, info):
    """Intramolecular O–H or N–H addition across C≡N or C=N.

    The new ring has five or six atoms. Three- and four-membered rings are
    not emitted. Runs for a thermal intramolecular step. It does not require
    a pyrolysis declaration and does not add a reactant.
    """
    if info is None or 'components' not in info:
        return
    aromatic = _aromatic_atoms(rule)
    neighbors = info['neighbors']
    pi_bonds = []
    for (left, right), order in zip(rule.pairs, state):
        if order not in (2, 3) or left in aromatic or right in aromatic:
            continue
        pair = _pair(rule, left, right)
        if pair != frozenset(('C', 'N')):
            continue
        if order == 3 and pair not in _TRIPLE:
            continue
        if not _closed(info, left, right):
            continue
        carbon, nitrogen = (left, right) if rule.elements[left] == 'C' else (right, left)
        pi_bonds.append((carbon, nitrogen, order))
    donors = []
    for heavy in range(rule.n):
        if rule.elements[heavy] not in ('O', 'N') or heavy in aromatic or not _closed(info, heavy):
            continue
        hydrogens = [atom for atom in neighbors[heavy]
                     if rule.elements[atom] == 'H' and state[rule.ix(heavy, atom)] == 1
                     and _closed(info, atom)]
        if hydrogens:
            donors.append((heavy, hydrogens[0]))
    seen = set()
    for carbon, nitrogen, order in pi_bonds:
        owner = _owner(info, carbon)
        for heavy, hydrogen in donors:
            if _owner(info, heavy) != owner or heavy in (carbon, nitrogen):
                continue
            if state[rule.ix(heavy, carbon)] or state[rule.ix(hydrogen, nitrogen)]:
                continue
            path = _heavy_path(rule, state, info, heavy, carbon)
            if path is None or len(path) not in (5, 6) or nitrogen in path:
                continue
            if len(set(path + [hydrogen, nitrogen])) != len(path) + 2:
                continue
            edited = _edit(rule, state, info, (
                (carbon, nitrogen, -1), (heavy, hydrogen, -1),
                (carbon, heavy, 1), (nitrogen, hydrogen, 1)))
            if edited is None:
                continue
            target, new = edited
            payload = _edge(rule, state, target, rule_id=CONCERTED_CYCLIZATION,
                operations=['hydrogen_transfer', 'bond_cleavage', 'bond_formation', 'bond_order_change'],
                status='intramolecular X–H addition across C≡N or C=N; five- or six-membered ring')
            payload['evidence'] = dict(_CYCLIZATION_EVIDENCE)
            signature = tuple((tuple(edit['atoms']), edit['before'], edit['after'])
                              for edit in payload['physical_edits'])
            if signature in seen:
                continue
            seen.add(signature)
            yield target, new, payload


def _heavy_path(rule, state, info, start, end):
    from collections import deque
    queue = deque([(start, [start])])
    seen = {start}
    while queue:
        atom, path = queue.popleft()
        if atom == end:
            return path
        if len(path) >= 6:
            continue
        for nxt in info['neighbors'][atom]:
            if nxt in seen or rule.elements[nxt] == 'H' or not state[rule.ix(atom, nxt)]:
                continue
            seen.add(nxt)
            queue.append((nxt, path + [nxt]))
    return None


def generate(rule, state, info):
    """Neutral four-centre elimination and addition. Pyrolysis declaration required."""
    if info is None or 'components' not in info or not getattr(rule, 'gas_phase_pyrolysis', False):
        return
    aromatic = _aromatic_atoms(rule)
    yield from _eliminations(rule, state, info, aromatic)
    yield from _additions(rule, state, info, aromatic)


def _fragment(mol, index):
    for fragment in Chem.GetMolFrags(mol):
        if index in fragment:
            return fragment
    return ()


def _sum_bonds(atom):
    return sum(bond.GetBondTypeAsDouble() for bond in atom.GetBonds())


def _ionic_acid(atom):
    """Cationic acid, hydrogen halide, or carboxylic OH. Neutral water and alcohols are not this acid."""
    if atom.GetNumRadicalElectrons():
        return False
    hydrogens = [neighbor for neighbor in atom.GetNeighbors()
                 if neighbor.GetSymbol() == 'H' and not neighbor.GetFormalCharge()
                 and not neighbor.GetNumRadicalElectrons()]
    if not hydrogens:
        return False
    element, charge = atom.GetSymbol(), atom.GetFormalCharge()
    if charge == 1 and element in ('O', 'N', 'S'):
        return True
    if element in _HALOGENS and charge == 0 and atom.GetDegree() == 1:
        return True
    if element == 'O' and charge == 0 and _sum_bonds(atom) == 2:
        for neighbor in atom.GetNeighbors():
            if neighbor.GetSymbol() != 'C':
                continue
            if any(bond.GetBondTypeAsDouble() == 2 and bond.GetOtherAtom(neighbor).GetSymbol() == 'O'
                   for bond in neighbor.GetBonds()):
                return True
    return False


def _neutral_nucleophile(atom):
    if atom.GetFormalCharge() or atom.GetNumRadicalElectrons() or atom.GetIsAromatic():
        return False
    if not any(neighbor.GetSymbol() == 'H' and not neighbor.GetFormalCharge()
               for neighbor in atom.GetNeighbors()):
        return False
    element = atom.GetSymbol()
    if any(bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds()):
        return False
    valence = _sum_bonds(atom)
    if element in ('O', 'S'):
        return valence == 2
    if element == 'N':
        return valence == 3 and all(neighbor.GetSymbol() in ('H', 'C') for neighbor in atom.GetNeighbors())
    if element == 'C':
        neighbors = list(atom.GetNeighbors())
        return (len(neighbors) == 2 and any(item.GetSymbol() == 'H' for item in neighbors)
                and any(item.GetSymbol() == 'N' and atom.GetOwningMol().GetBondBetweenAtoms(
                    atom.GetIdx(), item.GetIdx()).GetBondTypeAsDouble() == 3 for item in neighbors))
    return False


def _protonated_leaving_group(atom):
    if (atom.GetFormalCharge() != 1 or atom.GetNumRadicalElectrons() or atom.GetIsAromatic()):
        return False
    if not any(neighbor.GetSymbol() == 'H' and not neighbor.GetFormalCharge()
               for neighbor in atom.GetNeighbors()):
        return False
    if any(bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds()):
        return False
    valence = _sum_bonds(atom)
    element = atom.GetSymbol()
    return ((element == 'O' and valence == 3) or (element == 'N' and valence == 4)
            or (element == 'S' and valence == 3))


def _plain_carbenium(atom):
    return (atom.GetSymbol() == 'C' and atom.GetFormalCharge() == 1
            and not atom.GetNumRadicalElectrons() and not atom.GetIsAromatic()
            and atom.GetBonds() and all(bond.GetBondTypeAsDouble() == 1 for bond in atom.GetBonds())
            and _sum_bonds(atom) <= 3)


def _saturated_neighbor(atom):
    return (atom.GetSymbol() == 'C' and not atom.GetFormalCharge() and not atom.GetNumRadicalElectrons()
            and not atom.GetIsAromatic() and _sum_bonds(atom) == 4
            and all(bond.GetBondTypeAsDouble() == 1 for bond in atom.GetBonds()))


def _separate(mol, left, right):
    return _fragment(mol, left) != _fragment(mol, right)


def _spec(rule_id, bond_changes, charge_changes, center, status):
    return {'rule_id': rule_id, 'family': FAMILY,
            'bond_changes': bond_changes, 'charge_changes': charge_changes,
            'center': center, 'note': status, 'elementary_status': status,
            'evidence': dict(_IONIC_EVIDENCE)}


def ionic_specs(mol, oxygen=()):
    """Ionic E1 steps. Every acid, base and X–Y atom is taken from mol."""
    masked = set(oxygen or ())
    for bond in mol.GetBonds():
        if bond.GetIsAromatic() or bond.GetBondTypeAsDouble() not in (2, 3):
            continue
        left, right = bond.GetBeginAtom(), bond.GetEndAtom()
        if left.GetSymbol() != 'C' or right.GetSymbol() != 'C':
            continue
        if (left.GetIsAromatic() or right.GetIsAromatic() or left.GetFormalCharge()
                or right.GetFormalCharge() or left.GetNumRadicalElectrons()
                or right.GetNumRadicalElectrons()):
            continue
        carbons = (left, right)
        for acid in mol.GetAtoms():
            if not _ionic_acid(acid) or acid.GetIdx() in masked:
                continue
            if not _separate(mol, acid.GetIdx(), left.GetIdx()):
                continue
            for hydrogen in acid.GetNeighbors():
                if hydrogen.GetSymbol() != 'H' or hydrogen.GetFormalCharge():
                    continue
                for destination, cation in (carbons, carbons[::-1]):
                    yield _spec(IONIC_PROTONATION,
                        [(acid.GetIdx(), hydrogen.GetIdx(), 0),
                         (destination.GetIdx(), hydrogen.GetIdx(), 1),
                         (left.GetIdx(), right.GetIdx(), int(bond.GetBondTypeAsDouble()) - 1)],
                        [(acid.GetIdx(), acid.GetFormalCharge() - 1),
                         (cation.GetIdx(), 1)],
                        [acid.GetIdx(), hydrogen.GetIdx(), destination.GetIdx(), cation.GetIdx()],
                        'acid protonates one carbon of a pi bond; the acid molecule is already in the mixture')
    for cation in mol.GetAtoms():
        if not _plain_carbenium(cation):
            continue
        for nucleophile in mol.GetAtoms():
            index = nucleophile.GetIdx()
            if index == cation.GetIdx() or index in masked or mol.GetBondBetweenAtoms(cation.GetIdx(), index):
                continue
            if not _separate(mol, cation.GetIdx(), index):
                continue
            if _neutral_nucleophile(nucleophile):
                yield _spec(IONIC_CAPTURE,
                    [(cation.GetIdx(), index, 1)],
                    [(cation.GetIdx(), 0), (index, 1)],
                    [cation.GetIdx(), index],
                    'neutral X–Y bonds to the carbenium; X–Y is consumed from the mixture')
            elif (nucleophile.GetSymbol() in _HALIDE_CAPTURE and nucleophile.GetFormalCharge() == -1
                  and nucleophile.GetDegree() == 0 and not nucleophile.GetNumRadicalElectrons()):
                yield _spec(IONIC_CAPTURE,
                    [(cation.GetIdx(), index, 1)],
                    [(cation.GetIdx(), 0), (index, 0)],
                    [cation.GetIdx(), index],
                    'chloride, bromide or iodide bonds to the carbenium; fluoride is not captured')
        for beta in cation.GetNeighbors():
            if not _saturated_neighbor(beta):
                continue
            for hydrogen in beta.GetNeighbors():
                if hydrogen.GetSymbol() != 'H' or hydrogen.GetFormalCharge() or hydrogen.GetNumRadicalElectrons():
                    continue
                link = mol.GetBondBetweenAtoms(beta.GetIdx(), hydrogen.GetIdx())
                if link is None or link.GetBondTypeAsDouble() != 1:
                    continue
                for base in mol.GetAtoms():
                    if base.GetIdx() in (cation.GetIdx(), beta.GetIdx(), hydrogen.GetIdx()):
                        continue
                    if base.GetSymbol() in ('Cl', 'Br'):
                        continue
                    if base.GetNumRadicalElectrons() or base.GetFormalCharge() not in (-1, 0):
                        continue
                    if base.GetSymbol() not in ('O', 'N', 'S', 'F', 'I'):
                        continue
                    if not _separate(mol, base.GetIdx(), cation.GetIdx()):
                        continue
                    if mol.GetBondBetweenAtoms(base.GetIdx(), hydrogen.GetIdx()):
                        continue
                    valence = _sum_bonds(base)
                    element, charge = base.GetSymbol(), base.GetFormalCharge()
                    if element in ('F', 'I'):
                        if charge != -1 or base.GetDegree():
                            continue
                    elif element == 'O' and valence != 2 + charge:
                        continue
                    elif element == 'N' and valence != 3 + charge:
                        continue
                    elif element == 'S' and valence != 2 + charge:
                        continue
                    pi = mol.GetBondBetweenAtoms(cation.GetIdx(), beta.GetIdx())
                    yield _spec(IONIC_DEPROTONATION,
                        [(beta.GetIdx(), hydrogen.GetIdx(), 0),
                         (base.GetIdx(), hydrogen.GetIdx(), 1),
                         (cation.GetIdx(), beta.GetIdx(), int(pi.GetBondTypeAsDouble()) + 1)],
                        [(cation.GetIdx(), 0), (base.GetIdx(), charge + 1)],
                        [cation.GetIdx(), beta.GetIdx(), hydrogen.GetIdx(), base.GetIdx()],
                        'a base already in the mixture takes the hydrogen next to the carbenium and forms the pi bond')
    for carbon in mol.GetAtoms():
        if (carbon.GetSymbol() != 'C' or carbon.GetFormalCharge() or carbon.GetNumRadicalElectrons()
                or carbon.GetIsAromatic() or _sum_bonds(carbon) != 4
                or any(bond.GetBondTypeAsDouble() != 1 for bond in carbon.GetBonds())):
            continue
        for leaving in carbon.GetNeighbors():
            if not _protonated_leaving_group(leaving):
                continue
            if any(neighbor.GetIdx() != leaving.GetIdx() and neighbor.GetSymbol() == 'O'
                   for neighbor in carbon.GetNeighbors()):
                continue
            yield _spec(IONIC_DEPARTURE,
                [(carbon.GetIdx(), leaving.GetIdx(), 0)],
                [(carbon.GetIdx(), 1), (leaving.GetIdx(), 0)],
                [carbon.GetIdx(), leaving.GetIdx()],
                'protonated O, N or S leaves a saturated carbon; C–F heterolysis is not emitted')


def nitrile_ionic_specs(mol, oxygen=()):
    """Protonate C≡N or C=N when an acid molecule is already present.

    The acid has to be a separate molecule. Addition of an O–H or N–H that is
    already in the same molecule is the concerted six-atom cyclization.
    """
    masked = set(oxygen or ())
    for bond in mol.GetBonds():
        if bond.GetIsAromatic() or bond.GetBondTypeAsDouble() not in (2, 3):
            continue
        left, right = bond.GetBeginAtom(), bond.GetEndAtom()
        if {left.GetSymbol(), right.GetSymbol()} != {'C', 'N'}:
            continue
        if any(atom.GetFormalCharge() or atom.GetNumRadicalElectrons() for atom in (left, right)):
            continue
        carbon, nitrogen = (left, right) if left.GetSymbol() == 'C' else (right, left)
        for acid in mol.GetAtoms():
            if not _ionic_acid(acid) or acid.GetIdx() in masked:
                continue
            if not _separate(mol, acid.GetIdx(), carbon.GetIdx()):
                continue
            for hydrogen in acid.GetNeighbors():
                if hydrogen.GetSymbol() != 'H' or hydrogen.GetFormalCharge():
                    continue
                spec = _spec(IONIC_NITRILE_PROTONATION,
                    [(acid.GetIdx(), hydrogen.GetIdx(), 0),
                     (nitrogen.GetIdx(), hydrogen.GetIdx(), 1),
                     (carbon.GetIdx(), nitrogen.GetIdx(), int(bond.GetBondTypeAsDouble()) - 1)],
                    [(acid.GetIdx(), acid.GetFormalCharge() - 1),
                     (carbon.GetIdx(), carbon.GetFormalCharge() + 1)],
                    [acid.GetIdx(), hydrogen.GetIdx(), nitrogen.GetIdx(), carbon.GetIdx()],
                    'an acid already in the mixture protonates C≡N or C=N')
                spec['evidence'] = dict(_CYCLIZATION_EVIDENCE)
                yield spec
