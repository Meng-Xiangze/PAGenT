"""Transactional atom-mapped polymer windows and real continuation providers.

The current graph contains real, materialized atoms only. Open continuation
ports are metadata, not hydrogens or molecular species. Each context is a
snapshot: ``materialize`` and ``apply`` return a new context and never mutate
their receiver, including when expansion cannot be completed.

Network node IDs are globally unique positive atom maps. A provider resolves
an external *instance*, not an individual port; multiple ports with the same
external ID reconnect to one shared instance. Chemical search should enqueue
the returned context and re-enumerate the reaction on its expanded graph.
"""

from copy import deepcopy
import hashlib
import json

import networkx as nx
from rdkit import Chem


class PolymerContextError(ValueError):
    """Invalid model or edit, rather than a merely insufficient window."""


class WindowInsufficient(Exception):
    """The supplied external structure or atom budget cannot resolve a port."""


def _search_stopped():
    from search_observer import cancelled, enumeration_expired
    return cancelled() or enumeration_expired()


def _cancelled_window(context):
    return {'status': 'cancelled', 'reason': 'stop requested', 'context': None,
            'snapshot': context.snapshot(), 'added_atoms': [], 'activated_atoms': [],
            'expansion_ledger': []}


def _id_order(value):
    return (type(value).__name__, repr(value))


