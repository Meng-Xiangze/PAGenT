"""Execute a locked five-part reaction rule object on mapped molecules.

The rule object is rule_id, atom_roles, structural_edits, model_description,
display. This module looks up the rule, checks the named atoms against
atom_roles, resolves hydrogen scheme B, and applies structural_edits. It does
not enumerate candidates, rank them, or replace the written-step checker.
"""
from __future__ import annotations

import json
from pathlib import Path

from rdkit import Chem

from .photochemical_event_rules import apply_spec, _conjugated_alkene
from .concerted_event_rules import _TypedRules
from .hydrogen_exchange_rules import apply_named as apply_named_double_hydrogen_shift

LIBRARY_PATH = (
    Path(__file__).resolve().parents[3]
    / 'workbench' / 'polymer_pathway_ui' / 'rule_library.json'
)

_LIBRARY = None
_BY_ID = None
_SYNONYMS = None


def _load():
    global _LIBRARY, _BY_ID, _SYNONYMS
    if _LIBRARY is not None:
        return
    _LIBRARY = json.loads(LIBRARY_PATH.read_text(encoding='utf-8'))
    _BY_ID = {}
    for entry in _LIBRARY['entries']:
        if entry['rule_id'] in _BY_ID:
            raise ValueError('duplicate rule_id %s' % entry['rule_id'])
        _BY_ID[entry['rule_id']] = entry
    _SYNONYMS = dict(_RULE_ID_SYNONYMS)
    for key, rid in list(_SYNONYMS.items()):
        if rid not in _BY_ID:
            raise ValueError('synonym %s points at missing rule %s' % (key, rid))


def load_library():
    _load()
    return _LIBRARY


def find_rule(query):
    """Return the rule object for a rule_id, engine family, or known synonym."""
    _load()
    if query in _BY_ID:
        return _BY_ID[query]
    rid = _SYNONYMS.get(query)
    if rid is not None:
        return _BY_ID[rid]
    return None


def _order(mol, i, j):
    bond = mol.GetBondBetweenAtoms(i, j)
    return 0.0 if bond is None else bond.GetBondTypeAsDouble()


def _component(mol, i):
    seen = set()
    stack = [i]
    while stack:
        x = stack.pop()
        if x in seen:
            continue
        seen.add(x)
        for neighbor in mol.GetAtomWithIdx(x).GetNeighbors():
            stack.append(neighbor.GetIdx())
    return seen


def _heavy_neighbors(atom):
    return [n for n in atom.GetNeighbors() if n.GetAtomicNum() > 1]


def _hydrogen_count(atom):
    """Explicit neighboring H plus any implicit H. GetTotalNumHs is 0 after AddHs."""
    return atom.GetNumImplicitHs() + sum(
        1 for n in atom.GetNeighbors() if n.GetAtomicNum() == 1)


def _order_compatible(actual, expected):
    """Aromatic 1.5 is the same drawing as a Kekule 1 or 2; apply_spec already knows."""
    if actual == expected:
        return True
    return actual == 1.5 and expected in (1, 2)


def _is_z(mol, left, a, b, right):
    bond = mol.GetBondBetweenAtoms(a, b)
    if bond is None or bond.GetStereo() not in (
            Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOZ,
            Chem.BondStereo.STEREOCIS, Chem.BondStereo.STEREOTRANS):
        return False
    refs = list(bond.GetStereoAtoms())
    if len(refs) != 2:
        return False
    if bond.GetBeginAtomIdx() != a:
        refs.reverse()
    trans = bond.GetStereo() in (Chem.BondStereo.STEREOE, Chem.BondStereo.STEREOTRANS)
    is_trans = trans ^ (left != refs[0]) ^ (right != refs[1])
    return not is_trans


def _state_of(mol, idx, states):
    if not states:
        return {}
    for j in _component(mol, idx):
        mapped = mol.GetAtomWithIdx(j).GetAtomMapNum()
        if mapped and mapped in states:
            return states[mapped]
    return {}


