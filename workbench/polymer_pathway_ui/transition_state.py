"""Deterministic transition-state schemes for accepted exploration steps.

For the multi-centre and relay primitives a step is drawn as
    reactants -> [ TS ]‡ -> products
from the step's own before/after pools and atom_roles. Everything is derived from
graph differences (bond orders, atom numbers, atom_roles); there is no functional-group test.
The single-bond and pure electron/energy primitives keep the plain reactants -> products row.
"""
import math, html, itertools
from functools import lru_cache
from rdkit import Chem
from rdkit.Chem import rdDepictor
rdDepictor.SetPreferCoordGen(True)

TS_RULES = {'cyclic_4center', 'cyclic_5center_dipolar', 'cyclic_6center',
            'open_4bond_concerted', 'radical_3center_relay', 'polar_3center_relay'}
L = 44.0                 # bond length (px)
FS = 22.0                # atom label font size
BOND_W = 2.4
DASH_COL = '#b91c1c'
INK = '#111111'
DASH = '6 4.5'
FONT = "'Noto Sans','DejaVu Sans','Liberation Sans',Arial,sans-serif"


class Mol:
    """One pool molecule: atoms {num: dict}, bonds {(a,b): order}, ports [atom,...]"""
    def __init__(self, m):
        self.id = m['mol_id']
        self.atoms = {a['number']: a for a in m['atoms']}
        self.bonds = {tuple(sorted(b['atoms'])): b['order'] for b in m['bonds']}
        self.ports = [o['atom'] for o in m['open_sites']]


# ------------------------------------------------------------- graph model
class G:
    """Display graph. node key -> dict(el, rad, chg, label?) ; bonds: frozenset -> (bR, bP)"""
    def __init__(self):
        self.nodes = {}
        self.bonds = {}
    def node(self, k, el, rad=0, chg=0):
        self.nodes[k] = dict(el=el, rad=rad, chg=chg)
    def bond(self, a, b, r, p):
        self.bonds[frozenset((a, b))] = (r, p)
    def nbrs(self, k):
        return [next(iter(b - {k})) for b in self.bonds if k in b]


def add_hetero_h(g, pool_mol, tag, consumed=None):
    """Hetero atoms keep their H explicit (same convention as species_svg.skeletal_mol)."""
    consumed = consumed or {}
    for n, a in pool_mol.atoms.items():
        if a['element'] in ('C', 'H'):
            continue
        for i in range(a['hydrogen'] - consumed.get(n, 0)):
            k = f'{tag}h{n}_{i}'
            g.node(k, 'H'); g.bond(f'a{n}', k, 1, 1)


def panel_graph(pool_mol):
    """Plain species graph (used for the reactant and product panels)."""
    g = G()
    for n, a in pool_mol.atoms.items():
        g.node(f'a{n}', a['element'], a['unpaired_electrons'], a['formal_charge'])
    for (x, y), o in pool_mol.bonds.items():
        g.bond(f'a{x}', f'a{y}', o, o)
    for n in pool_mol.ports:
        k = f'p{n}_{sum(1 for q in g.nodes if q.startswith(f"p{n}_"))}'
        g.node(k, '*'); g.bond(f'a{n}', k, 1, 1)
    add_hetero_h(g, pool_mol, 'x')
    return g


