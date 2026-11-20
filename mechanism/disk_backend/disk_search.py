"""Isolated, single-coordinator SQLite search prototype.

The original outputs/ engine remains untouched. This module uses its own
versioned copy under ``src`` and returns receipts rather than whole networks.
"""
from copy import deepcopy
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import sqlite3
import tempfile
import psutil
from rdkit import rdBase

from .disk_store import SQLiteStore
from .db_lease import DatabaseBusyError,DatabaseLease,canonical_path,database_family,family_identities
from .src import mechanism_search as search


HERE=Path(__file__).resolve().parent
MAP_FIELDS=('nodes','events','state_groups','atom_provenance')
SEQUENCE_FIELDS=('transitions','expanded_ids','history','paths','path_keys','path_storage_trace')
TRACE_FIELDS=('generation_trace','deferred','context_deferred')
CACHE_NAMES=('cache','photo_cache','event_cache','chemical_cache','template_cache','state_build_cache')
_GENERATOR_SOURCE_NAMES=frozenset(search.source_manifest())


def _file_sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def backend_manifest():
    files=(HERE/'disk_search.py',HERE/'disk_store.py',HERE/'db_lease.py',HERE/'__init__.py',HERE/'src/__init__.py',
           HERE/'original_sources.json')
    return {str(path.relative_to(HERE)).replace('\\','/'):_file_sha(path) for path in files}


def backend_runtime():
    return {'python':platform.python_version(),'rdkit':rdBase.rdkitVersion,
            'sqlite':sqlite3.sqlite_version,'psutil':psutil.__version__}


def _check_sources(metadata):
    if metadata.get('disk_backend_source_sha256')!=backend_manifest():
        raise ValueError('Disk backend source differs from checkpoint')
    if metadata.get('disk_backend_runtime')!=backend_runtime():
        raise ValueError('Disk backend runtime differs from checkpoint')
    if metadata.get('runtime',{}).get('rdkit')!=rdBase.rdkitVersion:
        raise ValueError('Checkpoint RDKit version differs')
    original=json.loads((HERE/'original_sources.json').read_text(encoding='utf8'))['generation_source_sha256']
    source=metadata.get('source_sha256')
    if (not isinstance(source,dict) or set(source)!=_GENERATOR_SOURCE_NAMES or
            metadata.get('disk_original_source_sha256')!=original):
        raise ValueError('Prototype or original generator source manifest is incomplete')
    for name,expected in source.items():
        path=search.HERE/name
        if not path.is_file() or _file_sha(path)!=expected:
            raise ValueError('Prototype generator/rule source differs: '+name)


def _bind_map(store,obj,attr,bucket,*,fresh):
    prior=getattr(obj,attr,None)
    if prior is None:return
    target=store.map(bucket)
    if fresh:
        for key,value in prior.items():target[key]=value
    setattr(obj,attr,target)


def _bind_network(store,network,*,fresh,metadata):
    base=getattr(network,'network',network)
    legacy=base.legacy
    descriptors=store.map('descriptors',immutable_descriptor=True)
    if fresh:
        for key,value in base.descriptors.items():descriptors[key]=value
    base.descriptors=legacy.descriptors=descriptors
    network.descriptors=descriptors
    base._disk_store=store;network._disk_store=store
    for prefix,obj in (('unified',base),('legacy',legacy)):
        for name in CACHE_NAMES:_bind_map(store,obj,name,'cache/'+prefix+'/'+name,fresh=fresh)
    for prefix,obj in (('screening',base.energy.legacy),('legacy',legacy.energy)):
        _bind_map(store,obj,'cache','cache/energy/'+prefix,fresh=fresh)
    if fresh:
        for value in legacy._deferred_keys:store.set('cache/legacy/deferred_keys').add(value)
    legacy._deferred_keys=store.set('cache/legacy/deferred_keys')
    def attach_sequence(obj,attr,bucket):
        old=getattr(obj,attr,[]);new=store.sequence(bucket)
        if fresh:
            for item in old:new.append(item)
        setattr(obj,attr,new)
        return new
    base.deferred=attach_sequence(base,'deferred','deferred')
    base.generation_trace=attach_sequence(base,'generation_trace','generation_trace')
    legacy.deferred=attach_sequence(legacy,'deferred','legacy_deferred')
    if network is not base:
        network.deferred=base.deferred;network.generation_trace=base.generation_trace
        _bind_map(store,network,'_fingerprints','cache/context/fingerprints',fresh=fresh)
        for attr,bucket in (('_instance_maps','registry_instances'),('_map_owners','registry_owners')):
            _bind_map(store,network,attr,bucket,fresh=fresh)
        for attr,bucket in (('_occupied_maps','registry_occupied'),('_feed_maps','registry_feed')):
            prior=getattr(network,attr);target=store.set(bucket)
            if fresh:target.update(prior)
            setattr(network,attr,target)
        if not fresh:network._next_map=metadata['disk_context_next_map']
    if not fresh:
        base.initial_maps=set(metadata.get('disk_initial_maps',()))
        legacy.generated=metadata.get('disk_legacy_generated',0)
    return descriptors


