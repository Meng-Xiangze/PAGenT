"""One entry point for the starting structure the model writes.

The model writes one mapped SMILES. Real atoms are the material. A ``*`` has two
uses only: the mechanism figure draws it as a wavy line (the chain continues
there), and it is the place where the model may later attach another segment
with ``attach``. The engine never rejects a structure because of ``*`` and never
decides what lies beyond it; a ``*`` becomes a continuation mark on the atom it
is bonded to and is not an atom of any species, reactant or product.
"""
from copy import deepcopy

from .store import digest
from .tool_feedback import molecule_facts

TOOL = 'define_structure'


def _problem(code, field, actual, expected, message):
    return {'code': code, 'field': field, 'actual': actual, 'expected': expected, 'message': message}



def _light_label(conditions):
    """Plain-language light condition for a receipt."""
    if not conditions:
        return 'unspecified'
    if conditions.get('light') == 'dark':
        return 'dark'
    limit = conditions.get('max_photons', 0)
    if limit is None:
        return 'open illumination'
    if type(limit) is int and limit > 0:
        return 'cap ' + str(limit)
    return 'unspecified'


def task_condition_problems(a):
    """Validate optional targets, photons and ionic on this call. Returns (patch, problems).

    The patch contains only fields present in the call, to be merged into the
    session. An empty patch means those fields were omitted and previous values stay.
    """
    problems = []
    patch = {}
    if 'targets' in a:
        raw = a.get('targets')
        if raw is None or raw == []:
            patch['targets'] = None
        elif not isinstance(raw, list):
            problems.append(_problem('targets_invalid', 'targets', raw, 'a list of products, null, or empty',
                                     'targets is a list of products, or null or empty when there is no named product.'))
        else:
            for index, item in enumerate(raw):
                if not isinstance(item, dict):
                    problems.append(_problem('target_invalid', f'targets[{index}]', item, 'an object with mode and smiles or smarts',
                                             'Each target is an object with mode and either smiles or smarts.'))
                    continue
                for key in ('smiles', 'smarts'):
                    value = item.get(key)
                    if isinstance(value, str) and '*' in value:
                        problems.append(_problem('target_contains_star', f'targets[{index}].{key}', value,
                                                 'a SMILES or SMARTS with no *',
                                                 'A * is never part of a target. Write the real product or the chain feature without *.'))
            if not problems:
                try:
                    from disk_backend.src.mechanism_search import _clean_targets
                    patch['targets'] = _clean_targets(raw)
                except ValueError as exc:
                    problems.append(_problem('targets_invalid', 'targets', raw, 'each item: mode and exactly one of smiles or smarts',
                                             str(exc)))
    if 'photons' in a:
        value = a.get('photons')
        if value is None:
            patch['max_photons'] = None
            patch['light'] = None
        elif type(value) is int and value == 0:
            patch['max_photons'] = 0
            patch['light'] = 'dark'
        elif type(value) is int and value > 0:
            patch['max_photons'] = value
            patch['light'] = None
        else:
            problems.append(_problem('photons_invalid', 'photons', value,
                                     '0 (dark), null (open illumination), a positive cap, or omitted',
                                     'photons is 0 for dark, null for open illumination, a positive integer for a finite cap, or omitted when the user said nothing about light.'))
    if 'ionic' in a:
        value = a.get('ionic')
        if type(value) is bool:
            patch['enable_ionic'] = value
        else:
            problems.append(_problem('ionic_invalid', 'ionic', value, 'true, false, or omitted',
                                     'ionic is true when the user described acid, base, hydrolysis or other ionic chemistry, false when they required a non-ionic process, or omitted when they said nothing about it.'))
    return patch, problems


def apply_task_conditions(s, patch):
    """Merge a define_structure condition patch into the session and return the stored conditions."""
    stored = dict(s.get('model_conditions') or {})
    if 'targets' in patch:
        stored['targets'] = patch['targets']
    if 'max_photons' in patch or 'light' in patch:
        if patch.get('light') == 'dark':
            stored['light'] = 'dark'
            stored['max_photons'] = 0
        elif 'max_photons' in patch:
            stored.pop('light', None)
            stored['max_photons'] = patch['max_photons']
    if 'enable_ionic' in patch:
        stored['enable_ionic'] = bool(patch['enable_ionic'])
    from .session import _draft_opens_ionic
    if _draft_opens_ionic(s.get('material_draft') or {}):
        stored['enable_ionic'] = True
    s['model_conditions'] = stored
    return stored


