"""Objective facts of one checked step, computed from the graphs only.

step_facts(before, after, atom_roles, rule) reads the step's before/after pool views (pool atom
numbers are kept across the step), the role atoms and the rule card's bond edits (only to place
hydrogen vertices named "H@n"), and returns engine-computed facts: the topology of the transition
state formed by the changing bonds and of the rings formed or opened, the coordination numbers of
the participating atoms, radical / charge / molecularity changes, and the bond-change list with
its pre-step distances and electronic context. Facts only: nothing here accepts or rejects a step.
"""
from collections import deque

# Highest ordinary number of neighbours (implicit H included). In the transition state an atom that
# relays one bond (H, halogen) has one more partner than in a molecule.
TS_MAX = {'H': 2, 'F': 2, 'Cl': 2, 'Br': 2, 'I': 2, 'C': 4, 'N': 4, 'O': 3, 'B': 4, 'Si': 5, 'P': 5, 'S': 6}
MOL_MAX = {'H': 1, 'F': 1, 'Cl': 1, 'Br': 1, 'I': 1, 'C': 4, 'N': 4, 'O': 3, 'B': 4, 'Si': 5, 'P': 5, 'S': 6}
HETERO = {'N', 'O', 'S', 'P', 'F', 'Cl', 'Br', 'I', 'Si', 'B'}
# A bridge between two non-adjacent TS-ring atoms counts only when the smallest ring it closes through
# the TS ring (bridge bonds + ring separation atoms) is smaller than this; larger rings are strain-free.
BRIDGE_RING_MAX = 12
BRIDGE_DEFINITION = ('bridged when two non-adjacent TS-ring atoms are also linked outside the ring and the smallest ring '
                     'through that link has fewer than %d atoms' % BRIDGE_RING_MAX)


def _key(x, y):
    return frozenset((x, y))


