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


_BOND = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}


def depiction_smiles(molecule):
    """SMILES of one pool molecule, for the existing page to draw it.

    Atom numbers stay as maps. Unwritten hydrogen is the hydrogen count on that
    atom. A numbered H is an H atom. A * is an open site, not an atom.
    """
    if not isinstance(molecule, dict):
        return None
    atoms = molecule.get('atoms') or []
    if not atoms:
        return None
    rw = Chem.RWMol()
    index = {}
    for atom in atoms:
        number = atom.get('number')
        element = atom.get('element')
        if not isinstance(number, int) or not element:
            return None
        node = Chem.Atom(element)
        node.SetFormalCharge(int(atom.get('formal_charge') or 0))
        node.SetNumRadicalElectrons(int(atom.get('unpaired_electrons') or 0))
        node.SetNoImplicit(True)
        if element != 'H':
            node.SetNumExplicitHs(int(atom.get('hydrogen') or 0))
        node.SetAtomMapNum(number)
        index[number] = rw.AddAtom(node)
    for bond in molecule.get('bonds') or []:
        pair = bond.get('atoms') or []
        if len(pair) != 2 or pair[0] not in index or pair[1] not in index:
            return None
        order = bond.get('order')
        kind = _BOND.get(order if type(order) is int else int(order) if isinstance(order, float) and order == int(order) else None)
        if kind is None:
            return None
        rw.AddBond(index[pair[0]], index[pair[1]], kind)
    for site in molecule.get('open_sites') or []:
        anchor = site.get('atom')
        if anchor not in index:
            return None
        dummy = Chem.Atom(0)
        dummy.SetNoImplicit(True)
        rw.AddBond(index[anchor], rw.AddAtom(dummy), Chem.BondType.SINGLE)
    built = rw.GetMol()
    with rdBase.BlockLogs():
        try:
            Chem.SanitizeMol(built)
        except Exception:
            pass
        try:
            return Chem.MolToSmiles(built)
        except Exception:
            return None


def _specified_smiles(items):
    if not isinstance(items, list):
        return None
    out = []
    for item in items:
        if isinstance(item, str) and item.strip():
            out.append(item)
        elif isinstance(item, dict) and isinstance(item.get('specified'), str) and item['specified'].strip():
            out.append(item['specified'])
        else:
            return None
    return out


def _o2_term_of(molecule):
    """The recorded term of a neutral O2 pool molecule, else None."""
    from .pool_step import _is_written_o2, _oxygen_term
    return _oxygen_term(molecule) if _is_written_o2(molecule) else None


def _is_o2_key(key):
    return key in ('O=O', '[O][O]')


def _step_sides(pool_store, log):
    """(before molecules, after molecules, rule_id) of each accepted step, from the pools the session kept."""
    steps = [entry for entry in log or []
             if isinstance(entry, dict) and entry.get('kind') == 'step' and isinstance(entry.get('pool_before'), dict)]
    pools = [entry.get('pool_before') for entry in steps]
    pools.append(pool_store)
    sides = []
    for i, (before, after) in enumerate(zip(pools, pools[1:])):
        before_by = {row['mol_id']: row for row in before.get('molecules') or []}
        after_by = {row['mol_id']: row for row in after.get('molecules') or []}
        rule_id = steps[i].get('rule_id')
        sides.append(([row for mol_id, row in before_by.items() if mol_id not in after_by],
                      [row for mol_id, row in after_by.items() if mol_id not in before_by],
                      before, after, rule_id if isinstance(rule_id, str) else None))
    return sides