class DiskSession(dict):
    def __init__(self,store,network,metadata,*,fresh=False,initial=None,fault_hook=None):
        super().__init__(metadata);self.store=store;self.network=network;self.fault_hook=fault_hook
        for field in MAP_FIELDS:
            target=store.map(field)
            if fresh:
                for key,value in initial.get(field,{}).items():target[key]=value
            self[field]=target
        for field in SEQUENCE_FIELDS:
            target=store.sequence(field)
            if fresh:
                for value in initial.get(field,[]):target.append(value)
            self[field]=target
        self['descriptors']=network.descriptors
        self['generation_trace']=getattr(network,'generation_trace',store.sequence('generation_trace'))
        self['deferred']=getattr(network,'deferred',store.sequence('deferred'))
        self['context_deferred']=store.sequence('context_deferred')

    def disk_fault(self,stage):
        if self.fault_hook is not None:
            self.fault_hook(stage,{'expanded':self.get('expanded'),
                'work':deepcopy(self.get('work')),'cursor':self.get('cursor')})

    def _sync(self,reason):
        skip=set(MAP_FIELDS+SEQUENCE_FIELDS+TRACE_FIELDS+('descriptors',))
        metadata={key:value for key,value in self.items() if key not in skip}
        base=getattr(self.network,'network',self.network)
        metadata['disk_initial_maps']=sorted(base.initial_maps)
        metadata['disk_legacy_generated']=base.legacy.generated
        if self.network is not base:metadata['disk_context_next_map']=self.network._next_map
        metadata['disk_commit_count']=metadata.get('disk_commit_count',0)+1
        metadata['disk_last_commit_reason']=reason
        self['disk_commit_count']=metadata['disk_commit_count']
        self['disk_last_commit_reason']=reason
        self.store.put_meta('session',metadata)

    def disk_checkpoint(self,reason):
        self.disk_fault('before_commit')
        _check_sources(self)
        self._sync(reason)
        self.disk_fault('after_sync_before_commit')
        self.store.commit()
        self.disk_fault('after_commit')
        self.store.begin()

    def disk_receipt(self):
        return _receipt(self.store,self)


def _receipt(store,session):
    return {'storage':'sqlite','schema_version':'mechanism-sqlite-prototype-v1',
        'db_path':str(store.path.resolve()),'source_sha256':session['source_sha256'],
        'backend_source_sha256':session['disk_backend_source_sha256'],
        'original_source_sha256':session['disk_original_source_sha256'],
        'backend_runtime':session['disk_backend_runtime'],
        'input_sha256':session['input_sha256'],'search_sha256':session['search_sha256'],
        'expanded':session['expanded'],'stop_reason':session['stop_reason'],
        'commit_count':session.get('disk_commit_count',0),
        'counts':{key:len(session[key]) for key in ('nodes','events','transitions','paths')},
        'pending':{'frontier_remaining':len(session['frontier'])-session['cursor'],
                   'next_layer':len(session['next_candidates']),'backlog':len(session['backlog'])},
        'cache':{'accounted_bytes':store.cache.size,'accounted_limit':store.cache.limit,
                 'hits':store.cache.hits,'misses':store.cache.misses,'evictions':store.cache.evictions},
        'no_DFT':True}


def _check_limits(stop_after,stop_after_combinations):
    for name,limit in (('stop_after',stop_after),('stop_after_combinations',stop_after_combinations)):
        if limit is not None and (isinstance(limit,bool) or not isinstance(limit,int) or limit<1):
            raise ValueError(name+' must be positive')


