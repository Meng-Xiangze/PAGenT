"""Apply a named primitive or enabled SMARTS template to mapped atoms.

The pool supplies the bond orders. Hydrogen roles are vertices, including
temporary maps for H@n. No family-specific candidate generators run here.
"""
from __future__ import annotations

import json
from copy import deepcopy
import re
from pathlib import Path

from rdkit import Chem

from .graph_edits import apply_indexed

LIBRARY_PATH = Path(__file__).with_name('rule_library.json')

_LIBRARY = None
_BY_ID = None


def _load():
    global _LIBRARY, _BY_ID
    if _LIBRARY is not None:
        return
    _LIBRARY = json.loads(LIBRARY_PATH.read_text(encoding='utf-8'))
    _BY_ID = {}
    for entry in _LIBRARY['entries']:
        if entry['rule_id'] in _BY_ID:
            raise ValueError('duplicate rule_id %s' % entry['rule_id'])
        _BY_ID[entry['rule_id']] = entry


def load_library():
    _load()
    return _LIBRARY


def find_rule(query):
    _load()
    return _BY_ID.get(query)


def _validate_fields(rule):
    # Only the ten primitives and the template compiler produce executable rules.
    # Unknown requirements must never be silently ignored.
    extra = set(rule['structural_edits']) - {
        'primitive', 'attacker', 'leaver', 'bonds', 'charges', 'radicals', 'reversible', 'oxygen_terms'}
    for role in rule['atom_roles'].values():
        extra.update(set(role) - {'not_hydrogen', 'charge', 'radicals', 'bonds', 'oxygen_term'})
        for link in role.get('bonds', []):
            extra.update(set(link) - {'to', 'order', 'order_at_least'})
    if extra:
        raise ValueError(f'Unsupported rule fields: {sorted(extra)}')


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


def _order_compatible(actual, expected):
    """An added template may write an aromatic bond in Kekulé form."""
    if actual == expected:
        return True
    return actual == 1.5 and expected in (1, 2)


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
            errors.append('missing role %s' % name)
            continue
        atom = mol.GetAtomWithIdx(role_idx[name])
        if spec.get('not_hydrogen') and atom.GetAtomicNum() == 1:
            errors.append('role %s is hydrogen' % name)
        if spec.get('radicals') is not None and atom.GetNumRadicalElectrons() != spec['radicals']:
            errors.append('role %s radical count %s, not %s' % (
                name, atom.GetNumRadicalElectrons(), spec['radicals']))
        if spec.get('charge') is not None and atom.GetFormalCharge() != spec['charge']:
            errors.append('role %s charge %s, not %s' % (
                name, atom.GetFormalCharge(), spec['charge']))
        want_term = spec.get('oxygen_term')
        if want_term:
            got = _state_of(mol, atom.GetIdx(), states).get('oxygen_term')
            if got != want_term:
                errors.append('role %s oxygen term %s, not %s' % (name, got, want_term))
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
    return errors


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


