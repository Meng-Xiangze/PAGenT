"""A persistent local sample of incorporated residues, separate from reversible chemistry."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from secrets import randbits

from .store import digest
from .structure_definition import smiles_to_one_species


class UnknownNeighbour(ValueError):
    """The declared population supplies no eligible partner at this boundary."""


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
    names = set()
    types = []
    for u in units:
        if u['name'] in names:
            raise ValueError('Residue names must be unique')
        names.add(u['name'])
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


def _draw(sample, key, candidates):
    """A deterministic weighted draw. Each compatible free port has equal weight."""
    total = sum(weight for weight, _ in candidates)
    if not total:
        return None
    rank = int(digest([sample['seed'], key]), 16) % total
    for weight, choice in candidates:
        if rank < weight:
            return choice
        rank -= weight


def _allocate(sample, kind):
    number = len(sample['nodes'])
    sample['remaining'][kind] -= 1
    sample['nodes'].append(dict(kind=kind, links={}))
    return number


def _partner(sample, node_id, port, label):
    nodes, types = sample['nodes'], sample['types']
    wanted = sample['partners'][label]
    choices = [(sample['remaining'][i], (i, None, p)) for i, t in enumerate(types)
               if sample['remaining'][i] for p, c in t['ports'].items() if c == wanted]
    # Network branches may converge at an already reserved but unexposed residue.
    # Linear samples stay open. Never create a self-loop or a second edge to a neighbour.
    if sample['junction_fraction']:
        exclude = {node_id} | {link[0] for link in nodes[node_id]['links'].values() if link}
        for j, node in enumerate(nodes):
            if j not in exclude:
                choices.extend((1, (node['kind'], j, p)) for p, c in types[node['kind']]['ports'].items()
                               if c == wanted and p not in node['links'])
    chosen = _draw(sample, [node_id, port], choices)
    if chosen is None:
        return None
    kind, other, opposite = chosen
    if other is None:
        other = _allocate(sample, kind)
    nodes[other]['links'][opposite] = [node_id, port]
    return [other, opposite]


def reveal(sample, node_id):
    """Commit the first shell once, for the root and for every subsequent expansion."""
    node = sample['nodes'][node_id]
    residue = sample['types'][node['kind']]
    for port, label in residue['ports'].items():
        if port not in node['links']:
            node['links'][port] = _partner(sample, node_id, port, label)
    return residue


def create(spec):
    types, fraction = _residues(spec)
    partners = _partners(spec['pairs'], types)
    seed = spec['seed'] if 'seed' in spec else randbits(52)
    recipe = dict(deepcopy(spec), seed=seed)
    sample = dict(id=digest(recipe)[:12], spec=recipe, seed=seed, types=types,
                  partners=partners, junction_fraction=fraction, nodes=[], remaining=[t['count'] for t in types])
    focus = spec.get('focus', {})
    choices = [(t['count'], i) for i, t in enumerate(types)
               if ('name' not in focus or focus['name'] == t['name'])
               and ('junction' not in focus or focus['junction'] == (len(t['ports']) >= 3))]
    kind = _draw(sample, 'root', choices)
    if kind is None:
        raise ValueError('The requested starting environment is absent from the sample')
    _allocate(sample, kind)
    return sample


def _record(pool, sample, node_id, atoms):
    residue = sample['types'][sample['nodes'][node_id]['kind']]
    pool.sample['nodes'].append(dict(id=node_id, name=residue['name'],
                                     junction=len(residue['ports']) >= 3, atoms=atoms))


def register(pool, sample):
    root = pool.molecules[0]
    pool.sample = dict(id=sample['id'], seed=sample['seed'], junction_fraction=sample['junction_fraction'],
                       composition=[dict(name=t['name'], count=t['count'], degree=len(t['ports']))
                                    for t in sample['types']], focus=sample['spec'].get('focus'), nodes=[])
    for site in root['open_sites']:
        site.update(node=0, sample_port=site['site'])
    _record(pool, sample, 0, [a['number'] for a in root['atoms']])


def expand(pool, sample, mol_id, source):
    """Restore all previously paired edges to visible residues, even across fragments."""
    from .continuations import attach_unit
    link = sample['nodes'][source['node']]['links'][source['sample_port']]
    if not link:
        raise UnknownNeighbour('No compatible neighbour is assigned at this sample boundary')
    dest, _ = link
    visible = {n['id'] for n in pool.sample['nodes']}
    if dest in visible:
        raise ValueError('This sample residue is already in the pool')
    residue = reveal(sample, dest)
    piece, problems = smiles_to_one_species(residue['smiles'])
    if problems:
        raise ValueError(problems[0]['message'])
    opened = {(s['node'], s['sample_port']): (m['mol_id'], s)
              for m in pool.molecules for s in m['open_sites'] if 'node' in s}
    mates, outward = {}, {}
    for port, partner in sample['nodes'][dest]['links'].items():
        if partner and partner[0] in visible:
            if tuple(partner) not in opened:
                raise ValueError('An assigned sample port is no longer open')
            mates[port] = opened[tuple(partner)]
        else:
            outward[port] = dict(node=dest, sample_port=port)
    added = attach_unit(pool, mol_id, piece, mates, outward)
    added.update(sample_id=sample['id'], node=dest, residue=residue['name'])
    _record(pool, sample, dest, added['atoms'])
    return added