def o2_terms_for_drawing(reactants, products, pool_store, log):
    """The recorded term of every O2 species of a drawing, in drawn order; None for any other species.

    The drawing is matched to the accepted step whose consumed and created
    molecules it shows best. An O2 drawn there takes the term that step's O2
    molecule had before (reactant side) or has after (product side). An O2 that
    no step explains takes the term every O2 in the current pool has, and
    triplet when there is none or they differ.
    """
    from collections import Counter
    keys = {'reactants': [page_species_key(s) for s in reactants or []],
            'products': [page_species_key(s) for s in products or []]}
    if not any(_is_o2_key(k) for side in keys.values() for k in side):
        return {'reactants': [None] * len(keys['reactants']), 'products': [None] * len(keys['products'])}
    best, best_score, rule_id = None, 0, None
    for consumed, created, before, after, matched_rule in _step_sides(pool_store, log):
        left = Counter(page_species_key(depiction_smiles(row)) for row in consumed)
        right = Counter(page_species_key(depiction_smiles(row)) for row in created)
        score = sum((Counter(keys['reactants']) & left).values()) + sum((Counter(keys['products']) & right).values())
        if score and score >= best_score:
            best, best_score, rule_id = (consumed, created), score, matched_rule
    current = {t for t in (_o2_term_of(row) for row in (pool_store or {}).get('molecules') or []) if t}
    fallback = next(iter(current)) if len(current) == 1 else 'X3Sigma_g-'
    out = {}
    for side, rows in (('reactants', best[0] if best else []), ('products', best[1] if best else [])):
        pending = [t for t in (_o2_term_of(row) for row in rows) if t]
        terms = []
        for key in keys[side]:
            if not _is_o2_key(key):
                terms.append(None)
            else:
                terms.append(pending.pop(0) if pending else fallback)
        out[side] = terms
    out['rule_id'] = rule_id
    return out


def attach_o2_terms(result, pool_store, log):
    """Put oxygen_term on each O2 species of a drawn result, from the recorded terms."""
    drawing = result.get('chemical_drawing') if isinstance(result, dict) else None
    if not isinstance(drawing, dict):
        return result
    terms = o2_terms_for_drawing([row['specified'] for row in drawing.get('reactants') or []],
                                 [row['specified'] for row in drawing.get('products') or []], pool_store, log)
    for side in ('reactants', 'products'):
        for row, term in zip(drawing.get(side) or [], terms[side]):
            if term:
                row['oxygen_term'] = term
    change = o2_state_change_fields(
        [row.get('specified') for row in drawing.get('reactants') or []],
        [row.get('specified') for row in drawing.get('products') or []],
        terms['reactants'], terms['products'], terms.get('rule_id'))
    if change:
        drawing.update(change)
    return result


O2_TERM_LABELS = {'X3Sigma_g-': '³O₂', 'triplet': '³O₂', 'a1Delta_g': '¹O₂', 'b1Sigma_g+': '¹O₂ (b¹Σg⁺)'}


def o2_state_change_fields(reactants, products, reactant_terms, product_terms, rule_id=None):
    """Compact drawing fields for a step that only changes the O2 electronic term.

    One O2 on each side, same structure, different recorded terms. Other steps
    are left as a before/after pair.
    """
    if len(reactants or []) != 1 or len(products or []) != 1:
        return None
    if not (_is_o2_key(page_species_key(reactants[0])) and _is_o2_key(page_species_key(products[0]))):
        return None
    src = (reactant_terms or [None] + [])[0] if reactant_terms else None
    dst = (product_terms or [None] + [])[0] if product_terms else None
    left, right = O2_TERM_LABELS.get(src), O2_TERM_LABELS.get(dst)
    if not left or not right or src == dst:
        return None
    fields = {
        'presentation': 'o2_state_change',
        'state_change': {'from': src, 'to': dst, 'label': left + ' → ' + right},
    }
    if isinstance(rule_id, str) and rule_id:
        fields['rule_id'] = rule_id
    return fields


def _terms_of_rows(rows):
    terms = [row.get('oxygen_term') if isinstance(row, dict) else None for row in rows or []]
    return terms if any(terms) else None


def page_chemical_drawing(drawing):
    """The page still reads reactants and products as SMILES strings."""
    if not isinstance(drawing, dict):
        return drawing
    reactants = _specified_smiles(drawing.get('reactants'))
    products = _specified_smiles(drawing.get('products'))
    if reactants is None or products is None:
        return drawing
    shown = {**drawing, 'reactants': reactants, 'products': products}
    for side in ('reactants', 'products'):
        terms = _terms_of_rows(drawing.get(side))
        if terms:
            shown[side[:-1] + '_terms'] = terms
    if drawing.get('presentation') == 'o2_state_change' and isinstance(drawing.get('state_change'), dict):
        shown['presentation'] = 'o2_state_change'
        shown['state_change'] = drawing['state_change']
        if isinstance(drawing.get('rule_id'), str) and drawing['rule_id']:
            shown['rule_id'] = drawing['rule_id']
    return shown


