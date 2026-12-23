"""One entry point for the starting structure the model writes.

The model writes one mapped SMILES. Real atoms are the material. A ``*`` is not
an atom: it becomes an open site on the real atom it is bonded to. This call
establishes the material pool once and returns the complete pool. Expansion of
the chain at an open site is expand_chain, not this tool.
"""
import re
from copy import deepcopy

from .store import digest
from .reporting import illumination_label
from .tool_feedback import molecule_facts

TOOL = 'define_structure'


def _problem(code, field, actual, expected, message):
    return {'code': code, 'field': field, 'actual': actual, 'expected': expected, 'message': message}



OXYGEN_TERMS = ('X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+', 'unknown')
RESERVOIR_TERMS = ('X3Sigma_g-', 'a1Delta_g')

OXYGEN_HOW = (
    'A written O2 whose electronic state was not stated is recorded as triplet 3O2 (oxygen_term X3Sigma_g-). '
    'That is the default when the user only wrote oxygen or only drew O=O. '
    'Set oxygen_term to X3Sigma_g- for ground-state triplet O2, a1Delta_g for O2(a1Δg), '
    'b1Sigma_g+ for O2(b1Σg+), or unknown only when the user said the term is not known. '
    'Write that O2 as its own molecule. Do not pass oxygen_reservoir. This does not record a supply flag. '
    'Ozone is not an electronic state of O2. Add ozone only when the user wrote it.'
)

OZONE_LEWIS_HOW = (
    'This component is neutral ozone, recorded as the Lewis structure [O-][O+]=O. '
    'It is not O2, and it does not take oxygen_term. '
    'It is not given any other electronic term. Concerted ozone plus alkene cycloaddition uses this drawing. '
    'A diradical, cyclic, or OOO drawing is not this representation and is not rewritten into it.'
)

OZONE_NOT_LEWIS_HOW = (
    'This component contains only three oxygen atoms as its heavy atoms, but it is not the ozone Lewis structure [O-][O+]=O. '
    'It is recorded as written, including any implicit hydrogens the drawing requires. It is not rewritten into ozone, '
    'it is not O2, and it does not take oxygen_term. Ozone cycloaddition will not run on this drawing. '
    'If ozone is meant, write [O-][O+]=O as its own dot-separated component.'
)


def _is_neutral_o2(mol):
    """True when this connected component is neutral O2 (O=O or the [O][O] drawing)."""
    real = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum()]
    if len(real) != 2 or any(atom.GetAtomicNum() != 8 or atom.GetFormalCharge() != 0 for atom in real):
        return False
    bonds = [bond for bond in mol.GetBonds()
             if bond.GetBeginAtom().GetAtomicNum() and bond.GetEndAtom().GetAtomicNum()]
    return len(bonds) == 1 and bonds[0].GetBondTypeAsDouble() in (1, 2)


def _three_oxygen_only(mol):
    """True when the only heavy atoms are exactly three oxygens (H may be present)."""
    heavy = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() > 1]
    return len(heavy) == 3 and all(atom.GetAtomicNum() == 8 for atom in heavy)


def _is_ozone_lewis(mol):
    """True when this component is the documented ozone drawing [O-][O+]=O."""
    from pagent_engine.chemical_state import _ozone_sites
    return _ozone_sites(mol, [atom.GetIdx() for atom in mol.GetAtoms()]) == 'ozone'


def _attach_open_ports(row, ports):
    """Continuation marks whose real atom is in this connected component. A * is not an atom."""
    own = [port for port in ports or [] if port.get('anchor_map') in row['atom_maps']]
    if own:
        row['open_ports'] = [{'written_star_map': port.get('written_map'),
                              'anchor_map': port.get('anchor_map'),
                              'bond_order': port.get('bond_order')} for port in own]