def _prepare_resume(store):
    """Match the original resume boundary, where network caches start cold."""
    store.conn.execute("DELETE FROM rows WHERE bucket LIKE 'cache/%' OR bucket='selector_cache'")
    store.conn.execute("DELETE FROM items WHERE bucket='legacy_deferred'")
    # The original checkpoint retains only descriptors needed by stored
    # mixtures/events and their electronic parents, not rejected proposals.
    store.conn.execute("DELETE FROM rows WHERE bucket='descriptors' AND key NOT IN "
                       "(SELECT key FROM rows WHERE bucket='needed_tokens')")
    store.cache.clear()


def run_disk_job(job,db_path,*,stop_after=None,stop_after_combinations=None,
                 cache_bytes=8*1024**2,fault_hook=None):
    with DatabaseLease(db_path):
        return _run_disk_job(job,db_path,stop_after=stop_after,stop_after_combinations=stop_after_combinations,
                             cache_bytes=cache_bytes,fault_hook=fault_hook)


def _run_disk_job(job,db_path,*,stop_after=None,stop_after_combinations=None,
                  cache_bytes=8*1024**2,fault_hook=None):
    _check_limits(stop_after,stop_after_combinations)
    normalized=search.normalize_job(job)
    if normalized['mode']=='paths' and normalized['conditions'].get('oxygen_reservoir'):
        raise ValueError('Targeted ambient dioxygen search currently requires in-memory storage')
    network=search._make_network(normalized)
    initial=search._initial_session(normalized,network)
    store=SQLiteStore(db_path,cache_bytes=cache_bytes,create=True)
    try:
        store.begin()
        _bind_network(store,network,fresh=True,metadata={})
        skip=set(MAP_FIELDS+SEQUENCE_FIELDS+TRACE_FIELDS+('descriptors',))
        metadata={key:value for key,value in initial.items() if key not in skip}
        metadata['disk_backend_source_sha256']=backend_manifest()
        metadata['disk_original_source_sha256']=json.loads((HERE/'original_sources.json').read_text(encoding='utf8'))['generation_source_sha256']
        metadata['disk_backend_runtime']=backend_runtime()
        metadata['disk_cache_bytes']=cache_bytes
        session=DiskSession(store,network,metadata,fresh=True,initial=initial,fault_hook=fault_hook)
        session._sync('initial');_check_sources(session);store.commit();store.begin()
        return search._execute(session,network,stop_after=stop_after,
                               stop_after_combinations=stop_after_combinations,include_checkpoint=False)
    finally:store.close()


def resume_disk_job(db_path,*,expected_job=None,budget=None,depth=None,beam=None,family_cap=None,
                    stop_after=None,stop_after_combinations=None,cache_bytes=None,fault_hook=None):
    with DatabaseLease(db_path):
        return _resume_disk_job(db_path,expected_job=expected_job,budget=budget,depth=depth,beam=beam,
                                family_cap=family_cap,stop_after=stop_after,
                                stop_after_combinations=stop_after_combinations,
                                cache_bytes=cache_bytes,fault_hook=fault_hook)


def _resume_disk_job(db_path,*,expected_job=None,budget=None,depth=None,beam=None,family_cap=None,
                     stop_after=None,stop_after_combinations=None,cache_bytes=None,fault_hook=None):
    _check_limits(stop_after,stop_after_combinations)
    store=SQLiteStore(db_path,cache_bytes=8*1024**2 if cache_bytes is None else cache_bytes)
    try:
        store.begin();metadata=store.get_meta('session')
        if cache_bytes is None:
            cache_bytes=metadata.get('disk_cache_bytes',8*1024**2)
            if type(cache_bytes) is not int or cache_bytes<0:raise ValueError('Stored cache budget is invalid')
            store.cache.limit=cache_bytes
        metadata['disk_cache_bytes']=cache_bytes
        if metadata.get('version')!=search.VERSION:raise ValueError('Unsupported checkpoint version')
        _check_sources(metadata)
        if metadata.get('source_sha256')!=search.source_manifest():raise ValueError('Checkpoint source/rule versions differ')
        if metadata['runtime']['rdkit']!=rdBase.rdkitVersion:raise ValueError('Checkpoint RDKit version differs')
        if metadata.get('input_sha256')!=search._digest({k:v for k,v in metadata['job'].items() if k!='search'}):
            raise ValueError('Checkpoint material, query or condition digest differs')
        if metadata.get('search_sha256')!=search._digest(metadata['job']['search']):
            raise ValueError('Checkpoint search settings digest differs')
        if expected_job is not None and search._digest(search.normalize_job(expected_job))!=search._digest(metadata['job']):
            raise ValueError('Checkpoint job differs from expected input')
        old=deepcopy(metadata['job']['search'])
        for name,value in (('budget',budget),('depth',depth),('beam',beam),('family_cap',family_cap)):
            if value is not None:
                if value<old[name]:raise ValueError('Resume limits may only increase: '+name)
                metadata['job']['search'][name]=value
        metadata['job']=search.normalize_job(metadata['job'])
        if metadata['job']['mode']=='paths' and metadata['job']['conditions'].get('oxygen_reservoir'):
            raise ValueError('Targeted ambient dioxygen search currently requires in-memory storage')
        metadata['search_sha256']=search._digest(metadata['job']['search'])
        _prepare_resume(store)
        metadata['disk_initial_maps']=[]
        metadata['disk_legacy_generated']=0
        network=search._make_network(metadata['job'])
        _bind_network(store,network,fresh=False,metadata=metadata)
        session=DiskSession(store,network,metadata,fault_hook=fault_hook)
        if any(session['job']['search'][key]!=old[key] for key in ('beam','family_cap','depth')):
            if session.get('work') is None:search._reselect_saved(session,network)
            else:session['reselect_after_work']=True
        return search._execute(session,network,stop_after=stop_after,
                               stop_after_combinations=stop_after_combinations,include_checkpoint=False)
    finally:store.close()