def _copy_value(value):
    """Copy JSON-like node and bond attributes without deepcopy's memo walk."""
    if isinstance(value, list):
        return [_copy_value(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_copy_value(item) for item in value)
    if isinstance(value, dict):
        return {key: _copy_value(item) for key, item in value.items()}
    if isinstance(value, set):
        return {_copy_value(item) for item in value}
    return value


def _copy_graph(graph):
    if not isinstance(graph, nx.Graph) or graph.is_directed() or graph.is_multigraph():
        raise PolymerContextError('A simple undirected NetworkX graph is required')
    copied = nx.Graph()
    copied.graph.update(_copy_value(graph.graph))
    for node, attrs in graph.nodes(data=True):
        copied.add_node(node, **_copy_value(attrs))
    for a, b, attrs in graph.edges(data=True):
        copied.add_edge(a, b, **_copy_value(attrs))
    return copied


def _local_id(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise PolymerContextError('Serializable provider local atom IDs must be strings or integers')
    return value


def _provider_graph_data(graph):
    graph = _copy_graph(graph)
    nodes = [{'id': _local_id(n), 'attrs': deepcopy(a)}
             for n, a in sorted(graph.nodes(data=True), key=lambda item: _id_order(item[0]))]
    bonds = []
    for a, b, attrs in graph.edges(data=True):
        a, b = sorted((_local_id(a), _local_id(b)), key=_id_order)
        bonds.append({'a': a, 'b': b, 'attrs': deepcopy(attrs)})
    bonds.sort(key=lambda e: (_id_order(e['a']), _id_order(e['b'])))
    return {'nodes': nodes, 'bonds': bonds, 'attrs': deepcopy(graph.graph)}


def _provider_graph_from_data(data):
    graph = nx.Graph(**deepcopy(data.get('attrs', {})))
    for item in data['nodes']:
        node = _local_id(item['id'])
        if node in graph:
            raise PolymerContextError('Duplicate provider-local atom identity')
        graph.add_node(node, **deepcopy(item['attrs']))
    for item in data['bonds']:
        a, b = _local_id(item['a']), _local_id(item['b'])
        if a not in graph or b not in graph or a == b or graph.has_edge(a, b):
            raise PolymerContextError('Invalid provider graph bond')
        graph.add_edge(a, b, **deepcopy(item['attrs']))
    return graph


def _remap_stereo_graph(graph, mapping, boundary=None):
    """Map local stereo atom identities along with a repeat instance."""
    boundary = boundary or {}
    def map_neighbor(owner, reference):
        if reference in mapping:
            return mapping[reference]
        return boundary[owner][reference]
    for node, attrs in graph.nodes(data=True):
        if 'stereo_neighbors' in attrs:
            try:
                attrs['stereo_neighbors'] = [map_neighbor(node, x) for x in attrs['stereo_neighbors']]
            except KeyError as exc:
                raise PolymerContextError('A stereo neighbor is outside its materialized template') from exc
    for a, b, attrs in graph.edges(data=True):
        begin = attrs.get('stereo_begin')
        if 'stereo_begin' in attrs:
            try:
                attrs['stereo_begin'] = mapping[attrs['stereo_begin']]
            except KeyError as exc:
                raise PolymerContextError('A stereo bond orientation is outside its materialized template') from exc
        if attrs.get('stereo_atoms'):
            try:
                # Template bond begin still names the original endpoint.
                # Older callers relabel before calling, with no boundary refs.
                owners = (b, a) if begin == b else (a, b)
                if boundary and len(attrs['stereo_atoms']) == 2:
                    attrs['stereo_atoms'] = [map_neighbor(owner, x)
                                             for owner, x in zip(owners, attrs['stereo_atoms'])]
                else:
                    attrs['stereo_atoms'] = [mapping[x] for x in attrs['stereo_atoms']]
            except KeyError as exc:
                raise PolymerContextError('A stereo bond neighbor is outside its materialized template') from exc



def _local_token(value):
    """Encode a provider-local atom id inside a continuation port id."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str) and value and not any(ch in value for ch in '~,:'):
        return value
    return None


def _cut_port_id(external, outer, inner):
    base = external.split('~', 1)[0]
    return f'{base}:cut:{_local_token(outer)}:{_local_token(inner)}'


def _namespaced_cut_id(external, outer, inner):
    namespace, sep, inner_id = external.partition('::')
    local = _cut_port_id(inner_id if sep else external, outer, inner)
    return f'{namespace}::{local}' if sep else local


def _remainder_id(external, nodes):
    base = external.split('~', 1)[0]
    suffix = ','.join(_local_token(n) for n in sorted(nodes, key=_id_order))
    return f'{base}~{suffix}'


def _support_distances(graph, sources):
    dist = {}
    frontier = []
    for node in sources:
        if node in graph and node not in dist:
            dist[node] = 0
            frontier.append(node)
    index = 0
    while index < len(frontier):
        node = frontier[index]
        index += 1
        step = dist[node] + 1
        for nbr in graph.neighbors(node):
            if nbr not in dist:
                dist[nbr] = step
                frontier.append(nbr)
    return dist


def _stereo_stays_inside(template, included):
    """Real tetrahedral or double-bond stereo must keep every reference in the slice."""
    for node in included:
        if template.nodes[node].get('chirality', 'CHI_UNSPECIFIED') == 'CHI_UNSPECIFIED':
            continue
        for ref in template.nodes[node].get('stereo_neighbors') or ():
            if ref not in included:
                return False
    for a, b, attrs in template.edges(data=True):
        if attrs.get('stereo', 'STEREONONE') == 'STEREONONE':
            continue
        refs = list(attrs.get('stereo_atoms') or ())
        begin = attrs.get('stereo_begin')
        if begin is not None:
            refs.append(begin)
        if (a in included) != (b in included) or any(ref not in included for ref in refs):
            return False
    return True


def _static_window(template, connections, ports, host, sources, radius, external):
    """Keep the part of a static block inside the support radius.

    Blocks that already publish ``new_ports`` are one repeat and are not
    sliced. A positive radius pastes only atoms within that distance of the
    reactive support and writes a continuation port on every heavy bond that
    leaves the slice. Radius 0 still resolves the whole attached block.
    Returns ``stop`` when the block is entirely outside the radius, ``full``
    when the historical whole-block paste should run, or ``slice``.
    """
    if any(_local_token(node) is None for node in template):
        return ('full',)
    dist = _support_distances(host, sources)
    local_dist = {}
    queue = []
    for port in ports:
        local = connections.get(port['id'])
        start = dist.get(port['anchor_map'])
        if start is None or local not in template:
            continue
        arrived = start + 1
        if arrived <= radius and arrived < local_dist.get(local, radius + 1):
            local_dist[local] = arrived
            queue.append(local)
    if not local_dist:
        return ('stop',)
    index = 0
    while index < len(queue):
        node = queue[index]
        index += 1
        base = local_dist[node]
        for nbr in template.neighbors(node):
            if template.nodes[nbr].get('element') == 'H':
                continue
            arrived = base + 1
            if arrived <= radius and arrived < local_dist.get(nbr, radius + 1):
                local_dist[nbr] = arrived
                queue.append(nbr)
    included = set(local_dist)
    for node in list(included):
        for nbr in template.neighbors(node):
            if template.nodes[nbr].get('element') == 'H':
                included.add(nbr)
    if any(connections.get(port['id']) not in included for port in ports):
        return ('full',)
    excluded = set(template) - included
    if not excluded or not _stereo_stays_inside(template, included):
        return ('full',)
    new_ports = []
    seen = set()
    for comp in nx.connected_components(template.subgraph(excluded)):
        comp = set(comp)
        remainder = _remainder_id(external, comp)
        for a, b, attrs in template.edges(data=True):
            if (a in included) == (b in included):
                continue
            outer, inner = (a, b) if a in included else (b, a)
            if inner not in comp:
                continue
            port_id = _namespaced_cut_id(external, outer, inner)
            if port_id in seen:
                continue
            seen.add(port_id)
            new_ports.append({'id': port_id, 'anchor': outer, 'external_id': remainder,
                              'bond_order': attrs.get('order', 1)})
    window = _copy_graph(template.subgraph(included).copy())
    kept = {port['id']: connections[port['id']] for port in ports}
    return ('slice', window, kept, new_ports)


def _explicit_finite_instance(metadata, external):
    # Composite providers prefix both ports and instances with their owning
    # source namespace; merge_contexts preserves the original real atom IDs.
    if metadata.get('model') == 'explicit_finite_context':
        return True
    namespace, sep, inner = external.partition('::')
    if not sep:
        return False
    sources = [record['metadata'] for record in metadata.get('merged_sources', ())
               if record.get('namespace') == namespace]
    return bool(sources) and all(_explicit_finite_instance(item, inner) for item in sources)


def _provider_hash(content):
    try:
        encoded = json.dumps(content, ensure_ascii=True, sort_keys=True,
                             separators=(',', ':'), allow_nan=False).encode('ascii')
    except (TypeError, ValueError) as exc:
        raise PolymerContextError('Provider definition must be finite and JSON serializable') from exc
    return hashlib.sha256(encoded).hexdigest()


def serialize_provider(provider):
    """Return a content-addressed, lossless built-in provider definition.

    Built-in providers are immutable after construction, so the serialized
    record is cached on the instance. Context copies were rehashing the same
    template on every candidate.

    External providers may expose ``to_provider_content()`` for inspection,
    but automatic checkpoint restoration requires a registered built-in kind.
    A provider identifier by itself is never a content identity.
    """
    if provider is None:
        return None
    cached = getattr(provider, '_serialized_provider', None)
    if cached is not None:
        return cached
    if isinstance(provider, StaticBlockProvider):
        blocks = []
        for external, definition in sorted(provider.blocks.items()):
            if not isinstance(external, str):
                raise PolymerContextError('Static external IDs must be strings')
            item = {k: deepcopy(v) for k, v in definition.items()
                    if k not in ('graph', 'connections')}
            item['external_id'] = external
            item['graph'] = _provider_graph_data(definition['graph'])
            item['connections'] = [{'port_id': k, 'local_id': _local_id(v)}
                                   for k, v in sorted(definition['connections'].items())]
            blocks.append(item)
        content = {'kind': 'static', 'identifier': provider.identifier, 'blocks': blocks}
    elif isinstance(provider, RepeatingChainProvider):
        templates = []
        for name, definition in sorted(provider.templates.items()):
            item = {k: deepcopy(v) for k, v in definition.items() if k != 'graph'}
            item.update(name=name, graph=_provider_graph_data(definition['graph']))
            for side in ('left', 'right'):
                if item.get(side) is not None:
                    _local_id(item[side])
                else:
                    item[side] = None
            templates.append(item)
        content = {'kind': 'repeating_chain', 'identifier': provider.identifier,
                   'chain_id': provider.chain_id, 'sequence': list(provider.sequence),
                   'templates': templates}
    elif hasattr(provider, 'to_provider_content'):
        content = deepcopy(provider.to_provider_content())
        if not isinstance(content, dict) or content.get('identifier') != provider.identifier:
            raise PolymerContextError('Custom provider content must identify its provider')
    else:
        raise PolymerContextError('Provider has no serializable content; checkpoint unavailable')
    record = {'version': 'polymer-provider-v1', 'content': content,
              'sha256': _provider_hash(content)}
    if isinstance(provider, (StaticBlockProvider, RepeatingChainProvider)):
        provider._serialized_provider = record
    return record


def boundary_provenance(descriptor, port):
    """Classify an actual port, not an unlabeled dummy or a guessed end cap."""
    snapshot = descriptor.get('snapshot') or {}
    content = (descriptor.get('provider') or {}).get('content') or {}
    external = port.get('external_id', '')
    namespace = (snapshot.get('metadata') or {}).get('map_namespace', '')
    while content.get('kind') == 'composite':
        ns, sep, inner = external.partition('::')
        matches = [m for m in content.get('members', []) if m.get('namespace') == ns]
        if not sep or len(matches) != 1:
            return 'unknown', namespace, external
        namespace, external = ns, inner
        content = (matches[0].get('provider') or {}).get('content') or {}
    if content.get('kind') in ('repeating_chain', 'periodic_network'):
        return 'infinite', namespace, external
    if content.get('kind') == 'static':
        # A radius slice keeps the same static block and names the omitted
        # remainder ``block~local,ids``. That cut is still this block.
        base = external.split('~', 1)[0]
        if any(b.get('external_id') in (external, base) for b in content.get('blocks', [])):
            return 'finite', namespace, external
    if not content and str(snapshot.get('provider_id','')).startswith('repeat-chain-v1'):
        return 'infinite', namespace, external
    return 'unknown', namespace, external


def resolved_boundary_ports(mol, ports):
    """Match tracked stubs by exact ID; only an unambiguous legacy anchor may fall back."""
    dummies = [a for a in mol.GetAtoms() if a.GetAtomicNum() == 0 and a.GetDegree() == 1]
    anchors = {a.GetIdx(): next(iter(a.GetNeighbors())).GetAtomMapNum() for a in dummies}
    for atom in dummies:
        index = atom.GetIdx()
        anchor = anchors[index]
        candidates = [p for p in ports if p.get('anchor_map') == anchor]
        if atom.HasProp('_PolymerBoundaryPort'):
            identifier = atom.GetProp('_PolymerBoundaryPort')
            candidates = [p for p in candidates if p.get('id') == identifier]
        elif not anchor or sum(v == anchor for v in anchors.values()) != 1:
            continue
        if len(candidates) == 1:
            yield index, candidates[0]


def deserialize_provider(record):
    """Restore a built-in provider only after verifying its full content."""
    if record is None:
        return None
    if (not isinstance(record, dict) or record.get('version') != 'polymer-provider-v1'
            or not isinstance(record.get('content'), dict)
            or record.get('sha256') != _provider_hash(record['content'])):
        raise PolymerContextError('Provider content or SHA-256 mismatch')
    data = record['content']
    if data.get('kind') == 'static':
        blocks = {}
        for item in data['blocks']:
            external = item['external_id']
            if external in blocks:
                raise PolymerContextError('Duplicate static provider external ID')
            body = {k: deepcopy(v) for k, v in item.items()
                    if k not in ('external_id', 'graph', 'connections')}
            connections = {}
            for connection in item['connections']:
                key = connection['port_id']
                if key in connections:
                    raise PolymerContextError('Duplicate static provider port connection')
                connections[key] = _local_id(connection['local_id'])
            body.update(graph=_provider_graph_from_data(item['graph']), connections=connections)
            blocks[external] = body
        return StaticBlockProvider(blocks, identifier=data['identifier'])
    if data.get('kind') == 'repeating_chain':
        templates = {}
        for item in data['templates']:
            name = item['name']
            if name in templates:
                raise PolymerContextError('Duplicate repeating template name')
            body = {k: deepcopy(v) for k, v in item.items() if k not in ('name', 'graph')}
            body['graph'] = _provider_graph_from_data(item['graph'])
            templates[name] = body
        return RepeatingChainProvider(templates, tuple(data['sequence']),
                                      chain_id=data['chain_id'], identifier=data['identifier'])
    if data.get('kind') == 'periodic_network':
        return PeriodicNetworkProvider(_provider_graph_from_data(data['graph']), data['ports'],
            data['connections'], identifier=data['identifier'])
    if data.get('kind') == 'composite':
        from .context_merge import CompositeProvider
        return CompositeProvider.from_provider_content(data)
    raise PolymerContextError('Provider kind is not registered for checkpoint restoration')


def _order(value):
    if isinstance(value, bool) or value not in (0, 1, 1.5, 2, 3):
        raise PolymerContextError('Bond order must be 0, 1, 1.5, 2 or 3')
    return value


def _charge(attrs):
    formal, legacy = attrs.get('formal_charge'), attrs.get('charge')
    if formal is not None and legacy is not None and formal != legacy:
        raise PolymerContextError('Conflicting formal_charge and charge fields')
    value = formal if formal is not None else legacy if legacy is not None else 0
    if isinstance(value, bool) or not isinstance(value, int):
        raise PolymerContextError('Formal charge must be an integer')
    return value


def _validate_graph(graph):
    for node, attrs in graph.nodes(data=True):
        if isinstance(node, bool) or not isinstance(node, int) or node <= 0:
            raise PolymerContextError('Each real atom needs a positive integer map ID')
        if not isinstance(attrs.get('element'), str) or not attrs['element'] or attrs['element'] == '*':
            raise PolymerContextError('Each node must be a real chemical element, not a boundary stub')
        if attrs.get('atom_map', node) != node:
            raise PolymerContextError('Node ID and atom_map differ')
        _charge(attrs)
    for a, b, attrs in graph.edges(data=True):
        if a == b or _order(attrs.get('order')) == 0:
            raise PolymerContextError('Invalid materialized bond')


def _validate_port(port, graph):
    port = deepcopy(port)
    if not isinstance(port.get('id'), str) or not port['id']:
        raise PolymerContextError('Each continuation needs a nonempty string ID')
    if port.get('anchor_map') not in graph:
        raise PolymerContextError('Continuation anchor is not in the current graph')
    if not isinstance(port.get('external_id'), str) or not port['external_id']:
        raise PolymerContextError('Each continuation needs an external instance identity')
    port['bond_order'] = _order(port.get('bond_order', 1))
    if not port['bond_order']:
        raise PolymerContextError('A continuation must carry a real nonzero bond order')
    if port.get('status', 'open') != 'open':
        raise PolymerContextError('Only open continuations belong in open_ports')
    port['status'] = 'open'
    return port


class StaticBlockProvider:
    """Provide user-supplied, explicitly connected external fragments.

    Each ``blocks[external_id]`` has a NetworkX ``graph`` with *local* atom
    IDs, ``connections`` mapping existing port IDs to local atom IDs, and an
    optional ``new_ports`` list. Each new port has ``id``, ``anchor`` (local
    ID), ``external_id``, ``bond_order`` and optional ``reciprocal_id``. The
    latter names the old port consumed when the two sides of a bond meet.
    A block is instantiated once per external ID, even if reached by several
    ports at different times.
    """

    def __init__(self, blocks, identifier='static-blocks-v1'):
        self.blocks = deepcopy(blocks)
        self.identifier = str(identifier)

    def resolve(self, external_id):
        if not isinstance(external_id, str) or not external_id:
            return None
        base, sep, kept = external_id.partition('~')
        spec = self.blocks.get(base if sep else external_id)
        if spec is None:
            return None
        if not sep:
            return deepcopy(spec)
        graph = spec['graph']
        selected = []
        for token in kept.split(','):
            if not token:
                return None
            node = token if token in graph else None
            if node is None and token.lstrip('-').isdigit():
                number = int(token)
                if number in graph:
                    node = number
            if node is None or node in selected:
                return None
            selected.append(node)
        wanted = set(selected)
        if kept != ','.join(_local_token(n) for n in sorted(wanted, key=_id_order)):
            return None
        if not nx.is_connected(graph.subgraph(wanted)):
            return None
        connections = {}
        for a, b in graph.edges():
            if (a in wanted) == (b in wanted):
                continue
            inner, outer = (a, b) if a in wanted else (b, a)
            connections[_cut_port_id(base, outer, inner)] = inner
        body = {k: deepcopy(v) for k, v in spec.items() if k not in ('graph', 'connections', 'new_ports')}
        body['graph'] = _copy_graph(graph.subgraph(wanted).copy())
        body['connections'] = connections
        return body


class RepeatingChainProvider:
    """Lazy infinite linear repeat instances with a periodic sequence.

    ``templates[name]`` contains ``graph`` and ``left`` and/or ``right`` local
    atom IDs. A missing side is a real chain end already written in the
    template. Explicit hydrogens are part of the supplied repeat graph.
    ``sequence`` is an
    ordered nonempty tuple, e.g. ``('A', 'B')`` for an alternating copolymer.
    More complex networks can use StaticBlockProvider or a provider with the
    same ``resolve`` interface and explicit shared external IDs.
    """

    def __init__(self, templates, sequence, chain_id='polymer', identifier=None):
        if not templates or not sequence or any(name not in templates for name in sequence):
            raise PolymerContextError('Sequence must name existing repeat templates')
        if not isinstance(chain_id, str) or not chain_id or ':' in chain_id:
            raise PolymerContextError('chain_id must be a nonempty string without colon')
        self.templates = deepcopy(templates)
        self.sequence = tuple(sequence)
        self.chain_id = chain_id
        self.identifier = identifier or 'repeat-chain-v1:' + chain_id
        for template in self.templates.values():
            graph = _copy_graph(template['graph'])
            left, right = template.get('left'), template.get('right')
            if not graph or (left is None and right is None):
                raise PolymerContextError('A repeat needs one or two continuation anchors')
            if (left is not None and left not in graph) or (right is not None and right not in graph):
                raise PolymerContextError('Repeat anchor missing from template graph')
            if any(attrs.get('element') in (None, '', '*') for _, attrs in graph.nodes(data=True)):
                raise PolymerContextError('Repeat templates contain real atoms only')
            for _, _, attrs in graph.edges(data=True):
                if not _order(attrs.get('order')):
                    raise PolymerContextError('Invalid repeat-template bond')

    def instance_id(self, index):
        if isinstance(index, bool) or not isinstance(index, int):
            raise PolymerContextError('Repeat index must be an integer')
        return f'{self.chain_id}:{index}'

    def port_id(self, index, direction):
        if direction not in ('left', 'right'):
            raise PolymerContextError('Direction must be left or right')
        return f'{self.instance_id(index)}:{direction}'

    def resolve(self, external_id):
        prefix = self.chain_id + ':'
        if not isinstance(external_id, str) or not external_id.startswith(prefix):
            return None
        try:
            index = int(external_id[len(prefix):])
        except ValueError:
            return None
        if external_id != self.instance_id(index):
            return None
        name = self.sequence[index % len(self.sequence)]
        template = self.templates[name]
        left, right = template.get('left'), template.get('right')
        connections, new_ports = {}, []
        if left is not None:
            connections[self.port_id(index - 1, 'right')] = left
            new_ports.append({'id': self.port_id(index, 'left'), 'anchor': left,
                              'external_id': self.instance_id(index - 1), 'bond_order': 1,
                              'reciprocal_id': self.port_id(index - 1, 'right')})
        if right is not None:
            connections[self.port_id(index + 1, 'left')] = right
            new_ports.append({'id': self.port_id(index, 'right'), 'anchor': right,
                              'external_id': self.instance_id(index + 1), 'bond_order': 1,
                              'reciprocal_id': self.port_id(index + 1, 'left')})
        return {'graph': _copy_graph(template['graph']), 'connections': connections,
                'new_ports': new_ports, 'template_name': name}

    def seed(self, index=0, *, atom_budget=500, reserved_maps=(), metadata=None):
        """Materialize one repeat. Each present anchor stays an open continuation."""
        external = self.instance_id(index)
        spec = self.resolve(external)
        local_graph = spec['graph']
        reserved = _validate_reserved(reserved_maps)
        assigned = _allocate_maps(len(local_graph), reserved)
        local_to_map = dict(zip(sorted(local_graph.nodes, key=_id_order), assigned))
        graph = nx.relabel_nodes(local_graph, local_to_map, copy=True)
        _remap_stereo_graph(graph, local_to_map)
        for local, mapping in local_to_map.items():
            graph.nodes[mapping]['atom_map'] = mapping
            graph.nodes[mapping]['polymer_origin'] = {'external_id': external, 'local_id': local}
        ports = []
        for p in spec['new_ports']:
            port = {k: deepcopy(v) for k, v in p.items() if k not in ('anchor', 'reciprocal_id')}
            port['anchor_map'] = local_to_map[p['anchor']]
            ports.append(port)
        return PolymerContext(graph, set(graph), open_ports=ports, provider=self,
                              atom_budget=atom_budget, reserved_maps=reserved,
                              metadata=metadata,
                              instances={external: local_to_map})


def _validate_reserved(reserved_maps):
    result = set(reserved_maps)
    if any(isinstance(x, bool) or not isinstance(x, int) or x <= 0 for x in result):
        raise PolymerContextError('Reserved atom maps must be positive integers')
    return result


def _allocate_maps(count, used):
    cursor = max(used, default=0) + 1
    values = []
    while len(values) < count:
        if cursor not in used:
            values.append(cursor)
        cursor += 1
    return values


class PolymerContext:
    """Current real graph, active window, open ports, and expansion history."""

    def __init__(self, graph, active, *, open_ports=(), provider=None,
                 atom_budget=500, reserved_maps=(), metadata=None,
                 instances=None, ledger=(), provider_id=None, provider_sha256=None,
                 map_allocator=None):
        self.graph = _copy_graph(graph)
        _validate_graph(self.graph)
        self.active = set(active)
        if not self.active <= set(self.graph):
            raise PolymerContextError('An active atom is absent from the current graph')
        if isinstance(atom_budget, bool) or not isinstance(atom_budget, int) or atom_budget < len(self.graph):
            raise PolymerContextError('Atom budget must accommodate the initial materialized graph')
        self.atom_budget = atom_budget
        self.reserved_maps = _validate_reserved(reserved_maps)
        if self.reserved_maps & set(self.graph):
            raise PolymerContextError('Reserved maps overlap the current graph')
        ports = [_validate_port(p, self.graph) for p in open_ports]
        if len({p['id'] for p in ports}) != len(ports):
            raise PolymerContextError('Continuation port IDs must be unique')
        self.open_ports = {p['id']: p for p in ports}
        self.provider = provider
        supplied_id = None if provider is None else getattr(provider, 'identifier', None)
        if provider is not None and (not isinstance(supplied_id, str) or not supplied_id):
            raise PolymerContextError('Provider must expose a stable nonempty identifier')
        if provider_id and supplied_id and provider_id != supplied_id:
            raise PolymerContextError('Provider identity differs from the saved context')
        self.provider_id = provider_id or supplied_id
        if provider is None:
            actual_digest = None
        elif isinstance(provider, (StaticBlockProvider, RepeatingChainProvider)) or hasattr(provider, 'to_provider_content'):
            actual_digest = serialize_provider(provider)['sha256']
        else:
            actual_digest = None  # Runtime-only provider; checkpointing must refuse it.
        if provider_sha256 and provider is not None and actual_digest != provider_sha256:
            raise PolymerContextError('Provider content differs from the saved context')
        self.provider_sha256 = provider_sha256 or actual_digest
        if map_allocator is not None and not callable(map_allocator):
            raise PolymerContextError('A runtime atom-map allocator must be callable')
        self._map_allocator = map_allocator
        self.metadata = deepcopy(metadata or {})
        self.instances = deepcopy(instances or {})
        self.ledger = deepcopy(list(ledger))
        self._validate_instances()
        # The graph is built from typed attributes. Metadata, the ledger and
        # continuation ports are the caller-supplied JSON fields.
        try:
            json.dumps({'metadata': self.metadata, 'ledger': self.ledger,
                        'open_ports': list(self.open_ports.values())}, ensure_ascii=False)
        except (TypeError, ValueError) as exc:
            raise PolymerContextError('Context metadata must be JSON serializable') from exc

    def _validate_instances(self):
        all_maps = []
        for external, mapping in self.instances.items():
            if not isinstance(external, str) or not external or not isinstance(mapping, dict):
                raise PolymerContextError('Invalid external instance identity/mapping')
            if not set(mapping.values()) <= set(self.graph):
                raise PolymerContextError('Instance references an absent materialized atom')
            all_maps += list(mapping.values())
        if len(all_maps) != len(set(all_maps)):
            raise PolymerContextError('Materialized instances share an atom identity')

    def snapshot(self):
        """JSON-compatible complete current graph and port state."""
        return {'version': 'polymer-context-v1',
                'nodes': [{'map': node, 'attrs': _copy_value(attrs)}
                          for node, attrs in sorted(self.graph.nodes(data=True))],
                'bonds': [{'a': min(a, b), 'b': max(a, b), 'attrs': _copy_value(attrs)}
                          for a, b, attrs in sorted(self.graph.edges(data=True),
                              key=lambda e: (min(e[0], e[1]), max(e[0], e[1])))],
                'graph_attrs': deepcopy(self.graph.graph),
                'active': sorted(self.active),
                'open_ports': [deepcopy(self.open_ports[key]) for key in sorted(self.open_ports)],
                'provider_id': self.provider_id,
                'provider_sha256': self.provider_sha256,
                'atom_budget': self.atom_budget, 'reserved_maps': sorted(self.reserved_maps),
                'metadata': deepcopy(self.metadata), 'expansion_ledger': deepcopy(self.ledger),
                'instances': [{'external_id': key,
                               'atoms': [{'local_id': local, 'map': mapping}
                                         for local, mapping in sorted(value.items(), key=lambda x: _id_order(x[0]))]}
                              for key, value in sorted(self.instances.items())]}

    @classmethod
    def from_snapshot(cls, snapshot, *, provider=None):
        if snapshot.get('version') != 'polymer-context-v1':
            raise PolymerContextError('Unsupported context snapshot version')
        graph = nx.Graph(**deepcopy(snapshot.get('graph_attrs', {})))
        for item in snapshot['nodes']:
            if item['map'] in graph:
                raise PolymerContextError('Duplicate atom map in snapshot')
            graph.add_node(item['map'], **_copy_value(item['attrs']))
        for item in snapshot['bonds']:
            if item['a'] not in graph or item['b'] not in graph or graph.has_edge(item['a'], item['b']):
                raise PolymerContextError('Invalid or duplicated snapshot bond')
            graph.add_edge(item['a'], item['b'], **_copy_value(item['attrs']))
        instances = {}
        for instance in snapshot.get('instances', []):
            if instance['external_id'] in instances:
                raise PolymerContextError('Duplicate external instance')
            mapping = {}
            for atom in instance['atoms']:
                if atom['local_id'] in mapping:
                    raise PolymerContextError('Duplicate local atom identity')
                mapping[atom['local_id']] = atom['map']
            instances[instance['external_id']] = mapping
        return cls(graph, snapshot['active'], open_ports=snapshot['open_ports'], provider=provider,
                   atom_budget=snapshot['atom_budget'], reserved_maps=snapshot['reserved_maps'],
                   metadata=snapshot.get('metadata'), instances=instances,
                   ledger=snapshot.get('expansion_ledger', ()), provider_id=snapshot.get('provider_id'),
                   provider_sha256=snapshot.get('provider_sha256'))

    def _copy(self):
        result = self.from_snapshot(self.snapshot(), provider=self.provider)
        result._map_allocator = self._map_allocator
        return result

    def components(self):
        """Open ports make a graph component an incomplete polymer region."""
        result = []
        for atoms in sorted(nx.connected_components(self.graph), key=lambda c: min(c)):
            ports = [deepcopy(p) for p in self.open_ports.values() if p['anchor_map'] in atoms]
            result.append({'atoms': sorted(atoms), 'kind': 'polymer_region' if ports else 'complete_species',
                           'open_ports': sorted(ports, key=lambda p: p['id'])})
        return result

    def boundary_edges(self):
        """Existing A/F bonds and external continuation ports are distinct."""
        real = []
        for a, b, attrs in self.graph.edges(data=True):
            if (a in self.active) == (b in self.active):
                continue
            active, frozen = (a, b) if a in self.active else (b, a)
            real.append({'active_atom': active, 'frozen_atom': frozen, 'bond_order': attrs['order']})
        return {'real_cross_boundary_bonds': sorted(real, key=lambda x: (x['active_atom'], x['frozen_atom'])),
                'open_continuations': [deepcopy(self.open_ports[k]) for k in sorted(self.open_ports)]}

    def _expand_instance(self, external, *, support=None, support_radius=0):
        ports = sorted((deepcopy(p) for p in self.open_ports.values() if p['external_id'] == external),
                       key=lambda p: p['id'])
        if not ports:
            return False
        if external in self.metadata.get('retired_instances', ()) and external not in self.instances:
            raise WindowInsufficient('External instance was detached; its existing atom identities must be reconnected: ' + external)
        if self.provider is None:
            # An open * with nothing beyond it is the written chain end.
            # Do not invent atoms there, and do not fail the local step.
            return False
        spec = self.provider.resolve(external)
        if spec is None:
            # Same marker: no external block is attached to this *.
            return False
        try:
            template = _copy_graph(spec['graph'])
            connections = spec['connections']
            new_ports = spec.get('new_ports', ())
        except (KeyError, TypeError) as exc:
            raise WindowInsufficient('Incomplete external instance definition: ' + external) from exc
        if not template or not isinstance(connections, dict):
            raise WindowInsufficient('Empty or invalid external instance: ' + external)
        if any(p['id'] not in connections or connections[p['id']] not in template for p in ports):
            raise WindowInsufficient('An external port has no defined connection: ' + external)
        if any(attrs.get('element') in (None, '', '*') for _, attrs in template.nodes(data=True)):
            raise WindowInsufficient('External instance must contain real atoms only')
        for a, b, attrs in template.edges(data=True):
            if a == b or not _order(attrs.get('order')):
                raise WindowInsufficient('Invalid external bond: ' + external)
        explicit_finite = _explicit_finite_instance(self.metadata, external)
        if support_radius and not new_ports and external not in self.instances:
            decision = _static_window(template, connections, ports, self.graph,
                                      set(support or ()), support_radius, external)
            if decision[0] == 'stop':
                return False
            if decision[0] == 'slice':
                template, connections, new_ports = decision[1], decision[2], decision[3]
        existing = external in self.instances
        if existing:
            local_to_map = self.instances[external]
            if set(local_to_map) != set(template):
                # A radius slice of this block is already in the graph. Keep
                # those atoms. Do not replace the slice and do not abort the
                # other ports on this atom.
                if set(local_to_map) < set(template):
                    return False
                raise WindowInsufficient('External instance template changed: ' + external)
            added = []
        else:
            if len(self.graph) + len(template) > self.atom_budget:
                raise WindowInsufficient('Materialized atom budget exhausted')
            local_nodes = sorted(template.nodes, key=_id_order)
            used = set(self.graph) | self.reserved_maps
            allocated = (list(self._map_allocator(external, local_nodes, used))
                         if self._map_allocator is not None else _allocate_maps(len(local_nodes), used))
            if (len(allocated) != len(local_nodes) or len(set(allocated)) != len(allocated)
                    or any(isinstance(x, bool) or not isinstance(x, int) or x <= 0 or x in used
                           for x in allocated)):
                raise WindowInsufficient('Runtime allocator supplied colliding or invalid atom maps')
            local_to_map = dict(zip(local_nodes, allocated))
            # Explicit finite contexts partition one originally mapped graph.
            # A bordering atom can refer to the original ID of its neighbor
            # across a cut. Only the actual reciprocal port establishes that
            # identity, never the presence of an equal integer in the mixture.
            boundary = {}
            if explicit_finite:
                for port in ports:
                    anchor, local = port['anchor_map'], connections[port['id']]
                    if local != anchor:
                        boundary.setdefault(local, {})[anchor] = anchor
                        # A later slice still names the original map of the
                        # atom that was materialized on an earlier step.
                        origin = self.graph.nodes[anchor].get('polymer_origin') or {}
                        original = origin.get('local_id')
                        if type(original) is int and original != anchor:
                            boundary.setdefault(local, {})[original] = anchor
            _remap_stereo_graph(template, local_to_map, boundary)
            remapped_template = nx.relabel_nodes(template, local_to_map, copy=True)
            identity = (self.provider.instance_identity(external)
                        if hasattr(self.provider, 'instance_identity') else None)
            namespace, origin_external = (identity if identity is not None else
                                          (self.metadata.get('map_namespace'), external))
            for local in local_nodes:
                attrs = deepcopy(remapped_template.nodes[local_to_map[local]])
                attrs['atom_map'] = local_to_map[local]
                attrs['polymer_origin'] = {'external_id': origin_external, 'local_id': local}
                if namespace:
                    attrs['polymer_origin']['namespace'] = namespace
                self.graph.add_node(local_to_map[local], **attrs)
            for a, b, attrs in remapped_template.edges(data=True):
                self.graph.add_edge(a, b, **deepcopy(attrs))
            self.instances[external] = deepcopy(local_to_map)
            added = sorted(allocated)
        consumed = set()
        attachments = []
        for port in ports:
            anchor, other = port['anchor_map'], local_to_map[connections[port['id']]]
            if anchor == other or self.graph.has_edge(anchor, other):
                raise WindowInsufficient('Continuation would duplicate an existing bond: ' + port['id'])
            # Retained center stereo still uses original exterior IDs in
            # explicit finite context snapshots. Replace the particular missing
            # neighbor using the newly proven port attachment. Existing real
            # neighbors are not rewritten when an original ID equals a global
            # map already present in this component.
            if explicit_finite:
                source_neighbor = connections[port['id']]
                if source_neighbor != other and not self.graph.has_edge(anchor, source_neighbor):
                    attrs = self.graph.nodes[anchor]
                    if source_neighbor in attrs.get('stereo_neighbors', ()):
                        attrs['stereo_neighbors'] = [other if n == source_neighbor else n
                                                    for n in attrs['stereo_neighbors']]
                    for a, b, stereo in self.graph.edges(anchor, data=True):
                        saved = stereo.get('stereo_atoms')
                        if saved and len(saved) == 2:
                            index = 0 if stereo.get('stereo_begin') == anchor else 1
                            if saved[index] == source_neighbor:
                                stereo['stereo_atoms'] = list(saved)
                                stereo['stereo_atoms'][index] = other
            self.graph.add_edge(anchor, other, order=port['bond_order'])
            consumed.add(port['id'])
            attachments.append({'port_id': port['id'], 'anchor_map': anchor,
                                'external_atom_map': other, 'bond_order': port['bond_order']})
        for port_id in consumed:
            del self.open_ports[port_id]
        created = []
        if not existing:
            for raw in new_ports:
                if raw.get('reciprocal_id') in consumed:
                    continue
                if raw.get('anchor') not in local_to_map:
                    raise WindowInsufficient('A new continuation anchor is absent: ' + external)
                port = {k: deepcopy(v) for k, v in raw.items() if k not in ('anchor', 'reciprocal_id')}
                port['anchor_map'] = local_to_map[raw['anchor']]
                port = _validate_port(port, self.graph)
                if port['id'] in self.open_ports:
                    raise WindowInsufficient('A continuation ID was reused: ' + port['id'])
                self.open_ports[port['id']] = port
                created.append(port['id'])
        self.ledger.append({'event': 'real_continuation_materialized', 'external_id': external,
                            'provider_id': self.provider_id, 'previous_instance_reused': existing,
                            'added_atom_maps': added, 'attachments': attachments,
                            'new_port_ids': sorted(created),
                            'local_to_global': [{'local_id': x, 'map': local_to_map[x]}
                                                for x in sorted(local_to_map, key=_id_order)]})
        return True

    def materialize(self, required, radius=0, *, activate=None, only_external_ids=None):
        """Resolve required structure and return a new, enqueueable context.

        Ports attached to every required/context atom are resolved before
        traversal; attached explicit H atoms are exposed, never invented.
        The original state is retained if any external block is unknown or
        the materialized-atom budget would be exceeded. When ``activate`` is
        provided it is a subset of ``required``: the complete required support
        is materialized, but only the radius around these actual reaction
        centers becomes active. With ``activate=None`` the historical behavior
        of activating the entire support is retained. A positive radius pastes
        a static block only through that distance and leaves a new open
        continuation where the block continues. Radius 0 still resolves the
        whole attached block. Providers that already emit continuation ports
        are unchanged.
        """
        required = set(required)
        if activate is not None:
            activate = set(activate)
            if not activate <= required:
                raise PolymerContextError('Activated centers must belong to required support')
        if isinstance(radius, bool) or not isinstance(radius, int) or radius < 0:
            raise PolymerContextError('radius must be a nonnegative integer')
        if not required <= set(self.graph):
            return self._unresolved('Required atom is not yet mapped')
        candidate = self._copy()
        before_nodes, before_active, prior_ledger = set(candidate.graph), set(candidate.active), len(candidate.ledger)
        support, frontier = set(required), set(required)
        try:
            for depth in range(radius + 1):
                if _search_stopped():
                    return _cancelled_window(self)
                # Resolve every shared external instance touching this shell;
                # newly introduced ports on an already visited atom are also
                # resolved before this atom is considered complete.
                while True:
                    if _search_stopped():
                        return _cancelled_window(self)
                    external = sorted({p['external_id'] for p in candidate.open_ports.values()
                                       if p['anchor_map'] in frontier})
                    if only_external_ids is not None:
                        allowed = {item for item in only_external_ids if isinstance(item, str)}
                        external = [item for item in external if item in allowed]
                    if not external:
                        break
                    progressed = False
                    for instance in external:
                        if _search_stopped():
                            return _cancelled_window(self)
                        progressed = candidate._expand_instance(
                            instance, support=required, support_radius=radius) or progressed
                    if not progressed:
                        break
                if depth < radius:
                    frontier = {v for u in frontier for v in candidate.graph.neighbors(u)} - support
                    support.update(frontier)
            support.update(v for u in list(support) for v in candidate.graph.neighbors(u)
                           if candidate.graph.nodes[v].get('element') == 'H')
            if activate is None:
                active_support = support
            else:
                active_support, frontier = set(activate), set(activate)
                for _ in range(radius):
                    if _search_stopped():
                        return _cancelled_window(self)
                    frontier = {v for u in frontier for v in candidate.graph.neighbors(u)} - active_support
                    active_support.update(frontier)
                active_support.update(v for u in list(active_support) for v in candidate.graph.neighbors(u)
                                      if candidate.graph.nodes[v].get('element') == 'H')
            candidate.active.update(active_support)
            _validate_graph(candidate.graph)
            candidate._validate_instances()
        except (WindowInsufficient, PolymerContextError, KeyError, TypeError) as exc:
            return self._unresolved(str(exc))
        return {'status': 'ready', 'context': candidate, 'snapshot': candidate.snapshot(),
                'added_atoms': sorted(set(candidate.graph) - before_nodes),
                'activated_atoms': sorted(candidate.active - before_active),
                'expansion_ledger': deepcopy(candidate.ledger[prior_ledger:])}

    def _unresolved(self, reason):
        return {'status': 'window_insufficient', 'reason': str(reason), 'context': None,
                'snapshot': self.snapshot(), 'added_atoms': [], 'activated_atoms': [],
                'expansion_ledger': []}

    def apply(self, edits, attrs=None, required=(), radius=0):
        """Apply validated graph edits transactionally to an expanded copy.

        This checks bond preconditions, immutable atom identities and total
        formal charge. Chemistry-specific valence/spin and event validity are
        the caller's separate responsibility. Breaking an internal bond does
        not turn either actual end into an artificial continuation port.
        """
        attrs = attrs or {}
        needed = set(required) | set(attrs)
        for edit in edits:
            needed.update((edit['a'], edit['b']))
        expanded = self.materialize(needed, radius)
        if expanded['status'] != 'ready':
            return expanded
        candidate = expanded['context']
        original_charge = sum(_charge(a) for _, a in candidate.graph.nodes(data=True))
        changed_atoms = set()
        for edit in edits:
            a, b = edit['a'], edit['b']
            before, after = _order(edit['before']), _order(edit['after'])
            current = candidate.graph.get_edge_data(a, b, {}).get('order', 0)
            if a == b or current != before:
                raise PolymerContextError('Bond edit precondition mismatch')
            if before != after:
                changed_atoms.update((a, b))
            if after:
                existing = deepcopy(candidate.graph.get_edge_data(a, b, {}))
                existing['order'] = after
                existing['aromatic'] = after == 1.5
                for key in ('stereo', 'stereo_atoms', 'stereo_begin', 'direction'):
                    existing.pop(key, None)
                candidate.graph.add_edge(a, b, **existing)
            elif candidate.graph.has_edge(a, b):
                candidate.graph.remove_edge(a, b)
        # A topological edit may change local stereochemistry. Preserve an
        # explicit product assignment supplied by the rule below; otherwise
        # clear the old configuration and identify the pending reassignment.
        for atom in changed_atoms:
            atom_attrs = candidate.graph.nodes[atom]
            if atom_attrs.get('chirality', 'CHI_UNSPECIFIED') != 'CHI_UNSPECIFIED':
                atom_attrs['chirality'] = 'CHI_UNSPECIFIED'
                atom_attrs.pop('stereo_neighbors', None)
                atom_attrs['stereo_needs_review'] = True
            for _, _, bond_attrs in candidate.graph.edges(atom, data=True):
                if bond_attrs.get('stereo', 'STEREONONE') != 'STEREONONE':
                    bond_attrs['stereo'] = 'STEREONONE'
                    bond_attrs.pop('stereo_atoms', None)
                    bond_attrs.pop('stereo_begin', None)
                    bond_attrs['stereo_needs_review'] = True
        for atom, changes in attrs.items():
            for immutable in ('element', 'isotope', 'atom_map', 'polymer_origin'):
                if immutable in changes and changes[immutable] != candidate.graph.nodes[atom].get(immutable):
                    raise PolymerContextError('A reaction cannot change atom identity or isotope')
            candidate.graph.nodes[atom].update(deepcopy(changes))
        _validate_graph(candidate.graph)
        if sum(_charge(a) for _, a in candidate.graph.nodes(data=True)) != original_charge:
            raise PolymerContextError('A reaction must conserve total formal charge')
        expanded['snapshot'] = candidate.snapshot()
        return expanded


def graph_from_mol(mol):
    """Convert already mapped, explicit-atom RDKit input without adding H."""
    graph = nx.Graph()
    for atom in mol.GetAtoms():
        mapping = atom.GetAtomMapNum()
        if mapping in graph or mapping <= 0 or atom.GetSymbol() == '*':
            raise PolymerContextError('Every real atom must have a unique positive mapping')
        attrs = {'element': atom.GetSymbol(), 'atom_map': mapping,
                 'isotope': atom.GetIsotope(), 'formal_charge': atom.GetFormalCharge(),
                 'radical_electrons': atom.GetNumRadicalElectrons(),
                 'aromatic': bool(atom.GetIsAromatic()), 'chirality': str(atom.GetChiralTag())}
        if attrs['chirality'] != 'CHI_UNSPECIFIED':
            attrs['stereo_neighbors'] = [neighbor.GetAtomMapNum() for neighbor in atom.GetNeighbors()]
        graph.add_node(mapping, **attrs)
    for bond in mol.GetBonds():
        stereo_atoms = [mol.GetAtomWithIdx(i).GetAtomMapNum() for i in bond.GetStereoAtoms()]
        graph.add_edge(bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum(),
                       order=bond.GetBondTypeAsDouble(), aromatic=bool(bond.GetIsAromatic()),
                       stereo=str(bond.GetStereo()), stereo_atoms=stereo_atoms,
                       stereo_begin=bond.GetBeginAtom().GetAtomMapNum())
    _validate_graph(graph)
    return graph


def graph_to_mol(context, *, include_boundary_stubs=False):
    """Render current atoms; optional RDKit ``*`` stubs are metadata only.

    With open continuations the caller must explicitly request placeholders.
    Stubs have map 0 and ``_PolymerBoundaryPort``; they are not real atoms,
    products, reactants, or inventory, and must never be passed as reactive
    centers. This function does not call AddHs or infer protonation.
    """
    if context.open_ports and not include_boundary_stubs:
        raise WindowInsufficient('Open continuations require boundary stubs or real expansion')
    rw = Chem.RWMol()
    indices = {}
    for mapping, attrs in sorted(context.graph.nodes(data=True)):
        atom = Chem.Atom(attrs['element'])
        atom.SetAtomMapNum(mapping)
        atom.SetNoImplicit(True)
        atom.SetFormalCharge(_charge(attrs))
        atom.SetNumRadicalElectrons(int(attrs.get('radical_electrons', 0)))
        atom.SetIsotope(int(attrs.get('isotope', 0)))
        atom.SetIsAromatic(bool(attrs.get('aromatic', False)))
        indices[mapping] = rw.AddAtom(atom)
    bond_types = {1: Chem.BondType.SINGLE, 1.5: Chem.BondType.AROMATIC,
                  2: Chem.BondType.DOUBLE, 3: Chem.BondType.TRIPLE}
    for a, b, attrs in context.graph.edges(data=True):
        rw.AddBond(indices[a], indices[b], bond_types[attrs['order']])
        if attrs.get('aromatic', False) or attrs['order'] == 1.5:
            rw.GetBondBetweenAtoms(indices[a], indices[b]).SetIsAromatic(True)
    if include_boundary_stubs:
        for p in context.open_ports.values():
            atom = Chem.Atom('*')
            atom.SetNoImplicit(True)
            atom.SetProp('_PolymerBoundaryPort', p['id'])
            atom.SetProp('_PolymerExternalInstance', p['external_id'])
            stub = rw.AddAtom(atom)
            rw.AddBond(indices[p['anchor_map']], stub, bond_types[p['bond_order']])
    for mapping, attrs in sorted(context.graph.nodes(data=True)):
        name = attrs.get('chirality', 'CHI_UNSPECIFIED')
        if name == 'CHI_UNSPECIFIED':
            continue
        if name not in Chem.ChiralType.names:
            raise PolymerContextError('Unsupported chiral tag: ' + str(name))
        atom = rw.GetAtomWithIdx(indices[mapping])
        saved = attrs.get('stereo_neighbors')
        current = [n.GetAtomMapNum() for n in atom.GetNeighbors()]
        if not saved or len(saved) != len(current) or set(saved) != set(current):
            atom.SetProp('_PolymerStereoPending', 'Neighbour identities differ or are not fully materialized')
            continue
        if name not in ('CHI_TETRAHEDRAL_CW', 'CHI_TETRAHEDRAL_CCW'):
            atom.SetProp('_PolymerStereoPending', 'Only tetrahedral neighbour parity is implemented')
            continue
        permutation = [saved.index(item) for item in current]
        inversions = sum(permutation[i] > permutation[j]
                         for i in range(len(permutation)) for j in range(i + 1, len(permutation)))
        if inversions % 2:
            name = ('CHI_TETRAHEDRAL_CCW' if name == 'CHI_TETRAHEDRAL_CW'
                    else 'CHI_TETRAHEDRAL_CW')
        atom.SetChiralTag(Chem.ChiralType.names[name])
    for a, b, attrs in context.graph.edges(data=True):
        name = attrs.get('stereo', 'STEREONONE')
        if name == 'STEREONONE':
            continue
        if name not in Chem.BondStereo.names:
            raise PolymerContextError('Unsupported bond stereo: ' + str(name))
        bond = rw.GetBondBetweenAtoms(indices[a], indices[b])
        stereo_atoms = attrs.get('stereo_atoms', [])
        if len(stereo_atoms) != 2 or any(x not in indices for x in stereo_atoms):
            bond.SetProp('_PolymerStereoPending', 'Stereo neighbours are not fully materialized')
            continue
        first, second = stereo_atoms
        if bond.GetBeginAtom().GetAtomMapNum() != attrs.get('stereo_begin'):
            first, second = second, first
        begin, end = bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()
        if not context.graph.has_edge(begin, first) or not context.graph.has_edge(end, second):
            bond.SetProp('_PolymerStereoPending', 'Stereo neighbours changed')
            continue
        bond.SetStereoAtoms(indices[first], indices[second])
        bond.SetStereo(Chem.BondStereo.names[name])
    mol = rw.GetMol()
    # RDKit stores E/Z on the double bond; SMILES serialization also needs
    # consistent direction flags on its neighbouring single bonds.
    Chem.SetDoubleBondNeighborDirections(mol)
    return mol


def _assign_continuation_maps(markers):
    """One or two * ports. An unmapped * takes the unused port number in atom order."""
    maps = [marker.GetAtomMapNum() for marker in markers]
    if len(markers) == 1:
        if maps[0] not in (0, 1, 2):
            raise PolymerContextError('A single continuation port is an unmapped *, [*:1], or [*:2]')
        if maps[0] == 0:
            markers[0].SetAtomMapNum(1)
        return
    if set(maps) == {0}:
        ordered = sorted(markers, key=lambda atom: atom.GetIdx())
        ordered[0].SetAtomMapNum(1)
        ordered[1].SetAtomMapNum(2)
    elif set(maps) == {0, 1}:
        next(atom for atom in markers if atom.GetAtomMapNum() == 0).SetAtomMapNum(2)
    elif set(maps) == {0, 2}:
        next(atom for atom in markers if atom.GetAtomMapNum() == 0).SetAtomMapNum(1)
    elif set(maps) != {1, 2}:
        raise PolymerContextError('Two continuation ports must be [*:1] and [*:2]')


def _repeat_smiles_template(value):
    """Convert one or two attachment markers to a real template.

    Each * is an infinite-chain continuation. Atoms without * are real atoms.
    """
    if not isinstance(value, str) or not value.strip():
        raise PolymerContextError('A repeat template must be a nonempty SMILES string')
    params = Chem.SmilesParserParams()
    params.removeHs = False
    mol = Chem.MolFromSmiles(value, params)
    if mol is None:
        raise PolymerContextError('Invalid repeat SMILES')
    markers = [a for a in mol.GetAtoms() if a.GetAtomicNum() == 0]
    if len(markers) not in (1, 2):
        raise PolymerContextError('A repeat needs one or two continuation markers. Each * is an infinite-chain continuation; atoms without * are real atoms.')
    _assign_continuation_maps(markers)
    marker_indices = {a.GetIdx() for a in markers}
    for marker in markers:
        if (marker.GetDegree() != 1 or marker.GetFormalCharge() or marker.GetIsotope()
                or marker.GetNumRadicalElectrons()):
            raise PolymerContextError('Each attachment marker must have one neutral, non-isotopic neighbor')
        bond = marker.GetBonds()[0]
        if bond.GetBondTypeAsDouble() != 1 or bond.GetBondDir() != Chem.BondDir.NONE:
            raise PolymerContextError('Repeat attachment currently requires a non-stereospecified single bond')
        if marker.GetNeighbors()[0].GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
            raise PolymerContextError('Stereochemistry at a continuation anchor requires explicit expanded context')
    for bond in mol.GetBonds():
        if (bond.GetStereo() != Chem.BondStereo.STEREONONE
                and any(i in marker_indices for i in bond.GetStereoAtoms())):
            raise PolymerContextError('Double-bond stereochemistry across a continuation is unresolved')
    # Compute real hydrogens while both continuation valences are represented
    # by markers; do not add hydrogens after deleting these markers.
    mol = Chem.AddHs(mol)
    original_maps = {}
    next_local = 1
    for atom in mol.GetAtoms():
        if not atom.GetAtomicNum():
            continue
        original_maps[next_local] = atom.GetAtomMapNum()
        atom.SetAtomMapNum(next_local)
        atom.SetNoImplicit(True)
        next_local += 1
    anchors = {marker.GetAtomMapNum(): marker.GetNeighbors()[0].GetAtomMapNum()
               for marker in mol.GetAtoms() if not marker.GetAtomicNum()}
    rw = Chem.RWMol(mol)
    for index in reversed([a.GetIdx() for a in rw.GetAtoms() if not a.GetAtomicNum()]):
        rw.RemoveAtom(index)
    graph = graph_from_mol(rw.GetMol())
    for local, original in original_maps.items():
        if original:
            graph.nodes[local]['template_input_map'] = original
    return {'graph': graph, 'left': anchors.get(1), 'right': anchors.get(2),
            'source_repeat_smiles': value}


def context_from_repeat_smiles(repeat_smiles_or_templates, sequence=None, *,
                               minimum_repeats=3, atom_budget=500,
                               reserved_maps=(), chain_id='polymer'):
    """Create a linear/periodic context with one or two continuation ports.

    A string names one repeat. A mapping names templates and ``sequence``
    gives their periodic order. Markers are never actual material atoms.
    A one-port repeat is the written structure and is not tiled.
    """
    if isinstance(minimum_repeats, bool) or not isinstance(minimum_repeats, int) or minimum_repeats < 1:
        raise PolymerContextError('minimum_repeats must be a positive integer')
    if isinstance(repeat_smiles_or_templates, str):
        raw = {'repeat': repeat_smiles_or_templates}
        if sequence is None:
            sequence = ('repeat',)
    elif isinstance(repeat_smiles_or_templates, dict) and repeat_smiles_or_templates:
        raw = repeat_smiles_or_templates
        if sequence is None:
            if len(raw) != 1:
                raise PolymerContextError('A multicomponent repeat requires an explicit sequence')
            sequence = tuple(raw)
    else:
        raise PolymerContextError('Repeat input must be a SMILES string or a named-template mapping')
    templates = {name: _repeat_smiles_template(value) for name, value in raw.items()}
    one_port = any(item.get('left') is None or item.get('right') is None for item in templates.values())
    if one_port and minimum_repeats != 1:
        raise PolymerContextError(
            'A repeat with one continuation port is the written structure and does not tile into further copies. '
            f'minimum_repeats is {minimum_repeats}; set it to 1, or write the longer chain in the SMILES.')
    provider = RepeatingChainProvider(templates, tuple(sequence), chain_id=chain_id)
    ctx = provider.seed(index=0, atom_budget=atom_budget, reserved_maps=reserved_maps,
                        metadata={'model': 'repeat_smiles', 'minimum_repeats': minimum_repeats})
    while len(ctx.instances) < minimum_repeats:
        if not ctx.open_ports:
            raise WindowInsufficient('The repeat exposes too few continuation instances')
        port = sorted(ctx.open_ports.values(), key=lambda p: p['id'])[0]
        result = ctx.materialize({port['anchor_map']})
        if result['status'] != 'ready':
            raise WindowInsufficient(result['reason'])
        if not result['added_atoms']:
            raise WindowInsufficient('Repeat materialization made no progress')
        ctx = result['context']
    from .chemical_state import validate_context_molecule
    validate_context_molecule(graph_to_mol(ctx, include_boundary_stubs=True),
                              list(ctx.open_ports.values()), state_scope='representation')
    return ctx


def periodic_links(ports, connections):
    """One reciprocal partner per port, shared by drawings and the material pool."""
    links = {}
    for c in connections:
        a, b, offset = c['a'], c['b'], c['offset']
        if (a == b or a not in ports or b not in ports or a in links or b in links
                or len(offset) != 3 or any(type(x) is not int for x in offset) or not any(offset)):
            raise PolymerContextError('Invalid periodic port connection')
        if ports[a]['order'] != ports[b]['order']:
            raise PolymerContextError('Paired bond orders differ')
        links[a] = (b, tuple(offset))
        links[b] = (a, tuple(-x for x in offset))
    if set(links) != set(ports):
        raise PolymerContextError('Every continuation needs an explicit reciprocal connection')
    return links


class PeriodicNetworkProvider:
    """Explicit multi-port unit cells; equal cell offsets share one instance.

    Port labels specify real missing bonds, never cap atoms. Every undirected
    connection has a reciprocal port and a nonzero integer cell translation.
    A one-axis cell describes a chain/ladder; more axes can describe a network.
    """
    def __init__(self, graph, ports, connections, identifier='drawn-periodic-network-v1'):
        self.graph=_copy_graph(graph);self.ports=deepcopy(ports)
        self.connections=deepcopy(connections);self.identifier=str(identifier)
        self.links = periodic_links(ports, connections)
        if any(p['anchor'] not in self.graph for p in self.ports.values()):raise PolymerContextError('Missing continuation anchor')

    def to_provider_content(self):
        return {'kind':'periodic_network','identifier':self.identifier,
                'graph':_provider_graph_data(self.graph),'ports':deepcopy(self.ports),
                'connections':deepcopy(self.connections)}

    @staticmethod
    def instance_id(cell):return 'cell:'+','.join(str(x) for x in cell)

    def resolve(self, external_id):
        try:
            if not external_id.startswith('cell:'):return None
            cell=tuple(int(x) for x in external_id[5:].split(','))
            if len(cell)!=3 or external_id!=self.instance_id(cell):return None
        except (ValueError,AttributeError):return None
        connections={};new_ports=[]
        for label,p in self.ports.items():
            other,delta=self.links[label];neighbour=tuple(x+y for x,y in zip(cell,delta))
            port_id=external_id+':'+label;reciprocal=self.instance_id(neighbour)+':'+other
            connections[reciprocal]=p['anchor']
            new_ports.append({'id':port_id,'anchor':p['anchor'],'external_id':self.instance_id(neighbour),
                              'bond_order':p['order'],'reciprocal_id':reciprocal})
        return {'graph':_copy_graph(self.graph),'connections':connections,'new_ports':new_ports}

    def seed(self, *, atom_budget=180, reserved_maps=(), metadata=None):
        external=self.instance_id((0,0,0));spec=self.resolve(external)
        reserved=_validate_reserved(reserved_maps);local_ids=sorted(self.graph,key=_id_order)
        mapping=dict(zip(local_ids,_allocate_maps(len(local_ids),reserved)))
        graph=nx.relabel_nodes(self.graph,mapping,copy=True);_remap_stereo_graph(graph,mapping)
        for local,actual in mapping.items():
            graph.nodes[actual]['atom_map']=actual
            graph.nodes[actual]['polymer_origin']={'external_id':external,'local_id':local}
        ports=[{**{k:v for k,v in p.items() if k not in ('anchor','reciprocal_id')},
                'anchor_map':mapping[p['anchor']]} for p in spec['new_ports']]
        return PolymerContext(graph,set(graph),open_ports=ports,provider=self,
            atom_budget=atom_budget,reserved_maps=reserved,metadata=metadata,instances={external:mapping})
