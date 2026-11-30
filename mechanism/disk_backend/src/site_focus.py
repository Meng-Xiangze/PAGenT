"""Optional site and family limits for legal-event enumeration.

A focused call must return the events a full enumeration would return for
that site and family, and nothing a full enumeration would reject. Pruning
only drops a reactant tuple or a rule match when the atoms it can edit
cannot cover the requested maps. Context expansions are kept whenever their
support covers the site: their family name is the window change, and later
tools still need that edge to explain a chemical step.
"""
from contextvars import ContextVar


_STACK = ContextVar('site_focus', default=None)

# State-channel names. A chemical family request does not need these passes.
_STATE_FAMILIES = frozenset({
    'fragment correlation release',
    'product electronic relaxation',
    'conditional internal conversion',
    'conditional intersystem crossing',
    'conditional electronic deactivation',
    'conditional triplet energy transfer',
    'singlet oxygen physical deactivation',
    'O2 electronic representation normalization',
})

# Plain family names emitted by chemical generators. Used only to skip a
# generator that cannot emit the requested name. An unknown string skips nothing.
_CHEMICAL_FAMILIES = frozenset({
    'sigma homolysis', 'H atom abstraction', 'atom abstraction',
    'radical recombination', 'photo-Fries radical-pair recombination',
    'radical addition to pi bond', 'beta scission', 'peroxide oxygen transfer',
    'peroxy radical addition to CO', 'open-shell pi H abstraction',
    'disproportionation / H loss', 'disproportionation / radical H acceptor',
    'disproportionation / open-shell pi H acceptor',
    'lone-pair-assisted dehydrogenation / H loss',
    'lone-pair-assisted dehydrogenation / radical H acceptor',
    'lone-pair-assisted dehydrogenation / open-shell pi H acceptor',
    'acyl radical decarbonylation', 'alkoxy radical beta-scission',
    'acyloxy radical decarboxylation', 'radical disproportionation',
    'triplet O2 radical capture', 'triplet O2 H abstraction',
    'closed-shell six-center elimination', 'X-Y pi addition/elimination',
    'nitrile cyclization', 'thermal 6pi electrocyclic',
    'thermal 1,5 hydrogen shift', 'thermal 1,3 hydrogen tautomer',
    'thermal 1,4 molecular H2 elimination', 'alder ene',
    'proton transfer', 'nucleophilic carbonyl addition',
    'carbonyl-forming elimination', 'nucleophilic substitution',
    'E2 elimination', 'hydride transfer',
    'allylic or tertiary carbon–halogen heterolysis',
    'halide beta-hydrogen abstraction',
    'tetracoordinate silicon addition', 'pentacoordinate silicon ligand departure',
    'sulfide peroxide oxygen transfer',
    '1,3-dipolar cycloaddition', 'ozone alkene cycloaddition',
    'excited carbonyl alpha cleavage', 'excited carbonyl beta cleavage',
    'photon absorption', 'carbonyl electronic excitation',
    'alkene electronic excitation', 'peroxide photodissociation',
    'disulfide photohomolysis',
    'C–halogen photohomolysis', 'halogen–halogen photohomolysis',
    'carbonyl diradical excitation',
    'ambient dioxygen supplied',
})


class FocusStats:
    def __init__(self):
        self.combinations = 0
        self.combinations_skipped = 0
        self.rule_matches = 0
        self.rule_matches_skipped = 0

    def as_dict(self):
        return {
            'combinations': self.combinations,
            'combinations_skipped': self.combinations_skipped,
            'rule_matches': self.rule_matches,
            'rule_matches_skipped': self.rule_matches_skipped,
        }


class _Focus:
    def __init__(self, maps, family, radius, stats):
        self.maps = maps
        self.family = family
        self.radius = radius
        self.stats = stats


def normalize_maps(values):
    """Positive atom-map numbers, or None when the caller did not focus a site."""
    if not values:
        return None
    maps = []
    for item in values:
        if isinstance(item, bool) or not isinstance(item, int) or item <= 0:
            raise ValueError('focus_atom_maps must be positive integers')
        maps.append(item)
    return frozenset(maps)


def normalize_family(family):
    if family is None:
        return None
    if not isinstance(family, str):
        raise ValueError('family must be a string')
    text = family.strip()
    return text or None


