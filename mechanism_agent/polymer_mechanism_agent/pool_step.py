"""Check one submitted step n on the current material pool.

The model names the rule, the pool atom for each role and, if needed, the direction.
This tool reads that one rule, looks only at those atoms, and executes the
rule's defined structural change, including hydrogen scheme B. It does not
take a bond-change table, after-structures, or an event id. It does not
enumerate, rank, or judge the task complete. Accepting applies the change
to the pool and returns the complete pool. Failing leaves the pool as it was.
"""

from __future__ import annotations

from collections import Counter

from rdkit import Chem

from pagent_engine import photophysics as optical, radiation
from pagent_engine.material_pool import pool_on, pool_to_store
from . import step_facts

BOND = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}


def _problem(code, field, actual, expected, message):
    return {'code': code, 'field': field, 'actual': actual, 'expected': expected, 'message': message}


def _int_order(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, float) and value >= 0 and value == int(value):
        return int(value)
    return None


def _is_written_o2(mol):
    from pagent_engine.material_pool import _is_neutral_o2
    return _is_neutral_o2(mol)


def _oxygen_term(mol):
    """The electronic term of a neutral O2 molecule. Other molecules have no O2 term."""
    if not _is_written_o2(mol):
        return None
    state = mol.get('electronic_state')
    if state == 'triplet':
        return 'X3Sigma_g-'
    if isinstance(state, str) and state:
        return state
    return 'unknown'


def _o2_state_changes(molecules, after_states, products=()):
    """O2 terms the rule set. after_states is what execute_rule returned.

    An O2 already in the pool changes only when the rule changed its term. An O2
    the rule forms takes the rule's term. A drawing alone leaves it unassigned.
    """
    changes = []
    known = set()
    for mol in molecules:
        if not _is_written_o2(mol):
            continue
        before = _oxygen_term(mol)
        numbers = sorted(int(atom['number']) for atom in mol['atoms'])
        known.add(tuple(numbers))
        after = next((after_states[n]['oxygen_term'] for n in numbers
                      if (after_states.get(n) or {}).get('oxygen_term')), before)
        if after != before:
            changes.append({'atom': numbers[0],
                            'electronic_state': 'triplet' if after == 'X3Sigma_g-' else after})
    for frag in products:
        atoms = list(frag.GetAtoms())
        if not (len(atoms) == 2 and all(a.GetSymbol() == 'O' and a.GetAtomMapNum() for a in atoms)
                and not any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in atoms)
                and frag.GetNumBonds() == 1 and frag.GetBondWithIdx(0).GetBondTypeAsDouble() == 2):
            continue
        numbers = sorted(a.GetAtomMapNum() for a in atoms)
        if tuple(numbers) in known:
            continue
        term = next((after_states[n]['oxygen_term'] for n in numbers
                     if (after_states.get(n) or {}).get('oxygen_term')), None)
        changes.append({'atom': numbers[0],
                        'electronic_state': 'triplet' if term == 'X3Sigma_g-' else term or 'unknown'})
    return changes


def rules_for_verification(session):
    """Use the same frozen rule records for prompt cards and step execution."""
    return (session or {}).get('custom_rules') or []


def _added_rule(session, rule_id):
    """The rule object of an enabled added rule, or None. Its roles are its template labels."""
    from pagent_engine.rule_object import template_rule
    for rule in rules_for_verification(session):
        if rule.get('id') == rule_id and rule.get('status', 'enabled') == 'enabled':
            return template_rule(rule)
    return None


def _atom_index(pool):
    index = {}
    for mol in pool.molecules:
        for atom in mol['atoms']:
            index[atom['number']] = (mol, atom)
    return index


def _inventory(pool):
    elements = Counter()
    charge = 0
    hydrogen = 0
    for mol in pool.molecules:
        for atom in mol['atoms']:
            elements[atom['element']] += 1
            charge += int(atom.get('formal_charge') or 0)
            hydrogen += int(atom.get('hydrogen') or 0)
            if atom['element'] == 'H':
                hydrogen += 1
    return elements, charge, hydrogen