class _Step:
    """The step as one graph: real pool atoms (int) and hydrogen vertices of "H@n" roles (str)."""

    def __init__(self, before, after, atom_roles, rule):
        bmols = (before or {}).get('molecules') or []
        amols = (after or {}).get('molecules') or []
        self.n_before, self.n_after = len(bmols), len(amols)
        self.el, self.mol, self.hb, self.ha, self.ports = {}, {}, {}, {}, {}
        self.rad_b, self.rad_a, self.chg_b, self.chg_a = {}, {}, {}, {}
        self.bb, self.ab = {}, {}
        for m in bmols:
            for a in m.get('atoms') or []:
                n = a['number']
                self.el[n] = a['element']; self.mol[n] = m.get('mol_id')
                self.hb[n] = int(a.get('hydrogen') or 0)
                self.rad_b[n] = int(a.get('unpaired_electrons') or 0); self.chg_b[n] = int(a.get('formal_charge') or 0)
            for b in m.get('bonds') or []:
                self.bb[_key(*b['atoms'])] = int(round(float(b.get('order') or 1)))
            for p in m.get('open_sites') or []:
                self.ports[p['atom']] = self.ports.get(p['atom'], 0) + 1
        new_h = {}
        for m in amols:
            for a in m.get('atoms') or []:
                n = a['number']
                if n not in self.el:
                    self.el[n] = a['element']
                    if a['element'] == 'H':
                        new_h[n] = set()
                self.ha[n] = int(a.get('hydrogen') or 0)
                self.rad_a[n] = int(a.get('unpaired_electrons') or 0); self.chg_a[n] = int(a.get('formal_charge') or 0)
            for b in m.get('bonds') or []:
                self.ab[_key(*b['atoms'])] = int(round(float(b.get('order') or 1)))
        for k in self.ab:
            for n in k:
                if n in new_h:
                    new_h[n] |= set(k) - {n}
        # "H@n" roles: a numbered H on n when there is one, else one of n's unwritten H (a vertex).
        self.vertex, self.label, used = {}, {}, set()
        for role, value in (atom_roles or {}).items():
            if isinstance(value, str) and value.startswith('H@'):
                host = int(value[2:])
                explicit = sorted(x for k in self.bb for x in k
                                  if host in k and x != host and self.el.get(x) == 'H' and x not in used)
                if explicit:
                    used.add(explicit[0]); self.vertex[role] = explicit[0]
                else:
                    v = 'h:' + role
                    self.vertex[role] = v; self.el[v] = 'H'; self.mol[v] = self.mol.get(host)
                    self.label[v] = 'H@%d' % host; self.bb[_key(v, host)] = 1
                    self.hb[v] = 0; self.rad_b[v] = self.rad_a[v] = self.chg_b[v] = self.chg_a[v] = 0
            else:
                self.vertex[role] = value
        virtual = [v for v in self.vertex.values() if isinstance(v, str)]
        # Bond edits of the rule, forward or reverse, decide where each H vertex goes.
        edits = [(self.vertex.get(e['roles'][0]), self.vertex.get(e['roles'][1]), int(e.get('delta') or 0))
                 for e in ((rule or {}).get('structural_edits') or {}).get('bonds') or [] if 'delta' in e]
        def score(sign):
            bad = 0
            for x, y, d in edits:
                o = self.bb.get(_key(x, y), 0) + sign * d
                bad += 10 if not 0 <= o <= 3 else 0
                if isinstance(x, int) and isinstance(y, int) and x in self.ha and y in self.ha:
                    bad += o != self.ab.get(_key(x, y), 0)
            return bad
        sign = 1 if score(1) <= score(-1) else -1
        for v in virtual:
            orders = {k: o for k, o in self.bb.items() if v in k}
            for x, y, d in edits:
                if v in (x, y):
                    orders[_key(x, y)] = orders.get(_key(x, y), 0) + sign * d
            partners = {next(iter(k - {v})) for k, o in orders.items() if o > 0}
            match = next((n for n, nb in sorted(new_h.items()) if nb == partners), None)
            if match is not None:
                # The H vertex was written out as a new numbered H atom: they are one atom.
                del new_h[match]
                self.label[v] = 'H@%s=H%d' % (self.label[v][2:], match)
                for k in [k for k in self.ab if match in k]:
                    self.ab[_key(v, next(iter(k - {match})))] = self.ab.pop(k)
                self.el.pop(match, None); self.ha.pop(match, None)
            else:
                for k, o in orders.items():
                    if o > 0:
                        self.ab[k] = o
        self.virtual = set(virtual)
        self.nodes = [n for n in self.el if n in self.hb or n in self.ha]
        # Unwritten H on each atom, without the H vertices drawn separately.
        def vcount(bonds, n):
            return sum(1 for k, o in bonds.items() if n in k and o > 0 and (set(k) - {n}) & self.virtual)
        self.ib = {n: max(0, self.hb.get(n, 0) - vcount(self.bb, n)) for n in self.nodes}
        self.ia = {}
        for n in self.nodes:
            realized = sum(1 for v in self.virtual if '=' in self.label[v] and self.ab.get(_key(v, n), 0) > 0)
            self.ia[n] = max(0, self.ha.get(n, 0) - (vcount(self.ab, n) - realized)) if n in self.ha or n in self.virtual else 0
        self.changed = {k: (self.bb.get(k, 0), self.ab.get(k, 0)) for k in set(self.bb) | set(self.ab)
                        if self.bb.get(k, 0) != self.ab.get(k, 0)}

    def name(self, n):
        return self.label.get(n) or '%s%s' % (self.el[n], n)

    def adj(self, bonds, keep=lambda k: True):
        g = {}
        for k, o in bonds.items():
            if o > 0 and keep(k):
                x, y = tuple(k)
                g.setdefault(x, set()).add(y); g.setdefault(y, set()).add(x)
        return g


def _path(g, a, b, avoid=()):
    """Shortest path a..b in g whose inner atoms are not in avoid, or None."""
    prev, q = {a: None}, deque([a])
    while q:
        x = q.popleft()
        for y in g.get(x, ()):
            if y in prev or (y != b and y in avoid):
                continue
            prev[y] = x
            if y == b:
                out = [b]
                while prev[out[-1]] is not None:
                    out.append(prev[out[-1]])
                return out[::-1]
            q.append(y)
    return None