def task_condition_receipt(s):
    """Receipt fields: whether a target was recorded, the light condition, and ionic channels."""
    stored = s.get('model_conditions') or {}
    targets = stored.get('targets') or []
    receipt = {'targets': targets, 'target_declared': bool(targets), 'light': _light_label(stored)}
    if stored.get('light') == 'dark':
        receipt['photons'] = 0
    elif 'max_photons' in stored:
        receipt['photons'] = stored['max_photons']
    if 'enable_ionic' in stored:
        receipt['ionic'] = bool(stored['enable_ionic'])
    else:
        receipt['ionic'] = False
    return receipt


def _attach_segments(base_smiles, attachments):
    """Replace each named ``[*:N]`` of the recorded structure with a segment.

    The first atom written in ``segment_smiles`` bonds to the atom that carried
    that ``*``, with the same bond order. Every problem found is returned.
    """
    from rdkit import Chem
    problems = []
    mol = Chem.MolFromSmiles(base_smiles) if base_smiles else None
    if mol is None:
        return None, [_problem('no_recorded_structure', 'attach', None, 'a structure recorded earlier by define_structure',
                               'There is no recorded structure to attach a segment to. Write the whole structure in mapped_smiles.')]
    rw = Chem.RWMol(mol)
    marks = {}
    for atom in rw.GetAtoms():
        if atom.GetAtomicNum() == 0 and atom.GetAtomMapNum():
            marks.setdefault(atom.GetAtomMapNum(), []).append(atom.GetIdx())
    pending = []
    for number, item in enumerate(attachments or []):
        field = f'attach[{number}]'
        at = item.get('at') if isinstance(item, dict) else None
        segment = item.get('segment_smiles') if isinstance(item, dict) else None
        if type(at) is not int or at not in marks:
            problems.append(_problem('attach_mark_not_found', field + '.at', at, sorted(marks),
                                     'at must be the map number N of a [*:N] in the recorded structure.'))
            continue
        if len(marks[at]) != 1:
            problems.append(_problem('attach_mark_ambiguous', field + '.at', at, 'one [*:N] with this N',
                                     'Several * carry this map number; give each * its own number.'))
            continue
        written = Chem.MolFromSmiles(segment) if isinstance(segment, str) and segment.strip() else None
        if written is None:
            problems.append(_problem('segment_smiles_invalid', field + '.segment_smiles', segment, 'a valid SMILES',
                                     'The segment SMILES does not parse.'))
            continue
        if written.GetAtomWithIdx(0).GetAtomicNum() == 0:
            problems.append(_problem('segment_starts_with_mark', field + '.segment_smiles', segment,
                                     'a real atom written first', 'The first written atom bonds in place of the *; it must be a real atom.'))
            continue
        # A dummy neighbour keeps the stereo of the atom that bonds in place of *.
        # RDKit drops that stereo when the written atom has only two neighbours.
        part = Chem.MolFromSmiles('[*:999]' + segment) or written
        pending.append((at, part))
    if problems:
        return None, problems
    used = {atom.GetAtomMapNum() for atom in rw.GetAtoms() if atom.GetAtomMapNum()}
    for at, part in pending:
        star = marks[at][0]
        star_atom = rw.GetAtomWithIdx(star)
        bond = star_atom.GetBonds()[0] if star_atom.GetDegree() else None
        anchor = bond.GetOtherAtomIdx(star) if bond else None
        order = bond.GetBondType() if bond else Chem.BondType.SINGLE
        clashes = sorted({a.GetAtomMapNum() for a in part.GetAtoms() if a.GetAtomMapNum()} & used)
        if clashes:
            problems.append(_problem('segment_map_reused', f'attach(at={at}).segment_smiles', clashes,
                                     'map numbers not already used in the structure',
                                     'A segment atom reuses a map number already in the structure.'))
            continue
        offset = rw.GetNumAtoms()
        for atom in part.GetAtoms():
            rw.AddAtom(atom)
        for b in part.GetBonds():
            rw.AddBond(b.GetBeginAtomIdx() + offset, b.GetEndAtomIdx() + offset, b.GetBondType())
        join = offset
        dummy = None
        for atom in part.GetAtoms():
            if atom.GetAtomicNum() == 0 and atom.GetAtomMapNum() == 999:
                dummy = atom.GetIdx() + offset
                join = atom.GetNeighbors()[0].GetIdx() + offset
                break
        if anchor is not None:
            rw.AddBond(anchor, join, order)
        if dummy is not None:
            rw.RemoveAtom(dummy)
        used |= {a.GetAtomMapNum() for a in part.GetAtoms() if a.GetAtomMapNum()}
        marks[at] = [star]
    if problems:
        return None, problems
    for at, _ in sorted(pending, key=lambda item: -marks[item[0]][0]):
        rw.RemoveAtom(marks[at][0])
    out = rw.GetMol()
    try:
        Chem.SanitizeMol(out)
    except Exception as exc:  # report, never guess
        return None, [_problem('attached_structure_invalid', 'attach', str(exc), 'a valence-valid structure',
                               'The structure after attaching the segments is not chemically valid.')]
    return Chem.MolToSmiles(out), []