def page_reaction_view(record):
    """The page still reads reaction_view.before and after as SMILES strings."""
    if not isinstance(record, dict) or record.get('reaction_view'):
        return None
    before = record.get('before') if isinstance(record.get('before'), dict) else None
    after = record.get('after') if isinstance(record.get('after'), dict) else None
    if not before or not after:
        return None
    replaced = record.get('replaced') if isinstance(record.get('replaced'), dict) else {}
    consumed = [mol_id for mol_id in replaced.get('consumed_mol_ids') or [] if isinstance(mol_id, str)]
    created = [row.get('mol_id') for row in replaced.get('new_molecules') or []
               if isinstance(row, dict) and isinstance(row.get('mol_id'), str)]
    before_by = {row.get('mol_id'): row for row in before.get('molecules') or [] if isinstance(row, dict)}
    after_by = {row.get('mol_id'): row for row in after.get('molecules') or [] if isinstance(row, dict)}
    if consumed or created:
        before_mols = [before_by[mol_id] for mol_id in consumed if mol_id in before_by]
        after_mols = [after_by[mol_id] for mol_id in created if mol_id in after_by]
    else:
        before_mols = [row for row in before.get('molecules') or [] if isinstance(row, dict)]
        after_mols = [row for row in after.get('molecules') or [] if isinstance(row, dict)]
    smiles_before = [depiction_smiles(row) for row in before_mols]
    smiles_after = [depiction_smiles(row) for row in after_mols]
    if any(value is None for value in smiles_before + smiles_after):
        return None
    view = {'before': smiles_before, 'after': smiles_after}
    for side, mols in (('before', before_mols), ('after', after_mols)):
        terms = [_o2_term_of(row) for row in mols]
        if any(terms):
            view[side + '_terms'] = terms
    change = o2_state_change_fields(
        smiles_before, smiles_after,
        view.get('before_terms'), view.get('after_terms'),
        record.get('rule_id') if isinstance(record.get('rule_id'), str) else None)
    if change:
        view.update(change)
    return view


def page_species_key(smiles):
    """Same structure on the page, ignoring atom maps.

    Written [H] and unwritten hydrogen on that atom are the same structure
    here. The page draws both as ordinary hydrogen.
    """
    if not isinstance(smiles, str) or not smiles.strip():
        return None
    params = Chem.SmilesParserParams()
    params.removeHs = False
    with rdBase.BlockLogs():
        mol = Chem.MolFromSmiles(smiles, params)
        if mol is None:
            return None
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
        try:
            Chem.SanitizeMol(mol)
        except Exception:
            pass
        try:
            mol = Chem.RemoveHs(mol, sanitize=False)
        except Exception:
            return None
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
        try:
            Chem.SanitizeMol(mol)
        except Exception:
            pass
        try:
            return Chem.MolToSmiles(mol, isomericSmiles=False)
        except Exception:
            return None


def _page_smiles_list(items):
    if not isinstance(items, list):
        return []
    return [item.strip() for item in items if isinstance(item, str)]


def page_shown_drawing(drawing):
    """The drawing the page actually shows. Same rule as the page."""
    shown = page_chemical_drawing(drawing)
    if not isinstance(shown, dict) or shown.get('kind') not in ('structure', 'reaction'):
        return None
    reactants = _page_smiles_list(shown.get('reactants'))
    products = _page_smiles_list(shown.get('products'))
    if not reactants or any(not item for item in reactants + products):
        return None
    if (shown.get('kind') == 'reaction') != bool(products):
        return None
    return {**shown, 'reactants': reactants, 'products': products}


def page_equation_key(reactants, products):
    left = [page_species_key(item) for item in _page_smiles_list(reactants)]
    right = [page_species_key(item) for item in _page_smiles_list(products)]
    if not left or not right or any(item is None for item in left + right):
        return None
    return (tuple(sorted(left)), tuple(sorted(right)))


def _page_verified_key(record):
    if not isinstance(record, dict) or record.get('status') != 'accepted':
        return None
    view = record.get('reaction_view') if isinstance(record.get('reaction_view'), dict) else page_reaction_view(record)
    if not view:
        return None
    return page_equation_key(view.get('before'), view.get('after'))