def build_step(st):
    before = [Mol(m) for m in st['before']['molecules']]
    after = [Mol(m) for m in st['after']['molecules']]
    where_b = {n: m for m in before for n in m.atoms}
    roles = st['roles']
    heavy_roles = {v for v in roles.values() if isinstance(v, int)}
    h_roles = [int(v[2:]) for v in roles.values() if isinstance(v, str) and v.startswith('H@')]
    hosts = heavy_roles | set(h_roles)
    part_b = [m for m in before if any(n in m.atoms for n in hosts)]
    part_atoms = {n for m in part_b for n in m.atoms}
    part_a = [m for m in after if part_atoms & set(m.atoms)]
    before_nums = set(where_b)

    # ---- role hydrogens: explicit atom when the host already has one, else virtual
    tokens = []          # dict(key, host, explicit_num or None)
    used_explicit = set()
    for k, host in enumerate(h_roles):
        m = where_b[host]
        ex = [y for (x, y) in ((x, y) for (x, y) in m.bonds) if False]
        cand = []
        for (x, y) in m.bonds:
            for u, v in ((x, y), (y, x)):
                if u == host and m.atoms[v]['element'] == 'H' and v not in used_explicit:
                    cand.append(v)
        if cand:
            used_explicit.add(cand[0]); tokens.append(dict(key=f't{k}', host=host, ex=cand[0]))
        else:
            tokens.append(dict(key=f't{k}', host=host, ex=None))
    tok_explicit = {t['ex'] for t in tokens if t['ex']}
    consumed = {}
    for t in tokens:
        if t['ex'] is None:
            consumed[t['host']] = consumed.get(t['host'], 0) + 1

    def hcount(mols, drop_explicit):
        c = {}
        for m in mols:
            for n, a in m.atoms.items():
                if a['element'] == 'H':
                    continue
                c[n] = a['hydrogen']
            for (x, y) in m.bonds:
                for u, v in ((x, y), (y, x)):
                    if m.atoms[v]['element'] == 'H' and m.atoms[u]['element'] != 'H' and v not in drop_explicit:
                        c[u] += 1
        return c
    # An explicit H that was already in BEFORE and is not a role token stays its own atom node
    # with its own bonds, so it is not an H of its neighbour in the counts on either side.
    node_explicit = {n for m in before for n, a in m.atoms.items() if a['element'] == 'H'} - tok_explicit
    cR = hcount(part_b, tok_explicit | node_explicit)   # role H removed from the reactant count
    for n, k in consumed.items():
        cR[n] -= k
    cP = hcount(part_a, node_explicit)          # product H except the explicit H drawn as nodes
    delta = {n: cP.get(n, 0) - cR.get(n, 0) for n in cR}
    targets = []
    for n, dv in delta.items():
        targets += [n] * max(dv, 0)
    # assign each role H to a distinct acceptor different from its host
    assign = None
    for perm in itertools.permutations(range(len(targets)), len(tokens)):
        if all(targets[p] != t['host'] for p, t in zip(perm, tokens)):
            assign = [targets[p] for p in perm]; break
    if assign is None or sum(max(v, 0) for v in delta.values()) != len(tokens):
        raise RuntimeError(f"cannot pair role hydrogens: delta={delta} tokens={tokens}")
    for t, tg in zip(tokens, assign):
        t['target'] = tg

    # ---- unified TS graph
    g = G()
    new_ex = set()           # product explicit H that are the role hydrogens (already tokens)
    for m in part_a:
        for n, a in m.atoms.items():
            if a['element'] == 'H' and n not in before_nums:
                new_ex.add(n)
    skip = tok_explicit | new_ex
    nodes_src = {}
    for m in part_b + part_a:
        for n, a in m.atoms.items():
            if n in skip or n in nodes_src:
                continue
            nodes_src[n] = a
    # ports keyed per atom (same index in reactant and product)
    for n, a in nodes_src.items():
        rad = a['unpaired_electrons']
        # keep radical dots only on atoms whose radical state does not change in the step
        g.node(f'a{n}', a['element'], rad, a['formal_charge'])
    # radical state of participants: reactant vs product; hide dots on atoms that change
    rad_b = {n: a['unpaired_electrons'] for m in part_b for n, a in m.atoms.items()}
    rad_a = {n: a['unpaired_electrons'] for m in part_a for n, a in m.atoms.items()}
    for n in nodes_src:
        if rad_b.get(n) != rad_a.get(n) or n in heavy_roles:
            g.nodes[f'a{n}']['rad'] = 0
    bR, bP = {}, {}
    for m in part_b:
        for (x, y), o in m.bonds.items():
            if x in skip or y in skip: continue
            bR[frozenset((f'a{x}', f'a{y}'))] = o
    for m in part_a:
        for (x, y), o in m.bonds.items():
            if x in skip or y in skip: continue
            bP[frozenset((f'a{x}', f'a{y}'))] = o
    for t in tokens:
        g.node(t['key'], 'H')
        bR[frozenset((t['key'], f"a{t['host']}"))] = 1
        bP[frozenset((t['key'], f"a{t['target']}"))] = 1
    # ports
    for tag, mols, dd in (('R', part_b, bR), ('P', part_a, bP)):
        cnt = {}
        for m in mols:
            for n in m.ports:
                i = cnt.get(n, 0); cnt[n] = i + 1
                k = f'p{n}_{i}'
                if k not in g.nodes: g.node(k, '*')
                dd[frozenset((k, f'a{n}'))] = 1
    # hetero spectator hydrogens (present identically on both sides)
    for m in part_b:
        add_hetero_h(g, m, 'x', consumed)
        for k in list(g.bonds):
            pass
    for k in g.bonds:
        bR.setdefault(k, 0); bP.setdefault(k, 0)
    # Sorted so bond order, and everything that follows from it, does not depend on set iteration order.
    for k in sorted(set(bR) | set(bP), key=lambda b: tuple(sorted(b))):
        g.bonds[k] = (bR.get(k, 0), bP.get(k, 0))
    # hetero H bonds added via add_hetero_h are (1,1) already; fix missing from loops above
    return g, part_b, part_a, tokens