def _element_counts(molecules):
    """Element counts of these molecules. A written [H] is an H atom and counts
    once. Unwritten hydrogen is the hydrogen count on its atom. Not counted twice.
    A * is not an atom.
    """
    counts = Counter()
    for mol in molecules:
        for atom in mol['atoms']:
            counts[atom['element']] += 1
            counts['H'] += int(atom.get('hydrogen') or 0)
    return {element: counts[element] for element in sorted(counts)}


def _touched_side(view, mol_ids):
    """A pool-shaped view listing only these molecules, in pool order."""
    wanted = {mol_id for mol_id in mol_ids if mol_id}
    molecules = [row for row in view.get('molecules') or [] if row.get('mol_id') in wanted]
    return {
        'established': view.get('established'),
        'molecule_count': len(molecules),
        'max_assigned_atom_number': view.get('max_assigned_atom_number'),
        'next_molecule_number': view.get('next_molecule_number'),
        'molecules': molecules,
    }


def _o2_diradicals(mols):
    """Canonicalize free •O–O• connectivity without inferring spin coupling."""
    for m in mols:
        for bond in m.GetBonds():
            x, y = bond.GetBeginAtom(), bond.GetEndAtom()
            if (x.GetSymbol() == y.GetSymbol() == 'O' and x.GetDegree() == y.GetDegree() == 1
                    and bond.GetBondTypeAsDouble() == 1
                    and x.GetNumRadicalElectrons() == y.GetNumRadicalElectrons() == 1
                    and not x.GetFormalCharge() and not y.GetFormalCharge()
                    and not x.GetTotalNumHs() and not y.GetTotalNumHs()):
                bond.SetBondType(Chem.BondType.DOUBLE)
                x.SetNumRadicalElectrons(0)
                y.SetNumRadicalElectrons(0)


def rule_graph(mol):
    """The bond orders and unpaired electrons seen by both proposer and verifier."""
    if _oxygen_term(mol) != 'X3Sigma_g-':
        return mol
    return dict(mol, atoms=[dict(a, unpaired_electrons=1) for a in mol['atoms']],
                bonds=[dict(b, order=1) for b in mol['bonds']])


def _pool_mol_to_rdkit(mol):
    """Real atoms keep their pool numbers. Hydrogen info on an atom is unmapped H.

    A written [H] is already a numbered atom. A * is not an atom. Unmapped H
    is that atom's hydrogen info for scheme B; the rule moves it, and the tool
    numbers it when it leaves its original carbon.
    """
    mol = rule_graph(mol)
    rw = Chem.RWMol()
    index = {}
    problems = []
    for atom in mol['atoms']:
        try:
            node = Chem.Atom(atom['element'])
        except Exception:
            problems.append(_problem(
                'atom_not_readable', 'atom_roles', atom.get('number'),
                'an element the rule can execute',
                f"Atom {atom.get('number')} has element {atom.get('element')!r} the tool cannot build."))
            continue
        node.SetFormalCharge(int(atom.get('formal_charge') or 0))
        node.SetNumRadicalElectrons(int(atom.get('unpaired_electrons') or 0))
        node.SetNoImplicit(True)
        node.SetNumExplicitHs(0)
        node.SetAtomMapNum(int(atom['number']))
        index[int(atom['number'])] = rw.AddAtom(node)
    if problems:
        return None, problems
    for bond in mol['bonds']:
        order = _int_order(bond['order'])
        if order not in BOND:
            problems.append(_problem(
                'bond_order_not_integer', 'atom_roles', bond,
                'integer bond order 1, 2 or 3',
                f"Bond {bond['atoms']} has order {bond['order']}, not an integer 1, 2 or 3."))
            continue
        a, b = (int(x) for x in bond['atoms'])
        if a not in index or b not in index:
            problems.append(_problem(
                'bond_atom_missing', 'atom_roles', bond['atoms'],
                'two atom numbers of this molecule',
                f"Bond {bond['atoms']} names an atom that is not in this molecule."))
            continue
        rw.AddBond(index[a], index[b], BOND[order])
    if problems:
        return None, problems
    for atom in mol['atoms']:
        if atom['element'] == 'H':
            continue
        number = int(atom['number'])
        for _ in range(int(atom.get('hydrogen') or 0)):
            h = Chem.Atom(1)
            h.SetNoImplicit(True)
            h.SetNumExplicitHs(0)
            h.SetAtomMapNum(0)
            h.SetIntProp('_hydrogen_on', number)
            hi = rw.AddAtom(h)
            rw.AddBond(index[number], hi, Chem.BondType.SINGLE)
    out = rw.GetMol()
    saved = {int(atom['number']): (int(atom.get('formal_charge') or 0),
                                   int(atom.get('unpaired_electrons') or 0))
             for atom in mol['atoms']}
    try:
        # The pool already supplies explicit integer bond orders. Reperceiving
        # aromaticity can shift the double bonds before a rule applies its delta.
        flags = Chem.SanitizeFlags
        Chem.SanitizeMol(out, sanitizeOps=flags.SANITIZE_ALL ^ flags.SANITIZE_SETAROMATICITY)
    except Exception as exc:
        return None, [_problem(
            'molecule_not_executable', 'atom_roles', mol.get('mol_id'),
            'a molecule the rule can execute',
            f'Molecule {mol.get("mol_id")} could not be prepared for the rule: {exc}')]
    # A * is not an atom, so a chain-end carbon looks electron-deficient to RDKit.
    # Keep the pool charge and radical. Do not let sanitize invent a radical or an H.
    for atom in out.GetAtoms():
        n = atom.GetAtomMapNum()
        if n in saved:
            charge, rad = saved[n]
            atom.SetFormalCharge(charge)
            atom.SetNumRadicalElectrons(rad)
            atom.SetNoImplicit(True)
            atom.SetNumExplicitHs(0)
        elif atom.GetAtomicNum() == 1:
            atom.SetNoImplicit(True)
            atom.SetNumExplicitHs(0)
            atom.SetNumRadicalElectrons(0)
    return out, []