def execute_rule(rule_id, mols, roles, states=None, rule=None, *, direction=None):
    """Apply the rule's defined change.

    mols: mapped RDKit molecules (explicit H from parse_molecule is fine).
    roles: role name -> atom map number, or "H@n" for one hydrogen on atom n
           (hydrogen is an ordinary vertex of every primitive).
    states: atom map -> {'oxygen_term': ..., 'excited_state': ...} for the
            component that contains that atom.
    direction: 'forward' uses the declared edits, 'reverse' their inverse.
               Omission is valid only when a single direction matches.

    On failure the input molecules are unchanged and every error is returned.
    On success returns product fragment molecules and any oxygen-term change
    the rule defined.
    """
    rule = rule or find_rule(rule_id)
    if rule is None:
        return {'ok': False, 'errors': ['unknown rule_id %s' % rule_id],
                'mols': [Chem.Mol(m) for m in mols]}
    _validate_fields(rule)
    allowed = ('forward', 'reverse') if rule['structural_edits'].get('reversible') else ('forward',)
    if direction is not None and direction not in allowed:
        return {'ok': False, 'reason_code': 'invalid_direction', 'directions': list(allowed),
                'errors': ['Allowed direction for this rule: ' + ' or '.join(allowed)],
                'mols': [Chem.Mol(m) for m in mols], 'rule_id': rule_id}
    mols, roles, temp, errors = _hydrogen_vertices(mols, roles)
    if not errors:
        errors = _distinct_roles(roles)
    if errors:
        return {'ok': False, 'errors': errors, 'mols': _strip(mols, temp), 'rule_id': rule.get('rule_id')}
    trials = {d: _execute_concrete(rule if d == 'forward' else _reversed(rule), mols, roles, states)
              for d in (allowed if direction is None else (direction,))}
    matches = [d for d, trial in trials.items() if trial['ok']]
    if len(matches) > 1:
        return {'ok': False, 'reason_code': 'ambiguous_direction', 'directions': matches,
                'errors': ['Both directions match these atoms. Forward uses the listed edits, reverse inverts them.'],
                'mols': _strip(mols, temp), 'rule_id': rule_id}
    if matches:
        result = trials[matches[0]]
        result['direction'] = matches[0]
    else:
        result = next(iter(trials.values()))
        if len(trials) > 1:
            result['errors'] = [f'{d}: {e}' for d, trial in trials.items() for e in trial['errors']]
    result['mols'] = _strip(result.get('mols') or [], temp)
    return result


def _hydrogen_vertices(mols, roles):
    """Resolve "H@n" roles to one hydrogen on atom n. An unnumbered H gets a
    temporary map number only for this execution; _strip removes it again."""
    if not any(isinstance(v, str) for v in roles.values()):
        return mols, roles, set(), []
    mols = [Chem.Mol(m) for m in mols]
    top = max([a.GetAtomMapNum() for m in mols for a in m.GetAtoms()] + [0])
    used, temp, out, errors = set(), set(), {}, []
    for name, value in roles.items():
        if not isinstance(value, str):
            out[name] = value
            continue
        found = re.fullmatch(r'H@(\d+)', value.strip())
        if not found:
            errors.append('role %s value %r is not an atom number or H@n' % (name, value))
            continue
        owner = int(found.group(1))
        pick = None
        for k, mol in enumerate(mols):
            for atom in mol.GetAtoms():
                if atom.GetAtomMapNum() != owner:
                    continue
                for h in sorted((n for n in atom.GetNeighbors() if n.GetAtomicNum() == 1),
                                key=lambda n: (n.GetAtomMapNum() == 0, n.GetIdx())):
                    if (k, h.GetIdx()) not in used:
                        pick = (k, h)
                        break
        if pick is None:
            errors.append('role %s: atom %s has no hydrogen' % (name, owner))
            continue
        k, h = pick
        used.add((k, h.GetIdx()))
        if not h.GetAtomMapNum():
            top += 1
            h.SetAtomMapNum(top)
            temp.add(top)
        out[name] = h.GetAtomMapNum()
    return mols, out, temp, errors


def _strip(mols, temp):
    if not temp:
        return mols
    out = []
    for mol in mols:
        mol = Chem.Mol(mol)
        for atom in mol.GetAtoms():
            if atom.GetAtomMapNum() in temp:
                atom.SetAtomMapNum(0)
        out.append(mol)
    return out


def _distinct_roles(roles):
    """Every role of a primitive is its own atom: one vertex of one connected path or ring."""
    seen = {}
    for name, value in roles.items():
        if value in seen:
            return ['roles %s and %s are the same atom %s; each role is a different atom' % (seen[value], name, value)]
        seen[value] = name
    return []


def _atom_by_map(mols, mapped):
    for mol in mols:
        for atom in mol.GetAtoms():
            if atom.GetAtomMapNum() == mapped:
                return mol, atom
    return None, None


def _lone_electrons(mol, atom):
    pt = Chem.GetPeriodicTable()
    bonds = sum(b.GetBondTypeAsDouble() for b in atom.GetBonds())
    return pt.GetNOuterElecs(atom.GetAtomicNum()) - atom.GetFormalCharge() - bonds - atom.GetNumRadicalElectrons(), bonds


