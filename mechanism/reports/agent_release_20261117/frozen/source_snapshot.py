"""Capture a small, byte-verified Python source tree for fresh workers.

This module uses only the Python standard library.  A snapshot is an execution
input, not a general filesystem sandbox: arbitrary dynamic paths or external
dependencies are outside its guarantee. Local non-Python inputs must be
immediate package data or explicitly listed in ``extra_files``.
"""
from contextlib import suppress
import hashlib
import importlib
import importlib.abc
import importlib.machinery
import json
import keyword
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import sys
import tempfile


SCHEMA='mechanism-source-snapshot-v1'
MANIFEST='__source_snapshot_manifest__.json'
DEFAULT_FILE_BYTES=8*1024*1024
DEFAULT_TOTAL_BYTES=64*1024*1024
DEFAULT_FILE_COUNT=10000
_DATA_EXTENSIONS={'.json','.toml','.yaml','.yml','.csv','.txt','.dat'}
_OUTPUT_WORDS=('_report','_result','_results','_validation','_checkpoint',
               '_progress','_diagnostic','_diagnostics','_evidence')
_HASH=re.compile(r'^[0-9a-f]{64}$')
_LAUNCHERS={'mechanism_batch','mechanism_leases','mechanism_worker','windows_job','source_snapshot',
            'mechanism_api','mechanism_cli'}
_MAIN_FILES={name+'.py' for name in _LAUNCHERS} | {
    'check_source_snapshot.py','check_mechanism_batch.py'}


def _under(path,root):
    try:path.relative_to(root);return True
    except ValueError:return False


def _positive_int(value,name):
    if type(value) is not int or value<1:raise ValueError(name+' must be a positive integer')
    return value


def _relative_name(value):
    if not isinstance(value,str) or not value or '\x00' in value:
        raise ValueError('Snapshot path must be a nonempty relative string')
    text=value.replace('\\','/')
    raw=text.split('/')
    windows=PureWindowsPath(value);posix=PurePosixPath(text)
    if (windows.is_absolute() or windows.drive or posix.is_absolute() or
            any(part in ('','.','..') for part in raw) or ':' in text):
        raise ValueError('Snapshot path cannot be absolute or traverse directories')
    return posix.as_posix()


def _check_not_link(path):
    if path.is_symlink() or (hasattr(os.path,'isjunction') and os.path.isjunction(path)):
        raise ValueError('Source snapshot does not follow symbolic links or junctions')


def _safe_source(root,relative):
    name=_relative_name(relative);current=root
    for part in PurePosixPath(name).parts:
        current=current/part;_check_not_link(current)
    if not _under(current.resolve(),root):raise ValueError('Source path escapes its root')
    if not current.is_file():raise ValueError('Declared source file does not exist: '+name)
    return current


def _is_data(name):
    path=Path(name);stem=path.stem.lower()
    if path.suffix.lower() not in _DATA_EXTENSIONS:return False
    if stem.startswith(('test_','check_')) or any(stem.endswith(word) for word in _OUTPUT_WORDS):return False
    return name!=MANIFEST