def _states_of(mol):
    """The atom-map view execute_rule reads, built from the molecule's own state."""
    term = _oxygen_term(mol)
    if not term:
        return {}
    return {int(atom['number']): {'oxygen_term': term} for atom in mol['atoms']}


def _graph_of(mols, orig):
    """Mapped atoms, mapped-mapped bonds, carbon hydrogen info, and H that must be numbered."""
    atoms, bonds, carbon_h = {}, {}, {}
    numbered, pairs = [], []
    for mol in mols:
        for atom in mol.GetAtoms():
            n = atom.GetAtomMapNum()
            if n:
                atoms[n] = dict(element=atom.GetSymbol(), formal_charge=atom.GetFormalCharge(),
                                unpaired_electrons=atom.GetNumRadicalElectrons())
                if atom.GetSymbol() == 'C':
                    carbon_h.setdefault(n, 0)
                continue
            # The ten primitives edit existing atoms, so the only unnumbered
            # vertices here are H from an original carbon's hydrogen count.
            if atom.GetAtomicNum() != 1 or not atom.HasProp('_hydrogen_on'):
                raise ValueError('An unnumbered atom has no hydrogen origin')
            host = atom.GetIntProp('_hydrogen_on')
            spec = dict(element='H', origin=dict(hydrogen_on=host), bonded_to=[])
            if not atom.GetDegree():
                spec.update(free=True, formal_charge=atom.GetFormalCharge(),
                            unpaired_electrons=atom.GetNumRadicalElectrons())
                numbered.append(spec)
                continue
            owner, = atom.GetNeighbors()
            n = owner.GetAtomMapNum()
            if not n:
                if atom.GetIdx() < owner.GetIdx():
                    pairs.append((host, owner.GetIntProp('_hydrogen_on')))
            elif n == host and owner.GetAtomicNum() == 6:
                carbon_h[n] = carbon_h.get(n, 0) + 1
            else:
                # Once the H moves, retain its identity even on another carbon.
                spec['bonded_to'].append(dict(atom=n, order=1))
                numbered.append(spec)
        for bond in mol.GetBonds():
            a = bond.GetBeginAtom().GetAtomMapNum()
            b = bond.GetEndAtom().GetAtomMapNum()
            if a in orig and b in orig:
                bonds[tuple(sorted((a, b)))] = int(bond.GetBondTypeAsDouble())
    for i, j in pairs:
        numbered.append(dict(element='H', origin=dict(hydrogen_on=i), bonded_to=[]))
        numbered.append(dict(element='H', origin=dict(hydrogen_on=j),
                             bonded_to=[dict(new_atom=len(numbered) - 1, order=1)]))
    return atoms, bonds, carbon_h, numbered


