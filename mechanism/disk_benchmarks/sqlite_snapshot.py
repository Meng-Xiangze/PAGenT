"""Publish a fixed, independently inspected SQLite checkpoint snapshot.

SQLite's backup API copies a pinned read transaction, including committed WAL
pages. A raw copy of the main file is not a checkpoint snapshot. The caller
must not modify a published snapshot; no existing destination is replaced.
"""
import os
from pathlib import Path
import sqlite3
import uuid

from disk_backend.db_lease import DatabaseLease, database_family, family_identities
from disk_backend.disk_search import inspect_checkpoint, open_result
from .worker_common import sha256_file


def _logical_cursor(view):
    session, store = view._session, view.store
    work = session.get('work')
    return {
        'source_sha256': session['source_sha256'],
        'backend_source_sha256': session['disk_backend_source_sha256'],
        'original_source_sha256': session['disk_original_source_sha256'],
        'backend_runtime': session['disk_backend_runtime'],
        'input_sha256': session['input_sha256'], 'search_sha256': session['search_sha256'],
        'expanded': session['expanded'], 'stop_reason': session['stop_reason'],
        'commit_count': session.get('disk_commit_count', 0),
        'work': ({'node_id': work.get('node_id'), 'cursor': work.get('cursor'),
                  'combination_count': len(work.get('combinations', ())) } if work else None),
        'counts': {name: len(store.map(name) if name in ('nodes', 'events')
                              else store.sequence(name))
                   for name in ('nodes', 'events', 'transitions', 'paths')},
        'pending': {'frontier_remaining': len(session['frontier']) - session['cursor'],
                    'next_layer': len(session['next_candidates']), 'backlog': len(session['backlog'])}}


def _check_distinct(source, destination):
    if database_family(source) & database_family(destination):
        raise ValueError('Snapshot destination overlaps source or a SQLite sidecar')
    if family_identities(source) & family_identities(destination):
        raise ValueError('Snapshot destination aliases source or a sidecar by file identity')
    for name in database_family(destination):
        if Path(name).exists():
            raise FileExistsError('Snapshot destination or its SQLite sidecar already exists: ' + name)


def create_snapshot(source, destination):
    """Return the pinned checkpoint cursor and SHA after safe atomic publish.

    Acquires normal database leases for both paths; the source lease also
    composes with a same-thread lease held by the surrounding batch worker.
    Atomic non-replacing hard-link publication requires both names on one
    filesystem; the temporary file is created beside the destination.
    """
    source = Path(source).resolve(strict=True)
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    _check_distinct(source, destination)
    with DatabaseLease(source), DatabaseLease(destination):
        _check_distinct(source, destination)
        temporary = destination.with_name(destination.name + '.' + uuid.uuid4().hex + '.tmp')
        fd = os.open(str(temporary), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        try:
            # open_result establishes BEGIN before inspecting the first page.
            with open_result(source) as view:
                before = _logical_cursor(view)
                target = sqlite3.connect(str(temporary))
                try:
                    view.store.conn.backup(target, pages=512)
                    result = target.execute('PRAGMA integrity_check').fetchall()
                    if result != [('ok',)]:
                        raise ValueError('Backup failed SQLite integrity_check')
                finally:
                    target.close()
                if before != _logical_cursor(view):
                    raise ValueError('Pinned source cursor changed inside the read transaction')
            tested = inspect_checkpoint(temporary)
            actual = {key: tested[key] for key in before}
            if actual != before:
                raise ValueError('Backup checkpoint cursor or provenance differs from the pinned source')
            with temporary.open('r+b') as stream:
                os.fsync(stream.fileno())
            digest = sha256_file(temporary)
            size = temporary.stat().st_size
            _check_distinct(source, destination)
            # Unlike replace/rename, link fails atomically if destination exists.
            os.link(temporary, destination)
            temporary.unlink()
            return {'path': str(destination), 'sha256': digest, 'size_bytes': size,
                    'source': str(source), 'source_cursor': before,
                    'integrity_check': 'passed', 'method': 'sqlite-backup-pinned-read-transaction'}
        finally:
            if temporary.exists():
                temporary.unlink()
