"""Small cached RDKit renderings of the exact species returned in tool receipts."""
from collections import Counter
from functools import lru_cache
from math import hypot
import re
from types import SimpleNamespace


def mol_svg_drawer(width, height, **kwargs):
    from rdkit.Chem.Draw import rdMolDraw2D
    return rdMolDraw2D.MolDraw2DSVG(width, height, **kwargs)


def short_carbon_labels(mol):
    """IUPAC GR-2.1.2: a two-carbon component must not be a stray line."""
    from rdkit import Chem
    labelled=set()
    for component in Chem.GetMolFrags(mol):
        if len(component)<=2 and all(mol.GetAtomWithIdx(i).GetAtomicNum()==6 for i in component):
            labelled.update(component)
    return labelled


def prepare_draw_options(drawer):
    """Readable radicals and continuation marks, not RDKit's attachment glyphs."""
    opt = drawer.drawOptions()
    # The native radical mark is about 1.5px and disappears at figure scale.
    # A continuation port is a dashed or cut mark, not a wavy attachment bond.
    if hasattr(opt, 'includeRadicals'):
        opt.includeRadicals = False
    if hasattr(opt, 'dummiesAreAttachments'):
        opt.dummiesAreAttachments = False
    return opt


_TEXT_TAG = re.compile(r"<text\b([^>]*)>([^<]*)</text>")
_CHARGE_TEXT = re.compile(r"^(?:\d+)?[+\-]$")
_FONT_SIZE = re.compile(r"font-size:\s*([0-9.]+)px")
_FILL = re.compile(r"fill:#[0-9A-Fa-f]{3,8}")


def _minus_bar(node, colour, letter_size):
    """A font minus stays a hairline. Draw a bar as heavy as the plus sign."""
    small = node['size']
    cx = node['x'] + small * 0.34
    cy = node['y'] - small * 0.34
    half = max(letter_size, small) * 0.36
    # Match the plus, which has the weight of a full letter. A 2px stroke
    # shrinks back to a hairline once the figure is scaled into a step panel.
    stroke = max(3.6, letter_size * 0.28)
    return (f'<path class="formal-charge" d="M{cx-half:.2f} {cy:.2f} H{cx+half:.2f}" '
            f'fill="none" stroke="{colour}" stroke-width="{stroke:.2f}" stroke-linecap="round"/>')


def emphasize_formal_charges(svg):
    """Make formal-charge signs readable. Letters, counts and isotopes stay put.

    RDKit draws ``+`` and ``-`` as superscript text at about three-fifths of
    the atom font, and ``annotationFontScale`` does not apply to them. The
    plus is raised to the atom-letter size, in bold and in its own colour.
    The minus is redrawn as a bar of that same weight, because a bold font
    minus is still a hairline. A multi-charge count on that raised baseline
    is enlarged with the sign. Hydrogen counts and isotope digits sit on
    another baseline, or further along the label, and are left alone.
    """
    nodes = []
    for match in _TEXT_TAG.finditer(svg):
        attrs, body = match.group(1), match.group(2)
        size = _FONT_SIZE.search(attrs)
        x = re.search(r"\bx=['\"]([0-9.]+)['\"]", attrs)
        y = re.search(r"\by=['\"]([0-9.]+)['\"]", attrs)
        kind = re.search(r"\bclass=['\"]([^'\"]+)['\"]", attrs)
        nodes.append({
            'span': match.span(), 'attrs': attrs, 'body': body, 'text': body.strip(),
            'size': float(size.group(1)) if size else None,
            'x': float(x.group(1)) if x else None,
            'y': float(y.group(1)) if y else None,
            'cls': kind.group(1) if kind else '',
        })
    letter = {}
    for node in nodes:
        if node['size'] and not _CHARGE_TEXT.fullmatch(node['text']) and not node['text'].isdigit():
            letter[node['cls']] = max(letter.get(node['cls'], 0.), node['size'])
    chosen = {}
    for node in nodes:
        if node['x'] is None or node['y'] is None or node['size'] is None:
            continue
        if not _CHARGE_TEXT.fullmatch(node['text']):
            continue
        colour = '#C62828' if node['text'].endswith('+') else '#1565C0'
        chosen[id(node)] = colour
        if node['text'][0] in '+-':
            limit = max(8., 0.7 * (letter.get(node['cls']) or node['size']))
            cursor = node['x']
            digits = [other for other in nodes
                      if other['cls'] == node['cls'] and other['text'].isdigit()
                      and other['x'] is not None and other['y'] is not None
                      and other['x'] < node['x'] and abs(other['y'] - node['y']) <= 0.8]
            for other in sorted(digits, key=lambda item: item['x'], reverse=True):
                if cursor - other['x'] > limit:
                    break
                chosen[id(other)] = colour
                cursor = other['x']
    if not chosen:
        return svg
    parts, last = [], 0
    for node in nodes:
        parts.append(svg[last:node['span'][0]])
        colour = chosen.get(id(node))
        if not colour:
            parts.append(svg[node['span'][0]:node['span'][1]])
            last = node['span'][1]
            continue
        target = max(node['size'], letter.get(node['cls'], node['size']))
        attrs = _FONT_SIZE.sub(f"font-size:{target:.0f}px", node['attrs'], count=1)
        attrs = attrs.replace('font-weight:normal', 'font-weight:700')
        if 'font-weight' not in attrs:
            attrs += ';font-weight:700'
        attrs = _FILL.sub(f"fill:{colour}", attrs, count=1)
        if node['text'] == '-':
            attrs = attrs.replace('fill-opacity:1', 'fill-opacity:0')
            parts.append(_minus_bar(node, colour, letter.get(node['cls'], node['size'])))
        parts.append(f"<text{attrs}>{node['body']}</text>")
        last = node['span'][1]
    parts.append(svg[last:])
    return ''.join(parts)