def _check_roles(mol, rule, role_idx, states):
    errors = []
    roles = rule['atom_roles']
    for name, spec in roles.items():
        if name not in role_idx:
            if spec.get('optional'):
                continue
            errors.append('missing role %s' % name)
            continue
        atom = mol.GetAtomWithIdx(role_idx[name])
        if spec.get('not_hydrogen') and atom.GetAtomicNum() == 1:
            errors.append('role %s is hydrogen' % name)
        if spec.get('elements') and atom.GetSymbol() not in spec['elements']:
            errors.append('role %s is %s, not %s' % (name, atom.GetSymbol(), spec['elements']))
        if spec.get('radicals') is not None and atom.GetNumRadicalElectrons() != spec['radicals']:
            errors.append('role %s radical count %s, not %s' % (
                name, atom.GetNumRadicalElectrons(), spec['radicals']))
        if spec.get('charge') is not None and atom.GetFormalCharge() != spec['charge']:
            errors.append('role %s charge %s, not %s' % (
                name, atom.GetFormalCharge(), spec['charge']))
        if spec.get('has_hydrogen') and _hydrogen_count(atom) < 1:
            errors.append('role %s has no hydrogen' % name)
        if spec.get('hydrogen_count') is not None and _hydrogen_count(atom) != spec['hydrogen_count']:
            errors.append('role %s hydrogen count %s, not %s' % (
                name, _hydrogen_count(atom), spec['hydrogen_count']))
        if spec.get('aromatic') is False and atom.GetIsAromatic():
            errors.append('role %s is aromatic' % name)
        if spec.get('bare') and atom.GetDegree() != 0:
            errors.append('role %s is not a bare atom' % name)
        if spec.get('coordination') is not None and atom.GetDegree() != spec['coordination']:
            errors.append('role %s coordination %s, not %s' % (
                name, atom.GetDegree(), spec['coordination']))
        if spec.get('all_single_bonds') and any(
                bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds()):
            errors.append('role %s is not all single bonds' % name)
        if spec.get('tertiary') and len(_heavy_neighbors(atom)) != 3:
            errors.append('role %s is not tertiary' % name)
        if spec.get('allylic_or_tertiary'):
            tertiary = len(_heavy_neighbors(atom)) == 3
            allylic = False
            for neighbor in _heavy_neighbors(atom):
                if neighbor.GetSymbol() != 'C':
                    continue
                for bond in neighbor.GetBonds():
                    other = bond.GetOtherAtom(neighbor)
                    if other.GetIdx() == atom.GetIdx():
                        continue
                    if bond.GetBondTypeAsDouble() >= 2 and other.GetSymbol() == 'C':
                        allylic = True
            if not (tertiary or allylic):
                errors.append('role %s is not allylic or tertiary' % name)
        if spec.get('carbon_only_as_nitrile') and atom.GetSymbol() == 'C' and not any(
                bond.GetBondTypeAsDouble() == 3 and bond.GetOtherAtom(atom).GetSymbol() == 'N'
                for bond in atom.GetBonds()):
            errors.append('role %s is carbon but not a nitrile carbon' % name)
        if spec.get('bonded_to_one_of'):
            near = [other for other in spec['bonded_to_one_of'] if other in role_idx
                    and _order(mol, atom.GetIdx(), role_idx[other]) == 1]
            if not near:
                errors.append('role %s is not single-bonded to one of %s' % (
                    name, spec['bonded_to_one_of']))
        if spec.get('sulfur_two_carbon'):
            heavy = _heavy_neighbors(atom)
            if not (len(heavy) == 2 and all(n.GetSymbol() == 'C' for n in heavy)):
                errors.append('role %s is not a dicoordinate carbon-bound sulfur' % name)
        if spec.get('closed_shell_component'):
            for j in _component(mol, atom.GetIdx()):
                other = mol.GetAtomWithIdx(j)
                if other.GetNumRadicalElectrons() or other.GetFormalCharge():
                    errors.append('role %s is not in a neutral closed-shell component' % name)
                    break
        want_term = spec.get('oxygen_term')
        if want_term:
            got = _state_of(mol, atom.GetIdx(), states).get('oxygen_term')
            if got != want_term:
                errors.append('role %s oxygen term %s, not %s' % (name, got, want_term))
        want_ex = spec.get('excited_state')
        if want_ex:
            got = _state_of(mol, atom.GetIdx(), states).get('excited_state')
            if want_ex == 'S1/T1':
                if got not in ('S1', 'T1', 'S1/T1'):
                    errors.append('role %s is not in an S1/T1 drawing' % name)
            elif got != want_ex:
                errors.append('role %s excited state %s, not %s' % (name, got, want_ex))
        for link in spec.get('bonds') or []:
            other = link['to']
            if other not in role_idx:
                errors.append('missing role %s for bond from %s' % (other, name))
                continue
            actual = _order(mol, role_idx[name], role_idx[other])
            if 'order' in link and not _order_compatible(actual, link['order']):
                errors.append('bond %s-%s order %s, not %s' % (name, other, actual, link['order']))
            if 'order_at_least' in link and actual < link['order_at_least']:
                errors.append('bond %s-%s order %s, below %s' % (
                    name, other, actual, link['order_at_least']))
            if link.get('conjugated_nonaromatic'):
                bond = mol.GetBondBetweenAtoms(role_idx[name], role_idx[other])
                if bond is not None and (bond.GetIsAromatic()
                                        or atom.GetIsAromatic()
                                        or mol.GetAtomWithIdx(role_idx[other]).GetIsAromatic()):
                    errors.append('bond %s-%s is aromatic' % (name, other))
                elif not _conjugated_alkene(mol, role_idx[name], role_idx[other]):
                    errors.append('bond %s-%s is not a conjugated nonaromatic C=C' % (name, other))
            if link.get('z_configuration'):
                left_name = _flank(roles, name, other, 'left')
                right_name = _flank(roles, other, name, 'right')
                if not left_name or not right_name:
                    errors.append('bond %s-%s has no chain for Z' % (name, other))
                elif left_name not in role_idx or right_name not in role_idx:
                    errors.append('missing flank for Z of %s-%s' % (name, other))
                elif not _is_z(mol, role_idx[left_name], role_idx[name],
                               role_idx[other], role_idx[right_name]):
                    errors.append('bond %s-%s is not Z' % (name, other))
    return errors


def _flank(roles, center, away, side):
    """Neighbor role of `center` that is not `away`, for the Z-chain check."""
    spec = roles.get(center) or {}
    for link in spec.get('bonds') or []:
        if link['to'] != away:
            return link['to']
    # also a role that lists a bond to center
    for name, other in roles.items():
        if name in (center, away):
            continue
        for link in (other.get('bonds') or []):
            if link['to'] == center:
                return name
    return None


def _explicit_hydrogens(mol, idx, used):
    atom = mol.GetAtomWithIdx(idx)
    found = []
    for neighbor in atom.GetNeighbors():
        if neighbor.GetAtomicNum() != 1:
            continue
        if neighbor.GetIdx() in used:
            continue
        if neighbor.GetFormalCharge() or neighbor.GetNumRadicalElectrons():
            continue
        if _order(mol, idx, neighbor.GetIdx()) != 1:
            continue
        found.append(neighbor)
    found.sort(key=lambda a: (a.GetAtomMapNum() or 10 ** 9, a.GetIdx()))
    return found


def _realize_hydrogen(rw, idx, used):
    """Return (h_idx, assigned_map_or_None). Adds an explicit H if needed."""
    found = _explicit_hydrogens(rw, idx, used)
    if found:
        return found[0].GetIdx(), None
    atom = rw.GetAtomWithIdx(idx)
    if _hydrogen_count(atom) < 1:
        return None, None
    # Implicit H still on the atom. Tool assigns the next map number.
    next_map = max((a.GetAtomMapNum() for a in rw.GetAtoms()), default=0) + 1
    hydrogen = Chem.Atom(1)
    hydrogen.SetAtomMapNum(next_map)
    hydrogen.SetNoImplicit(True)
    h_idx = rw.AddAtom(hydrogen)
    rw.AddBond(idx, h_idx, Chem.BondType.SINGLE)
    atom.SetNumExplicitHs(max(0, atom.GetNumExplicitHs() - 1))
    return h_idx, next_map


