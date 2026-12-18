"""Local evidence inbox and CPU worker. No model credentials or network required."""
import argparse
from contextlib import contextmanager
import gzip
import re
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'mechanism_agent')]
from polymer_mechanism_agent import calculations, evidence


def capacity(psutil, threads, memory):
    """Leave headroom for the desktop. One child at a time with multithreaded integrals."""
    logical = psutil.cpu_count() or 1
    physical = psutil.cpu_count(logical=False) or logical
    idle = 1 - psutil.cpu_percent(interval=0.3) / 100
    free = psutil.virtual_memory().available // 2**20
    slots = max(1, int(min(physical, logical * idle)) - 2)
    return min(threads or slots, slots), min(memory or 12288, int(free * 0.65), free - 2048)


@contextmanager
def compute_slot():
    """One CPU-heavy task per user across independent GUI, batch and CLI databases."""
    home = Path.home() / '.cache' / 'pagent'
    home.mkdir(exist_ok=True, parents=True)
    lock = sqlite3.connect(home / 'cpu.sqlite3', timeout=60)
    try:
        while True:
            try:
                lock.execute('BEGIN IMMEDIATE')
                break
            except sqlite3.OperationalError as exc:
                if getattr(exc, 'sqlite_errorcode', None) != sqlite3.SQLITE_BUSY:
                    raise
        yield
    finally:
        lock.close()


def snapshot_progress(folder, job_id, owners, resources):
    """Commit complete numerical observations only. Never store optimizer logs or paths."""
    trace = folder / 'progress.jsonl'
    if not trace.exists():
        return
    raw = trace.read_bytes()
    raw = raw[:raw.rfind(b'\n') + 1]
    if not raw:
        return
    last = json.loads(raw.splitlines()[-1])
    progress = dict(resources, stage=last['stage'], events=raw.count(b'\n'))
    with evidence.inbox() as db:
        db.execute("""UPDATE attempts SET trace=? WHERE job=? AND state='running'""",
                   (gzip.compress(raw, mtime=0), job_id))
        db.execute("""UPDATE evidence SET result=?,updated=? WHERE id=? AND state='running'""",
                   (json.dumps(dict(owners=owners, progress=progress)), int(time.time()), job_id))


def run_child(job, threads, memory, seconds, job_id):
    import psutil
    with tempfile.TemporaryDirectory(prefix='pagent-dft-') as tmp:
        folder = Path(tmp)
        (folder / 'job.json').write_text(json.dumps(job, allow_nan=False), encoding='utf-8')
        env = dict(calculations.environment(), OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS='1',
                   OPENBLAS_NUM_THREADS='1', BLIS_NUM_THREADS='1', PYSCF_TMPDIR=tmp,
                   TMP=tmp, TEMP=tmp, TMPDIR=tmp, PYTHONUTF8='1')
        cmd = [*calculations.command(), str(threads), str(int(memory * 0.7))]
        children, owners = [], []
        stats = dict(threads=threads, rss_limit_MiB=memory, peak_rss_MiB=0)
        trace = folder / 'progress.jsonl'
        last_size = 0
        with (folder / 'run.log').open('wb') as log, subprocess.Popen(
                cmd, cwd=tmp, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)) as child:
            try:
                process = psutil.Process(child.pid)
                owners = [(p.pid, p.create_time()) for p in (psutil.Process(), process)]
                with evidence.inbox() as db:
                    db.execute("UPDATE evidence SET result=? WHERE id=? AND state='running'",
                               (json.dumps(dict(owners=owners)), job_id))
                start = time.monotonic()
                while child.poll() is None:
                    if seconds and time.monotonic() - start >= seconds:
                        raise TimeoutError('Wall time limit reached')
                    try:
                        # On Windows a venv may launch through a small redirector.
                        children = process.children(recursive=True)
                        rss = sum(p.memory_info().rss for p in [process, *children] if p.is_running())
                        stats['peak_rss_MiB'] = max(stats['peak_rss_MiB'], round(rss / 2**20, 1))
                        if rss > memory * 2**20:
                            raise MemoryError('Child RSS limit reached')
                    except psutil.NoSuchProcess:
                        if child.poll() is not None:
                            break
                    if trace.exists() and (size := trace.stat().st_size) != last_size:
                        snapshot_progress(folder, job_id, owners, stats)
                        last_size = size
                    time.sleep(0.5)
            finally:
                if child.poll() is None:
                    for process in reversed(children):
                        try:
                            process.kill()
                        except psutil.NoSuchProcess:
                            pass
                    child.kill()
                child.wait()
                snapshot_progress(folder, job_id, owners, stats)
        if child.returncode:
            lines = (folder / 'run.log').read_text(encoding='utf-8', errors='replace').strip().splitlines()
            # Only forward deliberate, path-free solver diagnostics.
            message = lines[-1] if lines else ''
            if (message.startswith(('RuntimeError: ', 'ValueError: ')) and '/' not in message
                    and chr(92) not in message):
                raise RuntimeError(re.sub(r' at 0x[\da-fA-F]+', '', message.split(': ', 1)[1][:240]))
            raise RuntimeError(f'Numerical worker exited ({child.returncode}, {message.split(":")[0][:35] if message.split(":")[0].isidentifier() else "unclassified"})')
        # Use exactly the archived observations, for every real numerical protocol.
        from dft import audit
        result = json.loads((folder / 'result.json').read_text(encoding='utf-8'))
        with evidence.inbox() as db:
            raw = db.execute("SELECT trace FROM attempts WHERE job=? AND state='running'", (job_id,)).fetchone()[0]
        audit.path(job['calculation'], result, [json.loads(line) for line in gzip.decompress(raw or b'').splitlines()])
        return result


