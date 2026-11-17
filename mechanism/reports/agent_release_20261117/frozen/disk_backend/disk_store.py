"""Work-only SQLite primitives for a bounded-memory mechanism prototype.

Rows are detached values: callers must explicitly write a changed row back.
Content fields are immutable and SHA-addressed. This module is not the public
checkpoint API and must not be pointed at an existing JSON checkpoint.
"""
from collections import OrderedDict
from collections.abc import MutableMapping, MutableSequence, MutableSet
from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path
import sqlite3
import sys
import weakref


CONTENT_FIELDS=frozenset(('snapshot','provider','context_before','context_after'))
CONTENT_TAG='__disk_content_ref_v1__'
TUPLE_TAG='__disk_tuple_v1__'
DICT_TAG='__disk_dict_v1__'
EVENT_TAG='__disk_event_ref_v1__'
RESERVED=frozenset((CONTENT_TAG,TUPLE_TAG,DICT_TAG,EVENT_TAG))
SCHEMA='mechanism-sqlite-prototype-v1'


def canonical_hash(value):
    digest=hashlib.sha256()
    encoder=json.JSONEncoder(sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False)
    for chunk in encoder.iterencode(value):digest.update(chunk.encode('ascii'))
    return digest.hexdigest()


class FrozenDict(dict):
    __slots__=('__weakref__',)
    def _deny(self,*args,**kwargs):raise TypeError('Registered content is immutable; deepcopy before editing')
    __setitem__=__delitem__=clear=pop=popitem=setdefault=update=__ior__=_deny
    def __deepcopy__(self,memo):
        result={};memo[id(self)]=result
        for key,value in self.items():result[deepcopy(key,memo)]=deepcopy(value,memo)
        return result


class FrozenList(list):
    __slots__=('__weakref__',)
    def _deny(self,*args,**kwargs):raise TypeError('Registered content is immutable; deepcopy before editing')
    __setitem__=__delitem__=append=clear=extend=insert=pop=remove=reverse=sort=__iadd__=__imul__=_deny
    def __deepcopy__(self,memo):
        result=[];memo[id(self)]=result
        result.extend(deepcopy(value,memo) for value in self)
        return result


def _shallow_signature(obj):
    def part(value):
        if isinstance(value,(dict,list)):return ('container',id(value))
        if isinstance(value,tuple):return ('tuple',tuple(part(x) for x in value))
        return (type(value).__name__,value)
    if isinstance(obj,dict):return ('dict',tuple((key,part(value)) for key,value in obj.items()))
    return ('list',tuple(part(value) for value in obj))


class FrozenRegistry:
    """Weak certificates detect even deliberate base-class mutation while held."""
    def __init__(self):self._certificates=[];self._by_id={};self._next_scan=4096
    def freeze(self,value):
        if isinstance(value,(FrozenDict,FrozenList)):
            return value
        if isinstance(value,dict):
            result=FrozenDict({key:self.freeze(item) for key,item in value.items()})
        elif isinstance(value,list):
            result=FrozenList(self.freeze(item) for item in value)
        elif isinstance(value,tuple):
            return tuple(self.freeze(item) for item in value)
        else:return value
        certificate=(weakref.ref(result),_shallow_signature(result))
        self._certificates.append(certificate);self._by_id[id(result)]=certificate
        if len(self._certificates)>=self._next_scan:
            self.validate_live()
            self._next_scan=max(4096,len(self._certificates)*2,len(self._certificates)+4096)
        return result
    def validate_live(self):
        live=[];by_id={}
        for reference,certificate in self._certificates:
            value=reference()
            if value is not None:
                if _shallow_signature(value)!=certificate:
                    raise ValueError('Registered content was mutated after retrieval')
                live.append((reference,certificate))
                by_id[id(value)]=(reference,certificate)
        self._certificates=live;self._by_id=by_id
    def validate_value(self,root):
        """Check frozen descendants before they can be persisted elsewhere."""
        stack=[root];seen=set()
        while stack:
            value=stack.pop()
            if isinstance(value,(dict,list,tuple)):
                ident=id(value)
                if ident in seen:continue
                seen.add(ident)
                if isinstance(value,(FrozenDict,FrozenList)):
                    entry=self._by_id.get(ident)
                    if entry is None or entry[0]() is not value or _shallow_signature(value)!=entry[1]:
                        raise ValueError('Registered content was mutated after retrieval')
                stack.extend(value.values() if isinstance(value,dict) else value)