def _same_molecule(mols, x, y):
    for mol in mols:
        maps = {a.GetAtomMapNum() for a in mol.GetAtoms()}
        if x in maps:
            if y not in maps:
                return False
            ax = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum() == x][0]
            ay = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomMapNum() == y][0]
            return ay in _component(mol, ax)
    return False


def _execute_concrete(rule, mols, roles, states):
    """Primitives whose electron bookkeeping depends on the atoms named are made
    concrete here (which side supplies the electron pair, which way a spin flips),
    then run as an ordinary rule object."""
    edits = rule['structural_edits']
    kind = edits.get('primitive')
    if kind is None:
        return _execute(rule, mols, roles, states)
    rule = deepcopy(rule)
    edits = rule['structural_edits']
    missing = [n for n in rule['atom_roles'] if n not in roles]
    if missing:
        return {'ok': False, 'errors': ['missing role %s' % n for n in missing], 'mols': mols,
                'rule_id': rule['rule_id']}
    def fail(text):
        return {'ok': False, 'errors': [text], 'mols': mols, 'rule_id': rule['rule_id']}
    if kind == 'polar_relay':
        att, lea = edits['attacker'], edits['leaver']
        mol, atom = _atom_by_map(mols, roles[att])
        if atom is None:
            return _execute(rule, mols, roles, states)
        lone, bonds = _lone_electrons(mol, atom)
        has_pi = any(b.GetBondTypeAsDouble() >= 2 for b in atom.GetBonds())
        full = 2 if atom.GetAtomicNum() <= 2 else 8
        if atom.GetNumRadicalElectrons():
            return fail('role %s is a radical' % att)
        if lone >= 2 or has_pi:
            sign = 1   # the attacking atom supplies the new electron pair (lone pair or pi pair)
        elif 2 * bonds + lone < full:
            sign = -1  # the attacking atom has an empty valence orbital; the pair comes from the bond to the leaving atom
        else:
            return fail('role %s has neither an electron pair nor an empty valence orbital' % att)
        # A pair can move off a radical ion without moving its odd electron.
        # The departing site is neutralized and the radical remains there.
        _, leaving = _atom_by_map(mols, roles[lea])
        if leaving is not None and leaving.GetFormalCharge() == sign and leaving.GetNumRadicalElectrons() == 1:
            rule['atom_roles'][lea]['radicals'] = 1
        edits['charges'] = [{'role': att, 'shift': sign}, {'role': lea, 'shift': -sign}]
    elif kind == 'electron_transfer':
        d, a = roles['donor'], roles['acceptor']
        if _same_molecule(mols, d, a):
            return fail('donor and acceptor are in one molecule; single_electron_transfer is between two molecules')
        rad = []
        for name in ('donor', 'acceptor'):
            _, atom = _atom_by_map(mols, roles[name])
            if atom is None:
                return fail('missing atom for role %s' % name)
            u = atom.GetNumRadicalElectrons()
            rad.append({'role': name, 'shift': 1 if u == 0 else -1})
        edits['radicals'] = rad
    elif kind == 'energy_transfer':
        if _same_molecule(mols, roles['d1'], roles['a1']):
            return fail('donor and acceptor are in one molecule; energy_transfer is between two molecules')
        mol, x = _atom_by_map(mols, roles['a1'])
        other, y = _atom_by_map(mols, roles['a2'])
        if x is None or y is None or mol is not other:
            return fail('expected two bonded acceptor atoms')
        # A vertical transfer may change pi occupancy or pair two radicals.
        occupation = x.GetNumRadicalElectrons(), y.GetNumRadicalElectrons()
        paired = occupation == (1, 1)
        if not paired and (occupation != (0, 0) or _order(mol, x.GetIdx(), y.GetIdx()) < 2):
            return fail('energy transfer requires a pi bond or two singly occupied sites and preserves sigma connectivity')
        step = 1 if paired else -1
        edits['bonds'].append({'roles': ['a1', 'a2'], 'delta': step})
        edits['radicals'] += [{'role': 'a1', 'shift': -step}, {'role': 'a2', 'shift': -step}]
        if paired and x.GetSymbol() == 'O' and y.GetSymbol() == 'O':
            edits['oxygen_terms'] = [{'role': 'a1', 'after': 'a1Delta_g'}]
    return _execute(rule, mols, roles, states)