def claim(now, key=None):
    with evidence.inbox() as db:
        db.execute('BEGIN IMMEDIATE')
        row = evidence.next_job(db, key)
        if row:
            import psutil
            owner = json.dumps({'owners': [(os.getpid(), psutil.Process().create_time())]})
            db.execute("UPDATE evidence SET state='running', updated=?, result=? WHERE id=?", (now, owner, row['id']))
            db.execute("""INSERT INTO attempts(job,sequence,started,state)
                      SELECT ?,COALESCE(MAX(sequence),0)+1,?,'running' FROM attempts WHERE job=?""",
                       (row['id'], time.time(), row['id']))
            return evidence.describe(row)


def admit(inputs, result):
    """Validate once at the data boundary, including replayed records."""
    spec = inputs['calculation']
    if (result.get('protocol') != inputs['protocol'] or result.get('method') != inputs['method']
            or result.get('medium', 'gas') != spec.get('medium', 'gas')):
        raise ValueError('Unexpected calculation protocol in result')
    if spec.get('scan'):
        from dft import scan
        from dft.protocol import molecule
        from polymer_mechanism_agent.reaction_model import _matches
        bound, free, *_ = scan.coordinate(spec)
        if (result['kind'] != 'scan' or result['spin'] != spec.get('multiplicity', 1) - 1
                or result['charge'] != spec.get('charge', 0) or 'entry' in result):
            raise ValueError('Unexpected scan result')
        samples = result['samples']
        result['profile'] = scan.profile(spec, samples)
        for side, point in ((bound, samples[0]), (free, samples[-1])):
            if not _matches(molecule(spec, side), point['xyz_angstrom']):
                raise ValueError('Distance scan changed the intended connectivity or stereo')
        result['conditions'] = result['method'] + '. ' + result['profile']['scope']
        return
    calculations.check_stability(result)
    if 'reactants' in spec:
        from polymer_mechanism_agent.reaction_model import verify
        result['entry'] = verify(spec, result)
    if not result.get('thermochemistry'):
        raise ValueError('DFT worker did not return thermal totals')
    if inputs['protocol'] == calculations.OPEN_PROTOCOL:
        calculations.check_open_minimum(spec, result)
    calculations.annotate(result)


def execute_job(job, threads, memory, seconds):
    key = job['id']
    print(key, 'running', threads, 'threads', memory, 'MiB', flush=True)
    state, result = 'failed', {'error': 'interrupted'}
    try:
        request = job['request']
        inputs = {k: request[k] for k in ('protocol', 'method', 'calculation')}
        result = run_child(inputs, threads, memory, seconds, key)
        admit(inputs, result)
        state = 'computed'
    except Exception as exc:
        # A rejected calculation may still have observations. Never index it as a barrier.
        result = {'error': str(exc), **({'candidate': result} if result.get('stationary') or result.get('samples') else {})}
    finally:
        with evidence.inbox() as db:
            live = json.loads(db.execute('SELECT result FROM evidence WHERE id=?', (key,)).fetchone()[0])
            if 'progress' in live:
                result['resources'] = live['progress']
                if state == 'failed':
                    result['stage'] = live['progress']['stage']
                    result['observation'] = 'Candidate not verified. No inference of zero barrier.'
            data = json.dumps(result, allow_nan=False)
            now = time.time()
            db.execute("UPDATE attempts SET state=?, detail=?, finished=? WHERE job=? AND state='running'",
                       (state, data, now, key))
            db.execute('UPDATE evidence SET state=?, result=?, updated=? WHERE id=?',
                       (state, data, int(now), key))
    print(key, state, result.get('error', ''), flush=True)
    return 0 if state == 'computed' else 1


