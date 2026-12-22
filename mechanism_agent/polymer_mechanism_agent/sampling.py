"""Reveal residues from the fixed material graph. Only the pool changes here."""
from .continuations import attach_unit
from .structure_definition import smiles_to_one_species


class UnknownNeighbour(ValueError):
    """The declared sample stops at this boundary."""


def residue(sample, node_id):
    return sample['types'][sample['nodes'][node_id]['kind']]


def _record(pool, sample, node_id, atoms):
    unit = residue(sample, node_id)
    pool.sample['nodes'].append(dict(id=node_id, name=unit['name'], junction=len(unit['ports']) >= 3, atoms=atoms))


def _component_size(sample, start):
    """Count the starting component without materializing any additional atom."""
    seen = {start}
    queue = [start]
    for node in queue:
        for link in sample['nodes'][node]['links'].values():
            if link and link[0] not in seen:
                seen.add(link[0])
                queue.append(link[0])
    return len(seen)


def register(pool, sample):
    root = pool.molecules[0]
    index = sample.get('root', 0)
    pool.sample = dict(id=sample['id'], seed=sample['seed'], junction_fraction=sample['junction_fraction'],
                       composition=[dict(name=t['name'], count=t['count'], degree=len(t['ports']))
                                    for t in sample['types']], focus=sample['spec'].get('focus'), nodes=[])
    if 'root' in sample:
        pool.sample.update(sample_size=len(sample['nodes']), component_size=_component_size(sample, index),
                           backbone=sample['spec']['backbone'])
    for site in root['open_sites']:
        site.update(node=index, sample_port=site['site'])
    _record(pool, sample, index, [a['number'] for a in root['atoms']])


def expand(pool, sample, mol_id, source):
    """Join all known edges to the visible pool, even across reaction fragments."""
    link = sample['nodes'][source['node']]['links'].get(source['sample_port'])
    if not link:
        raise UnknownNeighbour('The stored sample has no assigned neighbour at this boundary')
    dest, _ = link
    visible = {n['id'] for n in pool.sample['nodes']}
    if dest in visible:
        raise ValueError('This sample residue is already in the pool')
    unit = residue(sample, dest)
    piece, problems = smiles_to_one_species(unit['smiles'])
    if problems:
        raise ValueError(problems[0]['message'])
    opened = {(s['node'], s['sample_port']): (m['mol_id'], s)
              for m in pool.molecules for s in m['open_sites'] if 'node' in s}
    mates, outward = {}, {}
    for port in unit['ports']:
        partner = sample['nodes'][dest]['links'].get(port)
        if partner and partner[0] in visible:
            if tuple(partner) not in opened:
                raise ValueError('An assigned sample port is no longer open')
            mates[port] = opened[tuple(partner)]
        else:
            outward[port] = dict(node=dest, sample_port=port)
    added = attach_unit(pool, mol_id, piece, mates, outward)
    added.update(sample_id=sample['id'], node=dest, residue=unit['name'])
    _record(pool, sample, dest, added['atoms'])
    return added