def pool_from_real_mol(name, written, real_only, ports, stereo, oxygen_term=None,
                       separate_unmarked=False):
    """Separate species for a numbered, * -removed molecule.

    A continuation mark belongs to the chain, so only a connected component that
    carries one is the polymer fragment. Every other disconnected component is
    an ordinary reactant. If the structure has no continuation mark, the
    components stay one polymer-context graph as before, except that a
    disconnected neutral O2 is still its own oxygen species. A written O2
    without a stated electronic term is recorded as triplet 3O2 (X3Sigma_g-). A disconnected three-oxygen component is also its own
    species, even when the structure has no continuation mark. The Lewis
    [O-][O+]=O is ozone; any other three-oxygen drawing is recorded as written.
    Neither is O2, and neither is rewritten into the other.
    separate_unmarked also makes every component that does not carry a
    continuation mark its own ordinary species. Use that when the added
    drawing is only the new components of a pool whose chain is already recorded.
    """
    from rdkit import Chem
    from pagent_engine.polymer_context import PolymerContext, StaticBlockProvider, serialize_provider, graph_from_mol
    anchors = {p['anchor_map'] for p in ports}
    polymer_maps = set()
    reactants = []
    species = []
    for frag in Chem.GetMolFrags(real_only, asMols=True):
        maps = sorted(atom.GetAtomMapNum() for atom in frag.GetAtoms() if atom.GetAtomMapNum())
        smiles = Chem.MolToSmiles(frag)
        oxygen = _is_neutral_o2(frag)
        ozone = _is_ozone_lewis(frag)
        three_oxygen = _three_oxygen_only(frag)
        on_chain = bool(anchors and (set(maps) & anchors))
        separate = (not on_chain) and (oxygen or three_oxygen or bool(anchors) or separate_unmarked)
        if separate:
            item = {'smiles': smiles, 'count': 1, 'role': 'reactant'}
            if oxygen:
                kind = 'oxygen'
            elif ozone:
                kind = 'ozone'
            else:
                kind = 'molecule'
            row = {'kind': kind, 'smiles': smiles, 'atom_maps': maps}
            _attach_open_ports(row, ports)
            if oxygen:
                item['oxygen_term'] = 'X3Sigma_g-' if oxygen_term is None else oxygen_term
                row['oxygen_term'] = item['oxygen_term']
            if ozone:
                row['ozone_how'] = OZONE_LEWIS_HOW
            elif three_oxygen:
                row['ozone_how'] = OZONE_NOT_LEWIS_HOW
                row['ozone_lewis'] = False
            reactants.append(item)
            species.append(row)
        else:
            polymer_maps.update(maps)
            row = {'kind': 'polymer_fragment' if on_chain else 'molecule',
                   'smiles': smiles, 'atom_maps': maps}
            _attach_open_ports(row, ports)
            species.append(row)
    provider = StaticBlockProvider({})
    contexts = []
    if polymer_maps:
        keep = Chem.RWMol(real_only)
        for index in sorted((atom.GetIdx() for atom in keep.GetAtoms()
                             if atom.GetAtomMapNum() not in polymer_maps), reverse=True):
            keep.RemoveAtom(index)
        graph = graph_from_mol(keep.GetMol())
        for number, neighbors in stereo.items():
            if number in graph:
                graph.nodes[number]['stereo_neighbors'] = neighbors
        context_ports = [p for p in ports if p['anchor_map'] in polymer_maps]
        context = PolymerContext(
            graph, set(graph),
            open_ports=[{k: v for k, v in p.items() if k != 'written_map'} for p in context_ports],
            provider=provider, atom_budget=max(180, len(graph)),
            metadata={'model': 'explicit_finite_context', 'written_smiles': written,
                      'marks': {p['id']: p['written_map'] for p in context_ports}})
        contexts.append({'id': name, 'snapshot': context.snapshot(),
                         'provider': serialize_provider(provider)})
    inputs = {}
    if contexts:
        inputs['contexts'] = contexts
    if reactants:
        inputs['reactants'] = reactants
    return inputs, species, provider, polymer_maps


def _next_ordinary_map(used):
    from pagent_engine.oxygen_reservoir import MAP_FLOOR
    ordinary = [int(n) for n in used if n and int(n) < MAP_FLOOR]
    n = max(ordinary, default=0) + 1
    if n >= MAP_FLOOR:
        raise ValueError('Ordinary atom-map numbers are exhausted below the oxygen supply namespace')
    return n


def written_pool_inputs(name, smiles, reserved_maps=(), oxygen_term=None, separate_unmarked=False):
    """Contexts and ordinary reactants for one written SMILES, maps preserved."""
    from rdkit import Chem
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError('The added component SMILES does not parse.')
    numbered = [atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
    written = Chem.MolToSmiles(mol)
    full = Chem.AddHs(mol)
    next_map = _next_ordinary_map([*numbered, *reserved_maps])
    for atom in full.GetAtoms():
        atom.SetNoImplicit(True)
        if atom.GetAtomicNum() and not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map)
            next_map += 1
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
    inputs, species, provider, polymer_maps = pool_from_real_mol(
        name, written, rw.GetMol(), ports, stereo, oxygen_term=oxygen_term,
        separate_unmarked=separate_unmarked)
    all_maps = sorted({atom.GetAtomMapNum() for atom in rw.GetAtoms() if atom.GetAtomMapNum()})
    return {'inputs': inputs, 'species': species, 'provider': provider,
            'polymer_maps': sorted(polymer_maps), 'maps': all_maps, 'written': written,
            'ports': ports}