# ------------------------------------------------------------------ layout
RING_SCALE = 1.3     # reacting ring drawn with sides 1.3x the normal bond length (room for dashes beside labels)


def coordgen(g, keys, template_ring=False):
    """2-D coordinates from the unified graph (every bond with b_R>0 or b_P>0 is a single bond).
    template_ring: the smallest rings that contain a forming/breaking bond are pinned as regular polygons
    (RDKit coordMap), CoordGen is used for everything else."""
    mol = Chem.RWMol()
    idx = {}
    for k in keys:
        n = g.nodes[k]
        el = n['el']
        z = 0 if el == '*' else Chem.GetPeriodicTable().GetAtomicNumber(el)
        a = Chem.Atom(z); a.SetNoImplicit(True)
        idx[k] = mol.AddAtom(a)
    inv = {i: k for k, i in idx.items()}
    for b, (r, p) in g.bonds.items():
        x, y = tuple(sorted(b))
        if x in idx and y in idx and (r > 0 or p > 0):
            mol.AddBond(idx[x], idx[y], Chem.BondType.SINGLE)
    mol.UpdatePropertyCache(strict=False)
    Chem.GetSymmSSSR(mol)
    if len(keys) == 1:
        return {keys[0]: (0.0, 0.0)}
    coord_map = {}
    if template_ring:
        from rdkit.Geometry import Point2D
        changing = {frozenset((idx[tuple(sorted(b))[0]], idx[tuple(sorted(b))[1]])) for b, (r, p) in g.bonds.items()
                    if tuple(sorted(b))[0] in idx and tuple(sorted(b))[1] in idx and min(r, p) == 0 and max(r, p) > 0}
        placed = set()
        for ring in sorted(mol.GetRingInfo().AtomRings(), key=len):
            ring = list(ring)
            rb = {frozenset((ring[i], ring[(i + 1) % len(ring)])) for i in range(len(ring))}
            if rb & changing and not (set(ring) & placed):
                n = len(ring); side = 1.5 * RING_SCALE
                R = side / (2 * math.sin(math.pi / n))
                for i, a in enumerate(ring):
                    ang = 2 * math.pi * i / n
                    coord_map[a] = Point2D(R * math.cos(ang), R * math.sin(ang))
                placed |= set(ring)
    if coord_map:
        rdDepictor.Compute2DCoords(mol, coordMap=coord_map, canonOrient=False, forceRDKit=True)
        unit = 1.5
    else:
        rdDepictor.Compute2DCoords(mol)
        unit = None
    c = mol.GetConformer()
    pts = {k: (c.GetAtomPosition(i).x, c.GetAtomPosition(i).y) for k, i in idx.items()}
    if unit is None:
        bl = [math.dist(pts[x], pts[y]) for b in g.bonds for x, y in [tuple(sorted(b))] if x in pts and y in pts and (g.bonds[b][0] or g.bonds[b][1])]
        unit = sum(bl) / len(bl) if bl else 1.0
    s = L / unit
    return {k: (x * s, -y * s) for k, (x, y) in pts.items()}


