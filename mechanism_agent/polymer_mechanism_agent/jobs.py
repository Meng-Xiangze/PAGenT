"""Bridge committed evidence requests to the local worker, outside the model loop."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time

from . import calculations, evidence
from .expert_notes import notes_file

WORKER = Path(__file__).resolve().parents[2] / 'scripts' / 'local_evidence.py'


def launch(key):
    """The CLI rechecks state under the host lock. No provider settings reach the child."""
    if not WORKER.is_file() or not calculations.WORKER.is_file() or not calculations.available():
        return None
    env = dict(calculations.environment(), POLYMER_UI_DATA=str(notes_file().resolve().parent),
               PAGENT_DFT_PYTHON=os.environ.get('PAGENT_DFT_PYTHON') or sys.executable)
    return subprocess.Popen([sys.executable, '-I', '-B', '-X', 'utf8', str(WORKER),
                             'work', '--job-id', key], cwd=WORKER.parent.parent, env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def register(state, cid):
    entry = state['journal'][cid]
    args, reply = entry.get('arguments', {}), entry['result']
    if entry['tool'] != 'evidence' or reply.get('status') != 'returned':
        return
    wait = args.get('wait', False)
    if args.get('action') == 'compute':
        key = reply['id']
    elif args.get('action') == 'read' and wait and args.get('id') and reply.get('records'):
        key = args['id']
    else:
        return
    state.setdefault('pending_jobs', {})[cid] = dict(id=key, wait=wait)


def settle(state, save, stopped, emit):
    """An explicit wait is one durable tool operation, no extra assistant/user turns."""
    for cid, pending in list(state.get('pending_jobs', {}).items()):
        key = pending['id']
        process = None
        entry = state['journal'][cid]
        if stopped and stopped():
            return False
        result = dict(entry['result'])
        if pending['wait']:
            emit('calculation_wait', call_id=cid, job=key)
        while True:
            with evidence.inbox() as db:
                evidence.recover_interrupted(db)
                row = db.execute('SELECT * FROM evidence WHERE id=?', (key,)).fetchone()
            if not row:
                break
            status = row['state']
            if status not in ('running', 'queued'):
                if pending['wait'] or status in ('computed', 'failed'):
                    result.update(id=key, state=status, records=[evidence._public(row)])
                break
            if status == 'queued' and process is None:
                try:
                    process = launch(key)
                except OSError:
                    process = None
                if process is None:
                    if pending['wait']:
                        result['worker'] = 'unavailable'
                    break
            if not pending['wait']:
                break
            if status == 'queued' and process.poll() is not None:
                # Re-read after exit to avoid racing an atomic completion.
                with evidence.inbox() as db:
                    if db.execute('SELECT state FROM evidence WHERE id=?', (key,)).fetchone()[0] == 'queued':
                        result['worker'] = 'unavailable'
                        break
                continue
            if stopped and stopped():
                return False
            time.sleep(1)
        if result != entry['result']:
            entry['submitted'] = entry['result']
            entry['result'] = result
            entry['completed_at'] = time.time()
            msg = next(m for m in reversed(state['messages']) if m.get('tool_call_id') == cid)
            msg['content'] = json.dumps(result, ensure_ascii=False)
            emit('calculation_result', call_id=cid, job=key, state=result.get('state'))
        del state['pending_jobs'][cid]
        save()
    return True