def component_records(smiles):
    """Each disconnected component of a written structure, keyed by atom maps."""
    from rdkit import Chem
    mol = Chem.MolFromSmiles(smiles) if smiles else None
    if mol is None:
        return None
    rows = []
    for frag in Chem.GetMolFrags(mol, asMols=True):
        maps = tuple(sorted(atom.GetAtomMapNum() for atom in frag.GetAtoms() if atom.GetAtomMapNum()))
        rows.append({'maps': maps, 'smiles': Chem.MolToSmiles(frag)})
    return rows


def added_pool_components(old_smiles, new_smiles):
    """New disconnected components if new is a pure extension of old; otherwise None."""
    old = component_records(old_smiles)
    new = component_records(new_smiles)
    if not old or not new:
        return None
    old_by_maps = {row['maps']: row['smiles'] for row in old}
    new_by_maps = {row['maps']: row['smiles'] for row in new}
    if len(old_by_maps) != len(old) or len(new_by_maps) != len(new):
        return None
    for maps, smiles in old_by_maps.items():
        if maps not in new_by_maps or new_by_maps[maps] != smiles:
            return None
    return [row['smiles'] for row in new if row['maps'] not in old_by_maps]


def current_pool_smiles(base_smiles, added_groups):
    """The starting written structure plus components later added to the pool."""
    parts = [base_smiles] if base_smiles else []
    for group in added_groups or []:
        parts.extend(group)
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]
    from rdkit import Chem
    mol = Chem.MolFromSmiles('.'.join(parts))
    return Chem.MolToSmiles(mol) if mol is not None else '.'.join(parts)


def explicit_context_from_smiles(name, smiles, reserved_maps=()):
    """The same explicit polymer context define_structure records, for this SMILES only."""
    from rdkit import Chem
    from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider, serialize_provider, graph_from_mol
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError('The added component SMILES does not parse.')
    numbered = [atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
    written = Chem.MolToSmiles(mol)
    full = Chem.AddHs(mol)
    next_map = max([0, *numbered, *reserved_maps]) + 1
    for atom in full.GetAtoms():
        atom.SetNoImplicit(True)
        if atom.GetAtomicNum() and not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map); next_map += 1
    ports = []
    for atom in full.GetAtoms():
        if atom.GetAtomicNum():
            continue
        bond = atom.GetBonds()[0]
        neighbor = bond.GetOtherAtom(atom)
        ident = f'mark{len(ports) + 1}'
        ports.append({'id': ident, 'anchor_map': neighbor.GetAtomMapNum(), 'external_id': ident,
                      'bond_order': bond.GetBondTypeAsDouble(), 'written_map': atom.GetAtomMapNum() or None})
    stereo = {}
    for atom in full.GetAtoms():
        if atom.GetAtomicNum() and str(atom.GetChiralTag()) != 'CHI_UNSPECIFIED':
            stereo[atom.GetAtomMapNum()] = [n.GetAtomMapNum() for n in atom.GetNeighbors()]
    rw = Chem.RWMol(full)
    for index in sorted((atom.GetIdx() for atom in rw.GetAtoms() if not atom.GetAtomicNum()), reverse=True):
        rw.RemoveAtom(index)
    graph = graph_from_mol(rw.GetMol())
    for number, neighbors in stereo.items():
        graph.nodes[number]['stereo_neighbors'] = neighbors
    provider = StaticBlockProvider({})
    maps = sorted(node for node in graph if node)
    context = PolymerContext(graph, set(graph), open_ports=[{k: v for k, v in p.items() if k != 'written_map'} for p in ports],
                             provider=provider, atom_budget=max(180, len(graph)),
                             metadata={'model': 'explicit_finite_context', 'written_smiles': written,
                                       'source_id': name, 'marks': {p['id']: p['written_map'] for p in ports}})
    return context, provider, maps, written


