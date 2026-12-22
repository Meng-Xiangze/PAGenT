"""Build one immutable, labelled material graph per finite statistical sample."""
from collections import Counter, defaultdict
from fractions import Fraction
from random import Random
from secrets import randbits

from .store import digest
from .structure_definition import smiles_to_one_species

DEFAULT_SIZE = 100
MAX_SIZE = 10000


def recipe(spec, seed):
    """Normalize ratios before allocating any sites or selecting the starting residue."""
    size = spec.get('sample_size', DEFAULT_SIZE)
    if type(size) is not int or not 1 <= size <= MAX_SIZE:
        raise ValueError(f'sample_size must be an integer from 1 to {MAX_SIZE}')
    units = sorted(spec['units'], key=lambda u: u['name'])
    if len({u['name'] for u in units}) != len(units):
        raise ValueError('Residue names must be unique')
    ratios = [Fraction(str(u.get('ratio', u.get('count')))) for u in units]
    total = sum(ratios)
    if not ratios or min(ratios) <= 0:
        raise ValueError('Each incorporated mole ratio must be positive')
    normalized = []
    for unit, ratio in zip(units, ratios):
        number = size * ratio / total
        if number.denominator != 1:
            raise ValueError('The mole ratios must give whole residues at this sample_size')
        fields = {k: v for k, v in unit.items() if k not in ('count', 'ratio')}
        normalized.append(dict(fields, count=int(number)))
    pairs = spec['pairs']
    if len(pairs) > 1 and 'backbone' not in spec:
        raise ValueError('Declare the backbone ports and chain layout, or use null for no preformed chains')
    backbone = spec.get('backbone', {})
    if backbone is not None:
        ports = backbone.get('ports', pairs[0])
        lengths = backbone.get('lengths', [size])
        cyclic = backbone.get('cyclic', False)
        if any(type(n) is not int or n < (3 if cyclic else 1) for n in lengths) or sum(lengths) != size:
            raise ValueError('Backbone lengths must sum to sample_size with at least 3 residues per cyclic chain')
        if sorted(ports) not in [sorted(pair) for pair in pairs]:
            raise ValueError('Backbone ports must be a declared pair')
        backbone = dict(ports=ports, lengths=lengths, cyclic=cyclic)
    return dict(spec, seed=seed, units=normalized, sample_size=size, backbone=backbone,
                pairs=sorted(sorted(p) for p in pairs))


def _residues(spec):
    """Split a monomer's alternative linkage states without changing its abundance."""
    units = spec['units']
    total = sum(u['count'] for u in units)
    fixed = sum(u['count'] for u in units if len(u['ports']) >= 3)
    flexible = sum(u['count'] for u in units if 'junction' in u)
    if flexible and 'junction_fraction' not in spec:
        raise ValueError('Alternative junction states need the fraction of residues with three or more links')
    target = Fraction(str(spec['junction_fraction'])) * total if 'junction_fraction' in spec else fixed
    if not fixed <= target <= fixed + flexible:
        raise ValueError('Junction fraction is inconsistent with the declared residue counts and ports')
    types = []
    for u in units:
        n = 0
        if 'junction' in u:
            if len(u['ports']) >= 3 or len(u['junction']['ports']) < 3:
                raise ValueError('A junction alternative changes a non-junction into a three-or-more-port residue')
            n = (target - fixed) * u['count'] / flexible
            if int(n) != n:
                raise ValueError('The junction proportion must give whole counts for each eligible residue')
            n = int(n)
        for form, count in [(u, u['count'] - n), (u.get('junction'), n)]:
            if not count:
                continue
            piece, problems = smiles_to_one_species(form['smiles'])
            if problems:
                raise ValueError(problems[0]['message'])
            ports = {f's{i}': label for i, label in enumerate(form['ports'], 1)}
            if {p['site'] for p in piece['open_sites']} != set(ports):
                raise ValueError('Each residue needs exactly the declared ports, numbered from s1')
            types.append(dict(name=u['name'], smiles=form['smiles'], ports=ports, count=int(count)))
    return types, float(target / total)


def _partners(pairs, types):
    """One complementary class per class. Different residues may share a class."""
    partners = {}
    counts = Counter()
    for t in types:
        for label in t['ports'].values():
            counts[label] += t['count']
    for a, b in pairs:
        if a in partners or b in partners:
            raise ValueError('Each port class belongs to one reciprocal pair')
        partners[a], partners[b] = b, a
        if counts[a] != counts[b] or (a == b and counts[a] % 2):
            raise ValueError('Partner counts do not balance for the declared sample population')
    if counts.keys() - partners.keys():
        raise ValueError('Every active port class needs a partner')
    return partners


def _connect(nodes, a, b):
    i, p = a
    j, q = b
    nodes[i]['links'][p] = [j, q]
    nodes[j]['links'][q] = [i, p]


def _chain_ports(residue, classes):
    """One left and one right port, even if both have the same class."""
    labels = [p for label in dict.fromkeys(classes) for p, c in residue['ports'].items() if c == label]
    if Counter(residue['ports'][p] for p in labels) != Counter(classes):
        raise ValueError('Each residue needs exactly the declared backbone ports')
    return labels