def _combine(mols):
    copies = [Chem.Mol(m) for m in mols]
    out = copies[0]
    for mol in copies[1:]:
        out = Chem.CombineMols(out, mol)
    return Chem.RWMol(out), copies


def template_rule(rule):
    """The five-part rule object of an added template rule (user.* or literature.*).

    Each template label is a role, named by its number. The reactant SMARTS must
    match on the named atoms. oxygen_edits {label, before, after}: before is the
    term the O2 holding that label must have; after is the term of the O2 that
    holds that label after the step.
    """
    roles = {}
    for text in rule.get('reactant_smarts') or []:
        query = Chem.MolFromSmarts(text) if isinstance(text, str) else None
        for atom in (query.GetAtoms() if query is not None else []):
            if atom.GetAtomMapNum():
                roles[str(atom.GetAtomMapNum())] = {}
    edits = {
        'bonds': [{'roles': [str(x) for x in e['labels']], 'before': e['before'], 'after': e['after']}
                  for e in rule.get('bond_edits') or []],
        'radicals': [{'role': str(e['label']), 'before': e['before'], 'after': e['after']}
                     for e in rule.get('atom_edits') or [] if e.get('field') == 'radicals'],
        'charges': [{'role': str(e['label']), 'before': e['before'], 'after': e['after']}
                    for e in rule.get('atom_edits') or [] if e.get('field') == 'charge'],
    }
    for e in rule.get('oxygen_edits') or []:
        name = str(e.get('label'))
        if name not in roles:
            continue
        if e.get('before'):
            roles[name]['oxygen_term'] = e['before']
        if e.get('after'):
            edits.setdefault('oxygen_terms', []).append({'role': name, 'after': e['after']})
    return {'rule_id': rule.get('id'), 'atom_roles': roles, 'structural_edits': edits,
            'reactant_smarts': list(rule.get('reactant_smarts') or [])}


def _template_errors(mol, rule, role_idx):
    """Each reactant SMARTS of a template rule must match on the named atoms."""
    errors = []
    for text in rule.get('reactant_smarts') or []:
        query = Chem.MolFromSmarts(text)
        if query is None:
            errors.append('pattern %s does not parse' % text)
            continue
        want = {}
        for atom in query.GetAtoms():
            name = str(atom.GetAtomMapNum())
            if name not in role_idx:
                break
            want[atom.GetIdx()] = role_idx[name]
        else:
            if not any(all(match[q] == i for q, i in want.items())
                       for match in mol.GetSubstructMatches(query, uniquify=False, maxMatches=10000)):
                errors.append('pattern %s does not match on the named atoms' % text)
    return errors


def execute_rule(rule_id, mols, roles, states=None, rule=None):
    """Apply the rule's defined change.

    mols: mapped RDKit molecules (explicit H from parse_molecule is fine).
    roles: role name -> atom map number. The model does not name hydrogens.
    states: atom map -> {'oxygen_term': ..., 'excited_state': ...} for the
            component that contains that atom.

    On failure the input molecules are unchanged and every error is returned.
    On success returns product fragment molecules, assigned hydrogen maps,
    and any oxygen-term or excited-state change the rule defined.
    """
    rule = rule or find_rule(rule_id)
    if rule is None:
        return {'ok': False, 'errors': ['unknown rule_id %s' % rule_id],
                'mols': [Chem.Mol(m) for m in mols]}
    result = _execute(rule, mols, roles, states)
    if result.get('ok') or not rule['structural_edits'].get('reversible'):
        return result
    back = _execute(_reversed(rule), mols, roles, states)
    if back.get('ok'):
        return back
    result['errors'] = (['forward: %s' % e for e in result.get('errors') or []]
                        + ['reverse: %s' % e for e in back.get('errors') or []])
    return result


def _reversed(rule):
    """The same rule read backwards: every declared bond, charge, radical and
    hydrogen move runs from its after value to its before value."""
    rule = json.loads(json.dumps(rule))
    edits = rule['structural_edits']
    flip = {}
    delta_shift = {}
    for item in edits.get('bonds') or []:
        if 'delta' in item:
            delta_shift[frozenset(item['roles'])] = item['delta']
            item['delta'] = -item['delta']
            continue
        flip[frozenset(item['roles'])] = (item['before'], item['after'])
        item['before'], item['after'] = item['after'], item['before']
    for key in ('radicals', 'charges'):
        for item in edits.get(key) or []:
            if 'shift' in item:
                item['shift'] = -item['shift']
            else:
                item['before'], item['after'] = item['after'], item['before']
    hydrogen = edits.get('hydrogen') or {}
    for move in hydrogen.get('moves') or []:
        rule['atom_roles'][move['from']].pop('has_hydrogen', None)
        move['from'], move['to'] = move['to'], move['from']
    for name, spec in rule['atom_roles'].items():
        for link in spec.get('bonds') or []:
            pair = flip.get(frozenset((name, link['to'])))
            if pair and link.get('order') == pair[0]:
                link['order'] = pair[1]
            shift = delta_shift.get(frozenset((name, link['to'])))
            if shift is None:
                continue
            # A bond that changed by delta now starts from the other side of that change.
            for key in ('order', 'order_at_least', 'order_at_most'):
                if key in link:
                    link[key] += shift
            if link.get('order_at_least', 1) <= 0:
                link.pop('order_at_least')
    return rule


