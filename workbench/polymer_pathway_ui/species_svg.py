"""Small cached RDKit renderings of the exact species returned in tool receipts."""
from functools import lru_cache
from html import escape
from math import hypot, isfinite
import os, re, sys
from types import SimpleNamespace


def android_depiction():
    return (sys.platform == 'android' or hasattr(sys, 'getandroidapilevel')
            or os.environ.get('PAGENT_EMBEDDED_ANDROID') == '1')


def mol_svg_drawer(width, height, **kwargs):
    if android_depiction():
        return _CoreSVG(width, height)
    from rdkit.Chem.Draw import rdMolDraw2D
    return rdMolDraw2D.MolDraw2DSVG(width, height, **kwargs)


_SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
_SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


class _CoreSVG:
    """Mobile SVG for the RDKit conformer and graph; no native Draw module."""
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.options = SimpleNamespace(
            atomLabels={}, clearBackground=False, padding=.12,
            bondLineWidth=1.5, fixedBondLength=25, minFontSize=14,
            maxFontSize=18, useBWAtomPalette=lambda: None,
        )

    def drawOptions(self):
        return self.options

    def GetDrawCoords(self, index):
        return self.points[index]

    def FinishDrawing(self):
        pass

    def GetDrawingText(self):
        return self.svg

    @staticmethod
    def _color(rgb):
        return '#' + ''.join(f'{round(max(0, min(1, x))*255):02x}' for x in rgb)

    @staticmethod
    def _label(atom, override, one_atom):
        if override is not None and not override.strip():
            return ''
        charge = atom.GetFormalCharge()
        radicals = atom.GetNumRadicalElectrons()
        isotope = atom.GetIsotope()
        if override is None and atom.GetAtomicNum() == 6 and not (charge or radicals or isotope or one_atom):
            return ''
        label = override if override is not None else atom.GetSymbol()
        if isotope:
            label = str(isotope).translate(_SUP) + label
        # Explicit hydrogens are vertices when present; only attached,
        # non-vertex H counts appear in the symbol.
        count = atom.GetTotalNumHs(includeNeighbors=False)
        if count:
            label += 'H' + (str(count).translate(_SUB) if count > 1 else '')
        if charge:
            label += (str(abs(charge)).translate(_SUP) if abs(charge) > 1 else '') + ('⁺' if charge > 0 else '⁻')
        return label + '•' * radicals

    def DrawMolecule(self, mol, highlightAtoms=(), highlightAtomColors=None,
                     highlightBonds=(), highlightBondColors=None):
        from rdkit import Chem
        conformer = mol.GetConformer()
        if any(int(atom.GetChiralTag()) for atom in mol.GetAtoms()):
            # Use RDKit's bond stereo projection, not a guess from SMILES.
            Chem.WedgeMolBonds(mol, conformer)
        positions = [conformer.GetAtomPosition(a.GetIdx()) for a in mol.GetAtoms()]
        if any(not (isfinite(p.x) and isfinite(p.y)) for p in positions):
            raise ValueError('Nonfinite molecular depiction')
        width,height = self.width,self.height
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
        self.points = []
        opt = self.options
        forced = short_carbon_labels(mol)
        if positions:
            xmin,xmax = min(p.x for p in positions),max(p.x for p in positions)
            ymin,ymax = min(p.y for p in positions),max(p.y for p in positions)
            gutter = max(13, min(width,height)*opt.padding)
            # Leave room for both group labels AND a visible central bond.
            nominal = max(54,opt.fixedBondLength) if len(forced)>=2 else opt.fixedBondLength
            scale = min(nominal/1.5,
                        (width-2*gutter)/max(.01,xmax-xmin),
                        (height-2*gutter)/max(.01,ymax-ymin))
            self.points = [SimpleNamespace(x=width/2+(p.x-(xmin+xmax)/2)*scale,
                                           y=height/2-(p.y-(ymin+ymax)/2)*scale) for p in positions]
        atoms = list(mol.GetAtoms())
        labels = [self._label(a, opt.atomLabels.get(a.GetIdx()), a.GetIdx() in forced) for a in atoms]
        fs = min(opt.maxFontSize, max(opt.minFontSize, 16))
        ink = '#111111'
        for i in highlightAtoms:
            p = self.points[i]
            color = self._color((highlightAtomColors or {}).get(i,(.83,.9,.85)))
            svg.append(f'<circle class="atom-highlight atom-{i}" cx="{p.x:.2f}" cy="{p.y:.2f}" r="10" fill="{color}"/>')
        for b in mol.GetBonds():
            id_, i, j = b.GetIdx(), b.GetBeginAtomIdx(), b.GetEndAtomIdx()
            a,c = self.points[i],self.points[j]
            dx,dy = c.x-a.x,c.y-a.y
            length = hypot(dx,dy)
            if not length:
                continue
            dx,dy = dx/length,dy/length
            # Leave room around element and electronic-state labels.
            def margin(k):
                return min(length*.36, 2 + fs*.29*len(labels[k])) if labels[k] else 0
            x,y = a.x+dx*margin(i),a.y+dy*margin(i)
            z,w = c.x-dx*margin(j),c.y-dy*margin(j)
            cls = f'bond-{id_} atom-{i} atom-{j}'
            def path(s, color=ink, stroke=opt.bondLineWidth, dash='', fill='none'):
                svg.append(f'<path class="{cls}" d="{s}" stroke="{color}" stroke-width="{stroke}"{dash} fill="{fill}"/>')
            def line(t=0):
                return f'M{x-dy*t:.2f} {y+dx*t:.2f} L{z-dy*t:.2f} {w+dx*t:.2f}'
            if id_ in highlightBonds:
                color = self._color((highlightBondColors or {}).get(id_,(.83,.9,.85)))
                path(line(),color,7)
            direction = str(b.GetBondDir())
            order = b.GetBondTypeAsDouble()
            if direction == 'BEGINWEDGE':
                path(f'M{x:.2f} {y:.2f} L{z-dy*3.3:.2f} {w+dx*3.3:.2f} L{z+dy*3.3:.2f} {w-dx*3.3:.2f} Z',stroke=0,fill=ink)
            elif direction == 'BEGINDASH':
                for step in range(1,7):
                    t=step/6
                    q,r=x+(z-x)*t,y+(w-y)*t
                    u,v=-dy*3.3*t,dx*3.3*t
                    path(f'M{q-u:.2f} {r-v:.2f} L{q+u:.2f} {r+v:.2f}')
            elif order == 3:
                for offset in (-3.4,0,3.4):path(line(offset))
            elif order == 2:
                for offset in (-2.1,2.1):path(line(offset))
            elif b.GetIsAromatic():
                path(line(-1.5))
                path(line(2),dash=' stroke-dasharray="3 2"')
            else:
                path(line())
        for atom,point,label in zip(atoms,self.points,labels):
            i,m = atom.GetIdx(),atom.GetAtomMapNum()
            metadata = f' data-map="{m}"' if m else ''
            symbol = escape(atom.GetSymbol(),quote=True)
            # Retain atom type and source identity even for skeletal carbons.
            svg.append(f'<g class="atom-{i}"{metadata} data-element="{symbol}" data-formal-charge="{atom.GetFormalCharge()}" data-formal-radicals="{atom.GetNumRadicalElectrons()}">')
            if label:
                svg.append(f'<text x="{point.x:.2f}" y="{point.y+fs*.34:.2f}" font-size="{fs}" font-family="sans-serif" text-anchor="middle" fill="{ink}">{escape(label)}</text>')
            svg.append('</g>')
        self.svg = ''.join(svg) + '</svg>'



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