def page_withdrawn_call_ids(journal):
    """Earlier drawings of a step that was drawn again. Page only.

    A shown reaction is that verified step when their structures are the
    same. A shown reaction that matches no verified step is an attempt at
    the earliest accepted step that still has no matching drawing, including
    an accepted step whose equation key could not be formed. A later
    drawing of the same step withdraws the earlier ones. The drawings are
    not deleted. Illustration drawings are not a pathway step. The journal
    is not changed.
    """
    journal = journal or {}
    verifies = []
    draws = []
    for call_id, entry in journal.items():
        if not isinstance(entry, dict):
            continue
        started = entry.get('started_at')
        started = started if isinstance(started, (int, float)) else 0
        result = entry.get('result') if isinstance(entry.get('result'), dict) else {}
        if entry.get('tool') == 'verify_step' and result.get('status') == 'accepted':
            # Keep the step even when no equation key can be formed (a
            # verified structure that SMILES cannot name). Exact match
            # still requires a key; leftover assignment uses the rest.
            verifies.append((started, call_id, _page_verified_key(result)))
        elif entry.get('tool') == 'draw_chemistry' and result.get('status') == 'drawn':
            arguments = entry.get('arguments') if isinstance(entry.get('arguments'), dict) else {}
            if arguments.get('basis') == 'illustration':
                continue
            shown = page_shown_drawing(result.get('chemical_drawing'))
            if not shown or shown.get('kind') != 'reaction':
                continue
            draws.append((started, call_id, page_equation_key(shown['reactants'], shown['products'])))
    verifies.sort()
    draws.sort()
    matched = set()
    assigned = {}
    for started, call_id, key in draws:
        index = next((i for i, row in enumerate(verifies) if key is not None and row[2] == key), None)
        if index is None:
            # The earliest accepted step that still has no drawing, including
            # when the drawing's equation key does not match (spectator
            # species, or several species written as one dotted SMILES).
            index = next((i for i in range(len(verifies)) if i not in matched), None)
        if index is None:
            continue
        matched.add(index)
        assigned.setdefault(index, []).append(call_id)
    withdrawn = set()
    for call_ids in assigned.values():
        withdrawn.update(call_ids[:-1])
    return withdrawn



def page_drawing_step_call_ids(journal):
    """Which accepted step each shown reaction drawing is a drawing of. Page only.

    Same matching as page_withdrawn_call_ids: a shown reaction is the
    accepted step whose structures it shows, otherwise the earliest accepted
    step that still has no matching drawing, including an accepted step
    whose equation key could not be formed. Returns draw call_id -> the
    call_id of that step. Withdrawn steps are left out by the caller. The
    journal is not changed.
    """
    journal = journal or {}
    verifies = []
    draws = []
    for call_id, entry in journal.items():
        if not isinstance(entry, dict):
            continue
        started = entry.get('started_at')
        started = started if isinstance(started, (int, float)) else 0
        result = entry.get('result') if isinstance(entry.get('result'), dict) else {}
        if entry.get('tool') == 'verify_step' and result.get('status') == 'accepted':
            # Keep the step even when no equation key can be formed (a
            # verified structure that SMILES cannot name). Exact match
            # still requires a key; leftover assignment uses the rest.
            verifies.append((started, call_id, _page_verified_key(result)))
        elif entry.get('tool') == 'draw_chemistry' and result.get('status') == 'drawn':
            arguments = entry.get('arguments') if isinstance(entry.get('arguments'), dict) else {}
            if arguments.get('basis') == 'illustration':
                continue
            shown = page_shown_drawing(result.get('chemical_drawing'))
            if not shown or shown.get('kind') != 'reaction':
                continue
            draws.append((started, call_id, page_equation_key(shown['reactants'], shown['products'])))
    verifies.sort()
    draws.sort()
    matched = set()
    assigned = {}
    for started, call_id, key in draws:
        index = next((i for i, row in enumerate(verifies) if key is not None and row[2] == key), None)
        if index is None:
            # The earliest accepted step that still has no drawing, including
            # when the drawing's equation key does not match (spectator
            # species, or several species written as one dotted SMILES).
            index = next((i for i in range(len(verifies)) if i not in matched), None)
        if index is None:
            continue
        matched.add(index)
        assigned[call_id] = verifies[index][1]
    return assigned