def _backbones(nodes, types, layout, seed):
    """Assign residues to fixed chain positions. Side bonds never consume a backbone port."""
    ports = [_chain_ports(t, layout['ports']) for t in types]
    edges = []
    start = 0
    for length in layout['lengths']:
        end = start + length
        edges.extend((i, i + 1) for i in range(start, end - 1))
        if layout['cyclic']:
            edges.append((end - 1, start))
        start = end

    # A side contact cannot be duplicated by a backbone edge. A swap of
    # positions preserves every chain length and all chemical port classes.
    side = [{link[0] for link in n['links'].values() if link} for n in nodes]
    neighbours = [[] for _ in nodes]
    for i, j in edges:
        neighbours[i].append(j)
        neighbours[j].append(i)
    order = list(range(len(nodes)))
    priority = order.copy()
    Random(digest([seed, 'placement'])).shuffle(priority)

    def score(i, k):
        # An edge between the two positions is unchanged by the swap.
        return sum((order[j] in side[order[i]]) - (order[j] in side[order[k]])
                   for j in neighbours[i] if j != k)

    while True:
        clashes = [(i, j) for i, j in edges if order[i] in side[order[j]]]
        if not clashes:
            break
        swap = next(((p, k) for edge in clashes for p in edge for k in priority
                     if score(p, k) + score(k, p) > 0), None)
        if swap is None:
            raise ValueError('Cannot place the side links on these backbones without duplicate contacts')
        p, k = swap
        order[p], order[k] = order[k], order[p]
    for i, j in edges:
        a, b = order[i], order[j]
        _connect(nodes, (a, ports[nodes[a]['kind']][1]), (b, ports[nodes[b]['kind']][0]))
    return order


def _match(nodes, left, right, rng):
    """Augment one matching in seeded order. No redrawing or component-size test."""
    rng.shuffle(left)
    if left is not right:
        rng.shuffle(right)
    matched = {}

    def augment(start):
        # Walk alternating free and assigned edges to a free opposite port.
        # A port enters the queue once. The order is fixed before the walk.
        queue = [(start, ())]
        visited = {start}
        for a, path in queue:
            used = {a[0]} | {x[0] for x in nodes[a[0]]['links'].values() if x}
            for u, v in path:
                if a[0] in (u[0], v[0]):
                    used.update((u[0], v[0]))
            for j in reversed(range(len(right))):
                if right[j][0] not in used:
                    return path + ((a, right.pop(j)),)
            for b, other in matched.items():
                if b[0] not in used and other not in visited and b not in visited:
                    queue.append((other, path + ((a, b),)))
                    visited.add(other)
        raise ValueError('Unmatched ports in this sample layout under the single-contact constraint')

    while left:
        for a, b in augment(left.pop()):
            _connect(nodes, a, b)
            matched[b] = a
            if left is right:
                matched[a] = b


def _graph(spec, types):
    """Node IDs are positions in the material, independent of the observation point."""
    seed = spec['seed']
    kinds = [i for i, t in enumerate(types) for _ in range(t['count'])]
    Random(digest([seed, 'residues'])).shuffle(kinds)
    nodes = [dict(kind=i, links=dict.fromkeys(types[i]['ports'])) for i in kinds]
    layout = spec['backbone']
    ports = defaultdict(list)
    for i, node in enumerate(nodes):
        for p, c in types[node['kind']]['ports'].items():
            ports[c].append((i, p))
    # Allocate scarce pairs first. Common port classes must not consume the
    # only possible contact between two rare sites.
    for a, b in sorted(spec['pairs'], key=lambda pair: len(ports[pair[0]])):
        if layout and [a, b] == sorted(layout['ports']):
            continue
        _match(nodes, ports[a], ports[b], Random(digest([seed, a, b])))

    if layout:
        order = _backbones(nodes, types, layout, seed)
        positions = {old: new for new, old in enumerate(order)}
        nodes = [nodes[i] for i in order]
        for node in nodes:
            for link in node['links'].values():
                if link:
                    link[0] = positions[link[0]]
    return nodes


def create(spec):
    seed = spec['seed'] if 'seed' in spec else randbits(52)
    spec = recipe(spec, seed)
    types, fraction = _residues(spec)
    partners = _partners(spec['pairs'], types)
    nodes = _graph(spec, types)
    focus = spec.get('focus', {})
    eligible = [i for i, node in enumerate(nodes)
                if ('name' not in focus or focus['name'] == types[node['kind']]['name'])
                and ('junction' not in focus or focus['junction'] == (len(node['links']) >= 3))]
    if not eligible:
        raise ValueError('The requested starting environment is absent from the sample')
    root = Random(digest([seed, 'focus'])).choice(eligible)
    return dict(id=digest([types, nodes])[:12], seed=seed, spec=spec, types=types,
                partners=partners, junction_fraction=fraction, root=root, nodes=nodes)


def matches(sample, spec):
    seed = spec.get('seed', sample['seed'])
    # Already-saved, partially sampled sessions retain just their original links.
    if 'root' not in sample:
        return dict(spec, seed=seed) == sample['spec']
    return recipe(spec, seed) == sample['spec']