def _source_files(root,module,out,extra_files):
    parts=module.split('.')
    if (not parts or any(not p.isidentifier() or keyword.iskeyword(p) for p in parts)):
        raise ValueError('Engine module must be a dotted Python identifier')
    # Every parent component must be an ordinary importable package.
    parent=root
    for part in parts[:-1]:
        parent=parent/part;_check_not_link(parent)
        if not (parent/'__init__.py').is_file():raise ValueError('Missing importable engine package: '+str(parent))
    entry_file=parent/(parts[-1]+'.py');entry_package=parent/parts[-1]/'__init__.py'
    if entry_file.is_file():_check_not_link(entry_file)
    elif entry_package.is_file():_check_not_link(entry_package)
    else:raise ValueError('Engine module is not present beneath its importable root')
    files={}
    def add(path):
        _check_not_link(path)
        relative=path.relative_to(root).as_posix()
        files[relative]=_safe_source(root,relative)
    def is_excluded(path):
        absolute=path.resolve()
        if out!=root and _under(out,root) and _under(absolute,out):return True
        return out==root and path.name.startswith('source_snapshot_')
    def walk_package(directory):
        _check_not_link(directory)
        for child in sorted(directory.iterdir(),key=lambda p:p.name):
            if is_excluded(child):continue
            if child.is_symlink() or (hasattr(os.path,'isjunction') and os.path.isjunction(child)):
                if child.suffix=='.py' or _is_data(child.name) or child.is_dir():_check_not_link(child)
                continue
            if child.is_file() and (child.suffix=='.py' or _is_data(child.name)):add(child)
            elif child.is_dir() and (child/'__init__.py').is_file():walk_package(child)
    # Include flat siblings even for a package entry: delayed absolute helper
    # imports can then resolve to the captured root rather than the workspace.
    for child in sorted(root.iterdir(),key=lambda p:p.name):
        if is_excluded(child):continue
        if child.is_symlink() or (hasattr(os.path,'isjunction') and os.path.isjunction(child)):
            if child.suffix=='.py' or (len(parts)==1 and _is_data(child.name)) or child.is_dir():
                _check_not_link(child)
            continue
        if child.is_file() and (child.suffix=='.py' or (len(parts)==1 and _is_data(child.name))):add(child)
        elif child.is_dir() and (child/'__init__.py').is_file():walk_package(child)
    for item in extra_files:
        relative=_relative_name(item)
        if relative==MANIFEST:raise ValueError('Reserved manifest path cannot be declared as source')
        source=_safe_source(root,relative)
        if ((out!=root and _under(out,root) and _under(source.resolve(),out)) or
                source.suffix.lower() in ('.sqlite','.db','.wal','.shm')):
            raise ValueError('Snapshot output and database files cannot be source dependencies')
        files[relative]=source
    # Windows filesystems cannot distinguish case-only names. Refuse a source
    # that would collapse differently named modules on another platform.
    if len({name.casefold() for name in files})!=len(files):
        raise ValueError('Source names collide under case-insensitive comparison')
    return files


def _stream_hash(path):
    digest=hashlib.sha256();size=0
    with path.open('rb') as stream:
        while True:
            chunk=stream.read(128*1024)
            if not chunk:break
            size+=len(chunk);digest.update(chunk)
    return size,digest.hexdigest()


def _cleanup_snapshot(path,out):
    resolved=path.resolve()
    if resolved==out or not _under(resolved,out):raise ValueError('Refusing cleanup outside snapshot output')
    def onerror(func,name,info):
        os.chmod(name,stat.S_IWRITE|stat.S_IREAD);func(name)
    shutil.rmtree(path,onerror=onerror)