def _execute(rule, mols, roles, states=None):
    states = states or {}
    errors = []
    if not mols:
        return {'ok': False, 'errors': ['no molecules'], 'mols': []}
    combined, originals = _combine(mols)
    by_map = {}
    for atom in combined.GetAtoms():
        mapped = atom.GetAtomMapNum()
        if not mapped:
            continue
        if mapped in by_map:
            errors.append('duplicate atom map %s' % mapped)
        by_map[mapped] = atom.GetIdx()
    role_idx = {}
    for name, mapped in roles.items():
        if mapped not in by_map:
            errors.append('role %s map %s is not in the molecules' % (name, mapped))
        else:
            role_idx[name] = by_map[mapped]
    extra = set(roles) - set(rule['atom_roles'])
    if extra:
        errors.append('roles not in the rule: %s' % sorted(extra))
    errors.extend(_check_roles(combined, rule, role_idx, states))
    if rule.get('reactant_smarts') and not errors:
        errors.extend(_template_errors(combined, rule, role_idx))
    edits = rule['structural_edits']
    used_h = set()
    assigned = {}
    h_moves = []
    hydrogen = edits.get('hydrogen') or {}
    if hydrogen and hydrogen.get('scheme') != 'B':
        errors.append('hydrogen scheme is not B')
    bonds = edits.get('bonds')
    if isinstance(bonds, dict) and bonds.get('kind') == 'six_atom_alternation':
        if errors:
            return {'ok': False, 'errors': errors, 'mols': originals,
                    'rule_id': rule['rule_id']}
        return _execute_six_atom_alternation(
            rule, combined, originals, role_idx, states, edits)
    if not errors:
        for move in hydrogen.get('moves') or []:
            src, dst = move['from'], move['to']
            if src not in role_idx or dst not in role_idx:
                errors.append('hydrogen move %s -> %s is missing a role' % (src, dst))
                continue
            h_idx, new_map = _realize_hydrogen(combined, role_idx[src], used_h)
            if h_idx is None:
                errors.append('role %s has no hydrogen to move' % src)
                continue
            used_h.add(h_idx)
            if new_map:
                assigned.setdefault(src, []).append(new_map)
            h_moves.append((h_idx, role_idx[src], role_idx[dst]))
        for pair in hydrogen.get('form_h2') or []:
            src, other = pair['from'], pair['and_from']
            if src not in role_idx or other not in role_idx:
                errors.append('H2 pair %s, %s is missing a role' % (src, other))
                continue
            h1, map1 = _realize_hydrogen(combined, role_idx[src], used_h)
            if h1 is not None:
                used_h.add(h1)
            h2, map2 = _realize_hydrogen(combined, role_idx[other], used_h)
            if h2 is not None:
                used_h.add(h2)
            if h1 is None:
                errors.append('role %s has no hydrogen to eliminate' % src)
            if h2 is None:
                errors.append('role %s has no hydrogen to eliminate' % other)
            if h1 is not None and h2 is not None:
                if map1:
                    assigned.setdefault(src, []).append(map1)
                if map2:
                    assigned.setdefault(other, []).append(map2)
                h_moves.append(('h2', h1, role_idx[src], h2, role_idx[other]))
    if errors:
        return {'ok': False, 'errors': errors, 'mols': originals,
                'rule_id': rule['rule_id']}
    spec = {'physical_edits': [], 'electronic_representation_edits': [],
            'radical_edits': [], 'charge_edits': []}
    # Rebuild index map: realizing H may have shifted nothing if AddAtom appends.
    def pair_edit(i, j, before, after, field='physical_edits'):
        spec[field].append({'atoms': [i, j], 'before': float(before), 'after': float(after)})

    for item in edits.get('bonds') or []:
        i, j = role_idx[item['roles'][0]], role_idx[item['roles'][1]]
        before = _order(combined, i, j)
        if 'delta' in item:
            after = before + item['delta']
        else:
            if not _order_compatible(before, item['before']):
                errors.append('bond %s-%s order %s, not %s' % (
                    item['roles'][0], item['roles'][1], before, item['before']))
                continue
            after = item['after']
        if after < 0:
            errors.append('bond %s-%s would have order %s' % (
                item['roles'][0], item['roles'][1], after))
            continue
        pair_edit(i, j, before, after)
    for item in edits.get('electronic_representation') or []:
        i, j = role_idx[item['roles'][0]], role_idx[item['roles'][1]]
        before = _order(combined, i, j)
        if not _order_compatible(before, item['before']):
            errors.append('electronic bond %s-%s order %s, not %s' % (
                item['roles'][0], item['roles'][1], before, item['before']))
            continue
        spec['electronic_representation_edits'].append(
            {'atoms': [i, j], 'before': float(before), 'after': float(item['after'])})
    for move in h_moves:
        if move[0] == 'h2':
            _, h1, c1, h2, c2 = move
            pair_edit(c1, h1, 1, 0)
            pair_edit(c2, h2, 1, 0)
            pair_edit(h1, h2, 0, 1)
        else:
            h_idx, src, dst = move
            pair_edit(src, h_idx, 1, 0)
            pair_edit(dst, h_idx, _order(combined, dst, h_idx), 1)
    for item in edits.get('radicals') or []:
        atom = combined.GetAtomWithIdx(role_idx[item['role']])
        if atom.GetNumRadicalElectrons() != item['before']:
            errors.append('role %s radical count %s, not %s' % (
                item['role'], atom.GetNumRadicalElectrons(), item['before']))
            continue
        spec['radical_edits'].append({
            'atom': role_idx[item['role']],
            'before': item['before'], 'after': item['after']})
    shifted = {}
    for item in edits.get('charges') or []:
        atom = combined.GetAtomWithIdx(role_idx[item['role']])
        before = atom.GetFormalCharge()
        if 'shift' in item:
            # Two roles may be one atom (a proton lands on the leaving atom): their shifts add.
            shifted[atom.GetIdx()] = shifted.get(atom.GetIdx(), 0) + item['shift']
            continue
        if before != item['before']:
            errors.append('role %s charge %s, not %s' % (
                item['role'], before, item['before']))
            continue
        spec['charge_edits'].append({
            'atom': atom.GetIdx(), 'before': before, 'after': item['after']})
    for idx, shift in shifted.items():
        if shift:
            before = combined.GetAtomWithIdx(idx).GetFormalCharge()
            spec['charge_edits'].append({'atom': idx, 'before': before, 'after': before + shift})
    if errors:
        return {'ok': False, 'errors': errors, 'mols': originals,
                'rule_id': rule['rule_id']}
    source = combined.GetMol()
    try:
        product = apply_spec(source, spec)
    except ValueError as exc:
        return {'ok': False, 'errors': ['apply failed: %s' % (exc,)],
                'mols': originals, 'rule_id': rule['rule_id']}
    fragments = Chem.GetMolFrags(product, asMols=True, sanitizeFrags=False)
    result_states = {}
    consumed_term = edits.get('oxygen_term_consumed')
    term_change = edits.get('oxygen_term')
    product_term = edits.get('product_oxygen_term')
    consumed_ex = edits.get('excited_state_consumed')
    set_ex = edits.get('excited_state')
    # Carry component state onto atoms that were not the defined change,
    # except when the rule consumes or replaces it.
    old_by_map = {a.GetAtomMapNum(): a.GetIdx() for a in source.GetAtoms() if a.GetAtomMapNum()}
    def component_maps(mol, idx):
        return [mol.GetAtomWithIdx(j).GetAtomMapNum()
                for j in _component(mol, idx) if mol.GetAtomWithIdx(j).GetAtomMapNum()]

    if term_change:
        target = None
        for name, spec_role in rule['atom_roles'].items():
            if spec_role.get('oxygen_term') == term_change['from']:
                target = role_idx[name]
                break
        if target is not None:
            for mapped in component_maps(product, _idx_in(product, source.GetAtomWithIdx(target).GetAtomMapNum())):
                result_states.setdefault(mapped, {})['oxygen_term'] = term_change['to']
    if product_term:
        for item in edits.get('bonds') or []:
            if item.get('after') == 2:
                i = _idx_in(product, source.GetAtomWithIdx(role_idx[item['roles'][0]]).GetAtomMapNum())
                j = _idx_in(product, source.GetAtomWithIdx(role_idx[item['roles'][1]]).GetAtomMapNum())
                if i is not None and j is not None and _order(product, i, j) == 2:
                    ai, aj = product.GetAtomWithIdx(i), product.GetAtomWithIdx(j)
                    if ai.GetSymbol() == 'O' and aj.GetSymbol() == 'O':
                        for mapped in component_maps(product, i):
                            result_states.setdefault(mapped, {})['oxygen_term'] = product_term
    for item in edits.get('oxygen_terms') or []:
        idx = _idx_in(product, source.GetAtomWithIdx(role_idx[item['role']]).GetAtomMapNum())
        if idx is not None:
            for mapped in component_maps(product, idx):
                result_states.setdefault(mapped, {})['oxygen_term'] = item['after']
    if set_ex:
        for name, spec_role in rule['atom_roles'].items():
            if spec_role.get('closed_shell_component') or spec_role.get('excited_state'):
                idx = _idx_in(product, source.GetAtomWithIdx(role_idx[name]).GetAtomMapNum())
                if idx is not None:
                    for mapped in component_maps(product, idx):
                        result_states.setdefault(mapped, {})['excited_state'] = set_ex
                break
    # Keep oxygen/excited state only on a component whose atom maps did not
    # change. Touching the component does not keep the old term unless the
    # rule set a new one.
    def _map_components(mol):
        seen_c = set()
        out = []
        for atom in mol.GetAtoms():
            if atom.GetIdx() in seen_c:
                continue
            comp = _component(mol, atom.GetIdx())
            seen_c.update(comp)
            out.append(frozenset(
                mol.GetAtomWithIdx(j).GetAtomMapNum()
                for j in comp if mol.GetAtomWithIdx(j).GetAtomMapNum()))
        return out

    unchanged = set()
    product_comps = _map_components(product)
    for comp in _map_components(source):
        if comp in product_comps:
            unchanged.update(comp)

    for mapped, state in states.items():
        idx = _idx_in(product, mapped)
        if idx is None:
            continue
        if mapped not in unchanged:
            continue
        carried = dict(state)
        if consumed_term and carried.get('oxygen_term') == consumed_term:
            # Only consume if this component was the role that required it.
            keep = True
            for name, spec_role in rule['atom_roles'].items():
                if spec_role.get('oxygen_term') == consumed_term:
                    src_idx = role_idx[name]
                    if mapped in component_maps(source, src_idx):
                        keep = False
            if not keep:
                carried.pop('oxygen_term', None)
        if consumed_ex and carried.get('excited_state'):
            keep = True
            for name, spec_role in rule['atom_roles'].items():
                if spec_role.get('excited_state'):
                    if mapped in component_maps(source, role_idx[name]):
                        keep = False
            if not keep:
                carried.pop('excited_state', None)
        if carried:
            result_states.setdefault(mapped, {}).update(
                {k: v for k, v in carried.items() if k not in result_states.get(mapped, {})})
    return {
        'ok': True,
        'errors': [],
        'rule_id': rule['rule_id'],
        'mols': list(fragments),
        'hydrogen_maps': assigned,
        'states': result_states,
        'photons': edits.get('photons', 0),
    }