def _reversed(rule):
    """The same rule read backwards: every declared bond, charge, radical and
    hydrogen move runs from its after value to its before value."""
    rule = deepcopy(rule)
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
                # A role that must carry a charge before the change carries the shifted charge before the reverse.
                field = 'charge' if key == 'charges' else 'radicals'
                spec = rule['atom_roles'].get(item['role']) or {}
                if spec.get(field) is not None:
                    spec[field] += item['shift']
                item['shift'] = -item['shift']
            else:
                item['before'], item['after'] = item['after'], item['before']
    if edits.get('primitive') == 'polar_relay':
        edits['attacker'], edits['leaver'] = edits['leaver'], edits['attacker']
    for name, spec in rule['atom_roles'].items():
        for link in spec.get('bonds') or []:
            pair = flip.get(frozenset((name, link['to'])))
            if pair and link.get('order') == pair[0]:
                link['order'] = pair[1]
            shift = delta_shift.get(frozenset((name, link['to'])))
            if shift is None:
                continue
            # A bond that changed by delta now starts from the other side of that change.
            for key in ('order', 'order_at_least'):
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
    if errors:
        return {'ok': False, 'errors': errors, 'mols': originals,
                'rule_id': rule['rule_id']}
    spec = {'physical_edits': [], 'radical_edits': [], 'charge_edits': []}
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
        if after not in (0, 1, 2, 3):
            errors.append('bond %s-%s would have order %s' % (
                item['roles'][0], item['roles'][1], after))
            continue
        spec['physical_edits'].append({'atoms': [i, j], 'before': before, 'after': after})
    for group, field, read, label in (
        ('radicals', 'radical_edits', Chem.Atom.GetNumRadicalElectrons, 'radical count'),
        ('charges', 'charge_edits', Chem.Atom.GetFormalCharge, 'charge'),
    ):
        for item in edits.get(group, []):
            idx = role_idx[item['role']]
            before = read(combined.GetAtomWithIdx(idx))
            if 'shift' in item:
                after = before + item['shift']
            elif before != item['before']:
                errors.append('role %s %s %s, not %s' % (item['role'], label, before, item['before']))
                continue
            else:
                after = item['after']
            if group == 'radicals' and after < 0:
                errors.append('role %s has no unpaired electron to pair' % item['role'])
                continue
            spec[field].append({'atom': idx, 'before': before, 'after': after})
    if errors:
        return {'ok': False, 'errors': errors, 'mols': originals,
                'rule_id': rule['rule_id']}
    source = combined.GetMol()
    try:
        product = apply_indexed(source, spec)
    except ValueError as exc:
        return {'ok': False, 'errors': ['apply failed: %s' % (exc,)],
                'mols': originals, 'rule_id': rule['rule_id']}
    fragments = Chem.GetMolFrags(product, asMols=True, sanitizeFrags=False)

    # Preserve a state only on an unchanged set of mapped atoms.
    def components(mol):
        return {frozenset(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in ids) - {0}
                for ids in Chem.GetMolFrags(mol)}

    unchanged = set().union(*(components(source) & components(product)))
    result_states = {n: dict(info) for n, info in states.items() if n in unchanged}
    for item in edits.get('oxygen_terms', []):
        for idx in _component(product, role_idx[item['role']]):
            mapped = product.GetAtomWithIdx(idx).GetAtomMapNum()
            if mapped:
                result_states.setdefault(mapped, {})['oxygen_term'] = item['after']
    return {'ok': True, 'errors': [], 'rule_id': rule['rule_id'], 'mols': list(fragments),
            'states': result_states, 'photons': edits.get('photons', 0)}