class DiskResultView:
    def __init__(self,db_path,*,cache_bytes=8*1024**2):
        self.store=SQLiteStore(db_path,cache_bytes=cache_bytes,read_only=True)
        self._session=self.store.get_meta('session')
        try:_check_sources(self._session)
        except BaseException:self.store.close();raise
    def __enter__(self):return self
    def __exit__(self,*unused):self.close()
    def close(self):self.store.close()
    def metadata(self):
        s=self._session
        return {'schema_version':search.RESULT_VERSION,'job':deepcopy(s['job']),
            'input_sha256':s['input_sha256'],'initial_mixture_id':s['root_id'],
            'initial_tokens':deepcopy(s['start']),'input_ledger':deepcopy(s['ledger']),
            'initial_ion_pairs':deepcopy(s['initial_ion_pairs']),'expanded':s['expanded'],
            'stop_reason':s['stop_reason'],'source_sha256':deepcopy(s['source_sha256']),
            'runtime':deepcopy(s['runtime']),'checkpoint_version':s['version'],
            'storage_provenance':{'backend':'sqlite-prototype',
                'backend_source_sha256':deepcopy(s['disk_backend_source_sha256']),
                'original_source_sha256':deepcopy(s['disk_original_source_sha256']),
                'backend_runtime':deepcopy(s['disk_backend_runtime'])},
            'pending':{'frontier_remaining':len(s['frontier'])-s['cursor'],
                       'next_layer':len(s['next_candidates']),'backlog':len(s['backlog'])},
            'truncation_diagnostics':deepcopy(s.get('truncation_diagnostics',{})),
            'no_DFT':True}
    def _items(self,bucket):
        mapping=self.store.map(bucket)
        for key in mapping:yield key,mapping[key]
    def iter_events(self):return self._items('events')
    def get_event(self,event_id):return self.store.map('events')[event_id]
    def iter_mixtures(self):return self._items('nodes')
    def get_mixture(self,node_id):return self.store.map('nodes')[node_id]
    def iter_descriptors(self):
        descriptors=self.store.map('descriptors')
        for token in self.store.map('needed_tokens'):
            if token in descriptors:yield token,descriptors[token]
    def get_descriptor(self,token):return self.store.map('descriptors')[token]
    def iter_species_tokens(self):return iter(self.store.map('species_tokens'))
    def get_species(self,token):
        if token not in self.store.map('species_tokens'):raise KeyError(token)
        return self.get_descriptor(token)
    def iter_transitions(self):return iter(self.store.sequence('transitions'))
    def iter_paths(self):
        pairs=self._session['initial_ion_pairs']
        if not pairs:
            yield from self.store.sequence('paths')
            return
        network=search._make_network(self._session['job'])
        _bind_network(self.store,network,fresh=False,metadata=self._session)
        for stored in self.store.sequence('paths'):
            item=deepcopy(stored)
            actual=search._pair_annotations(network,item['final_tokens'],pairs)
            if 'final_ion_pair_annotations' in item and item['final_ion_pair_annotations']!=actual:
                raise ValueError('Stored final ion-pair annotation differs from actual material')
            item['final_ion_pair_annotations']=actual
            yield item
    def iter_history(self):return iter(self.store.sequence('history'))
    def iter_path_storage_trace(self):return iter(self.store.sequence('path_storage_trace'))
    def iter_state_groups(self):return self._items('state_groups')
    def iter_generation_trace(self):return iter(self.store.sequence('generation_trace'))
    def iter_deferred(self):
        yield from self.store.sequence('deferred')
        yield from self.store.sequence('context_deferred')
    def iter_capability_deferred(self):
        yield from self.store.sequence('deferred')
        yield from self.store.sequence('legacy_deferred')
    def iter_provenance(self):return self._items('atom_provenance')
    def get_provenance(self,atom_map):return self.store.map('atom_provenance')[str(atom_map)]
    def iter_runtime_instances(self):
        cursor=self.store.conn.execute("SELECT key FROM rows WHERE bucket='registry_instances' "
            "ORDER BY json_extract(key,'$[0]') COLLATE BINARY,json_extract(key,'$[1]') COLLATE BINARY")
        mapping=self.store.map('registry_instances')
        for (raw,) in cursor:
            namespace,external=json.loads(raw);atoms=mapping[(namespace,external)]
            yield {'namespace':namespace,'external_id':external,
                   'atoms':[deepcopy(atoms[key]) for key in sorted(atoms)]}
    def _sorted_numeric_set(self,bucket):
        cursor=self.store.conn.execute('SELECT key FROM rows WHERE bucket=? ORDER BY CAST(key AS INTEGER)',(bucket,))
        for (raw,) in cursor:yield json.loads(raw)
    def iter_occupied_maps(self):return self._sorted_numeric_set('registry_occupied')
    def iter_feed_maps(self):return self._sorted_numeric_set('registry_feed')
    @property
    def next_map(self):return self._session.get('disk_context_next_map')


