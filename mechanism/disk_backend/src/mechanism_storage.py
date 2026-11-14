"""Content-addressed, JSON-safe checkpoint storage for immutable contexts.

Only context snapshots and provider templates are interned; event and state
descriptor objects remain independent. Callers must treat interned context
objects as read-only and copy before editing. ``pack_checkpoint(..., pool=)``
checks every runtime pool hash, so an in-place mutation is not silently saved
under an old identity. No reaction path is reduced or rebased here.
"""
from hashlib import sha256
import json
import math


STORAGE_VERSION = 'mechanism-storage-v1'
HASH_ALGORITHM = 'sha256-canonical-json-v1'
CONTENT_REF = '__mechanism_content_ref_v1__'
EVENT_REF = '__mechanism_event_ref_v1__'
RESERVED = frozenset((CONTENT_REF, EVENT_REF))
CONTENT_FIELDS = frozenset(('snapshot', 'provider', 'context_before', 'context_after'))


class ContentPool(dict):
    """Runtime pool with a safe fast path for already-interned identities.

    The index stores only IDs of objects already strongly held in this dict,
    not equal-but-distinct temporary values. A stale ID is ignored unless the
    current pool value is the identical object. Pack still hashes every entry
    to reject any in-place mutation.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._identities = {}


def _check_plain(value):
    """Reject reserved markers, non-JSON keys/types, cycles, and NaN/Inf."""
    active = set()
    stack = [(value, False)]
    while stack:
        obj, leaving = stack.pop()
        if leaving:
            active.remove(id(obj))
            continue
        if isinstance(obj, dict):
            if id(obj) in active:
                raise ValueError('Cyclic value is not JSON-safe')
            active.add(id(obj)); stack.append((obj, True))
            for key, item in obj.items():
                if not isinstance(key, str):
                    raise ValueError('JSON object keys must be strings')
                if key in RESERVED:
                    raise ValueError('Input uses a reserved mechanism storage marker')
                stack.append((item, False))
        elif isinstance(obj, (list, tuple)):
            if id(obj) in active:
                raise ValueError('Cyclic value is not JSON-safe')
            active.add(id(obj)); stack.append((obj, True))
            stack.extend((item, False) for item in obj)
        elif isinstance(obj, float) and not math.isfinite(obj):
            raise ValueError('Non-finite values are not JSON-safe')
        elif obj is not None and not isinstance(obj, (str, int, float, bool)):
            raise ValueError('Unsupported non-JSON storage value: '+type(obj).__name__)


def _hash(value):
    """Hash canonical JSON without materializing a complete encoded object."""
    try:
        payload = json.dumps(value, sort_keys=True, ensure_ascii=True,
                             separators=(',', ':'), allow_nan=False).encode('ascii')
        return sha256(payload).hexdigest()
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError('Value cannot be encoded as canonical JSON') from exc


def _digest_is_valid(key):
    return isinstance(key, str) and len(key) == 64 and all(x in '0123456789abcdef' for x in key)


def _validate_pool(pool):
    if not isinstance(pool, dict):
        raise TypeError('Content pool must be a dictionary')
    for key, value in pool.items():
        if not _digest_is_valid(key) or not isinstance(value, (dict, list, tuple)):
            raise ValueError('Invalid content-pool key or value')
        _check_plain(value)
        if _hash(value) != key:
            raise ValueError('Interned content was mutated or its SHA-256 key is invalid')


def intern_content(value, pool):
    """Intern only immutable snapshot/provider fields, modifying containers in place.

    ``pool`` is a runtime-only ``{sha256: original_json_value}`` dictionary.
    Top-level event/descriptor dictionaries and lists are never interned.
    Unrelated fields, including event validation flags, retain their own objects.
    """
    if not isinstance(pool, dict):
        raise TypeError('Content pool must be a dictionary')
    def intern(obj):
        if isinstance(pool, ContentPool):
            prior = pool._identities.get(id(obj))
            if prior is not None and pool.get(prior) is obj:
                return obj
            if prior is not None:
                del pool._identities[id(obj)]
        _check_plain(obj)
        key = _hash(obj)
        if key in pool:
            if pool[key] != obj:
                raise ValueError('Content-pool SHA-256 collision or mutation')
            result = pool[key]
        else:
            pool[key] = obj
            result = obj
        if isinstance(pool, ContentPool):
            pool._identities[id(result)] = key
        return result

    active = set()
    def visit(obj):
        if isinstance(obj, dict):
            if id(obj) in active:
                raise ValueError('Cyclic value is not JSON-safe')
            active.add(id(obj))
            if any(not isinstance(k, str) for k in obj):
                raise ValueError('JSON object keys must be strings')
            if RESERVED.intersection(obj):
                raise ValueError('Input uses a reserved mechanism storage marker')
            for key, item in list(obj.items()):
                if key in CONTENT_FIELDS and isinstance(item, (dict, list, tuple)):
                    obj[key] = intern(item)
                else:
                    obj[key] = visit(item)
            active.remove(id(obj))
            return obj
        if isinstance(obj, list):
            if id(obj) in active:
                raise ValueError('Cyclic value is not JSON-safe')
            active.add(id(obj))
            for i, item in enumerate(obj):
                obj[i] = visit(item)
            active.remove(id(obj))
            return obj
        if isinstance(obj, tuple):
            if id(obj) in active:
                raise ValueError('Cyclic value is not JSON-safe')
            active.add(id(obj))
            result = tuple(visit(item) for item in obj)
            active.remove(id(obj))
            return result
        if isinstance(obj, float) and not math.isfinite(obj):
            raise ValueError('Non-finite values are not JSON-safe')
        if obj is not None and not isinstance(obj, (str, int, float, bool)):
            raise ValueError('Unsupported non-JSON storage value: '+type(obj).__name__)
        return obj
    return visit(value)


def _events_at(session):
    if isinstance(session.get('events'), dict):
        return session['events'], ('events',)
    network = session.get('network')
    if isinstance(network, dict) and isinstance(network.get('events'), dict):
        return network['events'], ('network', 'events')
    return {}, None


def pack_checkpoint(session, *, pool=None):
    """Pack context content and matching path steps into a deterministic envelope.

    Snapshot/provider store values are complete, unnested JSON values. Path
    steps reference the exact equal central event when available; unmatched
    steps remain full events. No nodes, events, paths or side branches are
    discarded. A supplied runtime pool is checked before building the envelope.
    """
    if not isinstance(session, dict):
        raise TypeError('Checkpoint session must be a dictionary')
    if pool is not None:
        _validate_pool(pool)
    events, _ = _events_at(session)
    if any(not isinstance(key, str) for key in events):
        raise ValueError('Event IDs must be strings')
    by_identity = {id(event): key for key, event in sorted(events.items())}
    by_hash = None
    store, memo = {}, {}

    def put(obj):
        identity = id(obj)
        if identity in memo:
            return {CONTENT_REF: memo[identity]}
        _check_plain(obj)
        key = _hash(obj)
        if key in store and store[key] != obj:
            raise ValueError('Content-store SHA-256 collision')
        store.setdefault(key, obj)
        memo[identity] = key
        return {CONTENT_REF: key}

    def path_event(step):
        nonlocal by_hash
        event_id = by_identity.get(id(step))
        if event_id is not None:
            return {EVENT_REF: event_id}
        if not isinstance(step, dict):
            return None
        if by_hash is None:
            by_hash = {}
            for key, event in sorted(events.items()):
                digest = _hash(event)
                by_hash.setdefault(digest, []).append(key)
        for key in by_hash.get(_hash(step), ()):
            if events[key] == step:
                return {EVENT_REF: key}
        return None

    def visit(obj, path=()):
        if isinstance(obj, dict):
            if any(not isinstance(k, str) for k in obj):
                raise ValueError('JSON object keys must be strings')
            if RESERVED.intersection(obj):
                raise ValueError('Input uses a reserved mechanism storage marker')
            out = {}
            for key, item in obj.items():
                if key in CONTENT_FIELDS and isinstance(item, (dict, list, tuple)):
                    out[key] = put(item)
                elif path == () and key == 'paths' and isinstance(item, (list, tuple)):
                    out[key] = [visit(x, ('paths', i)) for i, x in enumerate(item)]
                elif len(path) == 2 and path[0] == 'paths' and key == 'steps' and isinstance(item, (list, tuple)):
                    out[key] = [path_event(step) or visit(step, path + ('steps', i))
                                for i, step in enumerate(item)]
                else:
                    out[key] = visit(item, path + (key,))
            return out
        if isinstance(obj, (list, tuple)):
            return [visit(item, path + (i,)) for i, item in enumerate(obj)]
        if isinstance(obj, float) and not math.isfinite(obj):
            raise ValueError('Non-finite values are not JSON-safe')
        if obj is not None and not isinstance(obj, (str, int, float, bool)):
            raise ValueError('Unsupported non-JSON storage value: '+type(obj).__name__)
        return obj

    encoded = visit(session)
    return {'storage_version': STORAGE_VERSION, 'hash_algorithm': HASH_ALGORITHM,
            'content_store': {key: store[key] for key in sorted(store)},
            'session_sha256': _hash(encoded), 'session': encoded}


def unpack_checkpoint(wire):
    """Verify and expand a wire envelope, or accept an unencoded legacy dict."""
    if not isinstance(wire, dict):
        raise TypeError('Checkpoint must be a dictionary')
    if 'storage_version' not in wire:
        _check_plain(wire)
        return wire
    if wire.get('storage_version') != STORAGE_VERSION or wire.get('hash_algorithm') != HASH_ALGORITHM:
        raise ValueError('Unsupported mechanism storage version or hash algorithm')
    store, encoded = wire.get('content_store'), wire.get('session')
    if not isinstance(store, dict) or not isinstance(encoded, dict):
        raise ValueError('Checkpoint envelope is missing content_store or session')
    _validate_pool(store)
    if not _digest_is_valid(wire.get('session_sha256')) or _hash(encoded) != wire['session_sha256']:
        raise ValueError('Checkpoint session SHA-256 mismatch')
    _, events_path = _events_at(encoded)
    used = set()

    def visit(obj, path=(), decoded_events=None):
        if isinstance(obj, dict):
            if CONTENT_REF in obj:
                if len(obj) != 1 or not path or path[-1] not in CONTENT_FIELDS:
                    raise ValueError('Content reference has an invalid location or marker collision')
                key = obj[CONTENT_REF]
                if not _digest_is_valid(key) or key not in store:
                    raise ValueError('Missing or invalid content reference')
                used.add(key)
                return store[key]
            if EVENT_REF in obj:
                if (len(obj) != 1 or len(path) != 4 or path[0] != 'paths' or path[2] != 'steps'
                        or not isinstance(path[1], int) or not isinstance(path[3], int)):
                    raise ValueError('Event reference has an invalid location or marker collision')
                key = obj[EVENT_REF]
                if not isinstance(key, str) or decoded_events is None or key not in decoded_events:
                    raise ValueError('Missing or invalid path event reference')
                return decoded_events[key]
            if any(not isinstance(k, str) for k in obj):
                raise ValueError('JSON object keys must be strings')
            out = {}
            for key, item in obj.items():
                child = path + (key,)
                if events_path is not None and child == events_path and decoded_events is not None:
                    out[key] = decoded_events
                else:
                    out[key] = visit(item, child, decoded_events)
            return out
        if isinstance(obj, (list, tuple)):
            return [visit(item, path + (i,), decoded_events) for i, item in enumerate(obj)]
        if isinstance(obj, float) and not math.isfinite(obj):
            raise ValueError('Non-finite values are not JSON-safe')
        if obj is not None and not isinstance(obj, (str, int, float, bool)):
            raise ValueError('Unsupported non-JSON storage value: '+type(obj).__name__)
        return obj

    if events_path == ('events',):
        decoded_events = visit(encoded['events'], events_path)
    elif events_path == ('network', 'events'):
        decoded_events = visit(encoded['network']['events'], events_path)
    else:
        decoded_events = {}
    result = visit(encoded, (), decoded_events)
    if used != set(store):
        raise ValueError('Checkpoint contains unreferenced content-store entries')
    return result