def mark_unpaired_electrons(svg, mol, drawer):
    """Draw one filled dot per unpaired electron. The mobile renderer uses •."""
    if isinstance(drawer, _CoreSVG):
        return svg, []
    coords = [drawer.GetDrawCoords(i) for i in range(mol.GetNumAtoms())]
    lengths = [hypot(coords[b.GetBeginAtomIdx()].x-coords[b.GetEndAtomIdx()].x,
                     coords[b.GetBeginAtomIdx()].y-coords[b.GetEndAtomIdx()].y)
               for b in mol.GetBonds()]
    lengths = [value for value in lengths if value > 1]
    scale = sorted(lengths)[len(lengths)//2] if lengths else 28
    radius = max(4.6, min(6.2, scale * 0.18))
    dots, points = [], []
    for atom in mol.GetAtoms():
        count = atom.GetNumRadicalElectrons()
        if count <= 0:
            continue
        origin = coords[atom.GetIdx()]
        neighbors = [coords[other.GetIdx()] for other in atom.GetNeighbors()]
        vx = sum(origin.x-point.x for point in neighbors)
        vy = sum(origin.y-point.y for point in neighbors)
        if hypot(vx, vy) < 1e-6:
            vx, vy = 0.0, -1.0
        length = hypot(vx, vy)
        vx, vy = vx/length, vy/length
        gap = max(radius+9, scale*0.48)
        shown = min(count, 3)
        for index in range(shown):
            shift = (index-(shown-1)/2)*(radius*2.4)
            cx, cy = origin.x+vx*gap-vy*shift, origin.y+vy*gap+vx*shift
            dots.append(f'<circle class="radical-dot" cx="{cx:.2f}" cy="{cy:.2f}" r="{radius:.2f}" fill="#111111"><title>unpaired electron</title></circle>')
            points.append((cx, cy))
    if not dots:
        return svg, []
    return svg.replace('</svg>', ''.join(dots)+'</svg>'), points


def apply_short_carbon_labels(mol, drawer):
    if isinstance(drawer, _CoreSVG):
        return  # The lightweight vector renderer labels directly from graph data.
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


@lru_cache(maxsize=256)
def species_svg(smiles, boundaries=()):
    from rdkit import Chem, rdBase

    if not 0 < len(smiles) <= 4096:
        raise ValueError('Unsupported structure length')
    with rdBase.BlockLogs():
        params = Chem.SmilesParserParams()
        params.removeHs = False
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
    if not android_depiction() or markers:
        for atom in mol.GetAtoms():
            atom.SetAtomMapNum(0)
    depict_coordinates(mol)
    width = min(780, max(120, 25 * mol.GetNumAtoms() + 72))
    drawer = mol_svg_drawer(width, 130)
    options = prepare_draw_options(drawer)
    options.clearBackground = False
    options.padding = .12
    options.bondLineWidth = 2
    options.fixedBondLength = 26
    options.maxFontSize = 21
    options.minFontSize = 12
    apply_short_carbon_labels(mol, drawer)
    for index in markers:
        if mol.GetAtomWithIdx(index).GetAtomicNum() == 0:
            options.atomLabels[index] = ' '
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg, points = decorate_boundaries(drawer.GetDrawingText(), mol, drawer, markers, 1.5)
    svg, radical_points = mark_unpaired_electrons(svg, mol, drawer)
    points = list(points)+radical_points
    if points:
        x0 = min([0.] + [x - 8 for x, _ in points]); y0 = min([0.] + [y - 8 for _, y in points])
        x1 = max([float(width)] + [x + 8 for x, _ in points]); y1 = max([130.] + [y + 8 for _, y in points])
        svg = re.sub(r"viewBox=['\"][^'\"]+['\"]", f'viewBox="{x0:.2f} {y0:.2f} {x1-x0:.2f} {y1-y0:.2f}"', svg, count=1)
    return svg