def open_result(db_path,*,cache_bytes=8*1024**2):return DiskResultView(db_path,cache_bytes=cache_bytes)


def inspect_checkpoint(db_path):
    with open_result(db_path) as view:
        metadata=view._session;store=view.store
        work=metadata.get('work')
        cursor=({'node_id':work.get('node_id'),'cursor':work.get('cursor'),
                 'combination_count':len(work.get('combinations',()))} if work else None)
        return {'storage':'sqlite','schema_version':'mechanism-sqlite-prototype-v1',
                'db_path':str(store.path.resolve()),'source_sha256':metadata['source_sha256'],
                'backend_source_sha256':metadata['disk_backend_source_sha256'],
                'original_source_sha256':metadata['disk_original_source_sha256'],
                'backend_runtime':metadata['disk_backend_runtime'],
                'input_sha256':metadata['input_sha256'],'search_sha256':metadata['search_sha256'],
                'expanded':metadata['expanded'],'stop_reason':metadata['stop_reason'],
                'commit_count':metadata.get('disk_commit_count',0),'work':cursor,
                'counts':{name:len(store.map(name) if name in ('nodes','events') else store.sequence(name))
                          for name in ('nodes','events','transitions','paths')},
                'pending':{'frontier_remaining':len(metadata['frontier'])-metadata['cursor'],
                           'next_layer':len(metadata['next_candidates']),'backlog':len(metadata['backlog'])},
                'no_DFT':True}