def _segment_distance(px, py, ax, ay, bx, by):
    dx, dy = bx-ax, by-ay
    span = dx*dx+dy*dy
    t = 0.0 if span < 1e-9 else max(0.0, min(1.0, ((px-ax)*dx+(py-ay)*dy)/span))
    return hypot(px-(ax+t*dx), py-(ay+t*dy))


def _radical_dot_positions(origin, count, radius, gap, segments, atoms, taken, own_bonds):
    """Dots beside the atom, in the clearest direction away from every bond.

    Candidate directions go round the atom. Each is scored by how far its dots
    stay from every drawn bond, every other atom and dots already placed.
    Among equally clear directions the middle of the widest gap between this
    atom's own bonds wins. Depiction only.
    """
    from math import atan2, cos, pi, sin
    angles = sorted(atan2(y-origin.y, x-origin.x) for x, y in own_bonds)
    if angles:
        widest, preferred = -1.0, -pi/2
        for i, angle in enumerate(angles):
            following = angles[(i+1) % len(angles)] + (2*pi if i+1 == len(angles) else 0)
            if following-angle > widest+1e-6:
                widest, preferred = following-angle, angle+(following-angle)/2
    else:
        preferred = -pi/2
    shown = min(count, 3)
    best = None
    for step in range(72):
        angle = preferred+(((step+1)//2)*(2*pi/72))*(1 if step % 2 else -1)
        vx, vy = cos(angle), sin(angle)
        dots = []
        for index in range(shown):
            shift = (index-(shown-1)/2)*(radius*2.4)
            dots.append((origin.x+vx*gap-vy*shift, origin.y+vy*gap+vx*shift))
        clear = min([_segment_distance(x, y, *seg) for x, y in dots for seg in segments] +
                    [hypot(x-ax, y-ay) for x, y in dots for ax, ay in atoms] +
                    [hypot(x-tx, y-ty)-radius for x, y in dots for tx, ty in taken] + [1e9])
        # Clearance beyond about two dot radii is all the same to a reader.
        score = min(clear, radius*2.2)
        off = abs((angle-preferred+pi) % (2*pi)-pi)
        if best is None or score > best[0]+1e-6 or (abs(score-best[0]) <= 1e-6 and off < best[1]):
            best = (score, off, dots)
    return best[2]


def _figure_metrics(mol, drawer):
    """Median bond length and the unpaired-electron dot radius for this figure."""
    coords = [drawer.GetDrawCoords(i) for i in range(mol.GetNumAtoms())]
    lengths = []
    for bond in mol.GetBonds():
        a, b = coords[bond.GetBeginAtomIdx()], coords[bond.GetEndAtomIdx()]
        length = hypot(a.x-b.x, a.y-b.y)
        if length > 1:
            lengths.append(length)
    scale = sorted(lengths)[len(lengths)//2] if lengths else 28
    radius = max(4.6, min(6.2, scale * 0.18))
    return coords, scale, radius


def mark_unpaired_electrons(svg, mol, drawer):
    """Draw one filled dot per unpaired electron, beside its atom and off every bond."""
    coords, scale, radius = _figure_metrics(mol, drawer)
    segments = [(coords[b.GetBeginAtomIdx()].x, coords[b.GetBeginAtomIdx()].y,
                 coords[b.GetEndAtomIdx()].x, coords[b.GetEndAtomIdx()].y) for b in mol.GetBonds()]
    dots, points = [], []
    for atom in mol.GetAtoms():
        count = atom.GetNumRadicalElectrons()
        if count <= 0:
            continue
        origin = coords[atom.GetIdx()]
        own = [(coords[other.GetIdx()].x, coords[other.GetIdx()].y) for other in atom.GetNeighbors()]
        others = [(point.x, point.y) for i, point in enumerate(coords) if i != atom.GetIdx()]
        gap = max(radius+9, scale*0.48)
        for cx, cy in _radical_dot_positions(origin, count, radius, gap, segments, others, points, own):
            dots.append(f'<circle class="radical-dot" cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="#111111"><title>unpaired electron</title></circle>')
            points.append((cx, cy))
    if not dots:
        return svg, []
    return svg.replace('</svg>', ''.join(dots)+'</svg>'), points


_PATH_TAG = re.compile(r"<path\b([^>]*)/>", re.S)
_TEXT_TAG_STAR = re.compile(r"<text\b([^>]*)>\s*\*\s*</text>")
_CLASS_ATTR = re.compile(r"""\bclass=(['"])(.*?)\1""")
_D_ATTR = re.compile(r"""\bd=(['"])(.*?)\1""", re.S)
_NUM = re.compile(r"[-+]?(?:\d+\.\d+|\d+\.|\.\d+|\d+)(?:[eE][-+]?\d+)?")
# A browser sans-serif asterisk. Measured on the ink, not the em box:
# about 0.47em wide and 0.40em tall, centred 0.23em right of the text
# origin and 0.53em above the baseline.
_STAR_INK_WIDTH = 0.47
_STAR_INK_ABOVE = 0.53
_STAR_INK_RIGHT = 0.23


def _path_points(d):
    nums = [float(value) for value in _NUM.findall(d)]
    if len(nums) < 2 or len(nums) % 2:
        return None
    return list(zip(nums[0::2], nums[1::2]))


def _write_points(d, points):
    """Replace coordinate numbers and leave commands, commas and spaces."""
    matches = list(_NUM.finditer(d))
    if len(matches) != len(points)*2:
        return None
    pieces, last = [], 0
    for index, match in enumerate(matches):
        x, y = points[index//2]
        pieces.append(d[last:match.start()])
        pieces.append(f'{(x if index % 2 == 0 else y):.2f}')
        last = match.end()
    pieces.append(d[last:])
    return ''.join(pieces)


def _bbox(points):
    xs = [x for x, _ in points]
    ys = [y for _, y in points]
    return min(xs), min(ys), max(xs), max(ys)


def _pull_bond_end(points, cx, cy, clearance):
    """Stop the bond at the edge of the enlarged asterisk, along the bond."""
    if len(points) < 2:
        return points
    ends = []
    if hypot(points[0][0]-cx, points[0][1]-cy) < clearance-0.05:
        ends.append(0)
    if hypot(points[-1][0]-cx, points[-1][1]-cy) < clearance-0.05:
        ends.append(len(points)-1)
    if not ends:
        return points
    index = min(ends, key=lambda i: hypot(points[i][0]-cx, points[i][1]-cy))
    neighbor = points[1] if index == 0 else points[index-1]
    ax, ay = points[index]
    bx, by = neighbor
    dx, dy = bx-ax, by-ay
    span = hypot(dx, dy)
    if span < 1e-6:
        return points
    # Smallest step from the near end toward the other end that reaches the clearance.
    fx, fy = ax-cx, ay-cy
    disc = (2*(fx*dx+fy*dy))**2 - 4*(dx*dx+dy*dy)*(fx*fx+fy*fy-clearance*clearance)
    if disc < 0:
        return points
    root = disc**0.5
    denom = 2*(dx*dx+dy*dy)
    steps = [(-2*(fx*dx+fy*dy)-root)/denom, (-2*(fx*dx+fy*dy)+root)/denom]
    steps = [step for step in steps if 0 < step < 1]
    if not steps:
        return points
    step = min(steps)
    # Keep a visible stub when the bond itself is shorter than the mark.
    step = min(step, max(0.0, (span-4.0)/span))
    if step <= 0:
        return points
    moved = list(points)
    moved[index] = (ax+step*dx, ay+step*dy)
    return moved


def enlarge_dummy_asterisks(svg, mol, drawer):
    """Draw each chain-end asterisk about as large as the radical dot.

    RDKit's dummy glyph is a few pixels across. The unpaired-electron dot
    drawn beside an atom is roughly twice that. Scale the asterisk in place,
    in its own colour, and stop the attached bond at the new edge. A blanked
    continuation mark is not an asterisk and is left alone. Depiction only.
    """
    _, _, radius = _figure_metrics(mol, drawer)
    target = 2*radius
    clearance = target/2 + max(1.2, radius*0.22)
    stars = {}
    for index, atom in enumerate(mol.GetAtoms()):
        if atom.GetAtomicNum() != 0:
            continue
        stars[index] = None
    if not stars:
        return svg, []
    edits, extra = [], []

    def add_star(index, cx, cy, size):
        if size <= 0 or size >= target*0.92:
            return False
        stars[index] = (cx, cy)
        half = target/2
        extra.extend(((cx-half, cy-half), (cx+half, cy+half)))
        return True

    for match in _PATH_TAG.finditer(svg):
        attrs = match.group(1)
        kind = _CLASS_ATTR.search(attrs)
        drawn = _D_ATTR.search(attrs)
        if not kind or not drawn:
            continue
        tokens = kind.group(2).split()
        atom_tokens = [token for token in tokens if token.startswith('atom-')]
        bond = any(token.startswith('bond-') for token in tokens)
        if bond or len(atom_tokens) != 1:
            continue
        index = int(atom_tokens[0].split('-', 1)[1])
        if index not in stars:
            continue
        points = _path_points(drawn.group(2))
        if not points:
            continue
        x0, y0, x1, y1 = _bbox(points)
        size = max(x1-x0, y1-y0)
        cx, cy = (x0+x1)/2, (y0+y1)/2
        if not add_star(index, cx, cy, size):
            continue
        scale = target/size
        moved = [(cx+(x-cx)*scale, cy+(y-cy)*scale) for x, y in points]
        rewritten = _write_points(drawn.group(2), moved)
        if rewritten is None:
            continue
        edits.append((match.start(1)+drawn.start(2), match.start(1)+drawn.end(2), rewritten))

    for match in _TEXT_TAG_STAR.finditer(svg):
        attrs = match.group(1)
        kind = _CLASS_ATTR.search(attrs)
        if not kind:
            continue
        tokens = kind.group(2).split()
        if len(tokens) != 1 or not tokens[0].startswith('atom-'):
            continue
        index = int(tokens[0].split('-', 1)[1])
        if index not in stars or stars[index] is not None:
            continue
        x = re.search(r"""\bx=(['"])([0-9.]+)\1""", attrs)
        y = re.search(r"""\by=(['"])([0-9.]+)\1""", attrs)
        size = _FONT_SIZE.search(attrs)
        if not x or not y or not size:
            continue
        font = float(size.group(1))
        cx = float(x.group(2))+_STAR_INK_RIGHT*font
        cy = float(y.group(2))-_STAR_INK_ABOVE*font
        ink = max(_STAR_INK_WIDTH*font, 0.40*font)
        if not add_star(index, cx, cy, ink):
            continue
        scale = target/ink
        edits.append((match.start(), match.end(),
                      f'<g transform="translate({cx:.2f} {cy:.2f}) scale({scale:.3f}) translate({-cx:.2f} {-cy:.2f})">{match.group(0)}</g>'))

    placed = {index: centre for index, centre in stars.items() if centre}
    if placed:
        for match in _PATH_TAG.finditer(svg):
            attrs = match.group(1)
            kind = _CLASS_ATTR.search(attrs)
            drawn = _D_ATTR.search(attrs)
            if not kind or not drawn:
                continue
            tokens = kind.group(2).split()
            if not any(token.startswith('bond-') for token in tokens):
                continue
            touched = [int(token.split('-', 1)[1]) for token in tokens
                       if token.startswith('atom-') and int(token.split('-', 1)[1]) in placed]
            if len(touched) != 1:
                continue
            points = _path_points(drawn.group(2))
            if not points:
                continue
            cx, cy = placed[touched[0]]
            moved = _pull_bond_end(points, cx, cy, clearance)
            if moved == points:
                continue
            rewritten = _write_points(drawn.group(2), moved)
            if rewritten is None:
                continue
            edits.append((match.start(1)+drawn.start(2), match.start(1)+drawn.end(2), rewritten))

    if not edits:
        return svg, extra
    parts, last = [], 0
    for start, end, text in sorted(edits, key=lambda item: item[0]):
        if start < last:
            continue
        parts.append(svg[last:start])
        parts.append(text)
        last = end
    parts.append(svg[last:])
    return ''.join(parts), extra


def apply_short_carbon_labels(mol, drawer):
    opt = drawer.drawOptions()
    required = short_carbon_labels(mol)
    if len(required)>=2:
        opt.fixedBondLength=max(48,opt.fixedBondLength)
    for i in required:
        atom=mol.GetAtomWithIdx(i)
        if i in opt.atomLabels or atom.GetIsotope() or atom.GetFormalCharge() or atom.GetNumRadicalElectrons():
            continue  # Explicit map text or RDKit's native isotope/charge/radical glyphs.
        h=atom.GetTotalNumHs(includeNeighbors=False)
        opt.atomLabels[i]='C'+('H'+(f'<sub>{h}</sub>' if h>1 else '') if h else '')


def skeletal_mol(mol, show_h_maps=()):
    """Prepare a display-only copy: hide only ordinary carbon-bound H."""
    from rdkit import Chem
    mol = Chem.Mol(mol)
    mol.UpdatePropertyCache(strict=False)
    selected = set(show_h_maps)
    used = {a.GetIsotope() for a in mol.GetAtoms()}
    marker = next(i for i in range(65535, 0, -1) if i not in used)
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() != 1 or atom.GetIsotope():
            continue
        neighbors = list(atom.GetNeighbors())
        if (atom.GetAtomMapNum() in selected or atom.GetFormalCharge()
                or atom.GetNumRadicalElectrons() or len(neighbors) != 1
                or neighbors[0].GetAtomicNum() != 6):
            # Mark only the private display copy so RDKit removes ordinary H
            # using its stereo-aware bookkeeping, not a raw atom deletion.
            atom.SetIsotope(marker)
    params = Chem.RemoveHsParameters()
    params.removeMapped = True
    params.removeIsotopes = False
    params.removeDefiningBondStereo = False
    params.removeWithWedgedBond = False
    params.removeNonimplicit = True
    mol = Chem.RemoveHs(mol, params, sanitize=False)
    for atom in mol.GetAtoms():
        if atom.GetIsotope() == marker:
            atom.SetIsotope(0)
    mol.UpdatePropertyCache(strict=False)
    hetero = [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() not in (0, 1, 6)
              and a.GetTotalNumHs(includeNeighbors=False)]
    if hetero:
        mol = Chem.AddHs(mol, onlyOnAtoms=hetero)
    return mol


def _flattened_double_bond_centers(mol, points):
    """Reject alignment pins that flatten an acyclic trigonal carbon.

    A pinned product can retain the reactant's coordinates after bond-order
    changes. A straight single/double junction then reads like a cumulene.
    This is a depiction criterion, not a constraint on molecular geometry.
    """
    score = 0
    for atom in mol.GetAtoms():
        if (atom.GetAtomicNum() != 6 or atom.GetDegree() != 3 or atom.IsInRing()
                or sorted(b.GetBondTypeAsDouble() for b in atom.GetBonds()) != [1., 1., 2.]):
            continue
        x, y = points[atom.GetIdx()]
        rays = [(points[a.GetIdx()][0]-x, points[a.GetIdx()][1]-y) for a in atom.GetNeighbors()]
        for i, (ax, ay) in enumerate(rays):
            for bx, by in rays[:i]:
                lengths = hypot(ax, ay) * hypot(bx, by)
                # Degenerate, narrower than ~75°, or wider than ~158°.
                if lengths < 1e-8 or not -.927 <= (ax*bx + ay*by)/lengths <= .259:
                    score += 1
    return score


def _layout_score(mol, points, expose_maps=False):
    """Lower is clearer. Scores crossings before overlaps/short edges."""
    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in mol.GetBonds()]
    def cross(a, b, c):
        return ((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    crossings = 0
    for k,(i,j) in enumerate(bonds):
        a,b = points[i],points[j]
        for p,q in bonds[:k]:
            if i in (p,q) or j in (p,q):continue
            c,d = points[p],points[q]
            if cross(a,b,c)*cross(a,b,d) < -1e-7 and cross(c,d,a)*cross(c,d,b) < -1e-7:
                crossings += 1
    overlap = 0.
    linked = {frozenset(b) for b in bonds}
    atoms = list(mol.GetAtoms())
    labelled = [a.GetAtomicNum()!=6 or a.GetFormalCharge()!=0
                or a.GetNumRadicalElectrons()!=0 or a.GetIsotope()!=0
                or (expose_maps and a.GetAtomMapNum()!=0) for a in atoms]
    for i,(ax,ay) in enumerate(points):
        for j in range(i):
            if frozenset((i,j)) in linked:continue
            x,y = points[j]
            threshold = .64 + .24*(labelled[i]+labelled[j])
            overlap += max(0., threshold-hypot(ax-x,ay-y))**2
        # Penalize bonds running through unrelated labels or skeletal vertices.
        for j,k in bonds:
            if i in (j,k):continue
            x,y = points[j]
            dx,dy = points[k][0]-x,points[k][1]-y
            length2 = dx*dx+dy*dy
            if length2 < 1e-8:continue
            t = ((ax-x)*dx+(ay-y)*dy)/length2
            if 0 < t < 1:
                threshold = .48 if labelled[i] else .24
                overlap += max(0., threshold-hypot(ax-x-dx*t,ay-y-dy*t))**2
    distortion = sum((hypot(points[i][0]-points[j][0], points[i][1]-points[j][1])-1.5)**2
                     for i,j in bonds)
    return crossings, overlap, distortion


def depict_coordinates(mol, anchors=None, expose_maps=False):
    """Try a few reproducible RDKit layouts, then align without reflection."""
    from math import atan2, cos, sin
    from rdkit.Chem import rdDepictor
    from rdkit.Geometry import Point2D
    anchors = anchors or {}
    common = {a.GetIdx():anchors[a.GetAtomMapNum()] for a in mol.GetAtoms()
              if a.GetAtomicNum()>1 and a.GetAtomMapNum() in anchors}

    def align(points):
        if not common:return points,0.
        n = len(common)
        x0,y0 = [sum(points[i][j] for i in common)/n for j in range(2)]
        x1,y1 = [sum(v[j] for v in common.values())/n for j in range(2)]
        dot = cross = 0.
        for i,(a,b) in common.items():
            x,y=points[i][0]-x0,points[i][1]-y0
            a,b=a-x1,b-y1
            dot += x*a+y*b
            cross += x*b-y*a
        angle = atan2(cross,dot)
        c,s = cos(angle),sin(angle)
        moved=[(x1+c*(x-x0)-s*(y-y0), y1+s*(x-x0)+c*(y-y0)) for x,y in points]
        drift=sum((moved[i][0]-a)**2+(moved[i][1]-b)**2 for i,(a,b) in common.items())/n
        return moved,drift

    n = mol.GetNumAtoms()
    rdDepictor.Compute2DCoords(mol, canonOrient=True, forceRDKit=True)
    def coords():
        conf=mol.GetConformer()
        return [(p.x,p.y) for p in (conf.GetAtomPosition(i) for i in range(n))]
    base=coords()
    if n<=1 or n>160:
        best,_=align(base)
    else:
        def candidate(points):
            points,drift=align(points)
            crossings,overlap,distortion=_layout_score(mol,points,expose_maps)
            flat=_flattened_double_bond_centers(mol,points)
            return (flat, crossings, round(overlap+2*distortion,5), round(drift,5)),points
        best_score,best=candidate(base)
        options=[]
        if n >= 5:
            options.append(dict(nFlipsPerSample=3,nSample=24,sampleSeed=17,permuteDeg4Nodes=True))
        if any(b.IsInRing() for b in mol.GetBonds()):
            options.append(dict(useRingTemplates=True))
        if 2 <= len(common) < n:
            options.append(dict(coordMap={i:Point2D(*xy) for i,xy in common.items()}))
        for kwargs in options:
            try:
                rdDepictor.Compute2DCoords(mol, canonOrient='coordMap' not in kwargs,
                                           forceRDKit=True, **kwargs)
                score,points=candidate(coords())
                if score<best_score:best_score,best=score,points
            except (RuntimeError, ValueError, TypeError):
                continue
    conf=mol.GetConformer()
    for i,(x,y) in enumerate(best):conf.SetAtomPosition(i,(x,y,0.))


def decorate_boundaries(svg, mol, drawer, kinds, stroke_width=1.5):
    """Draw port or explicitly declared cap continuations on a display-only SVG."""
    marks, endpoints = [], []
    for index, kind in kinds.items():
        atom = mol.GetAtomWithIdx(index)
        if kind not in ('finite', 'infinite'):
            continue
        if atom.GetAtomicNum() == 0:
            if atom.GetDegree() != 1:
                continue
            anchor = next(iter(atom.GetNeighbors()))
        else:
            neighbors = [a for a in atom.GetNeighbors() if a.GetAtomicNum() > 1]
            if kind != 'finite' or atom.GetAtomicNum() <= 1 or len(neighbors) != 1:
                continue
            anchor = neighbors[0]
        a, b = drawer.GetDrawCoords(anchor.GetIdx()), drawer.GetDrawCoords(index)
        dx, dy = b.x-a.x, b.y-a.y
        length = hypot(dx, dy)
        if length < 1e-6:
            continue
        dx, dy = dx/length, dy/length
        if atom.GetAtomicNum() == 0:
            bond = mol.GetBondBetweenAtoms(index,anchor.GetIdx()).GetIdx()
            pattern = r"""<path\b(?=[^>]*class=['"][^'"]*\bbond-""" + str(bond) + r"""\b)[^>]*?/>"""
            svg = re.sub(pattern, '', svg, flags=re.S)
        else:
            # Leave the real cap visible; clear a small margin for heteroatom labels.
            margin = 9 if atom.GetAtomicNum() != 6 else 0
            a = SimpleNamespace(x=b.x+dx*margin, y=b.y+dy*margin)
        if kind == 'finite':
            span = min(length, 17)
            def at(along, cross=0):
                return f'{a.x+dx*along-dy*cross:.2f} {a.y+dy*along+dx*cross:.2f}'
            # Use a solid lead and a transverse // cut, never a dashed bond.
            points = f'M{at(0)} L{at(span-3)}'
            for pos in (span-5, span):
                points += f' M{at(pos-2,-3.5)} L{at(pos+2,3.5)}'
            style, dash, title = 'cut', '', 'Omitted finite chain segment'
        else:
            span = length+8
            points = f'M{a.x:.2f} {a.y:.2f} L{a.x+dx*span:.2f} {a.y+dy*span:.2f}'
            style, dash, title = 'dashed', ' stroke-dasharray="4 3"', 'Infinite repeat continuation'
        marks.append(f'<g class="{kind}-continuation"><path class="{style}-continuation"'
                     f' data-boundary="{kind}" d="{points}" stroke="#111111" stroke-width="{stroke_width}"'
                     f' fill="none"{dash}/><title>{title}</title></g>')
        endpoints.append((a.x+dx*span,a.y+dy*span))
    return svg.replace('</svg>', ''.join(marks)+'</svg>'), endpoints


O2_TERM_LABELS = {'unknown': 'O₂ (?)', 'X3Sigma_g-': '³O₂', 'a1Delta_g': '¹O₂', 'b1Sigma_g+': '¹O₂ (b¹Σg⁺)'}


def o2_term_svg(term):
    """Draw only the O2 electronic-state name, in the species slot. No O=O structure."""
    label = O2_TERM_LABELS.get(term)
    if not label:
        return None
    text = label.encode('ascii', 'xmlcharrefreplace').decode('ascii')
    w, h = 80, 56
    return (
        "<?xml version='1.0' encoding='iso-8859-1'?>\n"
        f"<svg version='1.1' xmlns='http://www.w3.org/2000/svg' width='{w}px' height='{h}px' viewBox='0 0 {w} {h}'>\n"
        f"<text class='o2-term' x='{w/2:.1f}' y='{h/2 + 10:.1f}' text-anchor='middle' "
        f"style='font-family:sans-serif;font-size:28px;font-weight:600;fill:#000000'>{text}</text>\n"
        "</svg>"
    )


def _smiles_is_neutral_o2(smiles):
    stripped = re.sub(r':\d+', '', smiles or '')
    return stripped in ('O=O', '[O][O]', '[O]=[O]')


def unpaired_sites(pool):
    """One atom number per recorded unpaired electron. An empty tuple is an explicit zero."""
    if not pool or not pool.get('molecules'):
        return None
    return tuple(sorted(a['number'] for m in pool['molecules'] for a in m['atoms']
                        for _ in range(a.get('unpaired_electrons', 0))))


def step_sites(receipt):
    return {side: unpaired_sites(receipt.get(side)) for side in ('before', 'after')}


@lru_cache(maxsize=256)
def species_svg(smiles, boundaries=(), term='', unpaired=None):
    from rdkit import Chem, rdBase

    if not 0 < len(smiles) <= 4096:
        raise ValueError('Unsupported structure length')
    drawn = o2_term_svg(term if term in O2_TERM_LABELS else ('X3Sigma_g-' if _smiles_is_neutral_o2(smiles) else ''))
    if drawn:
        return drawn
    with rdBase.BlockLogs():
        params = Chem.SmilesParserParams()
        params.removeHs = params.parseName = params.allowCXSMILES = False
        mol = Chem.MolFromSmiles(smiles, params)
    if mol is None or not 0 < mol.GetNumAtoms() <= 200:
        raise ValueError('Cannot draw this molecular structure')
    mol = skeletal_mol(mol)
    requested = dict(boundaries)
    markers = {a.GetIdx(): requested[a.GetAtomMapNum()] for a in mol.GetAtoms()
               if a.GetAtomMapNum() in requested and
               ((a.GetAtomicNum() == 0 and a.GetDegree() == 1) or
                (a.GetAtomicNum() > 1 and requested[a.GetAtomMapNum()] == 'finite' and
                 len([n for n in a.GetNeighbors() if n.GetAtomicNum() > 1]) == 1))}
    if len(markers) != len(requested):
        raise ValueError('Continuation marks must identify distinct ports or terminal heavy-atom caps')
    # SMILES cannot encode every electronic configuration. The receipt takes
    # precedence over valence inference on the numbered atoms of the display copy.
    counts = Counter(unpaired) if unpaired is not None else None
    for atom in mol.GetAtoms():
        number = atom.GetAtomMapNum()
        if number and counts is not None:
            atom.SetNumRadicalElectrons(counts[number])
        atom.SetAtomMapNum(0)
    depict_coordinates(mol)
    # Size from the actual drawing so a compact ring and an extended chain
    # with the same atom count do not reserve the same horizontal space.
    drawer = mol_svg_drawer(-1, -1)
    options = prepare_draw_options(drawer)
    options.clearBackground = False
    options.padding = .05
    options.bondLineWidth = 2
    options.scalingFactor = 24
    options.maxFontSize = 21
    options.minFontSize = 19
    apply_short_carbon_labels(mol, drawer)
    for index in markers:
        if mol.GetAtomWithIdx(index).GetAtomicNum() == 0:
            options.atomLabels[index] = ' '
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg, points = decorate_boundaries(drawer.GetDrawingText(), mol, drawer, markers, 1.5)
    svg, radical_points = mark_unpaired_electrons(svg, mol, drawer)
    svg, star_points = enlarge_dummy_asterisks(svg, mol, drawer)
    points = list(points)+radical_points+star_points
    left, top, right, bottom = _bbox([(0, 0), (drawer.Width(), drawer.Height()), *points])
    width, height = max(68, right-left+16), max(96, bottom-top+16)
    x, y = (left+right-width)/2, (top+bottom-height)/2
    size = f'width="{width*.72:.2f}px" height="{height*.72:.2f}px" viewBox="{x:.2f} {y:.2f} {width:.2f} {height:.2f}"'
    return re.sub(r"""width=['"][^'"]+['"]\s+height=['"][^'"]+['"]\s+viewBox=['"][^'"]+['"]""", size, svg, count=1)


def _parse_species(smiles):
    from rdkit import Chem, rdBase
    if not 0 < len(smiles) <= 4096:
        raise ValueError('Unsupported structure length')
    with rdBase.BlockLogs():
        params = Chem.SmilesParserParams()
        params.removeHs = False
        mol = Chem.MolFromSmiles(smiles, params)
    if mol is None or not 0 < mol.GetNumAtoms() <= 200:
        raise ValueError('Cannot draw this molecular structure')
    return skeletal_mol(mol)


@lru_cache(maxsize=64)
def preview_conformer(smiles):
    """One display conformer. Keep polymer ports and atom indices in the returned graph."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    mol = _parse_species(smiles)
    if len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError('Select one species')
    ports = set()
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            # Use a terminal carbon to place a continuation marker during embedding only.
            ports.add(atom.GetIdx())
            atom.SetAtomicNum(6)
            atom.SetNoImplicit(False)
    Chem.SanitizeMol(mol)
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 1701
    params.numThreads = 1
    params.maxIterations = 25
    params.timeout = 5
    if AllChem.EmbedMolecule(mol, params) < 0:
        raise ValueError('No display geometry')
    from dft.protocol import matches_geometry
    if not matches_geometry(mol, mol.GetConformer()):
        raise ValueError('Stereo not retained')
    keep = [a.GetIdx() for a in mol.GetAtoms()
            if a.GetAtomicNum() != 1 or not any(n.GetIdx() in ports for n in a.GetNeighbors())]
    index = {n: i for i, n in enumerate(keep)}
    return dict(elements=['*' if i in ports else mol.GetAtomWithIdx(i).GetSymbol() for i in keep],
                numbers=[mol.GetAtomWithIdx(i).GetAtomMapNum() for i in keep],
                xyz=mol.GetConformer().GetPositions()[keep].tolist(),
                bonds=[[index[i], index[j], b.GetBondTypeAsDouble()] for b in mol.GetBonds()
                       for i, j in [(b.GetBeginAtomIdx(), b.GetEndAtomIdx())] if i in index and j in index])
