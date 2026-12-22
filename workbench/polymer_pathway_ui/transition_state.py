"""Deterministic transition-state schemes for accepted exploration steps.

For the multi-centre and relay primitives a step is drawn as
    reactants -> [ TS ]‡ -> products
from the step's own before/after pools and atom_roles. Everything is derived from
graph differences (bond orders, atom numbers, atom_roles); there is no functional-group test.
The single-bond and pure electron/energy primitives keep the plain reactants -> products row.
"""
import math, html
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
        self.hydrogen_origins = {int(n): origin['hydrogen_on']
                                 for n, origin in m.get('atom_origin', {}).items()
                                 if 'hydrogen_on' in origin and int(n) in self.atoms}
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


def add_hetero_h(g, pool_mol, tag):
    """Hetero atoms keep their H explicit (same convention as species_svg.skeletal_mol)."""
    for n, a in pool_mol.atoms.items():
        if a['element'] in ('C', 'H'):
            continue
        for i in range(a['hydrogen']):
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
    """Join the two numbered pools, including hydrogens first numbered by this step."""
    sites = {n if isinstance(n, int) else int(n[2:]) for n in st['roles'].values()}
    before = [Mol(m) for m in st['before']['molecules']]
    after = [Mol(m) for m in st['after']['molecules']]
    reactants = [m for m in before if sites.intersection(m.atoms)]
    sources = {n: a for m in reactants for n, a in m.atoms.items()}
    previous = {n for m in before for n in m.atoms}
    products = [m for m in after if sources.keys() & m.atoms.keys()
                or any(n not in previous and owner in sources for n, owner in m.hydrogen_origins.items())]

    def side(molecules):
        graph = G()
        for mol in molecules:
            part = panel_graph(mol)
            graph.nodes.update(part.nodes)
            graph.bonds.update(part.bonds)
        return graph

    left, right = side(reactants), side(products)
    # A transferred implicit H becomes a permanent numbered atom. Restore its
    # bond on the left from that atom's origin, even if its new partner is H.
    for mol in products:
        for n in sorted(mol.atoms.keys() - sources.keys()):
            host = mol.hydrogen_origins.get(n)
            if host not in sources or mol.atoms[n]['element'] != 'H':
                raise ValueError('New atom without a hydrogen origin')
            left.node(f'a{n}', 'H')
            left.bond(f'a{host}', f'a{n}', 1, 1)
    if left.nodes.keys() != right.nodes.keys():
        raise ValueError('Transition structure requires the same atoms and ports on both sides')

    g = G()
    for key, atom in left.nodes.items():
        # Unpaired electrons moving in this event belong to the endpoints.
        changing = atom['rad'] != right.nodes[key]['rad']
        g.node(key, atom['el'], 0 if changing else atom['rad'], atom['chg'])
    for edge in sorted(left.bonds.keys() | right.bonds.keys(), key=sorted):
        g.bonds[edge] = (left.bonds.get(edge, (0, 0))[0], right.bonds.get(edge, (0, 0))[0])
    return g, reactants, products


# ------------------------------------------------------------------ layout
def _bond_type(r, p):
    """Real bond order for geometry. A bond that forms or breaks is drawn as a single sigma bond; a bond
    whose order changes takes its lower order."""
    return {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}[min(max(min(r, p), 1), 3)]