_IONIZING = re.compile(
    r'(?P<beam>\belectron[- ]?beams?\b|\be[- ]beam\b|\belectron irradiation\b|电子束|电子辐照)|'
    r'\b(?:gamma(?:[- ]rays?|(?=[- ](?:irradiat|radiation)))|X[- ]rays?|radiolysis|'
    r'ioni[sz]ing radiation|radiolytic|high[- ]energy (?:radiation|irradiation)|'
    r'(?:proton|heavy[- ]ion|neutron|alpha)[- ](?:beam|irradiation|particles?))\b|'
    r'γ[- ]?(?:rays?|irradiat\w*|radiation|射线|辐照|辐射)|伽马|X[- ]?射线|电离辐射|高能辐射|辐解|离子束', re.I)


def exposure(text):
    """In a beam experiment, irradiation alone does not imply optical illumination."""
    normalized = re.sub('[‐‑–−]', '-', text)
    matches = list(_IONIZING.finditer(normalized))
    if not matches:
        return illumination(text)
    # Still allow an independently named optical source in a mixed experiment.
    explicit = re.search(r'\b(?:UV|ultraviolet|visible light|sunlight|VUV)\b|紫外|可见光|日光', text, re.I)
    light = illumination(text if explicit else re.sub(r'\b(?:irradiat(?:ed|ion)|photons?)\b', '', text, flags=re.I))
    for match in matches:
        if re.search(r'\b(?:no|without|excluding|absence of|not)\s+(?:any\s+)?$|(?:无|没有|未用|不含|非)$',
                     normalized[:match.start()], re.I):
            continue
        if re.match(r'\s*(?:diffraction|spectroscop\w*|衍射|光谱)', normalized[match.end():], re.I):
            continue
        light['radiation'] = 'electron_beam' if match['beam'] else 'ionizing'
        if match['beam']:
            break
    return light


def illumination(text):
    """Use the original exposure statement. A size in nm alone is not a wavelength."""
    dark = re.search(
        r'\b(?:in the dark|darkness|(?:no|without|not|absence of)\s+(?:any\s+)?(?:expos(?:ure|ed) to\s+)?'
        r'(?:(?:uv|ultraviolet|visible)\s+)?(?:sunlight|daylight|light|illumination|irradiat(?:ed|ion)|photons?))\b|'
        r'避光|暗处|无光|黑暗|不照光|(?:无|没有|未|不)(?:任何)?(?:光照|照光|光源|照射)', text, re.I)
    if dark:
        return dict(max_photons=0)
    wave = r'(?<![\d.>≥–-])(?:1\d\d(?:\.\d+)?|200(?:\.0+)?)\s*(?:nm\b|纳米)'
    short = re.search(
        r'\b(?:vacuum[- ]?(?:UV|ultraviolet)|VUV)\b|真空紫外|'
        r'(?:\b(?:irradiat(?:ed|ion)|illuminat(?:ed|ion)|light|laser|wavelength)(?:\s+(?:at|of|with))?|'
        rf'λ\s*=?|波长[为是]?)\s*{wave}|{wave}(?=\s*(?:UV\b|light\b|laser\b|辐照|照射|光))', text, re.I)
    if short and re.search(r'\b(?:no|not|without|excluding|above|over|longer than)\s*$|(?:无|排除|不含|非|不使用|大于|[>≥])\s*$',
                           text[:short.start()], re.I):
        short = None
    dose = re.search(r'\b(\d+|one|two|three|single|a)\s+photons?\b|(\d+|[一二两三])\s*个光子', text, re.I)
    if not (short or dose or re.search(
            r'\b(?:sunlight|daylight|irradiated|irradiation|illuminated|illumination|photochemical|photolysis|photo[- ]?oxidation|'
            r'(?:under|to|in|with|by)\s+(?:uv|ultraviolet|(?:bright |visible |solar )?light)|'
            r'(?:uv|ultraviolet|visible)\s+(?:light|radiation)|light exposure)\b|'
            r'光照|照光|(?:紫外线?|UV|可见光)(?:照射|辐照|老化|敏化)|日晒|阳光|日光|光氧化|光解|光激发|光降解', text, re.I)):
        return {}
    result = {'max_photons': None}
    if dose:
        count = (dose[1] or dose[2]).lower()
        words = {'a':1, 'one':1, 'single':1, 'two':2, 'three':3, '一':1, '两':2, '二':2, '三':3}
        result['max_photons'] = int(count) if count.isdigit() else words[count]
    if short:
        result['shortwave_source'] = short.group()
    return result