def work(args):
    import psutil
    if not calculations.available():
        raise SystemExit('No compatible DFT worker. Check PAGENT_DFT_PYTHON and dft/requirements.txt')
    key = getattr(args, 'job_id', None)
    while True:
        with compute_slot():
            threads, memory = capacity(psutil, args.threads, args.memory)
            job = claim(int(time.time()), key) if memory >= 1024 else None
            if job:
                code = execute_job(job, threads, memory, args.seconds)
                if not args.watch:
                    return code
                continue
        if not args.watch:
            print('No available job' if memory >= 1024 else 'Insufficient RAM, jobs remain queued')
            return 2 if memory < 1024 else 0
        time.sleep(5)


def derive_totals(results):
    """Use the same numerical code as new jobs, without launching a calculation."""
    worker = calculations.WORKER.with_name('thermochemistry.py')
    child = subprocess.run(calculations.command(worker), env=calculations.environment(),
                           input=json.dumps(results, allow_nan=False), capture_output=True,
                           encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if child.returncode:
        raise RuntimeError(child.stderr.strip() or 'RRHO postprocessing failed')
    return [calculations.annotate(r) for r in json.loads(child.stdout)]


def postprocess():
    """Back up once, then update only unchanged, previously computed rows in one transaction."""
    with evidence.inbox() as db:
        rows = db.execute("""SELECT id, result FROM evidence WHERE state='computed'
                             AND json_extract(result, '$.thermochemistry') IS NULL AND json_extract(result, '$.kind') IS NOT 'scan'""").fetchall()
        if not rows:
            print('No calculations need postprocessing')
            return
        results = derive_totals([json.loads(row['result']) for row in rows])
        folder = Path(db.execute('PRAGMA database_list').fetchone()['file']).parent
        with tempfile.NamedTemporaryFile(dir=folder, prefix='evidence.before-rrho-', suffix='.sqlite3',
                                         delete=False) as f:
            backup = f.name
        dest = sqlite3.connect(backup)
        try:
            db.backup(dest)
        finally:
            dest.close()
        print('Backup', backup)
        db.execute('BEGIN IMMEDIATE')
        for row, result in zip(rows, results, strict=True):
            changed = db.execute("""UPDATE evidence SET result=?
                                    WHERE id=? AND state='computed' AND result=?""",
                                 (json.dumps(result, allow_nan=False), row['id'], row['result']))
            if not changed.rowcount:
                raise RuntimeError('A calculation changed during postprocessing, rolling back')
    print('Updated', len(rows), 'calculations,', sum(len(r['energies']) for r in results), 'points')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    sub.add_parser('submit').add_argument('file', type=Path, help='One JSON evidence tool call')
    sub.add_parser('list')
    sub.add_parser('postprocess', help='Back up and add RRHO totals from saved geometries and frequencies')
    sub.add_parser('show').add_argument('id')
    sub.add_parser('retry', help='Only after confirming the old worker has stopped').add_argument('id')
    run = sub.add_parser('work', help='Run one job, or monitor the queue with --watch')
    run.add_argument('--watch', action='store_true')
    run.add_argument('--job-id', help='Only run this queued job')
    run.add_argument('--seconds', type=int, default=0, help='Optional wall time limit, 0 allows long calculations')
    run.add_argument('--threads', type=int, default=0, help='Additional cap, 0 for auto')
    run.add_argument('--memory', type=int, default=0, help='RSS limit in MiB, 0 for automatic')
    args = parser.parse_args()
    if args.cmd == 'postprocess':
        return postprocess()
    if args.cmd == 'work':
        if args.seconds < 0 or args.threads < 0 or (args.memory and args.memory < 1024):
            parser.error('Invalid resource limits')
        return work(args)
    if args.cmd == 'submit':
        from polymer_mechanism_agent import facade
        request = json.loads(args.file.read_text(encoding='utf-8-sig'))
        errors = facade.schema_problems(request, evidence.tool(facade._schema)['function']['parameters'])
        if errors:
            parser.error(errors[0]['message'])
        data = evidence.handle(request, evidence.snapshot())
    elif args.cmd == 'show':
        data = evidence.handle({'action': 'read', 'id': args.id}, evidence.snapshot())
    else:
        with evidence.inbox() as db:
            evidence.recover_interrupted(db)
            if args.cmd == 'retry':
                cur = db.execute("UPDATE evidence SET state='queued',result=NULL WHERE id=? "
                                 "AND (state='failed' OR (state='running' AND result IS NULL))", (args.id,))
                if not cur.rowcount:
                    parser.error('Only failed or interrupted jobs can be retried')
            data = [dict(row) for row in db.execute('SELECT id, template, state FROM evidence ORDER BY rowid')]
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return int(isinstance(data, dict) and data.get('status') == 'rejected')


if __name__ == '__main__':
    sys.exit(main())
