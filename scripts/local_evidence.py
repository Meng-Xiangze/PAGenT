"""Local evidence inbox and CPU worker. No model credentials or network required."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'mechanism_agent'))
from polymer_mechanism_agent import calculations, evidence


def capacity(psutil, threads, memory):
    """Leave headroom for the desktop. One child at a time with multithreaded integrals."""
    logical = psutil.cpu_count() or 1
    physical = psutil.cpu_count(logical=False) or logical
    idle = 1 - psutil.cpu_percent(interval=0.3) / 100
    free = psutil.virtual_memory().available // 2**20
    slots = max(1, int(min(physical, logical * idle)) - 2)
    return min(threads or slots, slots), min(memory, int(free * 0.65), free - 2048)


def run_child(job, threads, memory, seconds, job_id):
    import psutil
    with tempfile.TemporaryDirectory(prefix='pagent-dft-') as tmp:
        folder = Path(tmp)
        (folder / 'job.json').write_text(json.dumps(job, allow_nan=False), encoding='utf-8')
        env = dict(calculations.environment(), OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS='1',
                   OPENBLAS_NUM_THREADS='1', BLIS_NUM_THREADS='1', PYSCF_TMPDIR=tmp,
                   TMP=tmp, TEMP=tmp, TMPDIR=tmp, PYTHONUTF8='1')
        cmd = [*calculations.command(), str(threads), str(int(memory * 0.7))]
        children = []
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
                    if time.monotonic() - start >= seconds:
                        raise TimeoutError('Wall time limit reached')
                    try:
                        # On Windows a venv may launch through a small redirector.
                        children = process.children(recursive=True)
                        rss = sum(p.memory_info().rss for p in [process, *children] if p.is_running())
                        if rss > memory * 2**20:
                            raise MemoryError('Child RSS limit reached')
                    except psutil.NoSuchProcess:
                        if child.poll() is not None:
                            break
                    time.sleep(0.25)
            finally:
                if child.poll() is None:
                    for process in reversed(children):
                        try:
                            process.kill()
                        except psutil.NoSuchProcess:
                            pass
                    child.kill()
                child.wait()
        if child.returncode:
            lines = (folder / 'run.log').read_text(encoding='utf-8', errors='replace').strip().splitlines()
            raise RuntimeError(lines[-1][:240] if lines else f'Child exit {child.returncode}')
        return json.loads((folder / 'result.json').read_text(encoding='utf-8'))


def claim(now):
    with evidence.inbox() as db:
        db.execute('BEGIN IMMEDIATE')
        evidence.recover_interrupted(db)
        if db.execute("SELECT 1 FROM evidence WHERE state='running'").fetchone():
            return None
        row = db.execute("SELECT * FROM evidence WHERE state='queued' ORDER BY rowid LIMIT 1").fetchone()
        if row:
            import psutil
            owner = json.dumps({'owners': [(os.getpid(), psutil.Process().create_time())]})
            db.execute("UPDATE evidence SET state='running', updated=?, result=? WHERE id=?", (now, owner, row['id']))
            return evidence.describe(row)


def work(args):
    import psutil
    if not calculations.available():
        raise SystemExit('No compatible DFT worker. Check PAGENT_DFT_PYTHON and dft/requirements.txt')
    while True:
        threads, memory = capacity(psutil, args.threads, args.memory)
        job = claim(int(time.time())) if memory >= 1024 else None
        if not job:
            if args.watch:
                time.sleep(5)
                continue
            print('No available job' if memory >= 1024 else 'Insufficient RAM, jobs remain queued')
            return
        print(job['id'], 'running', threads, 'threads', memory, 'MiB', flush=True)
        state, result = 'failed', {'error': 'interrupted'}
        try:
            request = job['request']
            inputs = {k: request[k] for k in ('protocol', 'method', 'calculation')}
            result = run_child(inputs, threads, memory, args.seconds, job['id'])
            if result.get('protocol') != inputs['protocol'] or result.get('method') != inputs['method']:
                raise ValueError('Unexpected calculation protocol in result')
            if 'reactants' in inputs['calculation']:
                from polymer_mechanism_agent.reaction_model import verify
                result['entry'] = verify(inputs['calculation'], result)
            if 'thermochemistry' not in result:
                raise ValueError('DFT worker did not return thermal totals')
            calculations.annotate(result)
            state = 'computed'
        except Exception as exc:
            result = {'error': str(exc)}
        finally:
            with evidence.inbox() as db:
                db.execute('UPDATE evidence SET state=?, result=?, updated=? WHERE id=?',
                           (state, json.dumps(result), int(time.time()), job['id']))
        print(job['id'], state, result.get('error', ''), flush=True)
        if not args.watch:
            return 0 if state == 'computed' else 1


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
                             AND json_extract(result, '$.thermochemistry') IS NULL""").fetchall()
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
    run.add_argument('--seconds', type=int, default=1800)
    run.add_argument('--threads', type=int, default=0, help='Additional cap, 0 for auto')
    run.add_argument('--memory', type=int, default=4096, help='RSS limit in MiB')
    args = parser.parse_args()
    if args.cmd == 'postprocess':
        return postprocess()
    if args.cmd == 'work':
        if args.seconds <= 0 or args.threads < 0 or args.memory < 1024:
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