def _rings(st, bonds):
    """Smallest set of smallest rings of one side, as atom sets."""
    from rdkit import Chem
    rw, idx = Chem.RWMol(), {}
    g = st.adj(bonds)
    for n in g:
        a = Chem.Atom(Chem.GetPeriodicTable().GetAtomicNumber(st.el[n])); a.SetNoImplicit(True)
        idx[n] = rw.AddAtom(a)
    for k, o in bonds.items():
        if o > 0:
            x, y = tuple(k)
            rw.AddBond(idx[x], idx[y], Chem.BondType.SINGLE)
    back = {i: n for n, i in idx.items()}
    return [frozenset(back[i] for i in r) for r in Chem.GetSymmSSSR(rw)]


def _ring_system(rings):
    """'bridged' / 'fused' / 'spiro' relation between rings that share atoms, else None."""
    shared = [len(a & b) for i, a in enumerate(rings) for b in rings[i + 1:] if a & b]
    if not shared:
        return None
    return 'bridged' if max(shared) > 2 else 'fused' if 2 in shared else 'spiro'


def _order_cycle(nodes, edges):
    g = {}
    for x, y in edges:
        g.setdefault(x, []).append(y); g.setdefault(y, []).append(x)
    start = min(nodes, key=str)
    cyc, prev = [start], None
    while True:
        nxt = next(y for y in g[cyc[-1]] if y != prev and (len(cyc) < 2 or y != cyc[-2]))
        if nxt == start:
            return cyc
        prev = cyc[-1]; cyc.append(nxt)


def _topology(st):
    lines, data = [], []
    g = st.adj({k: 1 for k in st.changed})
    seen = set()
    exo = st.adj({k: o for k, o in st.bb.items() if o > 0 and st.ab.get(k, 0) > 0 and k not in st.changed})
    nb, na = {n: set(v) for n, v in st.adj(st.bb).items()}, {n: set(v) for n, v in st.adj(st.ab).items()}
    for start in sorted(g, key=str):
        if start in seen:
            continue
        comp, q = {start}, [start]
        while q:
            x = q.pop()
            for y in g[x]:
                if y not in comp:
                    comp.add(y); q.append(y)
        seen |= comp
        edges = [tuple(k) for k in st.changed if set(k) <= comp]
        nv, ne = len(comp), len(edges)
        if ne == nv - 1:
            data.append({'kind': 'open-chain', 'centers': nv, 'atoms': [st.name(n) for n in comp]})
            lines.append('open-chain %d-center TS (%s)' % (nv, ', '.join(st.name(n) for n in sorted(comp, key=str))))
            continue
        if ne != nv or any(len(g[n]) != 2 for n in comp):
            data.append({'kind': 'polycyclic changing-bond network', 'centers': nv, 'changed_bonds': ne, 'atoms': [st.name(n) for n in comp]})
            lines.append('polycyclic changing-bond network: %d centers, %d changing bonds' % (nv, ne))
            continue
        ring = _order_cycle(comp, edges)
        N = len(ring)
        pos = {n: i for i, n in enumerate(ring)}
        bridges, fused, spiro = [], [], []
        for i in range(N):
            for j in range(i + 1, N):
                a, b = ring[i], ring[j]
                p = _path(exo, a, b, avoid=comp)
                if p is None:
                    continue
                d = min(j - i, N - (j - i))
                k = len(p) - 1
                if d == 1:
                    fused.append('%s–%s share a %d-membered ring' % (st.name(a), st.name(b), k + 1))
                elif k + d < BRIDGE_RING_MAX:
                    desc = sorted([d - 1, N - d - 1, k - 1], reverse=True)
                    bridges.append({'atoms': [st.name(a), st.name(b)], 'bridge_bonds': k, 'ring_size': k + d,
                                    'via': [st.name(x) for x in p[1:-1]], 'bicyclo': '[%d.%d.%d]' % tuple(desc)})
        for r in ring:
            outs = [y for y in exo.get(r, ()) if y not in comp]
            for i, x in enumerate(outs):
                for y in outs[i + 1:]:
                    p = _path(exo, x, y, avoid=comp | {r})
                    if p:
                        spiro.append('%s is in a pre-existing %d-membered ring' % (st.name(r), len(p) + 1))
        text = 'monocyclic %d-center TS [%s]' % (N, '-'.join(st.name(n) for n in ring))
        kind = 'monocyclic'
        if bridges:
            kind = 'bridged bicyclic' if len(bridges) == 1 else 'bridged polycyclic'
            text = '%s %d-center TS [%s]: %s' % (kind, N, '-'.join(st.name(n) for n in ring), '; '.join(
                'non-adjacent ring atoms %s–%s linked by %d exocyclic bond%s%s, closing a ring of %d atoms (bicyclo%s-like)' % (
                    b['atoms'][0], b['atoms'][1], b['bridge_bonds'], 's' if b['bridge_bonds'] > 1 else '',
                    ' via ' + ','.join(b['via']) if b['via'] else '', b['ring_size'], b['bicyclo']) for b in bridges))
        elif fused or spiro:
            kind = 'fused' if fused else 'spiro'
        if fused:
            text += '; fused: ' + '; '.join(fused)
        if spiro:
            text += '; spiro: ' + '; '.join(sorted(set(spiro)))
        if all(st.ab.get(_key(ring[i], ring[(i + 1) % N]), 0) > 0 for i in range(N)):
            text += '; the TS ring stays a %d-membered ring in the product' % N
        data.append({'kind': kind, 'centers': N, 'ring': [st.name(n) for n in ring], 'text': text,
                     'atoms': [st.name(n) for n in ring], 'atom_changes_partner': any(nb.get(n, set()) - na.get(n, set()) and na.get(n, set()) - nb.get(n, set()) for n in ring), 'bridges': bridges,
                     'fused': fused, 'spiro': sorted(set(spiro))})
        lines.append(text)
    return data, lines