def snapshot_entry(engine_dir,engine_module,output_dir,*,extra_files=(),
                   max_file_bytes=DEFAULT_FILE_BYTES,max_total_bytes=DEFAULT_TOTAL_BYTES,
                   max_files=DEFAULT_FILE_COUNT):
    """Capture importable source and return its exact manifest SHA and root.

    ``engine_dir`` is the directory a worker would otherwise put on sys.path.
    Flat sibling modules and ordinary importable packages below it are copied.
    Runtime databases/results/caches are excluded. Copying and hashing stream
    bytes; limits are checked before and during each copy.
    """
    for value,name in ((max_file_bytes,'max_file_bytes'),(max_total_bytes,'max_total_bytes'),
                       (max_files,'max_files')):_positive_int(value,name)
    if max_files>DEFAULT_FILE_COUNT:raise ValueError('max_files exceeds the verifier file-count ceiling')
    if not isinstance(engine_module,str):raise ValueError('engine_module must be a string')
    if not isinstance(extra_files,(list,tuple)):raise ValueError('extra_files must be a sequence of paths')
    root=Path(engine_dir).resolve(strict=True)
    if not root.is_dir():raise ValueError('engine_dir must be a directory')
    out=Path(output_dir).resolve();out.mkdir(parents=True,exist_ok=True)
    files=_source_files(root,engine_module,out,extra_files)
    if not files or len(files)>max_files:raise ValueError('Source file count exceeds snapshot budget')
    total=0
    for relative,source in files.items():
        size=source.stat().st_size
        if size>max_file_bytes:raise ValueError('Source exceeds per-file snapshot budget: '+relative)
        total+=size
        if total>max_total_bytes:raise ValueError('Source exceeds total snapshot budget')
    snapshot=Path(tempfile.mkdtemp(prefix='source_snapshot_',dir=out)).resolve()
    entries=[];copied=0
    try:
        for relative,source in sorted(files.items()):
            _safe_source(root,relative)
            target=snapshot.joinpath(*PurePosixPath(relative).parts);target.parent.mkdir(parents=True,exist_ok=True)
            before=source.stat();digest=hashlib.sha256();length=0
            with source.open('rb') as original,target.open('xb') as dest:
                while True:
                    chunk=original.read(128*1024)
                    if not chunk:break
                    length+=len(chunk);copied+=len(chunk)
                    if length>max_file_bytes or copied>max_total_bytes:
                        raise ValueError('Source grew beyond the snapshot budget while copying')
                    digest.update(chunk);dest.write(chunk)
            after=source.stat();size,source_hash=_stream_hash(source)
            if (before.st_size!=after.st_size or before.st_mtime_ns!=after.st_mtime_ns or
                    length!=size or digest.hexdigest()!=source_hash):
                raise ValueError('Source changed while the snapshot was being captured: '+relative)
            entries.append({'path':relative,'size':length,'sha256':digest.hexdigest()})
        manifest={'schema':SCHEMA,'engine_module':engine_module,'source_root':str(root),
                  'snapshot_root':str(snapshot),'files':entries,
                  'extra_files':sorted(_relative_name(item) for item in extra_files),
                  'limitations':['external dynamic files and undeclared modules are not captured',
                                 'read-only file mode is advisory; verify before every import']}
        payload=json.dumps(manifest,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
        manifest_path=snapshot/MANIFEST
        with manifest_path.open('xb') as stream:stream.write(payload)
        for relative in files:os.chmod(snapshot.joinpath(*PurePosixPath(relative).parts),stat.S_IREAD)
        os.chmod(manifest_path,stat.S_IREAD)
        return {'manifest_path':str(manifest_path),'manifest_sha256':hashlib.sha256(payload).hexdigest(),
                'snapshot_root':str(snapshot),'engine_module':engine_module}
    except BaseException:
        with suppress(Exception):_cleanup_snapshot(snapshot,out)
        raise


def verify_snapshot(manifest_path,expected_sha256):
    """Check manifest bytes, exact file set and every source byte, then return metadata."""
    if not isinstance(expected_sha256,str) or not _HASH.fullmatch(expected_sha256):
        raise ValueError('Expected snapshot manifest SHA-256 must be lowercase hexadecimal')
    path=Path(manifest_path).resolve(strict=True);root=path.parent
    if path.name!=MANIFEST:raise ValueError('Unexpected snapshot manifest filename')
    _check_not_link(Path(manifest_path))
    with path.open('rb') as stream:payload=stream.read(16*1024*1024+1)
    if len(payload)>16*1024*1024:raise ValueError('Snapshot manifest exceeds validation budget')
    if hashlib.sha256(payload).hexdigest()!=expected_sha256:
        raise ValueError('Snapshot manifest SHA-256 mismatch')
    manifest=json.loads(payload)
    if manifest.get('schema')!=SCHEMA or Path(manifest.get('snapshot_root','')).resolve()!=root:
        raise ValueError('Snapshot manifest root or schema differs')
    entries=manifest.get('files')
    if not isinstance(entries,list) or not entries or len(entries)>DEFAULT_FILE_COUNT:
        raise ValueError('Invalid snapshot file list')
    expected={}
    for item in entries:
        if not isinstance(item,dict):raise ValueError('Invalid snapshot file entry')
        name=_relative_name(item.get('path'))
        if name==MANIFEST or name in expected or not _HASH.fullmatch(str(item.get('sha256',''))):
            raise ValueError('Duplicate, reserved or invalid snapshot file entry')
        if type(item.get('size')) is not int or item['size']<0:
            raise ValueError('Invalid snapshot file size')
        expected[name]=item
    if len({name.casefold() for name in expected})!=len(expected):
        raise ValueError('Snapshot names collide under case-insensitive comparison')
    module=manifest.get('engine_module')
    if not isinstance(module,str) or any(not part.isidentifier() or keyword.iskeyword(part)
                                         for part in module.split('.')):
        raise ValueError('Snapshot engine module is invalid')
    pieces=module.split('.')
    if any('/'.join(pieces[:i]+['__init__.py']) not in expected for i in range(1,len(pieces))):
        raise ValueError('Snapshot engine parent package is absent')
    entry='/'.join(pieces)
    if entry+'.py' not in expected and entry+'/__init__.py' not in expected:
        raise ValueError('Snapshot engine entry file is absent')
    declared=manifest.get('extra_files',[])
    if not isinstance(declared,list) or any(_relative_name(x) not in expected for x in declared):
        raise ValueError('A declared source dependency is absent')
    actual=set()
    for directory,dirs,files in os.walk(root,followlinks=False):
        base=Path(directory)
        for name in dirs:_check_not_link(base/name)
        for name in files:
            file=base/name;_check_not_link(file)
            rel=file.relative_to(root).as_posix()
            if rel!=MANIFEST:actual.add(rel)
    if actual!=set(expected):raise ValueError('Snapshot contains missing or undeclared files')
    for name,item in expected.items():
        source=_safe_source(root,name);size,digest=_stream_hash(source)
        if size!=item['size'] or digest!=item['sha256']:
            raise ValueError('Snapshot file SHA-256 or size differs: '+name)
    return manifest


class _OriginalSourceGuard(importlib.abc.MetaPathFinder):
    def __init__(self,source_root,snapshot_root,entries):
        self.source_root=source_root;self.snapshot_root=snapshot_root
        self.entries={item['path']:item for item in entries}
    def find_spec(self,fullname,path=None,target=None):
        spec=importlib.machinery.PathFinder.find_spec(fullname,path)
        if spec is None:return None
        locations=[]
        if spec.origin and spec.origin not in ('built-in','frozen'):
            lexical=Path(os.path.abspath(spec.origin));origin=lexical.resolve()
            if _under(lexical,self.snapshot_root):
                current=self.snapshot_root
                for part in lexical.relative_to(self.snapshot_root).parts:
                    current=current/part;_check_not_link(current)
                if not _under(origin,self.snapshot_root):
                    raise ImportError('Snapshot module escaped its verified root: '+fullname)
            if _under(origin,self.snapshot_root):
                name=origin.relative_to(self.snapshot_root).as_posix()
                expected=self.entries.get(name)
                if expected is None:raise ImportError('Undeclared module in snapshot: '+fullname)
                size,digest=_stream_hash(origin)
                if size!=expected['size'] or digest!=expected['sha256']:
                    raise ImportError('Snapshot module bytes changed before import: '+fullname)
            locations.append(spec.origin)
        if spec.submodule_search_locations is not None:locations.extend(spec.submodule_search_locations)
        for location in locations:
            try:resolved=Path(location).resolve()
            except (OSError,ValueError):continue
            if _under(resolved,self.source_root) and not _under(resolved,self.snapshot_root):
                raise ImportError('Undeclared import would read the original source tree: '+fullname)
        return None


def _verified_launchers(allowed,manifest):
    if allowed is None:return set()
    if not isinstance(allowed,dict):raise ValueError('allowed_loaded must map module names to exact SHA-256')
    engine=manifest['engine_module'];top=engine.split('.')[0]
    root=Path(manifest['source_root']).resolve();snapshot=Path(manifest['snapshot_root']).resolve()
    engine_packages=(root/top,snapshot/top)
    engine_parts=engine.split('.')
    engine_entries=tuple(base.joinpath(*engine_parts).with_suffix('.py') for base in (root,snapshot))
    verified=set()
    for name,expected in allowed.items():
        if not isinstance(name,str) or not isinstance(expected,str) or not _HASH.fullmatch(expected):
            raise ValueError('Allowed launcher needs a module name and lowercase SHA-256')
        if name==top or name.startswith(top+'.'):
            raise ValueError('Engine modules and their dependencies cannot be pre-authorized')
        main=name in ('__main__','__mp_main__');leaf=name.rsplit('.',1)[-1]
        if not main and leaf not in _LAUNCHERS:
            raise ValueError('Only named launcher modules may be pre-authorized')
        module=sys.modules.get(name);file=getattr(module,'__file__',None) if module else None
        if not file:raise ValueError('Allowed launcher is not already loaded from a file: '+name)
        path=Path(file).resolve(strict=True)
        if ((main and path.name not in _MAIN_FILES) or
                (not main and path.name!=leaf+'.py') or
                any(_under(path,package) and package.is_dir() for package in engine_packages) or
                path in engine_entries):
            raise ValueError('Allowed module is not an independent launcher: '+name)
        _,actual=_stream_hash(path)
        if actual!=expected:raise ValueError('Loaded launcher SHA-256 differs: '+name)
        verified.add(name)
    return verified


def import_snapshot(manifest_path,expected_sha256,*,allowed_loaded=None):
    """Verify and import the entry in a fresh worker; installs a source guard.

    This changes sys.path/sys.meta_path and disables pycache in the calling
    process. Use only once in a fresh worker. ``allowed_loaded`` can pin
    explicitly named launcher modules by SHA; engine modules/chemical helpers
    cannot be allowlisted. Third-party packages are external dependencies.
    """
    manifest=verify_snapshot(manifest_path,expected_sha256)
    root=Path(manifest['source_root']).resolve();snapshot=Path(manifest['snapshot_root']).resolve()
    verified=_verified_launchers(allowed_loaded,manifest)
    local_names=set()
    for item in manifest['files']:
        parts=PurePosixPath(item['path']).parts
        if len(parts)==1 and parts[0].endswith('.py'):local_names.add(parts[0][:-3])
        if len(parts)==2 and parts[1]=='__init__.py':local_names.add(parts[0])
    for name,module in list(sys.modules.items()):
        if name in verified:continue
        if name.split('.')[0] in local_names:
            raise RuntimeError('A source-tree module was already imported before snapshot activation: '+name)
        file=getattr(module,'__file__',None)
        if file:
            try:resolved=Path(file).resolve()
            except (OSError,ValueError):continue
            if ((_under(resolved,root) and not _under(resolved,snapshot)) or
                    (name in ('__main__','__mp_main__') and _under(resolved,snapshot))):
                raise RuntimeError('A source-tree module was already imported before snapshot activation: '+name)
    def allowed(entry):
        try:resolved=Path(entry or os.getcwd()).resolve()
        except (OSError,ValueError):return True
        return not _under(resolved,root) or _under(resolved,snapshot)
    sys.path[:]=[str(snapshot)]+[entry for entry in sys.path if allowed(entry) and Path(entry or os.getcwd()).resolve()!=snapshot]
    sys.dont_write_bytecode=True
    sys.meta_path.insert(0,_OriginalSourceGuard(root,snapshot,manifest['files']))
    module=importlib.import_module(manifest['engine_module'])
    path=getattr(module,'__file__',None)
    if not path or not _under(Path(path).resolve(),snapshot):
        raise ImportError('Engine did not import from its verified source snapshot')
    return module
