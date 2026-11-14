"""Checks shared by the isolated benchmark search and evaluation workers."""
import hashlib
import json
import os
import platform
from pathlib import Path
import sqlite3
import sys
import uuid

from .frozen_jobs import FROZEN_SHA256, canonical_bytes, case_to_job, load_manifest

SOFTWARE_SUMMARY_SHA256 = 'abe3900c44e17973ad0083954bb69873abcf2a737fac0cc6b3bc2705852da397'

def sha256_file(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def case_for_job(db_path, job):
    """Bind the exact frozen case to the database's dedicated case directory."""
    path = Path(db_path).resolve()
    if path.name != 'checkpoint.sqlite':
        raise ValueError('Benchmark database must be named checkpoint.sqlite')
    case_id = path.parent.name
    matches = [case for case in load_manifest()['cases'] if case['id'] == case_id]
    if len(matches) != 1 or matches[0]['substrate']['kind'] != 'periodic_repeat':
        raise ValueError('Database directory does not name a frozen chemical case')
    if canonical_bytes(case_to_job(matches[0])) != canonical_bytes(job):
        raise ValueError('The worker job differs from its frozen case')
    return matches[0]


def check_checkpoint_job(db_path, job):
    from disk_backend.disk_search import open_result, search
    with open_result(db_path) as view:
        metadata = view.metadata()
    if search._digest(search.normalize_job(job)) != search._digest(metadata['job']):
        raise ValueError('Checkpoint material, conditions, target or search settings differ')
    return metadata


def runtime_fingerprint(db_path):
    """Record runtime versions and the actual loaded native-module bytes."""
    import _sqlite3
    import networkx
    import numpy
    import psutil
    import yaml
    from rdkit import rdBase
    from rdkit.Chem import rdchem
    try:
        from psutil import _psutil_windows as psutil_native
    except ImportError:
        raise RuntimeError('Windows psutil native module is required') from None
    paths = {'python_executable': sys.executable, 'rdkit_rdBase': rdBase.__file__,
             'rdkit_rdchem': rdchem.__file__, 'sqlite_module': _sqlite3.__file__,
             'psutil_native': psutil_native.__file__}
    root = Path(db_path).resolve().parent.parent.parent
    summary_path = root / 'evidence' / 'software_summary.json'
    if sha256_file(summary_path) != SOFTWARE_SUMMARY_SHA256:
        raise ValueError('Worker software-validation evidence differs')
    with summary_path.open('r', encoding='utf-8') as stream:
        summary = json.load(stream)
    tested = summary['native_runtime_before']['binary_sha256']
    actual_tested = {path: sha256_file(path) for path in tested}
    if actual_tested != tested:
        raise ValueError('Worker tested-native binary bytes differ')
    return {'python': platform.python_version(), 'rdkit': rdBase.rdkitVersion,
            'sqlite': sqlite3.sqlite_version, 'psutil': psutil.__version__,
            'package_versions': {'networkx': networkx.__version__, 'numpy': numpy.__version__,
                                 'yaml': yaml.__version__},
            'tested_binary_sha256': actual_tested,
            'native_files': {key: {'path': str(Path(value).resolve()),
                                   'sha256': sha256_file(value)}
                             for key, value in paths.items()}}


def pin_case_runtime(db_path, job, runtime, *, create):
    """Pin actual native-runtime bytes before the first database is created."""
    path = Path(db_path).resolve().parent / 'runtime.json'
    expected = {'schema': 'disk-benchmark-case-runtime-v1',
                'frozen_manifest_sha256': FROZEN_SHA256,
                'job_sha256': hashlib.sha256(canonical_bytes(job)).hexdigest(),
                'runtime': runtime}
    if create:
        temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
        try:
            with temporary.open('x', encoding='utf-8', newline='\n') as stream:
                json.dump(expected, stream, sort_keys=True, separators=(',', ':'))
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            try:
                os.link(temporary, path)
            except FileExistsError:
                pass
        finally:
            if temporary.exists():
                temporary.unlink()
    if not path.is_file():
        raise ValueError('Case has no pinned runtime evidence')
    with path.open('r', encoding='utf-8') as stream:
        actual = json.load(stream)
    if actual != expected:
        raise ValueError('Case runtime or exact frozen job differs from its pinned record')
    return {'path': str(path), 'sha256': sha256_file(path)}