def task_condition_problems(a):
    """Validate optional conditions on this call. Returns (patch, problems).

    The patch contains only fields present in the call, to be merged into the
    session. An empty patch means those fields were omitted and previous values stay.
    """
    problems = []
    patch = {k:a[k] for k in ('medium',) if k in a}
    if 'targets' in a:
        problems.append(_problem('unknown_field', 'targets', a.get('targets'), 'omitted',
                                 'targets is not a field of define_structure.'))
    if 'oxygen_term' in a:
        value = a.get('oxygen_term')
        if value is None:
            patch['oxygen_term'] = None
        elif value in OXYGEN_TERMS:
            patch['oxygen_term'] = value
        else:
            problems.append(_problem('oxygen_term_invalid', 'oxygen_term', value,
                                     'X3Sigma_g-, a1Delta_g, b1Sigma_g+, unknown, or omitted',
                                     'oxygen_term is the electronic term of every neutral O2 written in the structure: '
                                     'X3Sigma_g- for ground-state triplet O2, a1Delta_g or b1Sigma_g+ for those singlet states, '
                                     'unknown only when the user said the term is not known. Omit to keep the previous value; '
                                     'if none was recorded, a written O2 is triplet 3O2 (X3Sigma_g-). ' + OXYGEN_HOW))
    if 'oxygen_reservoir' in a:
        problems.append(_problem('oxygen_reservoir_is_not_used', 'oxygen_reservoir', a.get('oxygen_reservoir'),
                                 'omitted',
                                 'Do not pass oxygen_reservoir. Write O2 as its own molecule when the user wrote oxygen or air or drew O=O. '
                                 'Whether another molecule may be added later is your judgment from the conditions and supply already set. This tool does not record a supply flag.'))
    return patch, problems


def apply_task_conditions(s, patch):
    """Merge a define_structure condition patch into the session and return the stored conditions."""
    stored = dict(s.get('model_conditions') or {})
    stored.pop('targets', None)
    if 'medium' in patch:
        stored['medium'] = patch['medium']
    if 'oxygen_term' in patch:
        if patch['oxygen_term'] is None:
            stored.pop('oxygen_term', None)
        else:
            stored['oxygen_term'] = patch['oxygen_term']
    stored.pop('oxygen_reservoir', None)
    s['model_conditions'] = stored
    return stored


def task_condition_receipt(s):
    """Return the recorded light, medium and oxygen conditions."""
    stored = s.get('model_conditions') or {}
    receipt = {'light': illumination_label(stored).lower()}
    for key in ('shortwave_source', 'medium', 'oxygen_term', 'radiation'):
        if key in stored:
            receipt[key] = stored[key]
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
    from pagent_engine.polymer_context import PolymerContext, StaticBlockProvider, serialize_provider, graph_from_mol
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError('The added component SMILES does not parse.')
    numbered = [atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()]
    written = Chem.MolToSmiles(mol)
    full = Chem.AddHs(mol)
    next_map = _next_ordinary_map([*numbered, *reserved_maps])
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


def _compact_smiles(smiles):
    """Whitespace may surround component separators, never join two tokens."""
    return '.'.join(part.strip() for part in smiles.split('.'))


def _parse_written_smiles(smiles, *, keep_hs=True):
    """Read the entire formula. An RDKit molecule name could hide later components."""
    from rdkit import Chem
    smiles = _compact_smiles(smiles)
    if not smiles or any(c.isspace() or c == '\0' for c in smiles):
        return None
    params = Chem.SmilesParserParams()
    params.parseName = params.allowCXSMILES = False
    params.removeHs = not keep_hs
    return Chem.MolFromSmiles(smiles, params)


def _bond_order_int(bond):
    order = bond.GetBondTypeAsDouble()
    if order == int(order) and order >= 1:
        return int(order)
    return None