def _ring_changes(st):
    rb, ra = _rings(st, st.bb), _rings(st, st.ab)
    formed = [r for r in ra if r not in rb]
    opened = [r for r in rb if r not in ra]
    def fmt(rs):
        return ', '.join('%d-membered [%s]' % (len(r), ','.join(st.name(n) for n in sorted(r, key=str))) for r in rs)
    parts = []
    if formed:
        parts.append('formed ' + fmt(formed))
        system = _ring_system([r for r in ra if any(r & f for f in formed)])
        if system:
            parts.append('product ring system with the new ring is %s' % system)
    if opened:
        parts.append('opened ' + fmt(opened))
    return {'formed': [len(r) for r in formed], 'opened': [len(r) for r in opened]}, ('rings: ' + '; '.join(parts) if parts else 'rings: none formed or opened')


def _bonds(st):
    rows, cnt = [], {'broken_sigma': 0, 'broken_pi': 0, 'formed_sigma': 0, 'formed_pi': 0}
    for k, (b, a) in sorted(st.changed.items(), key=lambda kv: sorted(map(str, kv[0]))):
        x, y = sorted(k, key=lambda n: (st.el[n] == 'H', str(n)))
        rows.append('%s-%s %d->%d' % (st.name(x), st.name(y), b, a))
        sb, sa, pb, pa = min(b, 1), min(a, 1), max(b - 1, 0), max(a - 1, 0)
        cnt['broken_sigma'] += max(0, sb - sa); cnt['formed_sigma'] += max(0, sa - sb)
        cnt['broken_pi'] += max(0, pb - pa); cnt['formed_pi'] += max(0, pa - pb)
    g = st.adj(st.bb)
    dist = []
    for k, (b, a) in st.changed.items():
        if b == 0:
            x, y = sorted(k, key=str)
            p = _path(g, x, y)
            dist.append('%s···%s %s' % (st.name(x), st.name(y), 'intermolecular' if p is None else '1,%d' % len(p)))
    text = 'bond changes: %s | broken %d sigma, %d pi; formed %d sigma, %d pi' % (
        '; '.join(rows), cnt['broken_sigma'], cnt['broken_pi'], cnt['formed_sigma'], cnt['formed_pi'])
    return {'changes': rows, **cnt, 'new_bond_distance': dist}, text, ('new-bond atoms before the step: ' + '; '.join(dist)) if dist else None


