"""Merge independent polymer contexts without changing atomic identities.

The returned context is only a representation of supplied atoms. No chemical
bond, radical, photon, or material is created by this operation. Its caller
must apply and validate an actual inter-chain event separately.
"""
from copy import deepcopy
import hashlib
import json

import networkx as nx

from .polymer_context import (PolymerContext, PolymerContextError,
                             serialize_provider, deserialize_provider)


def _stable(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def _namespace(value):
    if not isinstance(value, str) or not value or '::' in value:
        raise PolymerContextError('Context namespace must be a nonempty string without ::')
    return value


def _prefix(namespace, identifier):
    if not isinstance(identifier, str) or not identifier:
        raise PolymerContextError('Continuation and instance IDs must be nonempty strings')
    return namespace + '::' + identifier


def _derived_namespace(context):
    existing = context.metadata.get('map_namespace')
    if existing:
        return _namespace(existing)
    seed = {'provider': context.provider_sha256, 'source_id': context.metadata.get('source_id'),
            'initial_atoms': sorted(context.graph),
            'initial_instances': context.snapshot().get('instances', [])}
    return 'chain:' + hashlib.sha256(_stable(seed).encode('ascii')).hexdigest()[:24]


class CompositeProvider:
    """Dispatch namespaced continuations to the corresponding real provider.

    Distinct namespaces always denote distinct external physical networks,
    even when their provider content is identical. Reusing a namespace is an
    explicit assertion of shared external identity and requires identical
    provider content. Repeated materialization of one instance is handled by
    PolymerContext.instances, not by cloning it for each attachment port.
    """
    def __init__(self, members, *, identifier=None):
        if not isinstance(members, dict) or not members:
            raise PolymerContextError('Composite provider needs named members')
        self.members = {_namespace(k): v for k, v in members.items()}
        body = self._members_content()
        computed = 'composite:' + hashlib.sha256(_stable(body).encode('ascii')).hexdigest()
        if identifier is not None and identifier != computed:
            raise PolymerContextError('Composite provider identifier/content mismatch')
        self.identifier = computed

    def _members_content(self):
        return [{'namespace': ns, 'provider': serialize_provider(provider)}
                for ns, provider in sorted(self.members.items())]

    def to_provider_content(self):
        return {'kind': 'composite', 'identifier': self.identifier,
                'members': self._members_content()}

    @classmethod
    def from_provider_content(cls, data):
        if data.get('kind') != 'composite' or not isinstance(data.get('members'), list):
            raise PolymerContextError('Invalid composite provider definition')
        members = {}
        for entry in data['members']:
            namespace = _namespace(entry['namespace'])
            if namespace in members:
                raise PolymerContextError('Repeated composite namespace')
            members[namespace] = deserialize_provider(entry['provider'])
        return cls(members, identifier=data.get('identifier'))

    def _member(self, external_id):
        if not isinstance(external_id, str):
            return None, None, None
        ns, sep, inner = external_id.partition('::')
        if not sep or ns not in self.members or not inner:
            return None, None, None
        return ns, inner, self.members[ns]

    def instance_identity(self, external_id):
        """Return the original source namespace and unaliased instance ID."""
        namespace, inner, provider = self._member(external_id)
        if namespace is None:
            return None
        if provider is not None and hasattr(provider, 'instance_identity'):
            nested = provider.instance_identity(inner)
            if nested is not None:
                return tuple(nested)
        return namespace, inner

    def resolve(self, external_id):
        namespace, inner, provider = self._member(external_id)
        if namespace is None or provider is None:
            return None
        original = provider.resolve(inner)
        if original is None:
            return None
        result = deepcopy(original)
        result['connections'] = {_prefix(namespace, key): value
                                 for key, value in original['connections'].items()}
        result['new_ports'] = []
        for p in original.get('new_ports', ()):
            port = deepcopy(p)
            port['id'] = _prefix(namespace, p['id'])
            port['external_id'] = _prefix(namespace, p['external_id'])
            if p.get('reciprocal_id'):
                port['reciprocal_id'] = _prefix(namespace, p['reciprocal_id'])
            result['new_ports'].append(port)
        return result


def merge_contexts(contexts, namespaces=None):
    """Return ``(merged_context, aliases)`` without modifying inputs.

    ``namespaces`` optionally declares shared external networks. Two inputs
    with the same namespace must use byte-identical provider definitions;
    they may reference one hidden instance through different attachment ports.
    Each real atom still occurs in exactly one input context. With no explicit
    namespace, persisted ``map_namespace`` is used or derived from the mapped
    source context, so equal template/provider names do not merge molecules.
    """
    contexts = list(contexts)
    if len(contexts) < 2 or not all(isinstance(c, PolymerContext) for c in contexts):
        raise PolymerContextError('At least two PolymerContext inputs are required')
    if namespaces is None:
        namespaces = [_derived_namespace(c) for c in contexts]
    else:
        namespaces = list(namespaces)
    if len(namespaces) != len(contexts):
        raise PolymerContextError('One source namespace is required per context')
    namespaces = [_namespace(ns) for ns in namespaces]
    members, records = {}, {}
    for namespace, context in zip(namespaces, contexts):
        record = serialize_provider(context.provider)
        if namespace in records and records[namespace] != record:
            raise PolymerContextError('A shared namespace cannot have two different provider definitions')
        records[namespace] = record
        members[namespace] = context.provider
    provider = CompositeProvider(members)
    graph = nx.Graph(); active = set(); ports = []; instances = {}; reserved = set()
    aliases = []; ledger = []; retired = set(); metadata_sources = []
    for namespace, context in zip(namespaces, contexts):
        overlap = set(graph) & set(context.graph)
        if overlap:
            raise PolymerContextError('Real atoms cannot be duplicated across reactant contexts')
        source_graph = deepcopy(context.graph)
        for _, attrs in source_graph.nodes(data=True):
            origin = attrs.get('polymer_origin')
            if isinstance(origin, dict):
                origin.setdefault('namespace', namespace)
        graph = nx.compose(graph, source_graph)
        active.update(context.active)
        reserved.update(context.reserved_maps)
        port_alias, external_alias = {}, {}
        for old in context.open_ports.values():
            port = deepcopy(old)
            port_alias[old['id']] = _prefix(namespace, old['id'])
            external_alias[old['external_id']] = _prefix(namespace, old['external_id'])
            port['id'], port['external_id'] = port_alias[old['id']], external_alias[old['external_id']]
            ports.append(port)
        for external, mapping in context.instances.items():
            alias = _prefix(namespace, external)
            external_alias[external] = alias
            destination = instances.setdefault(alias, {})
            for local, atom_map in mapping.items():
                if local in destination and destination[local] != atom_map:
                    raise PolymerContextError('One external atom has conflicting global maps')
                destination[local] = atom_map
        retired.update(_prefix(namespace, x) for x in context.metadata.get('retired_instances', ()))
        for entry in context.ledger:
            entry = deepcopy(entry)
            entry['source_namespace'] = namespace
            if entry.get('external_id'):
                entry['external_id'] = _prefix(namespace, entry['external_id'])
            if 'attachments' in entry:
                for attachment in entry['attachments']:
                    attachment['port_id'] = _prefix(namespace, attachment['port_id'])
            if 'new_port_ids' in entry:
                entry['new_port_ids'] = [_prefix(namespace, p) for p in entry['new_port_ids']]
            ledger.append(entry)
        metadata_sources.append({'namespace': namespace, 'metadata': deepcopy(context.metadata)})
        aliases.append({'namespace': namespace, 'port_ids': port_alias,
                        'external_ids': external_alias, 'real_atom_maps': sorted(context.graph)})
    if len({p['id'] for p in ports}) != len(ports):
        raise PolymerContextError('Two inputs claim the same external attachment port')
    # A merged namespace only identifies this composite as a whole; each old
    # and future instance retains the leaf identity provided by the dispatcher.
    merged_namespace = 'merged:' + hashlib.sha256(_stable(aliases).encode('ascii')).hexdigest()[:24]
    metadata = {'map_namespace': merged_namespace, 'merged_sources': metadata_sources,
                'retired_instances': sorted(retired)}
    merged = PolymerContext(graph, active, open_ports=ports, provider=provider,
        atom_budget=sum(c.atom_budget for c in contexts), reserved_maps=reserved-set(graph),
        metadata=metadata, instances=instances, ledger=ledger)
    return merged, aliases