def written_to_pool_species(mol, oxygen_term=None, assign_unlabeled_sites=True):
    """Each connected real-atom structure becomes one pool species.

    A * is not an atom. It becomes an open site on the real atom it is bonded to.
    A written [*:N] is site sN. An unmarked * is numbered on that molecule.
    Hydrogen on carbon that is not itself a written [H] atom is hydrogen info.
    A written [H] is an atom. Hydrogen still counted on a non-carbon atom, and
    not already a written [H], is turned into H atoms; the pool numbers them.
    Atom numbers and site numbers are separate. A * may use the same N as an atom.
    This does not AddHs, and it does not use a separate number range for any species.
    A neutral O2 molecule (exactly two O atoms, no hydrogen and no other atom)
    gets electronic_state triplet when the term was not stated, or X3Sigma_g-
    was stated; any other stated term is stored as written. HOO·, H2O2, ROO·
    and O2·⁻ are not O2 and do not receive an electronic state.
    """
    from rdkit import Chem
    from pagent_engine.material_pool import _components, _site_n, _is_neutral_o2
    problems = []
    mol = Chem.Mol(mol)
    try:
        Chem.Kekulize(mol, clearAromaticFlags=True)
    except Exception:
        problems.append(_problem('bond_order_not_integer', 'mapped_smiles', None,
                                 'integer bond orders',
                                 'A bond does not have an integer bond order. The pool stores each bond as its two atoms and an integer order. '
                                 'Write the structure with integer bond orders.'))
        return None, problems
    n_atoms = mol.GetNumAtoms()
    real_idx = [i for i in range(n_atoms) if mol.GetAtomWithIdx(i).GetAtomicNum() > 0]
    star_idx = [i for i in range(n_atoms) if mol.GetAtomWithIdx(i).GetAtomicNum() == 0]
    for i in star_idx:
        atom = mol.GetAtomWithIdx(i)
        neigh = [a for a in atom.GetNeighbors() if a.GetAtomicNum() > 0]
        if atom.GetDegree() != 1 or len(neigh) != 1 or atom.GetBonds()[0].GetBondTypeAsDouble() != 1:
            problems.append(_problem('mark_not_single_bonded', 'mapped_smiles', atom.GetAtomMapNum() or None,
                                     'each * joined by one single bond to a real atom',
                                     'A * marks one continuation attached to a real atom by a single bond.'))
    real_bonds = []
    for bond in mol.GetBonds():
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if a.GetAtomicNum() > 0 and b.GetAtomicNum() > 0:
            order = _bond_order_int(bond)
            if order is None:
                problems.append(_problem('bond_order_not_integer', 'mapped_smiles',
                                         [a.GetAtomMapNum(), b.GetAtomMapNum()],
                                         'an integer bond order of at least 1',
                                         'Each bond between real atoms needs an integer bond order of at least 1.'))
            else:
                real_bonds.append((a.GetIdx(), b.GetIdx(), order))
    if problems:
        return None, problems
    pieces = _components(real_idx, [(a, b) for a, b, _ in real_bonds])
    written_numbers = [mol.GetAtomWithIdx(i).GetAtomMapNum() for i in real_idx]
    keep_written = bool(real_idx) and all(n >= 1 for n in written_numbers)
    if keep_written and len(set(written_numbers)) != len(written_numbers):
        repeated = sorted({n for n in written_numbers if written_numbers.count(n) > 1})
        problems.append(_problem('atom_map_repeated', 'mapped_smiles', repeated,
                                 'each real atom map number used once',
                                 'Several real atoms carry the same map number. Give each real atom its own map number. '
                                 'A * is not an atom; its number is a site number and may equal an atom number.'))
        return None, problems

    # Materialize non-carbon H that is not already a written [H] atom.
    extra_h = []  # (owner_idx, count)
    for i in real_idx:
        atom = mol.GetAtomWithIdx(i)
        if atom.GetAtomicNum() == 1:
            continue
        # GetTotalNumHs is H still counted on this atom. A written [H] neighbour is already an atom and is not in that count.
        rest = atom.GetTotalNumHs()
        if atom.GetAtomicNum() == 6:
            continue
        if rest:
            extra_h.append((i, rest))
    if problems:
        return None, problems

    next_number = (max(written_numbers) if keep_written else 0)
    assigned = {}
    if keep_written:
        for i, n in zip(real_idx, written_numbers):
            assigned[i] = n
    else:
        for i in real_idx:
            next_number += 1
            assigned[i] = next_number
    extra_atoms = []  # (owner_idx, number)
    for owner, count in extra_h:
        for _ in range(count):
            next_number += 1
            extra_atoms.append((owner, next_number))

    species = []
    for idxs in pieces:
        belong = set(idxs)
        atoms = []
        for i in idxs:
            atom = mol.GetAtomWithIdx(i)
            if atom.GetAtomicNum() == 1:
                hydrogen = 0
            elif atom.GetAtomicNum() == 6:
                hydrogen = atom.GetTotalNumHs()
            else:
                hydrogen = 0
            unpaired = atom.GetNumRadicalElectrons()
            atoms.append({'number': assigned[i], 'element': atom.GetSymbol(),
                          'formal_charge': atom.GetFormalCharge(),
                          'unpaired_electrons': unpaired,
                          'hydrogen': hydrogen})
        for owner, number in extra_atoms:
            if owner in belong:
                atoms.append({'number': number, 'element': 'H', 'formal_charge': 0,
                              'unpaired_electrons': 0, 'hydrogen': 0})
        # establish() takes 0-based indexes into this species' atom list, then keeps the written numbers.
        index_of = {atom['number']: i for i, atom in enumerate(atoms)}
        bonds = [{'atoms': [index_of[assigned[a]], index_of[assigned[b]]], 'order': order}
                 for a, b, order in real_bonds if a in belong and b in belong]
        bonds.extend({'atoms': [index_of[assigned[owner]], index_of[number]], 'order': 1}
                     for owner, number in extra_atoms if owner in belong)
        # Store relative sides of actual ligands, independent of CIP priorities and atom order.
        def local(i):
            return index_of[assigned[i]] if i in assigned else -1 - i
        for bond in mol.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            if i not in belong or bond.GetBondType() != Chem.BondType.DOUBLE:
                continue
            stereo = bond.GetStereo()
            if stereo in (Chem.BondStereo.STEREONONE, Chem.BondStereo.STEREOANY):
                continue
            a, b = bond.GetStereoAtoms()
            same = stereo in (Chem.BondStereo.STEREOZ, Chem.BondStereo.STEREOCIS)
            atoms[local(i)]['double_stereo'] = dict(other=local(j), ligand=local(a), side=1)
            atoms[local(j)]['double_stereo'] = dict(other=local(i), ligand=local(b), side=1 if same else -1)
        # An ordered ligand list encodes CCW parity. Real ligands use local
        # indices, ports use negative slots independent of mutable site names.
        for i in idxs:
            atom = mol.GetAtomWithIdx(i)
            tag = atom.GetChiralTag()
            if tag not in (Chem.ChiralType.CHI_TETRAHEDRAL_CW, Chem.ChiralType.CHI_TETRAHEDRAL_CCW):
                continue
            refs = [local(n.GetIdx()) for n in atom.GetNeighbors()]
            refs.extend(index_of[n] for owner, n in extra_atoms if owner == i)
            if tag == Chem.ChiralType.CHI_TETRAHEDRAL_CW:
                refs[0], refs[1] = refs[1], refs[0]
            atoms[index_of[assigned[i]]]['tetrahedral'] = refs
        sites = []
        taken = set()
        pending = []
        for i in star_idx:
            star = mol.GetAtomWithIdx(i)
            owner = star.GetNeighbors()[0]
            if owner.GetIdx() not in belong:
                continue
            label_n = star.GetAtomMapNum() if star.GetAtomMapNum() >= 1 else None
            owner_index = index_of[assigned[owner.GetIdx()]]
            site = {'site': None, 'atom': owner_index}
            if 'tetrahedral' in atoms[owner_index] or 'double_stereo' in atoms[owner_index]:
                site['stereo_slot'] = -1 - i
            if label_n is not None:
                if label_n in taken:
                    problems.append(_problem('open_site_duplicated', 'mapped_smiles', f's{label_n}',
                                             'a site number used once on this molecule',
                                             f'Two * on this molecule are both s{label_n}. Give each * its own site number, or leave one unmarked.'))
                    continue
                taken.add(label_n)
                sites.append(dict(site, site=f's{label_n}'))
            else:
                pending.append(site)
        if assign_unlabeled_sites:
            next_site = max(taken, default=0) + 1
            for site in pending:
                while next_site in taken:
                    next_site += 1
                taken.add(next_site)
                sites.append(dict(site, site=f's{next_site}'))
                next_site += 1
        else:
            # Expand: an unmarked * is numbered by the pool on that molecule.
            sites.extend(pending)
        item = {'atoms': atoms, 'bonds': bonds, 'open_sites': sites}
        if _is_neutral_o2(item, diradical=True):
            bonds[0]['order'] = 2
            for atom in atoms:
                atom['unpaired_electrons'] = 0
        if _is_neutral_o2(item):
            if oxygen_term in (None, 'X3Sigma_g-'):
                item['electronic_state'] = 'triplet'
            else:
                item['electronic_state'] = oxygen_term
        species.append(item)
    if problems:
        return None, problems
    return species, []


