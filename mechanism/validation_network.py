"""Private validation-only disk caches and lazy state lookup.

This adapter never writes the evidence view.  It stores *internally produced*
Python values in an isolated temporary SQLite DB; pickle is never read from a
checkpoint or accepted from a caller.  One candidate combination and live
descriptors may temporarily be in RAM. Context atom/map registries are restored
in the ordinary in-memory representation and may grow with the input.
"""
from collections.abc import MutableMapping, MutableSequence, MutableSet
from contextlib import contextmanager
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
import pickle
import sqlite3
from threading import Lock
import weakref


def _encode(value):
    return pickle.dumps(value, protocol=5)


_HELPER_LOCK = Lock()


@contextmanager
def bounded_helper_caches(max_entries=512):
    """Bound exact pure-function memos while this private verifier runs.

    These functions return strings/bools or metadata copied before use. The
    verification process must not concurrently alter module bindings. Original
    wrappers are restored even on failure; their pre-existing caches are not
    cleared. This is an execution adapter, not a modification of source 40.
    """
    import bond_energy_model
    import carbonyl_channels
    import elementary_event_network
    import reaction_engine
    with _HELPER_LOCK:
        bindings = ((bond_energy_model,'plain'),(carbonyl_channels,'plain'),
                    (elementary_event_network,'is_oxygen'),(reaction_engine,'is_oxygen'),
                    (reaction_engine,'_ordinary_metadata'))
        originals = [(module,name,getattr(module,name)) for module,name in bindings]
        if any(not hasattr(value,'__wrapped__') for _,_,value in originals):
            raise RuntimeError('Unexpected pure-function cache binding; refuse adapter')
        replacements = {}
        try:
            for module,name,value in originals:
                # The same is_oxygen wrapper is imported into two modules.
                replacement = replacements.get(value)
                if replacement is None:
                    replacement = lru_cache(maxsize=max_entries)(value.__wrapped__)
                    replacements[value] = replacement
                setattr(module,name,replacement)
            yield
        finally:
            for module,name,value in originals:setattr(module,name,value)


class DiskMap(MutableMapping):
    """Temporary detached values, keyed by their full internal Python value."""
    def __init__(self, db, name):
        self.db, self.name = db, name
    def __getitem__(self, key):
        row = self.db.execute('SELECT value FROM kv WHERE bucket=? AND key=?',
                              (self.name, _encode(key))).fetchone()
        if row is None: raise KeyError(key)
        return pickle.loads(row[0])
    def __setitem__(self, key, value):
        self.db.execute('INSERT INTO kv VALUES(?,?,?) ON CONFLICT(bucket,key) '
                        'DO UPDATE SET value=excluded.value',
                        (self.name, _encode(key), _encode(value)))
    def __delitem__(self, key):
        cursor = self.db.execute('DELETE FROM kv WHERE bucket=? AND key=?',
                                 (self.name, _encode(key)))
        if not cursor.rowcount: raise KeyError(key)
    def __iter__(self):
        for row in self.db.execute('SELECT key FROM kv WHERE bucket=? ORDER BY rowid', (self.name,)):
            yield pickle.loads(row[0])
    def __len__(self):
        return self.db.execute('SELECT count(*) FROM kv WHERE bucket=?', (self.name,)).fetchone()[0]
    def __contains__(self, key):
        return self.db.execute('SELECT 1 FROM kv WHERE bucket=? AND key=?',
                               (self.name, _encode(key))).fetchone() is not None


class DiskSet(MutableSet):
    def __init__(self, mapping): self.mapping = mapping
    def __contains__(self, value): return value in self.mapping
    def __iter__(self): return iter(self.mapping)
    def __len__(self): return len(self.mapping)
    def add(self, value): self.mapping[value] = True
    def discard(self, value):
        if value in self.mapping: del self.mapping[value]


class DiskLog(MutableSequence):
    """Append-only private diagnostics, not a copy of the saved evidence."""
    def __init__(self, mapping): self.mapping = mapping; self.length = 0
    def __len__(self): return self.length
    def __getitem__(self, i):
        if isinstance(i, slice): return [self[x] for x in range(*i.indices(self.length))]
        if i < 0: i += self.length
        if not 0 <= i < self.length: raise IndexError(i)
        return self.mapping[i]
    def __setitem__(self, i, value): raise TypeError('Validation diagnostics are append-only')
    def __delitem__(self, i): raise TypeError('Validation diagnostics are append-only')
    def insert(self, i, value):
        if i != self.length: raise TypeError('Validation diagnostics are append-only')
        self.mapping[self.length] = value; self.length += 1
    def __add__(self, other): return list(self) + list(other)