def _edits_from_execution(pool, before_mols, after_mols):
    orig = {int(atom['number']) for mol in pool.molecules for atom in mol['atoms']}
    before_atoms, before_bonds, before_h, before_new = _graph_of(before_mols, orig)
    after_atoms, after_bonds, after_h, after_new = _graph_of(after_mols, orig)
    if before_new:
        return None, [_problem(
            'hydrogen_not_in_pool', 'atom_roles', before_new,
            'hydrogen info on carbon, or a numbered [H] already in the pool',
            'A hydrogen that is not a pool atom is on a non-carbon atom before the step. '
            'That H should already be a numbered atom.')]
    bond_changes = []
    for pair in sorted(set(before_bonds) | set(after_bonds)):
        before = before_bonds.get(pair, 0)
        after = after_bonds.get(pair, 0)
        if before != after:
            bond_changes.append({'atoms': [pair[0], pair[1]], 'order': after})
    atom_changes = []
    for n in sorted(set(before_atoms) | set(after_atoms)):
        if n not in orig:
            continue
        if n not in after_atoms:
            return None, [_problem(
                'atom_missing_after_rule', 'rule_id', n,
                'every named atom still present after the rule',
                f'Atom {n} is gone after the rule. This tool does not delete an existing atom number.')]
        b, a = before_atoms[n], after_atoms[n]
        if b['element'] != a['element']:
            return None, [_problem(
                'element_changed', 'rule_id', {'atom': n, 'before': b['element'], 'after': a['element']},
                'the same element',
                f'Atom {n} changed element from {b["element"]} to {a["element"]}.')]
        patch = {}
        if b['formal_charge'] != a['formal_charge']:
            patch['formal_charge'] = a['formal_charge']
        if b['unpaired_electrons'] != a['unpaired_electrons']:
            patch['unpaired_electrons'] = a['unpaired_electrons']
        bh = before_h.get(n, 0)
        ah = after_h.get(n, 0)
        if bh != ah:
            patch['hydrogen'] = ah
        if patch:
            atom_changes.append({'atom': n, **patch})
    return {'bond_changes': bond_changes, 'atom_changes': atom_changes, 'new_atoms': after_new}, []


def _neighbours(molecules):
    count = Counter()
    for mol in molecules:
        for b in mol['bonds']:
            count.update(b['atoms'])
        count.update(p['atom'] for p in mol.get('open_sites', ()))
        for atom in mol['atoms']:
            count[atom['number']] += atom.get('hydrogen', 0)
    return count


def _product_problems(before, pool, replaced):
    """Check only committed molecules. A TS can have additional partners.

    The supported product coordination range is independent of octet bookkeeping.
    An existing centre above that range may still lose neighbours.
    """
    prior, now = _neighbours(before.molecules), _neighbours(pool.molecules)
    from pagent_engine.chemical_state import VALENCE_ELECTRONS
    new_ids = {row['mol_id'] for row in (replaced or {}).get('new_molecules') or []}
    problems = []
    for mol in pool.molecules:
        if mol['mol_id'] not in new_ids:
            continue
        bonded = Counter()
        for bond in mol['bonds']:
            for n in bond['atoms']:
                bonded[n] += int(bond['order'])
        for site in mol.get('open_sites') or []:
            bonded[site['atom']] += 1
        for atom in mol['atoms']:
            n, element = atom['number'], atom['element']
            limit = step_facts.MOL_MAX.get(element)
            if limit is not None and now[n] > max(prior[n], limit):
                problems.append(_problem(
                    'product_coordination_out_of_range', f'atom {n}',
                    {'element': element, 'before': prior[n], 'after': now[n],
                     'formal_charge': atom.get('formal_charge', 0)}, limit,
                    f'{element}{n} has {now[n]} neighbours in the product. Supported maximum is {limit}.'))
            outer = VALENCE_ELECTRONS.get(atom['element'])
            if outer is None:
                continue
            charge, unpaired = int(atom.get('formal_charge') or 0), int(atom.get('unpaired_electrons') or 0)
            bonds = bonded[atom['number']] + int(atom.get('hydrogen') or 0)
            lone = outer - charge - bonds - unpaired
            # First- and second-row atoms have no d shell: at most 2 (H) or 8 valence electrons.
            atomic = Chem.GetPeriodicTable().GetAtomicNumber(atom['element'])
            over = atomic <= 10 and 2 * bonds + lone + unpaired > (2 if atomic <= 2 else 8)
            if lone < 0 or lone % 2 or over:
                problems.append(_problem(
                    'valence_electrons_unbalanced', f"atom {atom['number']}",
                    {'element': atom['element'], 'formal_charge': charge, 'bond_orders_with_hydrogen': bonds,
                     'unpaired_electrons': unpaired, 'non_bonding_electrons': lone},
                    'outer electrons - charge - bond orders - unpaired = a non-negative even number',
                    f"After this step atom {atom['number']} ({atom['element']}, charge {charge:+d}) would have {bonds} bonds "
                    f'and {unpaired} unpaired electrons, leaving {lone} non-bonding electrons. The valence electrons do not balance.'))
    return problems