def smiles_to_one_species(smiles, oxygen_term=None, field='smiles', assign_unlabeled_sites=True):
    """One written connected species for expand or supplement. The pool assigns new atom numbers.

    Written atom maps on the added atoms are not kept. A * is an open site, not an atom.
    An unmarked * is numbered by the pool: s1, s2, ... on a new molecule, and the next
    free number on that molecule when this species is an expansion.
    A written sN is kept only if that number was never used on that molecule.
    Returns (species, problems). species atoms have no numbers; bonds and sites use
    0-based indexes into that atom list.
    """
    mol = _parse_written_smiles(smiles) if isinstance(smiles, str) and smiles.strip() else None
    if mol is None:
        return None, [_problem('smiles_invalid', field, smiles,
                               'a valid SMILES of one connected structure',
                               'The SMILES does not parse.')]
    species, problems = written_to_pool_species(mol, oxygen_term=oxygen_term,
                                             assign_unlabeled_sites=assign_unlabeled_sites)
    if problems:
        return None, problems
    if len(species) != 1:
        return None, [_problem('species_not_connected', field, smiles, 'one connected structure',
                               'This must be one connected structure. Disconnected pieces are separate species and are added one at a time.')]
    item = species[0]
    for atom in item['atoms']:
        atom.pop('number', None)
    return item, []