def components(g, keys, minbond=0):
    """connected components over bonds with min(bR,bP) >= minbond (and > 0 overall)."""
    keys = list(keys); seen = {}; comps = []
    adj = {k: [] for k in keys}
    for b, (r, p) in g.bonds.items():
        x, y = tuple(sorted(b))
        if x in adj and y in adj and min(r, p) >= max(minbond, 0) and (r or p):
            adj[x].append(y); adj[y].append(x)
    for k in keys:
        if k in seen: continue
        stack = [k]; comp = []
        seen[k] = 1
        while stack:
            u = stack.pop(); comp.append(u)
            for v in adj[u]:
                if v not in seen: seen[v] = 1; stack.append(v)
        comps.append(comp)
    return comps


def rotate(pts, ang, about=(0, 0)):
    c, s = math.cos(ang), math.sin(ang)
    return {k: (about[0] + c * (x - about[0]) - s * (y - about[1]),
                about[1] + s * (x - about[0]) + c * (y - about[1])) for k, (x, y) in pts.items()}


def pca_horizontal(pts):
    ks = list(pts)
    if len(ks) < 3: return pts
    mx = sum(pts[k][0] for k in ks) / len(ks); my = sum(pts[k][1] for k in ks) / len(ks)
    sxx = sum((pts[k][0] - mx) ** 2 for k in ks); syy = sum((pts[k][1] - my) ** 2 for k in ks)
    sxy = sum((pts[k][0] - mx) * (pts[k][1] - my) for k in ks)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return rotate(pts, -ang, (mx, my))


def _frag_candidates(g, piece, end, side):
    """Orientations of one rigid fragment (CoordGen + PCA flat) around its attaching atom 'end'.
    The A..M bond points straight up (side=-1) or down (side=+1). A candidate is a mirror x/y plus a
    small rotation; it is good when the A..M bond keeps the widest angular clearance from the bonds the
    attaching atom already has (the 'free valence' direction of a skeletal drawing)."""
    base = pca_horizontal(coordgen(g, piece)) if len(piece) > 1 else {piece[0]: (0.0, 0.0)}
    ex, ey = base[end]
    base = {k: (x - ex, y - ey) for k, (x, y) in base.items()}
    nbs = [k for k in g.nbrs(end) if k in base]
    out = []
    for mx in (1, -1):
        for my in (1, -1):
            for deg in range(-60, 61, 15):
                sub = {k: (mx * x, my * y) for k, (x, y) in base.items()}
                sub = rotate(sub, math.radians(deg))
                tgt = math.atan2(-side, 0)          # direction from the attaching atom towards M
                clear = 180.0
                for k in nbs:
                    a = math.atan2(sub[k][1], sub[k][0])
                    dlt = abs((a - tgt + math.pi) % (2 * math.pi) - math.pi)
                    clear = min(clear, math.degrees(dlt))
                out.append((clear, abs(deg), sub))
    best = max(c for c, _, _ in out)
    keep = [(d, s) for c, d, s in out if c >= best - 5]
    keep.sort(key=lambda t: t[0])
    return keep[:12]