def _coordination(st, part):
    ub = st.adj(st.bb); ua = st.adj(st.ab); ut = st.adj({k: max(st.bb.get(k, 0), st.ab.get(k, 0)) for k in set(st.bb) | set(st.ab)})
    rows, flags, data = [], [], {}
    for n in sorted(part, key=lambda n: (st.el[n] == 'H', str(n))):
        p = st.ports.get(n, 0)
        b = len(ub.get(n, ())) + st.ib.get(n, 0) + p
        a = len(ua.get(n, ())) + st.ia.get(n, 0) + p
        t = len(ut.get(n, ())) + max(st.ib.get(n, 0), st.ia.get(n, 0)) + p
        data[st.name(n)] = {'before': b, 'ts': t, 'after': a}
        rows.append('%s %d/%d/%d' % (st.name(n), b, t, a))
        el = st.el[n]
        if el in TS_MAX and t > TS_MAX[el]:
            flags.append('%s has %d neighbours in the TS (usual max %d)' % (st.name(n), t, TS_MAX[el]))
        if el in MOL_MAX and a > MOL_MAX[el]:
            flags.append('%s has %d neighbours after the step (usual max %d)' % (st.name(n), a, MOL_MAX[el]))
    text = 'coordination before/TS/after (implicit H and chain continuations counted): ' + ', '.join(rows)
    text += ' | hypercoordination: ' + ('; '.join(flags) if flags else 'none')
    return {'atoms': data, 'flags': flags}, text


def _charges(st, part):
    rb, ra = sum(st.rad_b.values()), sum(st.rad_a.get(n, 0) for n in st.nodes)
    cb, ca = sum(abs(v) for v in st.chg_b.values()), sum(abs(st.chg_a.get(n, 0)) for n in st.nodes)
    atoms = []
    for n in sorted(st.nodes, key=str):
        if (st.rad_b.get(n, 0), st.chg_b.get(n, 0)) != (st.rad_a.get(n, 0), st.chg_a.get(n, 0)):
            atoms.append('%s rad %d->%d chg %+d->%+d' % (st.name(n), st.rad_b.get(n, 0), st.rad_a.get(n, 0), st.chg_b.get(n, 0), st.chg_a.get(n, 0)))
    mols = sorted({st.mol[n] for n in part if st.mol.get(n)})
    kind = 'intramolecular (1 molecule)' if len(mols) <= 1 else 'intermolecular (%d molecules: %s)' % (len(mols), ', '.join(mols))
    text = 'unpaired electrons %d -> %d (net %+d); sum |formal charge| %d -> %d (net %+d)%s; %s; molecules %d -> %d' % (
        rb, ra, ra - rb, cb, ca, ca - cb, (' [' + '; '.join(atoms) + ']') if atoms else '', kind, st.n_before, st.n_after)
    return {'radicals': [rb, ra], 'sum_abs_formal_charge': [cb, ca], 'participating_molecules': len(mols),
            'molecules': [st.n_before, st.n_after]}, text