def focus_scope(focus_atom_maps=None, family=None, *, support_radius=None, stats=None):
    parent = _STACK.get()
    if focus_atom_maps is None and parent is not None:
        maps = parent.maps
    else:
        maps = normalize_maps(focus_atom_maps)
    if family is None and parent is not None:
        fam = parent.family
    else:
        fam = normalize_family(family)
    if support_radius is None:
        radius = parent.radius if parent is not None else 0
    else:
        radius = int(support_radius)
    if stats is None:
        stats = parent.stats if parent is not None else FocusStats()
    state = _Focus(maps, fam, radius, stats)
    token = _STACK.set(state)
    class _Scope:
        def __enter__(self):
            return state
        def __exit__(self, *exc):
            _STACK.reset(token)
    return _Scope()


def current():
    return _STACK.get()


def focus_active():
    state = _STACK.get()
    return bool(state and (state.maps or state.family))


def _slug(family):
    return family.replace(' ', '_').replace('/', '_').replace('–', '_')


def _family_hits(want, names):
    if not names:
        return True
    closed = {name for name in names if name}
    for name in list(closed):
        closed.add(_slug(name))
        for prefix in ('radical.', 'legacy.', 'concerted.', 'ionic.', 'photo.', 'polymer_state.'):
            closed.add(prefix + _slug(name))
    return want in closed


def admit_indexed(rule, indices, neighbors=None, *, names=()):
    """Site check for a graph-rule match before the product identity is built."""
    state = current()
    if state is None:
        return True
    if not (state.maps or state.family):
        state.stats.rule_matches += 1
        return True
    maps = list(getattr(rule, 'atom_maps', None) or [])
    if not maps:
        return admit_rule(None, names=names)
    allowed_idx = {i for i in indices if isinstance(i, int)}
    frontier = set(allowed_idx)
    if neighbors:
        for _ in range(max(state.radius, 2)):
            nxt = set()
            for index in frontier:
                if index < 0 or index >= len(neighbors):
                    continue
                for neighbor in neighbors[index]:
                    if neighbor not in allowed_idx:
                        nxt.add(neighbor)
            allowed_idx |= nxt
            frontier = nxt
    allowed = {maps[i] for i in allowed_idx if 0 <= i < len(maps) and maps[i]}
    return admit_rule(allowed, names=names)


def admit_rule(allowed_maps, *, names=()):
    """False when this match cannot cover the active site or family.

    ``allowed_maps`` is every map the match can edit, including the support
    neighborhood a continuation may activate. None means the caller cannot
    bound the site yet, so only the family can reject the match.
    """
    state = _STACK.get()
    if state is None:
        return True
    ok = True
    if state.family and not _family_hits(state.family, names):
        ok = False
    if ok and state.maps is not None and allowed_maps is not None:
        if not state.maps <= set(allowed_maps):
            ok = False
    if ok:
        state.stats.rule_matches += 1
    else:
        state.stats.rule_matches_skipped += 1
    return ok


def note_combination(*, kept):
    state = _STACK.get()
    if state is None:
        return
    if kept:
        state.stats.combinations += 1
    else:
        state.stats.combinations_skipped += 1


def generator_relevant(kind):
    """False only when the requested family is known to belong to another pass.

    Unknown names run every generator. That can do extra work and cannot drop
    an event the full enumeration would return.
    """
    state = _STACK.get()
    if state is None or not state.family:
        return True
    want = state.family
    chemical = (want in _CHEMICAL_FAMILIES or want.startswith((
        'radical.', 'legacy.', 'concerted.', 'ionic.', 'user.', 'photo.absorption')))
    state_like = want in _STATE_FAMILIES or want.startswith('polymer_state.')
    photo = ('photo' in want.lower() or 'absorption' in want.lower()
             or 'excitation' in want.lower() or 'photodissociation' in want.lower()
             or 'photohomolysis' in want.lower() or want.startswith('photo.'))
    if kind == 'state':
        if state_like or photo:
            return True
        if chemical:
            return False
        return True
    if kind == 'excitation':
        if photo:
            return True
        if chemical or state_like:
            return False
        return True
    if kind == 'chemistry':
        if state_like and not chemical:
            return False
        return True
    return True