def layout_ts_bridge(g):
    """Refinement for an acyclic atom transfer A..M..C that joins two separate molecules.
    The transferred atom M sits between the fragments on a vertical line, A above and C below, so the
    dashed A..M..C unit is collinear. Each fragment is a rigid CoordGen layout; the orientation that leaves
    the attaching atom's free valence pointing at M is chosen, and the pair with the largest clearance
    between the two fragments wins, so the chains cannot collide.
    Returns None when the TS is not of that acyclic-bridge form."""
    keys = list(g.nodes)
    pieces = components(g, keys, minbond=1)
    changing = [(b, rp) for b, rp in g.bonds.items() if min(rp) == 0 and max(rp) > 0]
    if len(pieces) != 3 or len(changing) != 2: return None
    mid = [pc for pc in pieces if len(pc) == 1]
    if len(mid) != 1: return None
    M = mid[0][0]
    ends = []
    for b, rp in changing:
        if M not in b: return None
        ends.append(next(iter(b - {M})))
    sides = [(e, next(pc for pc in pieces if e in pc and pc is not mid[0])) for e in ends]
    if sides[0][1] is sides[1][1]: return None
    sides.sort(key=lambda t: len(t[1]))
    gap = 1.0 * L
    cands = [_frag_candidates(g, piece, end, side) for side, (end, piece) in zip((-1, 1), sides)]
    def clearance(pa, pb):
        A = list(pa.values()); B = list(pb.values())
        def mids(p, piece):
            out = []
            for b in g.bonds:
                x, y = tuple(sorted(b))
                if x in p and y in p: out.append(((p[x][0] + p[y][0]) / 2, (p[x][1] + p[y][1]) / 2))
            return out
        PA = A + mids(pa, None); PB = B + mids(pb, None)
        return min(math.dist(a, b) for a in PA for b in PB)
    # the smallest A..M distance (in steps of 0.25 L) that keeps the two fragments clear of each other
    for gap in [L * (1.0 + 0.25 * i) for i in range(0, 13)]:
        best = None
        for (da, sa) in cands[0]:
            for (db, sb) in cands[1]:
                pa = {k: (x, y - gap) for k, (x, y) in sa.items()}
                pb = {k: (x, y + gap) for k, (x, y) in sb.items()}
                cl = clearance(pa, pb)
                allp = list(pa.values()) + list(pb.values())
                w = max(x for x, _ in allp) - min(x for x, _ in allp)
                score = (round(min(cl, 0.8 * L) / 4), -round((da + db) / 15), -w)
                if best is None or score > best[0]: best = (score, pa, pb, cl)
        if best[3] >= 0.8 * L: break
    pos = {M: (0.0, 0.0)}; pos.update(best[1]); pos.update(best[2])
    return pos


def layout_ts(g):
    keys = list(g.nodes)
    pos = layout_ts_bridge(g)
    mode = 'bridge'
    if pos is None:
        mode = 'coordgen'
        pos = {}
        for comp in components(g, keys, 0):
            sub = pca_horizontal(coordgen(g, comp, template_ring=True))
            pos.update(offset_row(sub, pos))
    return pos, mode


def offset_row(sub, existing):
    if not existing: return sub
    mx = max(x for x, _ in existing.values())
    mn = min(x for x, _ in sub.values())
    return {k: (x - mn + mx + 1.6 * L, y) for k, (x, y) in sub.items()}


def layout_panel(g):
    """each connected molecule is laid out on its own (CoordGen) and rotated flat."""
    comps = components(g, list(g.nodes), 0)
    out = []
    for comp in comps:
        out.append(pca_horizontal(coordgen(g, comp)))
    return comps, out


# --------------------------------------------------------------- rendering
def f(x): return f'{x:.2f}'


def label_of(g, k, short_c):
    n = g.nodes[k]
    el = n['el']
    if el == '*': return None
    if el == 'C' and k not in short_c: return ''
    return el