def _unmapped_product_key(typed, target):
    """Product identity without atom-map numbers. Which hydrogen moved is not a second product."""
    new = typed.info(target)
    if new is None:
        return None
    from .hydrogen_exchange_rules import _unmapped_product
    return _unmapped_product(new['key'])


def _donor_hydrogens(mol, idx, used):
    found = _explicit_hydrogens(mol, idx, used)
    if found:
        return [(atom.GetIdx(), None) for atom in found]
    h_idx, new_map = _realize_hydrogen(mol, idx, used)
    if h_idx is None:
        return []
    return [(h_idx, new_map)]


def _execute_six_atom_alternation(rule, combined, originals, role_idx, states, edits):
    """Apply the declared six-atom alternation on the named donors and acceptors.

    Hydrogen is scheme B: the model names the hydrogen-carrying atoms. The tool
    takes that atom's hydrogen and assigns a number only when one must be written.
    Other hydrogen pairs and other acceptors are not searched.
    """
    d1 = role_idx.get('d1')
    d2 = role_idx.get('d2')
    a1 = role_idx.get('a1')
    a2 = role_idx.get('a2')
    if d1 is None or d2 is None:
        return {'ok': False, 'errors': ['missing role d1 or d2'], 'mols': originals,
                'rule_id': rule['rule_id']}
    h1_opts = _donor_hydrogens(combined, d1, set())
    if d1 == d2:
        h2_opts = h1_opts
    else:
        used = {h for h, _ in h1_opts}
        h2_opts = _donor_hydrogens(combined, d2, used)
    assigned = {}
    for src, opts in (('d1', h1_opts), ('d2', h2_opts)):
        for _, new_map in opts:
            if new_map:
                assigned.setdefault(src, []).append(new_map)
    if not h1_opts:
        return {'ok': False, 'errors': ['role d1 has no hydrogen to move'],
                'mols': originals, 'rule_id': rule['rule_id']}
    if not h2_opts:
        return {'ok': False, 'errors': ['role d2 has no hydrogen to move'],
                'mols': originals, 'rule_id': rule['rule_id']}
    try:
        typed = _TypedRules(combined)
    except (ValueError, RuntimeError) as exc:
        return {'ok': False, 'errors': ['this structure cannot take the six-atom change: %s' % exc],
                'mols': originals, 'rule_id': rule['rule_id']}
    info = typed.info(typed.initial)
    if info is None:
        return {'ok': False, 'errors': ['this structure cannot take the six-atom change'],
                'mols': originals, 'rule_id': rule['rule_id']}
    found = []
    seen = set()
    last_errors = []
    for h1, _m1 in h1_opts:
        for h2, _m2 in h2_opts:
            if h1 == h2:
                continue
            target, errors = apply_named_double_hydrogen_shift(
                typed, typed.initial, info, d1, d2, h1, h2, a1, a2)
            last_errors = errors
            if target is None:
                continue
            signature = _unmapped_product_key(typed, target)
            if signature is None or signature in seen:
                continue
            seen.add(signature)
            found.append(target)
    if not found:
        return {'ok': False, 'errors': last_errors or ['those atoms do not close one six-atom double hydrogen shift'],
                'mols': originals, 'rule_id': rule['rule_id']}
    if len(found) > 1:
        return {'ok': False, 'errors': ['those atoms close more than one double hydrogen shift'],
                'mols': originals, 'rule_id': rule['rule_id']}
    try:
        product = typed.graph_mol(found[0])
    except ValueError as exc:
        return {'ok': False, 'errors': ['apply failed: %s' % exc],
                'mols': originals, 'rule_id': rule['rule_id']}
    fragments = Chem.GetMolFrags(product, asMols=True, sanitizeFrags=False)
    source = combined.GetMol()
    result_states = {}
    consumed_term = edits.get('oxygen_term_consumed')
    consumed_ex = edits.get('excited_state_consumed')

    def component_maps(mol, idx):
        return [mol.GetAtomWithIdx(j).GetAtomMapNum()
                for j in _component(mol, idx) if mol.GetAtomWithIdx(j).GetAtomMapNum()]

    def _map_components(mol):
        seen_c = set()
        out = []
        for atom in mol.GetAtoms():
            if atom.GetIdx() in seen_c:
                continue
            comp = _component(mol, atom.GetIdx())
            seen_c.update(comp)
            out.append(frozenset(
                mol.GetAtomWithIdx(j).GetAtomMapNum()
                for j in comp if mol.GetAtomWithIdx(j).GetAtomMapNum()))
        return out

    unchanged = set()
    product_comps = _map_components(product)
    for comp in _map_components(source):
        if comp in product_comps:
            unchanged.update(comp)
    for mapped, state in states.items():
        idx = _idx_in(product, mapped)
        if idx is None or mapped not in unchanged:
            continue
        carried = dict(state)
        if consumed_term and carried.get('oxygen_term') == consumed_term:
            keep = True
            for name, spec_role in rule['atom_roles'].items():
                if spec_role.get('oxygen_term') == consumed_term:
                    src_idx = role_idx.get(name)
                    if src_idx is not None and mapped in component_maps(source, src_idx):
                        keep = False
            if not keep:
                carried.pop('oxygen_term', None)
        if consumed_ex and carried.get('excited_state'):
            keep = True
            for name, spec_role in rule['atom_roles'].items():
                if spec_role.get('excited_state'):
                    src_idx = role_idx.get(name)
                    if src_idx is not None and mapped in component_maps(source, src_idx):
                        keep = False
            if not keep:
                carried.pop('excited_state', None)
        if carried:
            result_states.setdefault(mapped, {}).update(
                {k: v for k, v in carried.items() if k not in result_states.get(mapped, {})})
    return {
        'ok': True,
        'errors': [],
        'rule_id': rule['rule_id'],
        'mols': list(fragments),
        'hydrogen_maps': assigned,
        'states': result_states,
        'photons': edits.get('photons', 0),
    }