def expand_maps(mol, seeds, radius):
    """Maps within ``radius`` bonds of ``seeds``, plus attached hydrogens and a fused aromatic system."""
    seeds = {m for m in seeds if m}
    if mol is None or radius < 0:
        return set(seeds)
    by_map = {}
    for atom in mol.GetAtoms():
        number = atom.GetAtomMapNum()
        if number:
            by_map[number] = atom
    allowed = {m for m in seeds if m in by_map}
    missing = set(seeds) - allowed
    frontier = set(allowed)
    for _ in range(max(0, radius)):
        nxt = set()
        for number in frontier:
            atom = by_map.get(number)
            if atom is None:
                continue
            for neighbor in atom.GetNeighbors():
                mapped = neighbor.GetAtomMapNum()
                if mapped and mapped not in allowed:
                    nxt.add(mapped)
        allowed |= nxt
        frontier = nxt
    extra = set()
    for number in allowed:
        atom = by_map.get(number)
        if atom is None:
            continue
        for neighbor in atom.GetNeighbors():
            mapped = neighbor.GetAtomMapNum()
            if neighbor.GetSymbol() == 'H' and mapped and mapped not in allowed:
                extra.add(mapped)
    allowed |= extra
    # A ring edit can move a radical or charge onto the atom attached to that ring.
    attached = set()
    for number in allowed:
        atom = by_map.get(number)
        if atom is None:
            continue
        for neighbor in atom.GetNeighbors():
            mapped = neighbor.GetAtomMapNum()
            if mapped and mapped not in allowed:
                attached.add(mapped)
    allowed |= attached
    aromatic = {number for number, atom in by_map.items() if atom.GetIsAromatic()}
    wave = allowed & aromatic
    while wave:
        nxt = set()
        for number in wave:
            for neighbor in by_map[number].GetNeighbors():
                mapped = neighbor.GetAtomMapNum()
                if mapped in aromatic and mapped not in allowed:
                    nxt.add(mapped)
        if not nxt:
            break
        allowed |= nxt
        wave = nxt
    return allowed | missing


def _lookup_radius():
    state = _STACK.get()
    if state is None:
        return 0
    return max(state.radius, 2) if state.maps else 0


def spec_center_maps(spec, mol=None):
    maps = list(spec.get('source_atom_maps') or ())
    if not maps and mol is not None:
        maps = [atom.GetAtomMapNum() for atom in mol.GetAtoms()]
    center = set(spec.get('site_maps') or ())
    center.update(spec.get('excitation_bond_maps') or ())
    for field in ('physical_edits', 'electronic_representation_edits', 'edits'):
        for edit in spec.get(field) or ():
            for index in edit.get('atoms') or ():
                if isinstance(index, int) and 0 <= index < len(maps) and maps[index]:
                    center.add(maps[index])
    for field in ('radical_edits', 'charge_edits'):
        for edit in spec.get(field) or ():
            number = edit.get('map')
            if number:
                center.add(number)
    return center


def spec_names(spec):
    names = [spec.get('family'), spec.get('rule_id')]
    names.extend(spec.get('rule_aliases') or ())
    return tuple(name for name in names if name)


def admit_spec(spec, mol=None):
    """False when a built spec cannot cover the active site or family."""
    state = _STACK.get()
    if state is None or not (state.maps or state.family):
        return True
    names = spec_names(spec)
    center = spec_center_maps(spec, mol)
    if not center:
        allowed = None
    else:
        allowed = expand_maps(mol, center, _lookup_radius()) if mol is not None else center
    return admit_rule(allowed, names=names)


def changed_maps(edge):
    """Atom maps inspect uses: edits, radicals, charges, photon sites, or the whole source."""
    maps = edge.get('source_atom_maps') or []
    changed = set()
    for edit in edge.get('physical_edits') or ():
        for index in edit.get('atoms') or ():
            if isinstance(index, int) and 0 <= index < len(maps):
                changed.add(maps[index])
    for field in ('radical_edits', 'charge_edits'):
        for edit in edge.get(field) or ():
            changed.add(edit.get('map'))
    for edit in edge.get('electronic_representation_edits') or ():
        for index in edit.get('atoms') or ():
            if isinstance(index, int) and 0 <= index < len(maps):
                changed.add(maps[index])
    for field in ('site_maps', 'excitation_bond_maps'):
        changed.update(edge.get(field) or ())
    changed.discard(None)
    if not changed:
        changed.update(maps)
    return changed


def support_maps(edge):
    return set(edge.get('required_maps') or ()) | set(edge.get('activated_atom_maps') or ())


def event_retained(edge, focus, family):
    """Same keep-set ``enumerate_legal_events`` uses after a focused pass."""
    expansion = edge.get('event_kind') == 'context_expansion'
    if expansion:
        if focus:
            return bool(focus <= changed_maps(edge) or focus <= support_maps(edge))
        if not family:
            return True
        return family in (edge.get('family'), edge.get('rule_id'))
    if family and family not in (edge.get('family'), edge.get('rule_id')):
        return False
    if not focus:
        return True
    return focus <= changed_maps(edge)