def check_written_step(session, proposal):
    """Execute the named rule on the named role atoms. Does not write the session."""
    from pagent_engine.rule_object import execute_rule, find_rule

    pool = pool_on(session)
    step_n = session.get('n') or 1
    view = pool.complete()
    proposal = proposal or {}

    def reject(problems):
        rows = [dict(item) for item in problems]
        first = rows[0]
        return {'status': 'rejected', 'reason_code': first['code'], 'reason': first['message'],
                'message': first['message'], 'problems': rows, 'pool': view, 'n': step_n,
                'pool_established': view['established']}

    if not pool.established:
        return reject([_problem('pool_not_established', 'check_steps', None,
                                'an established pool',
                                'The material pool is not established.')])

    problems = []
    forbidden = ('bond_changes', 'products', 'event_id', 'atom_maps', 'family', 'steps', 'photons',
                 'consumes_oxygen', 'resonance_form', 'state_id', 'start_from', 'submit')
    for key in forbidden:
        if proposal.get(key) not in (None, False):
            problems.append(_problem(
                'not_the_step', key, proposal.get(key),
                'omitted; use rule_id, atom_roles and optionally direction or transition',
                f'{key} is not how a step is submitted. Submit the rule_id and the pool atom number of each role. '
                'Do not submit a bond-change table, after-structures, or an event id.'))
    from . import electron_rearrangement as rearrangement
    rearrange = proposal.get('electron_rearrangement')
    problems.extend(rearrangement.shape_problems(rearrange))
    rearrange = rearrange if rearrangement.requested(rearrange) else None
    rule_id = proposal.get('rule_id')
    if not isinstance(rule_id, str) or not rule_id.strip():
        problems.append(_problem(
            'rule_id_missing', 'rule_id', rule_id,
            'the rule_id of one rule in the rule library',
            'Submit the rule_id of the one rule to execute.'))
        rule = None
    else:
        rule_id = rule_id.strip()
        rule = find_rule(rule_id) or _added_rule(session, rule_id)
        if not rule and rule_id not in optical.EVENTS + radiation.EVENTS:
            problems.append(_problem(
                'unknown_rule', 'rule_id', rule_id,
                'a rule_id in the rule library',
                f'{rule_id} is not a rule in the rule library.'))
    roles_in = proposal.get('atom_roles')
    if not isinstance(roles_in, dict) or not roles_in:
        problems.append(_problem(
            'atom_roles_missing', 'atom_roles', roles_in,
            'each role name of that rule mapped to one pool atom number',
            'Submit the pool atom number of each role of that rule, or "H@n" for one hydrogen on atom n.'))
        roles_in = {}
    index = _atom_index(pool)
    roles = {}
    for name, number in roles_in.items():
        where = f'atom_roles.{name}'
        if isinstance(number, str) and number.strip().startswith('H@'):
            # One hydrogen on atom n: hydrogen is an ordinary vertex of the primitives.
            owner = number.strip()[2:]
            if owner.isdigit() and int(owner) in index:
                roles[str(name)] = 'H@' + owner
                continue
            problems.append(_problem(
                'atom_not_in_pool', where, number,
                'H@n with n an atom number in the current complete pool',
                f'{number} does not name an atom in the current complete pool.'))
            continue
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            problems.append(_problem(
                'role_atom_not_a_pool_number', where, number,
                'a current pool atom number',
                f'Role {name} must be a current pool atom number, or "H@n" for one hydrogen on atom n.'))
            continue
        if number not in index:
            problems.append(_problem(
                'atom_not_in_pool', where, number,
                'an atom number in the current complete pool',
                f'Atom {number} is not in the current complete pool.'))
            continue
        roles[str(name)] = number
    if rule is not None:
        expected = list((rule.get('atom_roles') or {}))
        for name in expected:
            if name not in roles_in:
                problems.append(_problem(
                    'missing_role', f'atom_roles.{name}', None,
                    f'atom_roles.{name} = a pool atom number',
                    f'Rule {rule_id} needs role {name}. Name the pool atom of that role.'))
        for name in roles_in:
            if name not in expected:
                problems.append(_problem(
                    'unknown_role', f'atom_roles.{name}', roles_in[name],
                    'a role of ' + rule_id + ': ' + ', '.join(expected),
                    f'{name} is not a role of {rule_id}. Roles: {", ".join(expected)}.'))
    if problems:
        return reject(problems)

    from .pathway import active_excitation, photon_count
    active = active_excitation(session)
    if 'absorbed_photons' in proposal or (rule and (rule.get('structural_edits') or {}).get('photons')):
        return reject([_problem('photon_on_rule', 'rule_id', rule_id, optical.ABSORB,
                                'Only a separate vertical absorption takes in photons.')])
    if 'transition' in proposal and rule_id not in optical.OPEN:
        return reject([_problem('unexpected_transition', 'transition', proposal['transition'], None,
                                'Only excitation chooses a transition.')])
    photo = None
    electron = None
    source = (session.get('model_conditions') or {}).get('radiation')
    if rule_id in optical.EVENTS + radiation.EVENTS:
        if (rule_id == optical.EXCITE or rule_id in radiation.EVENTS) and not source:
            return reject([_problem('radiation_required', 'rule_id', rule_id, None,
                                    'No ionizing source was specified.')])
        if rearrange or proposal.get('direction') == 'reverse':
            return reject([_problem('optical_edit', 'rule_id', rule_id, None,
                                    'Electronic events have fixed edits and no reverse direction.')])
        conditions = session.get('model_conditions') or {}
        limit = conditions.get('max_photons', 0)
        if rule_id == optical.ABSORB and limit is not None and photon_count(session) >= limit:
            return reject([_problem('photon_limit' if limit else 'light_forbidden', 'photons',
                                    photon_count(session) + 1, limit,
                                    'No further absorption is available under the declared conditions.')])
        new_atoms = []
        try:
            if rule_id in radiation.EVENTS:
                if active:
                    raise optical.Invalid('excitation_active', 'Resolve the active excitation first.')
                electron, bonds, atoms, new_atoms = radiation.exchange(
                    index, rule_id, roles, source, session['exploration_log'])
            else:
                photo, bonds, atoms = optical.event(index, rule_id, roles, proposal.get('transition'),
                                                   active, step_n, bool(conditions.get('shortwave_source')))
        except optical.Invalid as exc:
            return reject([_problem(exc.code, exc.field, proposal.get(exc.field), None, str(exc))])
        trial = pool.copy()
        ids = [index[optical.host(n)][0]['mol_id'] for n in roles.values()]
        if bonds or atoms:
            applied, after, replaced = trial.apply_reaction(bonds, atoms, new_atoms=new_atoms, vertical=not electron)
            if applied:
                return reject(applied)
            invalid = _product_problems(pool, trial, replaced)
            elements, charge, hydrogen = _inventory(pool)
            elements['H'] += len(new_atoms)
            expected = charge + (electron['delta'] if electron else 0)
            if invalid or (elements, expected, hydrogen) != _inventory(trial):
                return reject(invalid or [_problem('atom_conservation', 'rule_id', rule_id, None,
                                                   'Matter and total charge including the electron must be conserved.')])
            produced = [m['mol_id'] for m in replaced['new_molecules']]
        else:
            after, replaced, produced = view, {}, ids
        facts = (['Electron exchange. Localized charge and spin bookkeeping only.'] if electron else
                 ['Electronic event. Sigma connectivity is unchanged. No nuclear TS.'])
        accepted = _accepted(trial, _touched_side(view, ids), _touched_side(after, produced), after, replaced,
                             step_n, rule_id, roles, 'forward', photo, facts)
        if electron:
            accepted['electron'] = electron
        return accepted

    participating, seen = [], set()
    for number in roles.values():
        mol = index[int(str(number).replace('H@', ''))][0]
        if mol['mol_id'] not in seen:
            seen.add(mol['mol_id'])
            participating.append(mol)
    mols, states, build_problems = [], {}, []
    for mol in participating:
        rdmol, found = _pool_mol_to_rdkit(mol)
        if found:
            build_problems.extend(found)
            continue
        mols.append(rdmol)
        states.update(_states_of(mol))
    if build_problems:
        return reject(build_problems)

    direction = proposal.get('direction')
    result = execute_rule(rule_id, mols, roles, states=states, rule=rule, direction=direction)
    if not result.get('ok'):
        if 'directions' in result:
            return reject([_problem(result['reason_code'], 'direction', direction,
                                    result['directions'], result['errors'][0])])
        rows = []
        for err in result.get('errors') or []:
            text = err if isinstance(err, str) else str(err)
            rows.append(_problem('rule_not_applicable', 'atom_roles', roles, 'the roles as this rule defines them', text))
        if not rows:
            rows.append(_problem('rule_not_applicable', 'atom_roles', roles,
                                 'the roles as this rule defines them',
                                 f'{rule_id} did not execute on these atoms.'))
        return reject(rows)

    if (rule_id == 'primitive.homolysis_recombination' and result['direction'] == 'forward'
            and (session.get('model_conditions') or {}).get('max_photons', 0) != 0 and not photon_count(session)):
        return reject([_problem('excitation_required', 'rule_id', rule_id, optical.ABSORB,
                                'An isolated initial homolysis cannot serve as the absorption in a light-driven path.')])

    if (source and rule_id == 'primitive.homolysis_recombination' and result['direction'] == 'forward'
            and not any(op['kind'] == 'step' for op in session['exploration_log'])):
        return reject([_problem('radiation_required', 'rule_id', rule_id, None,
                                'Initial homolysis alone does not account for energy deposition.')])

    before_mols = [Chem.Mol(m) for m in mols]
    _o2_diradicals(before_mols)
    after_mols = [Chem.Mol(m) for m in result.get('mols') or []]
    _o2_diradicals(after_mols)
    result['mols'] = after_mols
    edits, found = _edits_from_execution(pool, before_mols, after_mols)
    if found:
        return reject(found)
    edits['state_changes'] = _o2_state_changes(participating, result.get('states') or {},
                                               result.get('mols') or [])
    if active:
        try:
            photo = optical.primary(active, index, rule_id, roles, result['direction'], edits)
        except optical.Invalid as exc:
            return reject([_problem(exc.code, exc.field, roles, active, str(exc))])
    trial = pool.copy()
    applied, after, replaced = trial.apply_reaction(
        edits['bond_changes'], edits['atom_changes'], new_atoms=edits['new_atoms'] or None,
        state_changes=edits['state_changes'] or None, vertical=rule_id == 'primitive.energy_transfer')
    if applied:
        return reject(applied)
    rearranged = None
    if rearrange is not None:
        # The rule product is checked first; the rearrangement is checked on it,
        # then rule and rearrangement are applied to the pool as one change.
        found, bond_orders, atom_patches, changes = rearrangement.check(trial, replaced, rearrange)
        if found:
            return reject(found)
        raw_ids = [row['mol_id'] for row in replaced.get('new_molecules') or []]
        raw_product = [row for row in after['molecules'] if row['mol_id'] in raw_ids]
        edits = rearrangement.merge(edits, bond_orders, atom_patches)
        if active:
            try:
                optical.primary(active, index, rule_id, roles, result['direction'], edits)
            except optical.Invalid as exc:
                return reject([_problem(exc.code, 'electron_rearrangement', rearrange, active, str(exc))])
        trial = pool.copy()
        applied, after, replaced = trial.apply_reaction(
            edits['bond_changes'], edits['atom_changes'], new_atoms=edits['new_atoms'] or None,
            state_changes=edits['state_changes'] or None)
        if applied:
            return reject(applied)
        new_ids = [row['mol_id'] for row in replaced.get('new_molecules') or []]
        rearranged = {
            'requested': rearrange,
            'rule_product': raw_product,
            'rearranged_product': [row for row in after['molecules'] if row['mol_id'] in new_ids],
            'changes': changes,
        }
    # The rule product alone may still wait for its rearrangement (a proton on an alkene carbon,
    # then the pi bond moves); the state that is committed has to balance its valence electrons.
    unbalanced = _product_problems(pool, trial, replaced) if proposal.get('committed') else []
    if unbalanced:
        return reject(unbalanced)
    before_el, before_charge, before_h = _inventory(pool)
    after_el, after_charge, after_h = _inventory(trial)
    conservation = []
    delta = after_el - before_el
    extra_h = delta.get('H', 0)
    if any(element != 'H' and count for element, count in delta.items()) or extra_h != len(edits['new_atoms']) or extra_h < 0:
        conservation.append(_problem(
            'atom_conservation', 'rule_id',
            {'before': dict(before_el), 'after': dict(after_el), 'new_atoms': len(edits['new_atoms'])},
            'the same atoms before and after; hydrogen info that leaves a carbon becomes an H atom when it must be written [H]',
            'This step does not conserve atoms.'))
    if before_charge != after_charge:
        conservation.append(_problem(
            'charge_conservation', 'rule_id',
            {'before': before_charge, 'after': after_charge},
            'the same total formal charge before and after',
            'This step does not conserve charge.'))
    if before_h != after_h:
        conservation.append(_problem(
            'atom_conservation', 'rule_id',
            {'hydrogen_before': before_h, 'hydrogen_after': after_h},
            'hydrogen info plus H atoms conserved',
            'This step does not conserve hydrogen.'))
    if conservation:
        return reject(conservation)
    consumed = [mol_id for mol_id in (replaced.get('consumed_mol_ids') or []) if mol_id]
    produced = [row['mol_id'] for row in (replaced.get('new_molecules') or [])
                if isinstance(row, dict) and row.get('mol_id')]
    before_view = _touched_side(view, consumed)
    after_view = _touched_side(after, produced)

    # A commit rechecks the electronic state. Reuse facts only for the very same
    # checked graph, including the roles. Rearranged products get their own facts.
    pending = session.get('pending_step') or {}
    prior = (session.get('journal', {}).get(pending.get('call_id')) or {}).get('result', {})
    facts = prior.get('step_facts') if (prior.get('before') == before_view and
            prior.get('after') == after_view and prior.get('rule_id') == rule_id and
            prior.get('atom_roles') == roles and prior.get('direction') == result['direction']) else None
    if not facts:
        facts = step_facts.step_facts(before_view, after_view, roles, rule)['lines']
    accepted = _accepted(trial, before_view, after_view, after, replaced, step_n, rule_id, roles,
                         result['direction'], photo, facts)
    if rearranged:
        accepted['electron_rearrangement'] = rearranged
    return accepted


def _accepted(trial, before_view, after_view, after, replaced, step_n, rule_id, roles, direction, photo, facts):
    return {
        'step_facts': facts,
        **({'photo': photo} if photo else {}),
        **({'absorbed_photons': 1} if rule_id == optical.ABSORB else {}),
        'status': 'accepted', 'before': before_view, 'after': after_view, 'pool': after, 'n': step_n,
        'element_counts': {
            'before': _element_counts(before_view['molecules']),
            'after': _element_counts(after_view['molecules']),
        },
        'pool_store': pool_to_store(trial),
        'pool_established': True,
        'replaced': replaced,
        'rule_id': rule_id,
        'direction': direction,
        'atom_roles': roles,
    }