def _context(st, part):
    g = st.adj(st.bb)
    rings = _rings(st, st.bb)
    def pi(n):
        return [y for y in g.get(n, ()) if st.bb.get(_key(n, y), 0) >= 2]
    rows = []
    for n in sorted(part, key=str):
        el = st.el[n]
        if el == 'H':
            continue
        f = []
        if st.rad_b.get(n):
            f.append('radical')
        if st.chg_b.get(n):
            f.append('charge %+d' % st.chg_b[n])
        own = pi(n)
        if own:
            f.append('pi bond to ' + ','.join(st.name(y) for y in own))
            if any(pi(y) for y in g.get(n, ()) if y not in own):
                f.append('conjugated')
        else:
            if any(st.el[y] == 'C' and any(st.el[z] == 'C' for z in pi(y)) for y in g.get(n, ())):
                f.append('allylic')
        if any(st.el[y] == 'C' and any(st.el[z] == 'O' for z in pi(y)) for y in g.get(n, ()) if y not in own):
            f.append('alpha to C=O')
        het = [st.name(y) for y in g.get(n, ()) if st.el[y] in HETERO]
        if el == 'C' and het:
            f.append('bears heteroatom ' + ','.join(het))
        sizes = sorted({len(r) for r in rings if n in r})
        if sizes:
            f.append('in %s-membered ring' % '/'.join(map(str, sizes)))
        rows.append('%s: %s' % (st.name(n), ', '.join(f) if f else 'saturated, no adjacent pi'))
    return 'context before the step: ' + '; '.join(rows)


def step_facts(before, after, atom_roles, rule=None):
    """dict(lines=[...], **structured facts). lines is what a model or reviewer reads."""
    st = _Step(before, after, atom_roles, rule)
    part = {n for k in st.changed for n in k}
    topo, topo_lines = _topology(st)
    rings, ring_line = _ring_changes(st)
    bonds, bond_line, dist_line = _bonds(st)
    coord, coord_line = _coordination(st, part)
    charge, charge_line = _charges(st, part)
    lines = ['TS: ' + ('; '.join(topo_lines) if topo_lines else 'no bond changes'), ring_line, bond_line]
    if dist_line:
        lines.append(dist_line)
    lines += [coord_line, charge_line, _context(st, part)]
    return {'lines': lines, 'ts': topo, 'rings': rings, 'bonds': bonds, 'coordination': coord, 'charges': charge}


def bridged_ts_problem(before, after, atom_roles, rule):
    """The rule-layer reason a step is not allowed when an atom on a bridged TS ring changes neighbours, else None."""
    for ts in step_facts(before, after, atom_roles, rule)['ts']:
        if ts['kind'].startswith('bridged') and ts['atom_changes_partner']:
            return ('The transition state is a %s. A TS ring is %s. An atom on this bridged ring changes neighbours '
                    '(breaks a bond to one atom and forms a bond to another), which the rules do not allow.' % (ts['text'], BRIDGE_DEFINITION))
    return None


def hypercoordinated_ts_problem(before, after, atom_roles, rule):
    """The reason a step is not allowed when an atom is flagged as exceeding TS_MAX in the TS and either the whole step
    breaks and forms unequal numbers of sigma bonds or the flagged atom's changing-bond component is not open-chain, else None."""
    facts = step_facts(before, after, atom_roles, rule)
    over = [flag.split(' has ')[0] for flag in facts['coordination']['flags'] if ' neighbours in the TS ' in flag]
    if not over:
        return None
    bonds = facts['bonds']
    if bonds['broken_sigma'] != bonds['formed_sigma']:
        return 'hypercoordinated %s in the TS while sigma bonds broken (%d) %s formed (%d)' % (
            ', '.join(over), bonds['broken_sigma'], chr(0x2260), bonds['formed_sigma'])
    cyclic = [atom for atom in over if any(atom in ts['atoms'] and ts['kind'] != 'open-chain' for ts in facts['ts'])]
    if cyclic:
        return 'hypercoordinated %s in a cyclic TS' % ', '.join(cyclic)
    return None


def receipt_facts(session, outcome):
    """The lines for an accepted or waiting check_steps outcome, or None when they cannot be read."""
    try:
        from disk_backend.src.rule_object import find_rule
        rule_id = outcome.get('rule_id')
        rule = find_rule(rule_id)
        if rule is None:
            from .pool_step import _added_rule
            rule = _added_rule(session, rule_id)
        return step_facts(outcome.get('before'), outcome.get('after'), outcome.get('atom_roles'), rule)['lines']
    except Exception:
        return None