def export_result(db_path,output_path):
    """Stream a standard result from one read-only SQLite snapshot.

    Publication uses a temporary sibling and atomic replacement; no complete
    event, node, descriptor, provenance or history table is constructed.
    """
    target=Path(output_path);target.parent.mkdir(parents=True,exist_ok=True)
    if (canonical_path(target) in database_family(db_path) or
            family_identities(target) & family_identities(db_path)):
        raise ValueError('Export cannot replace the working database, a SQLite sidecar, or its hard-link alias')
    fd,temp_name=tempfile.mkstemp(prefix=target.name+'.',suffix='.tmp',dir=target.parent)
    temp=Path(temp_name)
    try:
        with open_result(db_path) as view, os.fdopen(fd,'wb') as raw:
            metadata=view.metadata();job=metadata['job']
            network=search._make_network(job)
            capabilities=network.capability_report()
            _bind_network(view.store,network,fresh=False,metadata=view._session)
            capabilities.pop('generation_trace',None);capabilities.pop('deferred',None)
            packed=gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) if target.suffix=='.gz' else raw
            with io.TextIOWrapper(packed,encoding='utf8',write_through=True) as stream:
                def scalar(value):json.dump(value,stream,ensure_ascii=False,separators=(',',':'),allow_nan=False)
                def array(values):
                    stream.write('[');first=True
                    for value in values:
                        if not first:stream.write(',')
                        first=False;scalar(value)
                    stream.write(']')
                def mapping(items):
                    stream.write('{');first=True
                    for key,value in items:
                        if not first:stream.write(',')
                        first=False;scalar(str(key));stream.write(':');scalar(value)
                    stream.write('}')
                def field(name,write):
                    nonlocal first_field
                    if not first_field:stream.write(',')
                    first_field=False;scalar(name);stream.write(':');write()
                def paths():
                    for item in view.iter_paths():
                        yield item
                def network_field():
                    stream.write('{');scalar('species');stream.write(':')
                    mapping((token,view.get_species(token)) for token in view.iter_species_tokens())
                    stream.write(',');scalar('events');stream.write(':');mapping(view.iter_events())
                    stream.write(',');scalar('mixtures');stream.write(':');mapping(view.iter_mixtures())
                    stream.write(',');scalar('transitions');stream.write(':');array(view.iter_transitions())
                    stream.write(',');scalar('chemical_state_groups');stream.write(':');mapping(view.iter_state_groups())
                    stream.write('}')
                def runtime_registry():
                    if network is getattr(network,'network',network):
                        stream.write('{}');return
                    stream.write('{');scalar('version');stream.write(':');scalar('context-map-registry-v1')
                    stream.write(',');scalar('instances');stream.write(':');array(view.iter_runtime_instances())
                    stream.write(',');scalar('occupied_maps');stream.write(':');array(view.iter_occupied_maps())
                    stream.write(',');scalar('feed_maps');stream.write(':');array(view.iter_feed_maps())
                    stream.write(',');scalar('next_map');stream.write(':');scalar(view.next_map);stream.write('}')
                def capability_field():
                    stream.write('{');first=True
                    for key,value in capabilities.items():
                        if not first:stream.write(',')
                        first=False;scalar(key);stream.write(':');scalar(value)
                    for key,values in (('generation_trace',view.iter_generation_trace()),
                                       ('deferred',view.iter_capability_deferred())):
                        if not first:stream.write(',')
                        first=False;scalar(key);stream.write(':');array(values)
                    stream.write('}')
                stream.write('{');first_field=True
                for key in ('schema_version','job','input_sha256','initial_mixture_id','initial_tokens','input_ledger'):
                    field(key,lambda key=key:scalar(metadata[key]))
                field('atom_provenance',lambda:mapping(view.iter_provenance()))
                field('initial_ion_pairs',lambda:scalar(metadata['initial_ion_pairs']))
                field('paths',lambda:array(paths()))
                for key in ('expanded','stop_reason'):
                    field(key,lambda key=key:scalar(metadata[key]))
                field('history',lambda:array(view.iter_history()))
                field('network',network_field)
                field('pending',lambda:scalar(metadata['pending']))
                field('path_storage_trace',lambda:array(view.iter_path_storage_trace()))
                field('truncation_diagnostics',lambda:scalar(metadata['truncation_diagnostics']))
                field('electronic_states',lambda:mapping(view.iter_descriptors()))
                field('network_runtime_state',runtime_registry)
                field('generation_trace',lambda:array(view.iter_generation_trace()))
                field('deferred',lambda:array(view.iter_deferred()))
                field('capabilities',capability_field)
                for key in ('source_sha256','runtime','checkpoint_version','no_DFT'):
                    field(key,lambda key=key:scalar(metadata[key]))
                field('storage_provenance',lambda:scalar(metadata['storage_provenance']))
                field('limitations',lambda:scalar([
                    'Finite supported rules and budgets; absence is not exclusion.',
                    'Unknown energies remain unknown; no activation rates or yields are predicted.',
                    'Reference evidence, species-state dependence and a verified PES are distinct.']))
                stream.write('}');stream.flush()
                if packed is raw:
                    os.fsync(raw.fileno())
            if not raw.closed:
                raw.flush();os.fsync(raw.fileno())
        os.replace(temp,target)
        return {'status':'exported','path':str(target.resolve()),'schema_version':search.RESULT_VERSION}
    except BaseException:
        try:os.close(fd)
        except OSError:pass
        try:temp.unlink()
        except FileNotFoundError:pass
        raise
