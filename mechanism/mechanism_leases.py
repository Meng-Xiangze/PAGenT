"""Cross-process, crash-recoverable ownership of a mechanism database.

The worker owns its lease. A coordinator crash cannot release a live worker's
ownership. Registry transactions are short; independent databases remain
parallel. Callers must not replace an active database or its sidecar paths.
"""
import os
from pathlib import Path
import sqlite3
import tempfile
import threading
import uuid

import psutil


class DatabaseBusyError(RuntimeError):
    pass


def canonical_path(path):
    return os.path.normcase(os.path.realpath(os.path.abspath(os.fspath(path))))


def database_family(path):
    path = canonical_path(path)
    return {canonical_path(path + suffix) for suffix in ('', '-wal', '-shm', '-journal')}


def _identity(path):
    try:
        value = os.stat(path)
    except FileNotFoundError:
        return None
    return str(value.st_dev), str(value.st_ino)


def family_identities(path):
    return {identity for name in database_family(path)
            if (identity := _identity(name)) is not None}


def _owner_alive(row):
    try:
        process = psutil.Process(row['owner_pid'])
        if abs(process.create_time() - row['owner_started']) > 0.001:
            return False
        if process.status() == psutil.STATUS_ZOMBIE:
            return False
        return any(thread.id == row['owner_thread'] for thread in process.threads())
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        # Inability to inspect a live owner never authorizes stealing its DB.
        return True


class DatabaseLease:
    def __init__(self, db_path, *, registry_path=None):
        self.db_path = canonical_path(db_path)
        default = Path(tempfile.gettempdir()) / 'polymer-pathway-toolkit' / 'database-leases-v1.sqlite'
        self.registry_path = Path(registry_path or default).resolve()
        if database_family(self.registry_path) & database_family(self.db_path):
            raise ValueError('Lease registry must be separate from the task database')
        if family_identities(self.registry_path) & family_identities(self.db_path):
            raise ValueError('Task database aliases its lease registry')
        self.token = None
        self.owner_pid = os.getpid()
        self.owner_started = psutil.Process().create_time()
        self.owner_thread = threading.get_native_id()

    def _connection(self):
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.registry_path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA synchronous=FULL')
        connection.execute('''CREATE TABLE IF NOT EXISTS leases(
            token TEXT PRIMARY KEY, db_path TEXT NOT NULL UNIQUE,
            owner_pid INTEGER NOT NULL, owner_started REAL NOT NULL,
            owner_thread INTEGER NOT NULL, refs INTEGER NOT NULL,
            file_dev TEXT, file_ino TEXT)''')
        return connection

    def acquire(self):
        if self.token is not None:
            raise RuntimeError('This lease instance is already acquired')
        connection = self._connection()
        try:
            connection.execute('BEGIN IMMEDIATE')
            rows = connection.execute('SELECT * FROM leases').fetchall()
            live = []
            for row in rows:
                if not _owner_alive(row):
                    connection.execute('DELETE FROM leases WHERE token=?', (row['token'],))
                else:
                    live.append(row)
            requested_family = database_family(self.db_path)
            requested_ids = family_identities(self.db_path)
            for row in live:
                stored_identity = ((row['file_dev'], row['file_ino'])
                                   if row['file_dev'] is not None else None)
                current_identity = _identity(row['db_path'])
                # Store a newly created file's identity when first observed.
                # An already known identity remains protected across path changes.
                if stored_identity is None and current_identity is not None:
                    connection.execute('UPDATE leases SET file_dev=?,file_ino=? WHERE token=?',
                                       (*current_identity, row['token']))
                protected_ids = family_identities(row['db_path'])
                if stored_identity is not None:
                    protected_ids.add(stored_identity)
                overlap = (requested_family & database_family(row['db_path']) or
                           requested_ids & protected_ids)
                if not overlap:
                    continue
                same_owner = (row['owner_pid'] == self.owner_pid and
                    abs(row['owner_started'] - self.owner_started) <= 0.001 and
                    row['owner_thread'] == self.owner_thread)
                if row['db_path'] == self.db_path and same_owner:
                    if stored_identity is not None and current_identity != stored_identity:
                        raise DatabaseBusyError('Database identity changed while leased')
                    connection.execute('UPDATE leases SET refs=refs+1 WHERE token=?', (row['token'],))
                    self.token = row['token']
                    break
                raise DatabaseBusyError('Database or SQLite sidecar is owned by another execution')
            if self.token is None:
                self.token = uuid.uuid4().hex
                identity = _identity(self.db_path)
                connection.execute('INSERT INTO leases VALUES(?,?,?,?,?,?,?,?)',
                    (self.token, self.db_path, self.owner_pid, self.owner_started,
                     self.owner_thread, 1, *(identity or (None, None))))
            connection.commit()
            return self
        except BaseException:
            connection.rollback()
            self.token = None
            raise
        finally:
            connection.close()

    def release(self):
        if self.token is None:
            return
        if (os.getpid(), threading.get_native_id()) != (self.owner_pid, self.owner_thread):
            raise RuntimeError('Only the acquiring worker thread may release this lease')
        connection = self._connection()
        try:
            connection.execute('BEGIN IMMEDIATE')
            row = connection.execute('SELECT * FROM leases WHERE token=?', (self.token,)).fetchone()
            if row is None or (row['owner_pid'], row['owner_thread']) != (
                    self.owner_pid, self.owner_thread):
                raise RuntimeError('Database lease ownership changed unexpectedly')
            if row['refs'] == 1:
                connection.execute('DELETE FROM leases WHERE token=?', (self.token,))
            else:
                connection.execute('UPDATE leases SET refs=refs-1 WHERE token=?', (self.token,))
            connection.commit()
            self.token = None
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
