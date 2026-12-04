"""Validate depictable chat structures without applying a reaction or chemical policy."""
from collections import Counter
from rdkit import Chem, rdBase


def _bond_order(bond):
    value = bond.GetBondTypeAsDouble()
    return int(value) if value == int(value) else value


def _element_counts(atoms):
    counts = Counter()
    for atom in atoms:
        counts[atom['element']] += 1
        counts['H'] += int(atom.get('hydrogen') or 0)
    return {element: counts[element] for element in sorted(counts)}


def _drawn_molecule(molecule):
    """What was actually drawn. A * is a continuation mark, not an atom.

    Atom number is the map already on that atom. An atom with no map is listed
    without a number. This does not invent a number. Written [H] is an H atom;
    its map, if any, is kept. Unwritten hydrogen is the hydrogen count on its
    atom. The two are not counted twice.
    """
    pending = []
    for atom in molecule.GetAtoms():
        if atom.GetAtomicNum() == 0:
            continue
        row = {
            'element': atom.GetSymbol(),
            'formal_charge': int(atom.GetFormalCharge()),
            'unpaired_electrons': int(atom.GetNumRadicalElectrons()),
            'hydrogen': 0 if atom.GetAtomicNum() == 1 else int(atom.GetTotalNumHs()),
        }
        number = int(atom.GetAtomMapNum() or 0)
        if number:
            row['number'] = number
        pending.append((0 if number else 1, number, atom.GetIdx(), row))
    pending.sort(key=lambda item: (item[0], item[1], item[2]))
    atoms = [item[3] for item in pending]
    row_of = {item[2]: i for i, item in enumerate(pending)}
    bonds = []
    open_sites = []
    for bond in molecule.GetBonds():
        begin, end = bond.GetBeginAtom(), bond.GetEndAtom()
        order = _bond_order(bond)
        if begin.GetAtomicNum() == 0 or end.GetAtomicNum() == 0:
            dummy, real = (begin, end) if begin.GetAtomicNum() == 0 else (end, begin)
            site = {'order': order}
            anchor = int(real.GetAtomMapNum() or 0)
            if anchor:
                site['atom'] = anchor
            star = int(dummy.GetAtomMapNum() or 0)
            if star:
                site['written_star_map'] = star
            open_sites.append(site)
            continue
        left, right = row_of[begin.GetIdx()], row_of[end.GetIdx()]
        if left > right:
            left, right = right, left
        first, second = atoms[left].get('number'), atoms[right].get('number')
        item = {'atoms': [first, second], 'order': order}
        if first is None or second is None:
            item['drawn_index'] = [left, right]
        elif first > second:
            item['atoms'] = [second, first]
        bonds.append(item)
    bonds.sort(key=lambda item: (0, item['atoms'][0], item['atoms'][1])
               if item['atoms'][0] is not None and item['atoms'][1] is not None
               else (1, item['drawn_index']))
    drawn = {'atoms': atoms, 'bonds': bonds, 'element_counts': _element_counts(atoms)}
    if open_sites:
        drawn['open_sites'] = open_sites
    return drawn


def _side(molecules, specified):
    rows = []
    counts = Counter()
    for molecule, smiles in zip(molecules, specified):
        drawn = _drawn_molecule(molecule)
        counts.update(drawn['element_counts'])
        rows.append({'specified': smiles, **drawn})
    return rows, {element: counts[element] for element in sorted(counts)}


def draw_chemistry(args, language='zh', *, mixture=None):
    reactants = args.get('reactants') or []
    products = args.get('products') or []
    parser = Chem.SmilesParserParams()
    parser.removeHs = False
    parsed = {'reactants': [], 'products': []}
    for side, items in (('reactants', reactants), ('products', products)):
        for index, smiles in enumerate(items, 1):
            with rdBase.BlockLogs():
                molecule = (Chem.MolFromSmiles(smiles, parser)
                            if isinstance(smiles, str) and smiles.strip() else None)
            if molecule is None or not 0 < molecule.GetNumAtoms() <= 300:
                return {'status': 'rejected', 'reason_code': 'structure_not_drawable',
                        'reason': ('This structure cannot be drawn. Check its SMILES or show a clearly labeled local fragment.'),
                        'side': side, 'item_number': index, 'state_changed': False}
            parsed[side].append(molecule)
    if not reactants:
        return {'status': 'rejected', 'reason_code': 'missing_structure',
                'reason': 'Provide at least one structure.',
                'state_changed': False}
    caption = (args.get('caption') or '').strip()
    reactant_rows, reactant_counts = _side(parsed['reactants'], reactants)
    product_rows, product_counts = _side(parsed['products'], products)
    drawing = {'kind': 'reaction' if products else 'structure',
               'reactants': reactant_rows, 'products': product_rows,
               'element_counts': {'reactants': reactant_counts, 'products': product_counts},
               'caption': caption}
    result = {'status': 'drawn', 'state_changed': False, 'reaction_verified': False,
              'chemical_drawing': drawing}
    if args.get('basis') not in (None, ''):
        result['basis'] = args.get('basis')
    return result