def first_written_atom_is_star(smiles):
    mol = _parse_written_smiles(smiles) if isinstance(smiles, str) and smiles.strip() else None
    if mol is None or mol.GetNumAtoms() == 0:
        return False
    return mol.GetAtomWithIdx(0).GetAtomicNum() == 0


def define_structure(s, a):
    """Establish the material pool from the structure the model writes. Returns (result, problems)."""
    from rdkit import Chem
    from pagent_engine.material_pool import MaterialPool, pool_on, pool_to_store
    problems = []
    name = a.get('name')
    if not isinstance(name, str) or not name.strip():
        problems.append(_problem('name_missing', 'name', name, 'a nonempty string', 'Give the structure a name.'))
    smiles = a.get('mapped_smiles')
    sample = s.get('material_sample')
    recipe = a.get('statistical')
    if recipe or sample:
        from . import sample_graph, sampling
        try:
            same = sample and recipe and sample_graph.matches(sample, recipe)
            if sample and not same and not s.get('exploration_handed_back'):
                return {}, [_problem('sample_locked', 'statistical', None, 'the original sample',
                                     'Withdrawing or redefining a path cannot replace its statistical material.')]
            if recipe:
                if a.get('repeat_units') or (smiles and '*' in smiles):
                    raise ValueError('Only separate supplies belong in mapped_smiles with a statistical sample')
                if not same:
                    sample = sample_graph.create(recipe)
                first = sampling.residue(sample, sample.get('root', 0))
                smiles = first['smiles'] + ('.' + smiles if smiles else '')
        except ValueError as exc:
            return {}, [_problem('sample_invalid', 'statistical', None, 'a consistent sample and port pairs', str(exc))]
    attach = a.get('attach')
    if attach:
        problems.append(_problem('attach_is_not_establish', 'attach', attach,
                                 'omitted', 'The initial structure cannot attach to another chain.'))
    if not isinstance(smiles, str) or not smiles.strip():
        problems.append(_problem('mapped_smiles_missing', 'mapped_smiles', smiles, 'a SMILES string',
                                 'Write the whole starting structure in mapped_smiles, every separate species included. Dot-separated components are separate molecules.'))
    previous_pool = pool_on(s)
    replacing = bool(s.get('exploration_handed_back'))
    # Re-established by the model during the same exploration: the question and conditions stay.
    re_establishing = bool(previous_pool.established and not replacing)
    mol = _parse_written_smiles(smiles) if isinstance(smiles, str) and smiles.strip() else None
    if smiles and mol is None and not problems:
        problems.append(_problem('mapped_smiles_invalid', 'mapped_smiles', smiles, 'a valid SMILES', 'The SMILES does not parse.'))
    if mol is None:
        return {'pool': previous_pool.complete(), 'n': 1,
                'pool_established': previous_pool.established, 'not_a_chemical_step': True}, problems
    real = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() > 0]
    marks = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() == 0]
    if not real:
        problems.append(_problem('no_real_atoms', 'mapped_smiles', smiles, 'at least one real atom', 'The structure has no real atoms.'))
    marked_twice = [atom.GetAtomMapNum() for atom in marks if atom.GetDegree() != 1]
    if marked_twice:
        problems.append(_problem('mark_not_single_bonded', 'mapped_smiles', marked_twice,
                                 'each * joined by one single bond to a real atom',
                                 'A * marks one chain continuation on one atom, so it is bonded to exactly one atom.'))
    patch, found = task_condition_problems(a)
    problems += found
    stored_before = {} if replacing else s.get('model_conditions') or {}
    if stored_before and not found:
        current = apply_task_conditions({'model_conditions': stored_before}, {})
        proposed = apply_task_conditions({'model_conditions': current}, patch)
        if not current.items() <= proposed.items():
            problems.append(_problem('conditions_unchanged', 'conditions', patch, current,
                                     'Draft conditions can be completed, but recorded values cannot change.'))
    if problems:
        return {'pool': previous_pool.complete(), 'n': 1,
                'pool_established': previous_pool.established, 'not_a_chemical_step': True}, problems
    oxygen_term = patch.get('oxygen_term', stored_before.get('oxygen_term'))
    species, found = written_to_pool_species(mol, oxygen_term=oxygen_term)
    problems += found
    if problems:
        return {'pool': previous_pool.complete(), 'n': 1,
                'pool_established': previous_pool.established, 'not_a_chemical_step': True}, problems
    written_o2 = [item for item in species if item.get('electronic_state') is not None]
    if oxygen_term is not None and not written_o2:
        problems.append(_problem('oxygen_term_without_o2', 'oxygen_term', oxygen_term,
                                 'a written neutral O2, or omit oxygen_term',
                                 'oxygen_term applies only to neutral O2 written in the structure. There is no written O2. Omit oxygen_term, or write O=O as its own dot-separated component.'))
    if problems:
        return {'pool': previous_pool.complete(), 'n': 1,
                'pool_established': previous_pool.established, 'not_a_chemical_step': True}, problems
    pool = MaterialPool()
    found, view = pool.establish(species)
    if found:
        translated = [_problem(item['code'], item['field'], item.get('value'), item.get('expected'), item['message'])
                      for item in found]
        return {'pool': view, 'n': 1, 'pool_established': False, 'not_a_chemical_step': True}, translated
    if a.get('repeat_units'):
        from .continuations import register
        try:
            register(pool, a['repeat_units'])
        except ValueError as exc:
            return {}, [_problem('repeat_invalid', 'repeat_units', a['repeat_units'],
                                 'consistent repeat and continuation ports', str(exc))]
        view = pool.complete()
    if recipe:
        sampling.register(pool, sample)
        view = pool.complete()
    patterns = (a.get('endpoint') or {}).get('cleaved', [])
    unresolved = []
    if patterns:
        from .endpoints import input_cleavages
        missing, unresolved = input_cleavages(view, patterns, sample if recipe else None)
        if missing:
            return {'missing_cleavages': missing}, [
                _problem('input_bond_missing', f'endpoint/cleaved/{i-1}/pattern', patterns[i-1],
                         'a marked bond in the starting materials',
                         'No match in the starting structures and their declared continuations.')
                for i in missing]

    # Publish the pool, conditions and sample together, only after checking all inputs.
    if replacing:
        s['model_conditions'] = {}
    apply_task_conditions(s, patch)
    if not re_establishing:
        s['model_conditions'].update(exposure(s.get('last_user_text') or ''))
    if recipe:
        s['material_sample'] = sample
    elif replacing:
        s.pop('material_sample', None)
    dropped_steps = sorted(row.get('step') for row in s.get('exploration_log') or [] if row.get('kind') == 'step')
    had_pending = bool(s.pop('pending_step', None))
    s['material_pool'] = pool_to_store(pool)
    s['n'] = 1
    s['exploration_log'] = []
    s['structure_pending'] = False
    s.pop('exploration_handed_back', None)
    written = _compact_smiles(smiles)
    result = {
        'name': name.strip(),
        'written_smiles': written,
        'assumptions': list(a.get('assumptions') or []),
        'pool_established': True,
        'n': 1,
        'pool': view,
        'not_a_chemical_step': True,
    }
    if unresolved:
        result['unresolved_cleavages'] = unresolved
    if re_establishing:
        result['re_established'] = True
        result['dropped_steps'] = dropped_steps
        if had_pending:
            result['dropped_waiting_step'] = True
    if written_o2:
        states = [item['electronic_state'] for item in written_o2]
        result['oxygen_how'] = (
            'Written O2 is recorded with electronic_state ' + ', '.join(states)
            + '. Unspecified oxygen or a drawn O=O is triplet 3O2. '
            + '1O2 and O3 only if the user wrote them.')
    result.update(task_condition_receipt(s))
    return result, []