def define_structure(s, a):
    """Record the model-written structure. Returns (result, problems)."""
    from rdkit import Chem
    from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider, serialize_provider, graph_from_mol
    problems = []
    name = a.get('name')
    if not isinstance(name, str) or not name.strip():
        problems.append(_problem('name_missing', 'name', name, 'a nonempty string', 'Give the structure a name.'))
    smiles = a.get('mapped_smiles')
    attach = a.get('attach')
    if attach:
        if smiles:
            problems.append(_problem('mapped_smiles_and_attach', 'mapped_smiles', smiles, 'null when attach is used',
                                     'Use mapped_smiles to write a whole structure, or attach to lengthen the recorded one, not both.'))
        else:
            recorded = (s.get('material_draft') or {}).get('written_smiles')
            smiles, found = _attach_segments(recorded, attach)
            problems += found
    elif not isinstance(smiles, str) or not smiles.strip():
        problems.append(_problem('mapped_smiles_missing', 'mapped_smiles', smiles, 'a SMILES string',
                                 'Write the structure in mapped_smiles, or use attach to lengthen the recorded one.'))
    mol = Chem.MolFromSmiles(smiles) if isinstance(smiles, str) and smiles.strip() else None
    if smiles and mol is None and not problems:
        problems.append(_problem('mapped_smiles_invalid', 'mapped_smiles', smiles, 'a valid SMILES', 'The SMILES does not parse.'))
    if mol is None:
        return None, problems
    real = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() > 0]
    marks = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() == 0]
    if not real:
        problems.append(_problem('no_real_atoms', 'mapped_smiles', smiles, 'at least one real atom', 'The structure has no real atoms.'))
    used = [atom.GetAtomMapNum() for atom in real if atom.GetAtomMapNum()]
    numbered = [atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
    repeated = sorted({n for n in numbered if numbered.count(n) > 1})
    if repeated:
        problems.append(_problem('atom_map_repeated', 'mapped_smiles', repeated, 'each map number used once, including each *',
                                 'Several atoms or * marks carry the same map number. Give each atom and each * its own map number.'))
    marked_twice = [atom.GetAtomMapNum() for atom in marks if atom.GetDegree() != 1]
    if marked_twice:
        problems.append(_problem('mark_not_single_bonded', 'mapped_smiles', marked_twice,
                                 'each * bonded to exactly one real atom',
                                 'A * marks one chain continuation on one atom, so it is bonded to exactly one atom.'))
    real_numbers = {n for n in used}
    active = a.get('active_atom_maps')
    if active is not None:
        if not isinstance(active, list) or not active or any(type(n) is not int for n in active):
            problems.append(_problem('active_atom_maps_invalid', 'active_atom_maps', active, 'null or a nonempty list of map numbers',
                                     'active_atom_maps is null or a list of real-atom map numbers.'))
        else:
            missing = sorted(set(active) - real_numbers)
            if missing:
                problems.append(_problem('active_atom_map_absent', 'active_atom_maps', missing, sorted(real_numbers),
                                         'Every active map number must be on a real atom in the structure.'))
    patch, found = task_condition_problems(a)
    problems += found
    if problems:
        return None, problems
    written = Chem.MolToSmiles(mol)
    # Count hydrogens while each * still occupies its bond, then keep the * only
    # as a continuation mark on its neighbour.
    full = Chem.AddHs(mol)
    next_map = max(numbered, default=0) + 1
    for atom in full.GetAtoms():
        atom.SetNoImplicit(True)
        if atom.GetAtomicNum() and not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map); next_map += 1
    ports = []
    for atom in full.GetAtoms():
        if atom.GetAtomicNum():
            continue
        bond = atom.GetBonds()[0]
        neighbor = bond.GetOtherAtom(atom)
        ident = f'mark{len(ports) + 1}'
        ports.append({'id': ident, 'anchor_map': neighbor.GetAtomMapNum(), 'external_id': ident,
                      'bond_order': bond.GetBondTypeAsDouble(), 'written_map': atom.GetAtomMapNum() or None})
    stereo = {}
    for atom in full.GetAtoms():
        if atom.GetAtomicNum() and str(atom.GetChiralTag()) != 'CHI_UNSPECIFIED':
            stereo[atom.GetAtomMapNum()] = [n.GetAtomMapNum() for n in atom.GetNeighbors()]
    rw = Chem.RWMol(full)
    for index in sorted((atom.GetIdx() for atom in rw.GetAtoms() if not atom.GetAtomicNum()), reverse=True):
        rw.RemoveAtom(index)
    graph = graph_from_mol(rw.GetMol())
    for number, neighbors in stereo.items():
        # A * neighbour is drawn back as a map-0 stub, so parity is kept against it.
        graph.nodes[number]['stereo_neighbors'] = neighbors
    provider = StaticBlockProvider({})
    nodes = set(graph)
    chosen = set(active) if active else {n for n in nodes if n in real_numbers} or nodes
    context = PolymerContext(graph, nodes, open_ports=[{k: v for k, v in p.items() if k != 'written_map'} for p in ports],
                             provider=provider, atom_budget=max(180, len(graph)),
                             metadata={'model': 'explicit_finite_context', 'written_smiles': written,
                                       'marks': {p['id']: p['written_map'] for p in ports}})
    key = digest({'mapped_smiles': written, 'active_atom_maps': sorted(chosen)})
    old = s.get('material_draft') or {}
    if old.get('structure_sha256') == key:
        unchanged = True
    else:
        unchanged = False
        if old:
            s.setdefault('material_history', []).append(old)
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    real_only = rw.GetMol()
    formula = CalcMolFormula(real_only)
    s['material_draft'] = {'name': name.strip(), 'kind': 'explicit_context', 'mapped_smiles': Chem.MolToSmiles(rw.GetMol()),
                           'written_smiles': written, 'structure_sha256': key,
                           'version': old.get('version', 0) + (0 if unchanged else 1), 'confirmed': False, 'pending': [],
                           'assumptions': list(a.get('assumptions') or []),
                           'atom_states': [{'charge': atom.GetFormalCharge()} for atom in rw.GetAtoms()],
                           'model_inputs': {'contexts': [{'id': name.strip(), 'snapshot': context.snapshot(),
                                                          'provider': serialize_provider(provider)}]}}
    s['structure_pending'] = False
    facts = molecule_facts(mol, scope='polymer_fragment' if ports else 'molecule')
    result = {
        'name': name.strip(), 'material_reference': name.strip(), 'written_smiles': written,
        'real_atom_count_with_h': rw.GetNumAtoms(), 'written_atoms_formula': formula,
        'components': len(Chem.GetMolFrags(real_only)) if real else 0,
        'continuation_marks': [{'written_map': p['written_map'], 'on_atom_map': p['anchor_map'],
                                'bond_order': p['bond_order']} for p in ports],
        'continuation_mark_count': len(ports),
        'active_atom_maps': sorted(chosen) if active else 'all real atoms',
        'structure': facts, 'assumptions': list(a.get('assumptions') or []), 'unchanged': unchanged,
        'structure_changed': not unchanged,
        'attached': [{'at': item.get('at'), 'segment_smiles': item.get('segment_smiles')} for item in attach or []],
    }
    added = added_pool_components(old.get('written_smiles'), written) if old.get('written_smiles') and not unchanged and not attach else None
    if added:
        result['added_components'] = added
    apply_task_conditions(s, patch)
    result.update(task_condition_receipt(s))
    return result, []