def _idx_in(mol, mapped):
    for atom in mol.GetAtoms():
        if atom.GetAtomMapNum() == mapped:
            return atom.GetIdx()
    return None


# Known engine identifiers and old library names that resolve to a rule_id.
# These are lookup keys, not fields of the rule object.
_RULE_ID_SYNONYMS = {
    "E2 elimination": "beta_elimination_e2",
    "beta_elimination_e2": "beta_elimination_e2",
    "C–halogen heterolysis": "c_halogen_heterolysis",
    "c_halogen_heterolysis": "c_halogen_heterolysis",
    "carbonyl-forming elimination": "carbonyl_forming_elimination",
    "carbonyl_forming_elimination": "carbonyl_forming_elimination",
    "protonated_acetal_heterolysis": "carbonyl_forming_elimination",
    "tetrahedral_carbonyl_elimination": "carbonyl_forming_elimination",
    "carbonyl oxide dioxirane closure": "carbonyl_oxide_dioxirane_closure",
    "carbonyl_oxide_dioxirane_closure": "carbonyl_oxide_dioxirane_closure",
    "Alder ene": "concerted.alder_ene",
    "concerted.alder_ene": "concerted.alder_ene",
    "concerted.double_hydrogen_shift": "concerted.double_hydrogen_shift",
    "double hydrogen shift": "concerted.double_hydrogen_shift",
    "X-Y pi addition": "concerted.pi_xy_addition_elimination",
    "X-Y pi addition/elimination": "concerted.pi_xy_addition_elimination",
    "concerted.pi_xy_addition_elimination": "concerted.pi_xy_addition_elimination",
    "concerted.pi_xy_addition": "concerted.pi_xy_addition_elimination",
    "concerted.pi_xy_cyclization": "concerted.pi_xy_addition_elimination",
    "concerted.pi_xy_elimination": "concerted.pi_xy_addition_elimination",
    "ionic.pi_xy_capture": "concerted.pi_xy_addition_elimination",
    "ionic.pi_xy_departure": "concerted.pi_xy_addition_elimination",
    "ionic.pi_xy_deprotonation": "concerted.pi_xy_addition_elimination",
    "ionic.pi_xy_nitrile_protonation": "concerted.pi_xy_addition_elimination",
    "ionic.pi_xy_protonation": "concerted.pi_xy_addition_elimination",
    "concerted.thermal_1,4_molecular_H2_elimination": "concerted.thermal_1,4_molecular_H2_elimination",
    "legacy.thermal_1,4_molecular_H2_elimination": "concerted.thermal_1,4_molecular_H2_elimination",
    "thermal 1,4 molecular H2 elimination": "concerted.thermal_1,4_molecular_H2_elimination",
    "concerted.thermal_6pi_electrocyclic": "concerted.thermal_6pi_electrocyclic",
    "concerted.thermal_6pi_electrocyclic_closure": "concerted.thermal_6pi_electrocyclic",
    "thermal 6pi electrocyclic": "concerted.thermal_6pi_electrocyclic",
    "1,3-dipolar cycloaddition": "dipolar_3_2_cycloaddition",
    "dipolar_3_2_cycloaddition": "dipolar_3_2_cycloaddition",
    "ozone_alkene_cycloaddition": "dipolar_3_2_cycloaddition",
    "halide beta-hydrogen abstraction": "halide_beta_h_abstraction",
    "halide_beta_h_abstraction": "halide_beta_h_abstraction",
    "hydride transfer": "hydride_transfer",
    "hydride_transfer": "hydride_transfer",
    "hydroperoxysulfonium alkoxide addition": "hydroperoxysulfonium_alkoxide_addition",
    "hydroperoxysulfonium_alkoxide_addition": "hydroperoxysulfonium_alkoxide_addition",
    "1,3-hydrogen tautomerization": "legacy.1,3-hydrogen_tautomerization",
    "legacy.1,3-hydrogen_tautomerization": "legacy.1,3-hydrogen_tautomerization",
    "Korcek cyclic peroxide concerted fragmentation": "legacy.Korcek_cyclic_peroxide_concerted_fragmentation",
    "legacy.Korcek_cyclic_peroxide_concerted_fragmentation": "legacy.Korcek_cyclic_peroxide_concerted_fragmentation",
    "Korcek gamma-ketohydroperoxide cyclization": "legacy.Korcek_gamma-ketohydroperoxide_cyclization",
    "legacy.Korcek_gamma-ketohydroperoxide_cyclization": "legacy.Korcek_gamma-ketohydroperoxide_cyclization",
    "QOOH cyclic ether / OH concerted": "legacy.QOOH_cyclic_ether_/_OH_concerted",
    "legacy.QOOH_cyclic_ether_/_OH_concerted": "legacy.QOOH_cyclic_ether_/_OH_concerted",
    "closed-shell six-center elimination": "legacy.closed-shell_six-center_elimination",
    "legacy.closed-shell_six-center_elimination": "legacy.closed-shell_six-center_elimination",
    "carbonyl_nucleophilic_addition": "nucleophilic_carbonyl_addition",
    "nucleophilic carbonyl addition": "nucleophilic_carbonyl_addition",
    "nucleophilic_carbonyl_addition": "nucleophilic_carbonyl_addition",
    "anionic_pentacoordinate_silicon_collapse": "pentacoordinate_silicon_ligand_departure",
    "pentacoordinate silicon ligand departure": "pentacoordinate_silicon_ligand_departure",
    "pentacoordinate_silicon_collapse": "pentacoordinate_silicon_ligand_departure",
    "pentacoordinate_silicon_ligand_departure": "pentacoordinate_silicon_ligand_departure",
    "perepoxide allylic hydrogen abstraction": "perepoxide_allylic_hydrogen_abstraction",
    "perepoxide_allylic_hydrogen_abstraction": "perepoxide_allylic_hydrogen_abstraction",
    "alkene electronic excitation": "photo.absorption.alkene",
    "photo.absorption.alkene": "photo.absorption.alkene",
    "C–halogen photohomolysis": "photo.absorption.carbon_halogen",
    "photo.absorption.carbon_halogen": "photo.absorption.carbon_halogen",
    "carbonyl diradical excitation": "photo.absorption.carbonyl",
    "carbonyl electronic excitation": "photo.absorption.carbonyl",
    "photo.absorption.carbonyl": "photo.absorption.carbonyl",
    "disulfide photohomolysis": "photo.absorption.disulfide",
    "photo.absorption.disulfide": "photo.absorption.disulfide",
    "halogen–halogen photohomolysis": "photo.absorption.halogen_halogen",
    "photo.absorption.halogen_halogen": "photo.absorption.halogen_halogen",
    "peroxide photodissociation": "photo.absorption.peroxide",
    "photo.absorption.peroxide": "photo.absorption.peroxide",
    "excited carbonyl alpha cleavage": "photo.excited_carbonyl_alpha_cleavage",
    "photo.excited_carbonyl_alpha_cleavage": "photo.excited_carbonyl_alpha_cleavage",
    "excited carbonyl beta cleavage": "photo.excited_carbonyl_beta_cleavage",
    "photo.excited_carbonyl_beta_cleavage": "photo.excited_carbonyl_beta_cleavage",
    "primary ozonide cycloreversion": "primary_ozonide_cycloreversion",
    "primary_ozonide_cycloreversion": "primary_ozonide_cycloreversion",
    "proton transfer": "proton_transfer_hetero",
    "proton_transfer_dienone_ch": "proton_transfer_hetero",
    "proton_transfer_hetero": "proton_transfer_hetero",
    "peroxy radical addition to CO": "radical.CO_peroxy_addition",
    "radical.CO_peroxy_addition": "radical.CO_peroxy_addition",
    "H atom abstraction": "radical.H_atom_abstraction",
    "legacy.H_atom_abstraction": "radical.H_atom_abstraction",
    "legacy.intramolecular_H_migration": "radical.H_atom_abstraction",
    "radical.H_atom_abstraction": "radical.H_atom_abstraction",
    "acyl radical decarbonylation": "radical.acyl_radical_decarbonylation",
    "legacy.lone-pair-assisted_alpha_fragment_elimination": "radical.acyl_radical_decarbonylation",
    "radical.acyl_radical_decarbonylation": "radical.acyl_radical_decarbonylation",
    "acyloxy radical decarboxylation": "radical.acyloxy_decarboxylation",
    "radical.acyloxy_decarboxylation": "radical.acyloxy_decarboxylation",
    "alkoxy radical beta-scission": "radical.alkoxy_beta_scission",
    "radical.alkoxy_beta_scission": "radical.alkoxy_beta_scission",
    "atom abstraction": "radical.atom_abstraction",
    "radical.atom_abstraction": "radical.atom_abstraction",
    "beta scission": "radical.beta_scission",
    "legacy.beta_scission": "radical.beta_scission",
    "photo.local_beta_scission": "radical.beta_scission",
    "radical.beta_scission": "radical.beta_scission",
    "photo-Fries recombination": "radical.photo_fries_recombination",
    "radical.photo_fries_recombination": "radical.photo_fries_recombination",
    "legacy.radical_addition_to_pi_bond": "radical.radical_addition_to_pi_bond",
    "radical addition to pi bond": "radical.radical_addition_to_pi_bond",
    "radical.radical_addition_to_pi_bond": "radical.radical_addition_to_pi_bond",
    "legacy.disproportionation_/_H_loss": "radical.radical_disproportionation",
    "legacy.disproportionation_/_radical_H_acceptor": "radical.radical_disproportionation",
    "radical disproportionation": "radical.radical_disproportionation",
    "radical.radical_disproportionation": "radical.radical_disproportionation",
    "radical recombination": "radical.radical_recombination",
    "radical.radical_recombination": "radical.radical_recombination",
    "legacy.sigma_homolysis": "radical.sigma_homolysis",
    "radical.sigma_homolysis": "radical.sigma_homolysis",
    "sigma homolysis": "radical.sigma_homolysis",
    "sigma_homolysis": "radical.sigma_homolysis",
    "radical.triplet_O2_H_abstraction": "radical.triplet_O2_H_abstraction",
    "triplet O2 H abstraction": "radical.triplet_O2_H_abstraction",
    "radical.triplet_O2_radical_capture": "radical.triplet_O2_radical_capture",
    "triplet O2 radical capture": "radical.triplet_O2_radical_capture",
    "diene peroxide diradical ring closure": "ros.diene_peroxide_diradical_ring_closure",
    "ros.diene_peroxide_diradical_ring_closure": "ros.diene_peroxide_diradical_ring_closure",
    "hydroperoxyl H-atom disproportionation": "ros.hydroperoxyl_H-atom_disproportionation",
    "ros.hydroperoxyl_H-atom_disproportionation": "ros.hydroperoxyl_H-atom_disproportionation",
    "hydroperoxyl superoxide electron transfer": "ros.hydroperoxyl_superoxide_electron_transfer",
    "ros.hydroperoxyl_superoxide_electron_transfer": "ros.hydroperoxyl_superoxide_electron_transfer",
    "persulfoxide outer oxygen transfer": "ros.persulfoxide_outer_oxygen_transfer",
    "ros.persulfoxide_outer_oxygen_transfer": "ros.persulfoxide_outer_oxygen_transfer",
    "ros.singlet_O2_diene_diradical_addition": "ros.singlet_O2_diene_diradical_addition",
    "singlet O2 diene diradical addition": "ros.singlet_O2_diene_diradical_addition",
    "ros.singlet_O2_radical_capture": "ros.singlet_O2_radical_capture",
    "singlet O2 radical capture": "ros.singlet_O2_radical_capture",
    "ros.singlet_O2_sulfide_persulfoxide_addition": "ros.singlet_O2_sulfide_persulfoxide_addition",
    "singlet O2 sulfide persulfoxide addition": "ros.singlet_O2_sulfide_persulfoxide_addition",
    "singlet oxygen physical deactivation": "singlet_oxygen.physical_deactivation",
    "singlet_oxygen.physical_deactivation": "singlet_oxygen.physical_deactivation",
    "singlet oxygen diene 4+2 cycloaddition": "singlet_oxygen_diene_4_2_cycloaddition",
    "singlet_oxygen_diene_4_2_cycloaddition": "singlet_oxygen_diene_4_2_cycloaddition",
    "singlet O2 perepoxide addition": "singlet_oxygen_perepoxide_addition",
    "singlet_oxygen_perepoxide_addition": "singlet_oxygen_perepoxide_addition",
    "nucleophilic substitution": "sp3_nucleophilic_substitution",
    "sp3_nucleophilic_substitution": "sp3_nucleophilic_substitution",
    "sulfide peroxide oxygen transfer": "sulfide_peroxide_oxygen_transfer",
    "sulfide_peroxide_oxygen_transfer": "sulfide_peroxide_oxygen_transfer",
    "phosphite hydroperoxide ion pair": "phosphite_hydroperoxide_ion_pair",
    "phosphite_hydroperoxide_ion_pair": "phosphite_hydroperoxide_ion_pair",
    "hydroxyphosphonium alkoxide proton transfer": "hydroxyphosphonium_alkoxide_proton_transfer",
    "hydroxyphosphonium_alkoxide_proton_transfer": "hydroxyphosphonium_alkoxide_proton_transfer",
    "superoxide O-alkyl substitution": "superoxide O-alkyl substitution",
    "superoxide protonation": "superoxide protonation",
    "anionic_silicon_addition": "tetracoordinate_silicon_addition",
    "protonated_siloxane_addition": "tetracoordinate_silicon_addition",
    "tetracoordinate silicon addition": "tetracoordinate_silicon_addition",
    "tetracoordinate_silicon_addition": "tetracoordinate_silicon_addition",
    "thermal 1,5 hydrogen sigmatropic shift": "thermal 1,5 hydrogen sigmatropic shift",
}