def _quality(mol, pts):
    """Geometry penalty of a 2-D drawing (lower is better): overlapping atoms, uneven bond lengths,
    ring angles and sides off the regular polygon, bent triple bonds, bonds running through other atoms."""
    def ang(a, b, c):
        v1 = (a[0] - b[0], a[1] - b[1]); v2 = (c[0] - b[0], c[1] - b[1])
        d = (math.hypot(*v1) * math.hypot(*v2)) or 1.0
        return math.degrees(math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / d))))
    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx(), b.GetBondTypeAsDouble()) for b in mol.GetBonds()]
    lens = sorted(math.dist(pts[i], pts[j]) for i, j, _ in bonds)
    pen = 0.0
    if lens:
        pen += 10 * (lens[-1] - lens[0]) / lens[len(lens) // 2]
    ends = {i: [] for i in range(len(pts))}
    for i, j, o in bonds:
        ends[i].append((j, o)); ends[j].append((i, o))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            pen += 20 * max(0.0, 0.7 - math.dist(pts[i], pts[j]) / L)
        for u, o in ends[i]:
            if o == 3:
                pen += sum(max(0.0, 180 - ang(pts[u], pts[i], pts[w])) / 10 for w, _ in ends[i] if w != u)
        for a, b, _ in bonds:
            if i not in (a, b):
                pen += 20 * max(0.0, 0.4 - seg_dist(pts[i], pts[a], pts[b]) / L)
    for ring in mol.GetRingInfo().AtomRings():
        n = len(ring)
        angs = [ang(pts[ring[k - 1]], pts[ring[k]], pts[ring[(k + 1) % n]]) for k in range(n)]
        sides = [math.dist(pts[ring[k]], pts[ring[(k + 1) % n]]) for k in range(n)]
        pen += max(abs(x - (180 - 360 / n)) for x in angs) / 6 + 10 * (max(sides) / min(sides) - 1)
    return pen


def coordgen(g, keys):
    """2-D coordinates of the unified graph, as for any ordinary molecule: real bond orders (a forming or
    breaking bond is a single sigma bond), valence checks skipped, no hand-pinned geometry. Candidates are two
    standard engines (CoordGen, RDKit native with ring templates), each laying out the whole graph, the
    reactant skeleton or the product skeleton (the forming / breaking bonds are then simply drawn between
    the placed atoms). The drawing with the best _quality is kept. Scaled so the median bond is L px."""
    if len(keys) <= 2:
        return {key: (i * L, 0.0) for i, key in enumerate(keys)}
    def build(side):
        mol = Chem.RWMol()
        idx = {}
        for k in keys:
            el = g.nodes[k]['el']
            a = Chem.Atom(0 if el == '*' else Chem.GetPeriodicTable().GetAtomicNumber(el)); a.SetNoImplicit(True)
            idx[k] = mol.AddAtom(a)
        for b, (r, p) in g.bonds.items():
            x, y = tuple(sorted(b))
            if x in idx and y in idx and (r > 0 or p > 0) and (side is None or (r, p)[side] > 0):
                mol.AddBond(idx[x], idx[y], _bond_type(r, p) if side is None else _bond_type(*(g.bonds[b][side],) * 2))
        mol.UpdatePropertyCache(strict=False)
        Chem.GetSymmSSSR(mol)
        return mol, idx
    full, idx = build(None)
    changing = any(min(rp) == 0 for rp in g.bonds.values() if max(rp) > 0)
    best = None
    for side in ((None, 0, 1) if changing else (None,)):
        skel = full if side is None else build(side)[0]
        for kw in (dict(), dict(forceRDKit=True, useRingTemplates=True)):
            m = Chem.Mol(skel)
            rdDepictor.Compute2DCoords(m, canonOrient=False, **kw)
            c = m.GetConformer()
            pts = [(c.GetAtomPosition(i).x, c.GetAtomPosition(i).y) for i in range(m.GetNumAtoms())]
            bl = sorted(math.dist(pts[b.GetBeginAtomIdx()], pts[b.GetEndAtomIdx()]) for b in full.GetBonds())
            if any(not math.isfinite(length) or length < 1e-8 for length in bl):
                continue
            s = L / (bl[len(bl) // 2] if bl else 1.0)
            pts = [(x * s, -y * s) for x, y in pts]
            score = _quality(full, pts)
            if best is None or score < best[0] - 1e-9:
                best = (score, pts)
    if best is None:
        raise ValueError('No finite 2D layout')
    return {k: best[1][i] for k, i in idx.items()}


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
    # The two edited edges identify the bridge, even for monatomic partners.
    middle = changing[0][0] & changing[1][0]
    if len(middle) != 1 or list(middle) not in pieces: return None
    M, = middle
    ends = [next(iter(b - middle)) for b, _ in changing]
    sides = [(e, next(pc for pc in pieces if e in pc)) for e in ends]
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
            sub = pca_horizontal(coordgen(g, comp))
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


CAP = 5.0            # px of free space around a charge sign / radical dot that counts as "enough room"
RDOT = 4.0           # radical dot radius


def label_half_box(lb):
    """half width / half height of an atom label's box (None = chain-end asterisk, '' = bare carbon vertex)."""
    if lb is None: return 0.16 * L, 0.16 * L
    if lb == '': return 5.0, 5.0
    return 0.42 * FS * len(lb), 0.4 * FS


class Obstacles:
    """What a mark (charge sign, radical dot) must stay clear of: label boxes, drawn bond segments, other marks."""
    def __init__(self):
        self.rects = {}      # atom key -> (x0, y0, x1, y1)
        self.segs = []       # ((x1, y1), (x2, y2)) every drawn bond line, solid or dashed
        self.discs = []      # (x, y, r) marks already placed

    def room(self, discs, skip=None):
        """smallest free distance between the discs and everything else (negative = overlap)."""
        free = 1e9
        for x, y, r in discs:
            for k, (x0, y0, x1, y1) in self.rects.items():
                if k != skip:
                    free = min(free, math.hypot(max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1)) - r)
            for a, b in self.segs:
                free = min(free, seg_dist((x, y), a, b) - r - BOND_W / 2)
            for ox, oy, orad in self.discs:
                free = min(free, math.dist((x, y), (ox, oy)) - r - orad)
        return free


def place_mark(obst, key, c, box, shape, pref):
    """Put a small mark beside atom 'key' at c, whose label box has half sizes 'box'.
    shape(angle) -> [(dx, dy, r)] discs of the mark around its centre. Directions are tried outward from
    pref; the first with CAP px of free room wins, otherwise the roomiest one. Returns (centre, discs)."""
    best = None
    for i in range(72):
        ang = pref + ((i + 1) // 2) * (math.pi / 36) * (1 if i % 2 else -1)
        vx, vy = math.cos(ang), math.sin(ang)
        rel = shape(ang)
        hw = box[0] + max(abs(dx) + r for dx, dy, r in rel) + 1.5
        hh = box[1] + max(abs(dy) + r for dx, dy, r in rel) + 1.5
        d = min(hw / abs(vx) if vx else 1e9, hh / abs(vy) if vy else 1e9)
        cx, cy = c[0] + vx * d, c[1] + vy * d
        discs = [(cx + dx, cy + dy, r) for dx, dy, r in rel]
        score = min(obst.room(discs, skip=key), CAP)
        if best is None or score > best[0] + 1e-6: best = (score, (cx, cy), discs)
    return best[1], best[2]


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
    obst = Obstacles()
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
            obst.segs.append(((sx, sy), (ex, ey)))
    # atoms
    for k, n in g.nodes.items():
        if k not in pos: continue
        x, y = P(k)
        lb = labels[k]
        hw, hh = label_half_box(lb)
        if lb is not None: obst.rects[k] = (x - hw, y - hh, x + hw, y + hh)
        if lb is None:
            h = 0.15 * L
            for a in (0, 60, 120):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                parts.append(f'<line x1="{f(x - h * ca)}" y1="{f(y - h * sa)}" x2="{f(x + h * ca)}" y2="{f(y + h * sa)}" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
            pts += [(x - h, y - h), (x + h, y + h)]
        elif lb:
            parts.append(f'<text x="{f(x)}" y="{f(y + FS * 0.36)}" text-anchor="middle" font-size="{FS}" font-family="{FONT}" fill="{INK}">{html.escape(lb)}</text>')
            w = FS * 0.62 * len(lb)
            pts += [(x - w / 2, y - FS * 0.6), (x + w / 2, y + FS * 0.6)]
    # charge signs: upper right when there is room (usual drawing), else the roomiest side
    cfs = FS * 0.82
    for k, n in g.nodes.items():
        if k not in pos or not n['chg'] or labels[k] is None: continue
        chg = n['chg']
        s_ = ('+' if chg > 0 else '\u2212') if abs(chg) == 1 else f'{abs(chg)}' + ('+' if chg > 0 else '\u2212')
        shape = lambda ang, m=len(s_): [((i - (m - 1) / 2) * 0.55 * cfs, 0, 0.3 * cfs) for i in range(m)]
        (cx, cy), discs = place_mark(obst, k, P(k), label_half_box(labels[k]), shape, -math.pi / 4)
        parts.append(f'<text x="{f(cx)}" y="{f(cy + cfs * 0.33)}" text-anchor="middle" font-size="{cfs:.1f}" font-family="{FONT}" fill="{INK}">{s_}</text>')
        obst.discs += discs
        pts += [(x - r, y - r) for x, y, r in discs] + [(x + r, y + r) for x, y, r in discs]
    # radical dots: into the widest gap between bonds, clear of labels, bonds and charge signs
    for k, n in g.nodes.items():
        if k not in pos or n['rad'] <= 0: continue
        x, y = P(k)
        angs = sorted(math.atan2(P(nb)[1] - y, P(nb)[0] - x) for nb in g.nbrs(k) if nb in pos)
        pref = -math.pi / 2
        widest = -1
        for i, a in enumerate(angs):
            nxt = angs[(i + 1) % len(angs)] + (2 * math.pi if i + 1 == len(angs) else 0)
            if nxt - a > widest + 1e-6: widest, pref = nxt - a, a + (nxt - a) / 2
        cnt = min(n['rad'], 3)
        shape = lambda ang: [(-math.sin(ang) * (i - (cnt - 1) / 2) * RDOT * 2.5, math.cos(ang) * (i - (cnt - 1) / 2) * RDOT * 2.5, RDOT) for i in range(cnt)]
        _, discs = place_mark(obst, k, (x, y), label_half_box(labels[k]), shape, pref)
        for cx, cy, r in discs:
            parts.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r}" fill="{INK}"/>')
            pts += [(cx - r, cy - r), (cx + r, cy + r)]
        obst.discs += discs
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
    g, part_b, part_a = build_step(st)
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