class ByteLRU:
    """Cache byte payloads within an accounted budget, not a process RSS cap."""
    def __init__(self,limit):
        if type(limit) is not int or limit<0:raise ValueError('cache_bytes must be nonnegative')
        self.limit=limit;self.size=0;self.data=OrderedDict();self.hits=0;self.misses=0;self.evictions=0
    def get(self,key):
        if key not in self.data:self.misses+=1;return None
        self.hits+=1;self.data.move_to_end(key);return self.data[key][0]
    def put(self,key,value):
        self.drop(key)
        # Account for the actual bytes object, key tuple and key components,
        # plus conservative per-entry bookkeeping. SQLite/OS pages and
        # temporarily decoded values are outside this accounting.
        size=sys.getsizeof(value)+sys.getsizeof(key)+sum(sys.getsizeof(x) for x in key)+512
        if size>self.limit:return
        while self.data and self.size+size>self.limit:
            _,(_,old)=self.data.popitem(last=False);self.size-=old;self.evictions+=1
        self.data[key]=(value,size);self.size+=size
    def drop(self,key):
        item=self.data.pop(key,None)
        if item:self.size-=item[1]
    def clear(self):self.data.clear();self.size=0


class SQLiteStore:
    def __init__(self,path,*,cache_bytes=8*1024**2,create=False,read_only=False):
        self.path=Path(path)
        if create and read_only:raise ValueError('A new store cannot be read-only')
        if create and self.path.exists():raise FileExistsError('Refusing to overwrite an existing database')
        if not create and not self.path.is_file():raise FileNotFoundError(self.path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.read_only=read_only
        address=(self.path.resolve().as_uri()+'?mode=ro') if read_only else str(self.path)
        self.conn=sqlite3.connect(address,isolation_level=None,timeout=5,uri=read_only)
        if read_only:self.conn.execute('PRAGMA query_only=ON')
        else:
            self.conn.execute('PRAGMA journal_mode=WAL')
            self.conn.execute('PRAGMA synchronous=FULL')
        self.conn.execute('PRAGMA foreign_keys=ON')
        self.conn.execute('PRAGMA cache_size=-4096')
        self.cache=ByteLRU(cache_bytes);self.frozen=FrozenRegistry();self.in_transaction=False
        if create:
            self.conn.executescript('''
              CREATE TABLE meta(key TEXT PRIMARY KEY, payload BLOB NOT NULL);
              CREATE TABLE rows(seq INTEGER PRIMARY KEY AUTOINCREMENT, bucket TEXT NOT NULL,
                   key TEXT NOT NULL, payload BLOB NOT NULL, UNIQUE(bucket,key));
              CREATE INDEX rows_bucket_order ON rows(bucket,seq);
              CREATE TABLE items(seq INTEGER PRIMARY KEY AUTOINCREMENT, bucket TEXT NOT NULL,
                   payload BLOB NOT NULL, digest TEXT NOT NULL);
              CREATE INDEX items_bucket_order ON items(bucket,seq);
              CREATE INDEX items_bucket_digest ON items(bucket,digest);
              CREATE TABLE content(digest TEXT PRIMARY KEY, payload BLOB NOT NULL);
            ''')
            self.conn.execute('INSERT INTO meta(key,payload) VALUES(?,?)',('schema',SCHEMA.encode('utf8')))
        else:
            if read_only:self.conn.execute('BEGIN')
            row=self.conn.execute('SELECT payload FROM meta WHERE key=?',('schema',)).fetchone()
            if row is None or bytes(row[0]).decode('utf8')!=SCHEMA:
                self.conn.close();raise ValueError('Unsupported disk checkpoint schema')
    def begin(self):
        if self.read_only:raise RuntimeError('Read-only snapshot cannot begin a write transaction')
        if self.in_transaction:raise RuntimeError('Transaction already open')
        self.conn.execute('BEGIN IMMEDIATE');self.in_transaction=True
    def commit(self):
        if not self.in_transaction:raise RuntimeError('No transaction open')
        self.frozen.validate_live();self.conn.execute('COMMIT');self.in_transaction=False
    def rollback(self):
        if self.in_transaction:self.conn.execute('ROLLBACK');self.in_transaction=False
        self.cache.clear()
    def close(self):
        if self.in_transaction:self.rollback()
        if self.read_only:self.conn.execute('ROLLBACK')
        self.conn.close()
    def _require_write(self):
        if not self.in_transaction:raise RuntimeError('Writes require an explicit transaction')
    def _content_put(self,value):
        self._require_write()
        # Validate before new content is registered, not only at commit: a
        # caller could otherwise bypass a Python override, save the modified
        # object under a new SHA, then release its last live reference.
        self.frozen.validate_value(value)
        key=canonical_hash(value)
        payload=json.dumps(value,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode('ascii')
        previous=self.conn.execute('SELECT payload FROM content WHERE digest=?',(key,)).fetchone()
        if previous is not None:
            previous_value=json.loads(previous[0])
            if canonical_hash(previous_value)!=key or previous_value!=value:
                raise ValueError('Content hash collision or mutation')
        else:self.conn.execute('INSERT INTO content(digest,payload) VALUES(?,?)',(key,payload))
        return key
    def _content_get(self,key):
        # Always inspect actual DB content so a changed row cannot hide behind
        # a warm byte-cache entry. SQLite itself supplies a bounded page cache.
        row=self.conn.execute('SELECT payload FROM content WHERE digest=?',(key,)).fetchone()
        if row is None:raise ValueError('Missing referenced content')
        payload=bytes(row[0])
        value=json.loads(payload)
        if canonical_hash(value)!=key:raise ValueError('Stored content SHA-256 mismatch')
        return self.frozen.freeze(value)
    def freeze_content_fields(self,obj):
        """Freeze registered content before a caller can retain the record."""
        if isinstance(obj,(FrozenDict,FrozenList)):return obj
        if isinstance(obj,dict):
            for key,value in list(obj.items()):
                if key in CONTENT_FIELDS and isinstance(value,(dict,list)):
                    obj[key]=self.frozen.freeze(value)
                else:self.freeze_content_fields(value)
        elif isinstance(obj,(list,tuple)):
            for value in obj:self.freeze_content_fields(value)
        return obj
    def _encode(self,obj,*,key=None):
        if key in CONTENT_FIELDS and isinstance(obj,(dict,list)):
            return {CONTENT_TAG:self._content_put(obj)}
        if isinstance(obj,tuple):return {TUPLE_TAG:[self._encode(x) for x in obj]}
        if isinstance(obj,list):return [self._encode(x) for x in obj]
        if isinstance(obj,dict):
            if any(not isinstance(k,str) for k in obj):
                return {DICT_TAG:[[self._encode(k),self._encode(v)] for k,v in obj.items()]}
            if RESERVED.intersection(obj):
                return {DICT_TAG:[[self._encode(k),self._encode(v)] for k,v in obj.items()]}
            return {k:self._encode(v,key=k) for k,v in obj.items()}
        if obj is None or type(obj) in (str,int,float,bool):return obj
        raise TypeError('Unsupported disk value type: '+type(obj).__name__)
    def _decode(self,obj):
        if isinstance(obj,list):return [self._decode(x) for x in obj]
        if isinstance(obj,dict):
            if set(obj)=={CONTENT_TAG}:return self._content_get(obj[CONTENT_TAG])
            if set(obj)=={TUPLE_TAG}:return tuple(self._decode(x) for x in obj[TUPLE_TAG])
            if set(obj)=={DICT_TAG}:return {self._decode(k):self._decode(v) for k,v in obj[DICT_TAG]}
            if set(obj)=={EVENT_TAG}:return self.map('events')[obj[EVENT_TAG]]
            return {k:self._decode(v) for k,v in obj.items()}
        return obj
    def pack(self,value):
        return json.dumps(self._encode(value),ensure_ascii=True,separators=(',',':'),allow_nan=False).encode('ascii')
    def unpack(self,payload):return self._decode(json.loads(payload))
    def map(self,bucket,*,immutable_descriptor=False):
        return DiskMap(self,bucket,immutable_descriptor=immutable_descriptor)
    def sequence(self,bucket):return DiskSequence(self,bucket)
    def set(self,bucket):return DiskSet(self.map(bucket))
    def mark_needed(self,tokens):
        needed=self.map('needed_tokens');descriptors=self.map('descriptors')
        pending=list(tokens)
        while pending:
            token=pending.pop()
            if not isinstance(token,str) or token in needed:continue
            needed[token]=True
            if token in descriptors:
                descriptor=descriptors[token]
                for parent in (descriptor.get('parent_token'),
                               descriptor.get('electronic',{}).get('parent_token')):
                    if parent and parent not in needed:pending.append(parent)
    def put_meta(self,key,value):
        self._require_write();self.frozen.validate_value(value);payload=self.pack(value)
        self.conn.execute('INSERT INTO meta(key,payload) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET payload=excluded.payload',
                          (key,payload))
    def get_meta(self,key):
        row=self.conn.execute('SELECT payload FROM meta WHERE key=?',(key,)).fetchone()
        if row is None:raise KeyError(key)
        return self.unpack(row[0])


class DiskMap(MutableMapping):
    def __init__(self,store,bucket,*,immutable_descriptor=False):
        self.store=store;self.bucket=bucket;self.immutable_descriptor=immutable_descriptor
        self._disk_mapping=True
    @staticmethod
    def _key(key):
        # Buckets use fixed-domain scalar/tuple keys; do not silently accept
        # an unhashable list/dict that an ordinary Python mapping rejects.
        hash(key)
        return json.dumps(key,ensure_ascii=True,separators=(',',':'),allow_nan=False)
    def __getitem__(self,key):
        encoded=self._key(key);cache_key=('row',self.bucket,encoded);payload=self.store.cache.get(cache_key)
        if payload is None:
            row=self.store.conn.execute('SELECT payload FROM rows WHERE bucket=? AND key=?',(self.bucket,encoded)).fetchone()
            if row is None:raise KeyError(key)
            payload=bytes(row[0]);self.store.cache.put(cache_key,payload)
        # Returned records are snapshots, not write-through mutable aliases.
        # Editing requires deepcopy + explicit __setitem__, so eviction cannot
        # silently discard a caller's later nested mutation.
        return self.store.frozen.freeze(self.store.unpack(payload))
    def __setitem__(self,key,value):
        self.store._require_write();self.store.frozen.validate_value(value);encoded=self._key(key)
        if self.bucket in ('nodes','events','descriptors','atom_provenance') and not isinstance(value,dict):
            raise TypeError(self.bucket+' records must be dictionaries')
        if self.bucket=='state_groups' and not isinstance(value,list):
            raise TypeError('state_groups records must be lists')
        if self.immutable_descriptor and key in self:
            old=self[key]
            old_body={k:v for k,v in old.items() if k!='resonance_truncated'}
            new_body={k:v for k,v in value.items() if k!='resonance_truncated'}
            if old_body!=new_body:raise ValueError('Existing token descriptor chemistry cannot be replaced')
        self.store.freeze_content_fields(value)
        payload=self.store.pack(value)
        self.store.conn.execute('INSERT INTO rows(bucket,key,payload) VALUES(?,?,?) ON CONFLICT(bucket,key) DO UPDATE SET payload=excluded.payload',
                                (self.bucket,encoded,payload))
        self.store.cache.drop(('row',self.bucket,encoded))
        if self.bucket=='nodes':
            tokens=value.get('tokens',())
            species=self.store.map('species_tokens')
            for token in tokens:
                if token not in species:species[token]=True
            self.store.mark_needed(tokens)
        elif self.bucket=='events':
            self.store.mark_needed(list(value.get('reactant_tokens',()))+list(value.get('product_tokens',())))
        elif self.bucket=='descriptors' and key in self.store.map('needed_tokens'):
            self.store.mark_needed((value.get('parent_token'),value.get('electronic',{}).get('parent_token')))
    def __delitem__(self,key):
        self.store._require_write();encoded=self._key(key)
        changed=self.store.conn.execute('DELETE FROM rows WHERE bucket=? AND key=?',(self.bucket,encoded)).rowcount
        self.store.cache.drop(('row',self.bucket,encoded))
        if not changed:raise KeyError(key)
    def __iter__(self):
        cursor=self.store.conn.execute('SELECT key FROM rows WHERE bucket=? ORDER BY seq',(self.bucket,))
        for (key,) in cursor:
            value=json.loads(key)
            yield _tuple_keys(value)
    def __len__(self):return self.store.conn.execute('SELECT count(*) FROM rows WHERE bucket=?',(self.bucket,)).fetchone()[0]
    def __contains__(self,key):
        return self.store.conn.execute('SELECT 1 FROM rows WHERE bucket=? AND key=?',(self.bucket,self._key(key))).fetchone() is not None


def _tuple_keys(value):
    if isinstance(value,list):return tuple(_tuple_keys(x) for x in value)
    return value


class DiskSequence(MutableSequence):
    def __init__(self,store,bucket):self.store=store;self.bucket=bucket
    def __len__(self):return self.store.conn.execute('SELECT count(*) FROM items WHERE bucket=?',(self.bucket,)).fetchone()[0]
    def __iter__(self):
        cursor=self.store.conn.execute('SELECT payload FROM items WHERE bucket=? ORDER BY seq',(self.bucket,))
        for (payload,) in cursor:yield self.store.frozen.freeze(self.store.unpack(payload))
    def _row(self,index):
        if index<0:index+=len(self)
        if index<0:raise IndexError(index)
        row=self.store.conn.execute('SELECT seq,payload FROM items WHERE bucket=? ORDER BY seq LIMIT 1 OFFSET ?',
                                    (self.bucket,index)).fetchone()
        if row is None:raise IndexError(index)
        return row
    def __getitem__(self,index):
        if isinstance(index,slice):
            start,stop,step=index.indices(len(self))
            if step<0:return [self[i] for i in range(start,stop,step)]
            return list(itertools.islice(iter(self),start,stop,step))
        return self.store.frozen.freeze(self.store.unpack(self._row(index)[1]))
    def __setitem__(self,index,value):
        self.store._require_write();self.store.frozen.validate_value(value)
        seq,_=self._row(index);self.store.freeze_content_fields(value);payload=self.store.pack(value)
        self.store.conn.execute('UPDATE items SET payload=?,digest=? WHERE seq=?',
                                (payload,canonical_hash(value),seq))
    def __delitem__(self,index):
        self.store._require_write();seq,_=self._row(index);self.store.conn.execute('DELETE FROM items WHERE seq=?',(seq,))
    def insert(self,index,value):
        if index != len(self):raise NotImplementedError('Only append is supported by this disk sequence')
        self.append(value)
    def append(self,value):
        self.store._require_write();self.store.frozen.validate_value(value);self.store.freeze_content_fields(value)
        if self.bucket=='paths' and (not isinstance(value,dict) or not isinstance(value.get('steps'),list)
                or any(not isinstance(step,dict) for step in value['steps'])):
            raise TypeError('Stored paths require a list of event dictionaries')
        if self.bucket=='paths' and isinstance(value,dict) and isinstance(value.get('steps'),list):
            # Retain actual event references on disk rather than duplicating
            # each full event in every stored path.
            encoded=self.store._encode({k:v for k,v in value.items() if k!='steps'})
            encoded_steps=[];events=self.store.map('events')
            for event in value['steps']:
                event_id=canonical_hash(event)
                if event_id in events and events[event_id]==event:encoded_steps.append({EVENT_TAG:event_id})
                else:encoded_steps.append(self.store._encode(event))
            encoded['steps']=encoded_steps
            payload=json.dumps(encoded,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode('ascii')
        else:payload=self.store.pack(value)
        self.store.conn.execute('INSERT INTO items(bucket,payload,digest) VALUES(?,?,?)',
                                (self.bucket,payload,canonical_hash(value)))
    def __contains__(self,value):
        digest=canonical_hash(value)
        cursor=self.store.conn.execute('SELECT payload FROM items WHERE bucket=? AND digest=?',(self.bucket,digest))
        return any(self.store.unpack(payload)==value for (payload,) in cursor)
    def remove(self,value):
        self.store._require_write();digest=canonical_hash(value)
        cursor=self.store.conn.execute('SELECT seq,payload FROM items WHERE bucket=? AND digest=? ORDER BY seq',
                                       (self.bucket,digest))
        for seq,payload in cursor:
            if self.store.unpack(payload)==value:
                self.store.conn.execute('DELETE FROM items WHERE seq=?',(seq,));return
        raise ValueError('value is not in sequence')


class DiskSet(MutableSet):
    def __init__(self,mapping):self.mapping=mapping
    def __contains__(self,value):return value in self.mapping
    def __iter__(self):return iter(self.mapping)
    def __len__(self):return len(self.mapping)
    def add(self,value):self.mapping[value]=True
    def discard(self,value):
        if value in self.mapping:del self.mapping[value]
    def update(self,values):
        for value in values:self.add(value)