class _TrackedDescriptor(dict):
    __slots__ = ('__weakref__', '_changed')
    def __init__(self, value, changed):
        dict.__init__(self, value); self._changed = changed
    def __setitem__(self, key, value): dict.__setitem__(self, key, value); self._changed(self)
    def __delitem__(self, key): dict.__delitem__(self, key); self._changed(self)
    def clear(self): dict.clear(self); self._changed(self)
    def pop(self, *args):
        value = dict.pop(self, *args); self._changed(self); return value
    def popitem(self):
        value = dict.popitem(self); self._changed(self); return value
    def setdefault(self, key, default=None):
        if key not in self: self[key] = default
        return self[key]
    def update(self, *args, **kwargs): dict.update(self, *args, **kwargs); self._changed(self)
    def __ior__(self, other): self.update(other); return self
    def __deepcopy__(self, memo):
        result = {}; memo[id(self)] = result
        for key, value in self.items(): result[deepcopy(key, memo)] = deepcopy(value, memo)
        return result
    def __reduce_ex__(self, protocol):
        # Candidate caches are private serialized values, never a callback or
        # an alias into the evidence. Reconstitute their headers as plain dicts.
        return (dict, (dict(self),))


class LazyDescriptors(MutableMapping):
    """Saved non-G states loaded on demand; G metadata is independently built.

    A live retrieved header writes top-level changes back even after any other
    record is accessed. Nested registered context/provider content is treated
    as immutable by the same contract as the original validation network.
    """
    def __init__(self, mapping, view):
        self.mapping, self.view = mapping, view
        self.live = weakref.WeakValueDictionary()
    def _track(self, key, value):
        def changed(obj):
            if self.live.get(key) is obj:
                self.mapping[key] = dict(obj)
        result = _TrackedDescriptor(value, changed)
        self.live[key] = result
        return result
    def __getitem__(self, key):
        value = self.live.get(key)
        if value is not None: return value
        if key in self.mapping: return self._track(key, self.mapping[key])
        if key.startswith('G|'): raise KeyError(key)
        try: value = self.view.get_descriptor(key)
        except KeyError: raise KeyError(key) from None
        return self._track(key, deepcopy(dict(value)))
    def __setitem__(self, key, value):
        self.mapping[key] = deepcopy(dict(value))
        self._track(key, deepcopy(dict(value)))
    def __delitem__(self, key):
        if key not in self: raise KeyError(key)
        if key in self.mapping: del self.mapping[key]
        self.live.pop(key, None)
    def __contains__(self, key):
        if key in self.mapping: return True
        if key.startswith('G|'): return False
        try: self.view.get_descriptor(key); return True
        except KeyError: return False
    def __iter__(self):
        # Not needed by verification; avoid silently materializing every state.
        raise TypeError('Lazy validation descriptors are available by token only')
    def __len__(self): raise TypeError('Lazy validation descriptors are available by token only')


class ValidationWorkspace:
    def __init__(self, path, view):
        self.db = sqlite3.connect(str(Path(path) / 'validation_scratch.sqlite3'))
        self.db.execute('PRAGMA temp_store=FILE')
        self.db.execute('PRAGMA cache_size=-4096')
        self.db.execute('CREATE TABLE kv(bucket TEXT NOT NULL,key BLOB NOT NULL,value BLOB NOT NULL, '
                        'PRIMARY KEY(bucket,key))')
        self.view = view
    def map(self, name): return DiskMap(self.db, name)
    def build(self, network, runtime):
        backend = getattr(network, 'network', network)
        legacy = backend.legacy
        descriptors = LazyDescriptors(self.map('descriptors'), self.view)
        backend.descriptors = legacy.descriptors = descriptors
        if backend is not network: network.descriptors = descriptors
        for name in ('cache',): setattr(backend, name, self.map('backend_' + name))
        for name in ('cache','photo_cache','event_cache','chemical_cache','template_cache','state_build_cache'):
            setattr(legacy, name, self.map('legacy_' + name))
        legacy._deferred_keys = DiskSet(self.map('deferred_keys'))
        legacy.deferred = DiskLog(self.map('legacy_deferred'))
        backend.deferred = DiskLog(self.map('backend_deferred'))
        backend.generation_trace = DiskLog(self.map('generation_trace'))
        legacy.energy.cache = self.map('legacy_energy')
        backend.energy.legacy.cache = self.map('screening_energy')
        if backend is not network:
            network.deferred = backend.deferred
            network.generation_trace = backend.generation_trace
            network._fingerprints = self.map('fingerprints')
            network.restore_runtime_state(runtime)
        return network
    def close(self): self.db.close()