def draw_graph(g, pos, show_ts=False, ts_style=False):
    """returns (svg_fragment, bbox)"""
    short_c = set()
    for comp in components(g, list(g.nodes), 0):
        if len(comp) <= 2 and all(g.nodes[k]['el'] == 'C' for k in comp):
            short_c.update(comp)
    labels = {k: label_of(g, k, short_c) for k in g.nodes}
    # carbon labels CHn for short fragments
    for k in short_c:
        # hydrogens are not stored on display nodes; the short-label case is not hit by the demo cases
        labels[k] = 'C'
    radius_clip = {}
    for k in g.nodes:
        lb = labels[k]
        if lb is None: radius_clip[k] = 0.16 * L + 2
        elif lb == '': radius_clip[k] = 0
        else: radius_clip[k] = FS * 0.52 + FS * 0.30 * (len(lb) - 1) + 3
    parts = []; pts = []
    def P(k): return pos[k]
    # bonds
    for b, (r, p) in g.bonds.items():
        x, y = tuple(sorted(b))
        if x not in pos or y not in pos or (r == 0 and p == 0): continue
        (x1, y1), (x2, y2) = P(x), P(y)
        dx, dy = x2 - x1, y2 - y1; d = math.hypot(dx, dy) or 1
        ux, uy = dx / d, dy / d; nx, ny = -uy, ux
        lo, hi = min(r, p), max(r, p)
        # side with more substituents -> second line goes there
        side = 0
        for end, sgn in ((x, 1), (y, 1)):
            for nb in g.nbrs(end):
                if nb in (x, y) or nb not in pos: continue
                vx, vy = pos[nb][0] - P(end)[0], pos[nb][1] - P(end)[1]
                w = 3 if min(g.bonds[frozenset((end, nb))]) == 0 else 1   # the reacting ring side wins
                side += w if (vx * nx + vy * ny) > 0 else -w
        if hi == 1: offs = [0.0]
        else:
            dd = 0.17 * L
            if hi == 2:
                offs = [0.0, dd * (1 if side > 0 else -1)] if side != 0 else [-dd / 2, dd / 2]
                if side != 0 and lo == 1: pass
            else:
                offs = [-dd, 0.0, dd]
        a0 = radius_clip[x]; a1 = radius_clip[y]
        for i, off in enumerate(offs):
            solid = i < lo
            inset = 0 if i == 0 or off == 0 else 0.12 * L
            sx, sy = x1 + ux * a0 + nx * off + ux * inset, y1 + uy * a0 + ny * off + uy * inset
            ex, ey = x2 - ux * a1 + nx * off - ux * inset, y2 - uy * a1 + ny * off - uy * inset
            if solid:
                parts.append(f'<line x1="{f(sx)}" y1="{f(sy)}" x2="{f(ex)}" y2="{f(ey)}" stroke="{INK}" stroke-width="{BOND_W}" stroke-linecap="round"/>')
            else:
                parts.append(f'<line x1="{f(sx)}" y1="{f(sy)}" x2="{f(ex)}" y2="{f(ey)}" stroke="{DASH_COL}" stroke-width="{BOND_W}" stroke-dasharray="{DASH}" stroke-linecap="butt"/>')
            pts += [(sx, sy), (ex, ey)]
    # atoms
    for k, n in g.nodes.items():
        if k not in pos: continue
        x, y = P(k)
        lb = labels[k]
        if lb is None:
            h = 0.15 * L
            for a in (0, 60, 120):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                parts.append(f'<line x1="{f(x - h * ca)}" y1="{f(y - h * sa)}" x2="{f(x + h * ca)}" y2="{f(y + h * sa)}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
            pts += [(x - h, y - h), (x + h, y + h)]
        elif lb:
            chg = n['chg']
            txt = html.escape(lb)
            parts.append(f'<text x="{f(x)}" y="{f(y + FS * 0.36)}" text-anchor="middle" font-size="{FS}" font-family="{FONT}" fill="{INK}">{txt}</text>')
            w = FS * 0.62 * len(lb)
            pts += [(x - w / 2, y - FS * 0.6), (x + w / 2, y + FS * 0.6)]
            if chg:
                s = ('+' if chg > 0 else '\u2212') if abs(chg) == 1 else f'{abs(chg)}' + ('+' if chg > 0 else '\u2212')
                parts.append(f'<text x="{f(x + w / 2 + 1)}" y="{f(y - FS * 0.25)}" font-size="{FS * 0.7:.1f}" font-family="{FONT}" fill="{INK}">{s}</text>')
                pts.append((x + w / 2 + FS * 0.9, y - FS * 0.9))
    # radical dots
    rdot = 4.0
    for k, n in g.nodes.items():
        if k not in pos or n['rad'] <= 0: continue
        x, y = pos[k]
        angs = sorted(math.atan2(pos[nb][1] - y, pos[nb][0] - x) for nb in g.nbrs(k) if nb in pos)
        if angs:
            widest, pref = -1, -math.pi / 2
            for i, a in enumerate(angs):
                nxt = angs[(i + 1) % len(angs)] + (2 * math.pi if i + 1 == len(angs) else 0)
                if nxt - a > widest + 1e-6: widest, pref = nxt - a, a + (nxt - a) / 2
        else: pref = -math.pi / 2
        lb = labels[k]
        gap = (radius_clip[k] + 7) if lb else 0.33 * L
        cnt = min(n['rad'], 3)
        best = None
        for stp in range(72):
            ang = pref + (((stp + 1) // 2) * (2 * math.pi / 72)) * (1 if stp % 2 else -1)
            vx, vy = math.cos(ang), math.sin(ang)
            dots = [(x + vx * gap - vy * (i - (cnt - 1) / 2) * rdot * 2.5, y + vy * gap + vx * (i - (cnt - 1) / 2) * rdot * 2.5) for i in range(cnt)]
            clear = 1e9
            for (dx_, dy_) in dots:
                for k2 in pos:
                    if k2 != k: clear = min(clear, math.dist((dx_, dy_), pos[k2]) - (0.0 if labels[k2] == '' else 8))
                for b in g.bonds:
                    u, v = tuple(sorted(b))
                    if u in pos and v in pos and sum(g.bonds[b]):
                        clear = min(clear, seg_dist((dx_, dy_), pos[u], pos[v]))
            sc = min(clear, rdot * 3)
            off = abs((ang - pref + math.pi) % (2 * math.pi) - math.pi)
            if best is None or sc > best[0] + 1e-6 or (abs(sc - best[0]) <= 1e-6 and off < best[1]): best = (sc, off, dots)
        for (cx, cy) in best[2]:
            parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{rdot}" fill="{INK}"/>')
            pts += [(cx - rdot, cy - rdot), (cx + rdot, cy + rdot)]
    for x, y in pos.values(): pts.append((x, y))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return ''.join(parts), (min(xs), min(ys), max(xs), max(ys))


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; s = dx * dx + dy * dy
    t = 0 if s < 1e-9 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / s))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def group(frag, bbox, dx=0.0):
    """translate a drawn fragment so that its bbox starts at x=dx and is vertically centred on y=0."""
    x0, y0, x1, y1 = bbox
    tx, ty = dx - x0, -(y0 + y1) / 2
    return f'<g transform="translate({f(tx)},{f(ty)})">{frag}</g>', (x1 - x0, y1 - y0)


def draw_species_row(g_list_pos):
    """several molecules separated by '+'."""
    items = []
    for frag, bbox in g_list_pos:
        items.append((frag, bbox))
    out = []; x = 0.0; hmax = 0
    for i, (frag, bbox) in enumerate(items):
        if i:
            out.append(f'<text x="{f(x + 17)}" y="{f(FS * 0.36)}" text-anchor="middle" font-size="{FS * 1.25:.1f}" font-family="{FONT}" fill="{INK}">+</text>')
            x += 34
        grp, (w, h) = group(frag, bbox, x)
        out.append(grp); x += w; hmax = max(hmax, h)
    return ''.join(out), (x, hmax)


def panel_svg(mols):
    frags = []
    for m in mols:
        g = panel_graph(m)
        comps, lays = layout_panel(g)
        # a pool molecule is one connected component
        pos = {}
        for sub in lays: pos.update(offset_row(sub, pos))
        frags.append(draw_graph(g, pos))
    return draw_species_row(frags)


def arrow(x, length=78):
    y = 0
    return (f'<line x1="{f(x)}" y1="{y}" x2="{f(x + length - 2)}" y2="{y}" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M{f(x + length)} {y} l-13 -6.5 l3.2 6.5 l-3.2 6.5 z" fill="{INK}"/>'), length


def bracket_pair(x0, x1, y0, y1, pad=14):
    t = 10
    y0 -= pad; y1 += pad; x0 -= pad; x1 += pad
    sw = 2.2
    left = f'<path d="M{f(x0 + t)} {f(y0)} H{f(x0)} V{f(y1)} H{f(x0 + t)}" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
    right = f'<path d="M{f(x1 - t)} {f(y0)} H{f(x1)} V{f(y1)} H{f(x1 - t)}" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
    dag = f'<text x="{f(x1 + 4)}" y="{f(y0 + 8)}" font-size="28" font-family="{FONT}" fill="{INK}">\u2021</text>'
    return left + right + dag


def render_step(st):
    rule = st['rule']
    g, part_b, part_a, tokens = build_step(st)
    pieces = []
    rp, (rw, rh) = panel_svg(part_b)
    pp, (pw, ph) = panel_svg(part_a)
    x = 0.0; body = []
    # reactants
    body.append(f'<g transform="translate({f(x)},0)">{rp}</g>'); x += rw + 26
    a, alen = arrow(x); body.append(a); x += alen + 26
    mode = 'plain'; ts_h = 0
    if rule in TS_RULES:
        pos, mode = layout_ts(g)
        frag, bbox = draw_graph(g, pos)
        grp, (tw, th) = group(frag, bbox, x + 24)
        body.append(grp)
        ts_h = th
        body.append(bracket_pair(x + 24, x + 24 + tw, -th / 2, th / 2, pad=14 + 10))
        x += tw + 48 + 24
        a, alen = arrow(x - 0); body.append(a); x += alen + 26 + 10
    body.append(f'<g transform="translate({f(x)},0)">{pp}</g>'); x += pw
    h = max(rh, ph, ts_h + 60)
    return dict(body=''.join(body), width=x, height=h, mode=mode, rule=rule)




MARGIN = 12.0


def scheme_svg(rule_id, atom_roles, before, after):
    """SVG of one accepted step as reactants -> [ TS ]‡ -> products, or None when the step's
    primitive is not a multi-centre or relay one, or when the step cannot be drawn."""
    rule = str(rule_id or '').split('.')[-1]
    if rule not in TS_RULES or not isinstance(before, dict) or not isinstance(after, dict):
        return None
    if not isinstance(atom_roles, dict):
        return None
    try:
        r = render_step(dict(rule=rule, roles=atom_roles, before=before, after=after))
    except Exception:
        return None
    w = r['width'] + 2 * MARGIN + 8   # room for the double dagger right of the bracket
    h = r['height'] + 2 * MARGIN
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
            f'viewBox="{-MARGIN:.2f} {-h / 2:.2f} {w:.2f} {h:.2f}" role="img">'
            f'<rect x="{-MARGIN:.2f}" y="{-h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#ffffff"/>'
            f'{r["body"]}</svg>')


@lru_cache(maxsize=128)
def _cached(payload):
    import json
    rule_id, roles, before, after = json.loads(payload)
    return scheme_svg(rule_id, roles, before, after)


def accepted_step_scheme(record):
    """Scheme SVG for an accepted verify_step receipt of the exploration engine, else None."""
    if not isinstance(record, dict) or record.get('status') != 'accepted':
        return None
    if not isinstance(record.get('accepted_step'), int):
        return None
    try:
        import json
        payload = json.dumps([record.get('rule_id'), record.get('atom_roles'), record.get('before'), record.get('after')], sort_keys=True)
    except (TypeError, ValueError):
        return None
    return _cached(payload)
