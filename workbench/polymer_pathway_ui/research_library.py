"""Local-only research references and the same calculation inbox used by the agent."""
from functools import cache
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

from fastapi import APIRouter, HTTPException
from . import common
from polymer_mechanism_agent import evidence, expert_notes, facade, pathway

router = APIRouter(prefix='/api')
DB = common.ROOT / 'docs' / 'barrier-db-notes'
WORKER = common.ROOT / 'scripts' / 'local_evidence.py'
_lock = threading.Lock()
_automatic = threading.Event()
_shutdown = threading.Event()
_worker = None
_worker_error = None


def session_info(state):
    snap = state.get('evidence') or {}
    notes = state.get('expert_notes') or {}
    actions = []
    for entry in state.get('journal', {}).values():
        if entry.get('tool') == 'evidence':
            result = entry.get('result') or {}
            if result.get('id'):
                actions.append(result['id'])
    supplies = [dict(step=op.get('n'), smiles=state.get('journal', {}).get(op['call_id'], {})
                     .get('arguments', {}).get('mapped_smiles'))
                for op in state.get('exploration_log', []) if op.get('kind') == 'supplement_pool']
    check = pathway.last_check(state)
    units = [{k: v for k, v in u.items() if k != 'tails'}
             for u in (state.get('material_pool') or {}).get('repeat_units', [])]
    setup = next((e['result'] for e in reversed(state.get('journal', {}).values())
                  if e.get('tool') == 'define_structure' and e.get('result', {}).get('status') == 'accepted'), {})
    return dict(confirmed=pathway.confirmed(state), endpoint=state.get('endpoint'),
                checks=check.get('checks', []), **pathway.record(state),
                endpoint_quotes=state.get('endpoint_quotes', {}), open_question=state.get('open_question'),
                assumptions=setup.get('assumptions', []),
                refinement=state.get('endpoint_refinement'),
                endpoint_verified=check.get('endpoint_verified'), repeat_units=units,
                sample=(state.get('material_pool') or {}).get('sample'),
                across_units=check.get('across_units', []), unresolved=check.get('unresolved', []),
                missing=check.get('missing', []), limited=check.get('limited', []),
                supplies=supplies, cards=snap.get('rows', {}), notes=notes.get('text'), requests=list(dict.fromkeys(actions)),
                steps=sum(op.get('kind') == 'step' for op in state.get('exploration_log', [])),
                pending=bool(state.get('pending_step')))


def archived_steps(state):
    """Build the panel from retained receipts, independent of the UI event stream."""
    from polymer_mechanism_agent.chemistry_drawing import page_reaction_view
    from .transition_state import accepted_step_scheme
    result = []
    for op in state.get('exploration_log', []):
        if op.get('kind') != 'step':
            continue
        key, number = op.get('call_id'), op.get('step')
        entry = state.get('journal', {}).get(key) or {}
        receipt = entry.get('result') or {}
        if entry.get('withdrawn') or receipt.get('status') != 'accepted':
            continue
        summary = pathway.caption(receipt, state.get('language', 'zh'))
        view = page_reaction_view(receipt) or {}
        result.append(dict(n=number, callId=key, time=entry.get('completed_at', 0),
                           title=summary.get('title', ''), summary=summary.get('summary', ''),
                           scheme=accepted_step_scheme(receipt) or '',
                           verified=dict(reactants=view.get('before', []), products=view.get('after', []),
                                         reactantTerms=view.get('before_terms'), productTerms=view.get('after_terms'))
                           if view else None))
    return result


@router.get('/research-library')
def library():
    from polymer_mechanism_agent.connection import public_settings
    try:
        model = public_settings()
    except (ValueError, OSError, TypeError):
        model = {}
    current = evidence.snapshot()
    shipped = common.read(Path(evidence.__file__).with_name('evidence_cards.json'))
    cards = current['rows'] if current else shipped
    notes = expert_notes.snapshot(common.DATA)
    return dict(cards=cards, enabled=bool(current), notes=bool(notes),
                model=model.get('model'), effort=model.get('reasoning_effort'),
                rule_count=len(common.read(Path(__file__).with_name('rule_library.json'))['entries']),
                catalog=(DB / 'barrier_db_v8.json').is_file())


@router.get('/research-library/catalog')
def catalog():
    raw = common.read(DB / 'barrier_db_v8.json', {})
    groups = {k: section['title'] for section in raw.get('_sections', []) for k in section['ids']}
    return [{k: row.get(k) for k in ('id', 'template', 'template_example', 'status', 'findings')}
            | {'group': groups.get(row['id'])} for row in raw.get('entries', []) + raw.get('extra_items', [])]


@router.get('/research-library/local/{card}')
def local_record(card: str):
    # Only bundled identifiers, never a path received from a browser or model.
    ref = common.read(Path(evidence.__file__).with_name('evidence_cards.json')).get(card, {})
    if ref.get('source') == '自算':
        record = common.read(DB / 'self-computed' / (ref['id'] + '.json'))
        if record:
            evidence.prepare_read(record['result'])
            return record
    raise HTTPException(404, 'No bundled calculation')


@cache
def available():
    from polymer_mechanism_agent import calculations
    return WORKER.is_file() and calculations.available()


def records():
    with evidence.inbox() as db:
        evidence.recover_interrupted(db)
        rows = db.execute('''SELECT id, template, request, state, updated,
                             (SELECT count(*) FROM related_requests r WHERE r.id=e.id) AS related
                             FROM evidence e ORDER BY updated DESC, rowid DESC''')
        return [dict(id=r['id'], state=r['state'], updated=r['updated'], template=r['template'], related=r['related'],
                     **{k: v for k, v in json.loads(r['request']).items() if k in ('question','action','calculation')})
                for r in rows]


@router.get('/calculations')
def queue():
    import psutil
    return dict(records=records(), worker_error=_worker_error, available=available(), auto=_automatic.is_set(),
                working=bool(_worker and _worker.is_alive() and not _automatic.is_set()),
                cores=psutil.cpu_count(logical=False) or psutil.cpu_count(),
                memory_mb=psutil.virtual_memory().available // 2**20)


@router.get('/calculations/{key}')
def record(key: str):
    with evidence.inbox() as db:
        evidence.recover_interrupted(db)
        row = db.execute('SELECT * FROM evidence WHERE id=?', (key,)).fetchone()
        if not row:
            raise HTTPException(404, 'Unknown record')
        return evidence.describe(row, db)


@router.post('/evidence')
def submit(body: dict):
    problems = facade.schema_problems(body, evidence.tool(facade._schema)['function']['parameters'])
    if problems:
        raise HTTPException(422, problems[0]['message'])
    result = evidence.handle(body, evidence.snapshot() if body.get('action') == 'read' else None)
    if result['status'] != 'returned':
        raise HTTPException(422, result['reason'])
    return result


@router.post('/calculations/{key}/retry')
def retry(key: str):
    with evidence.inbox() as db:
        evidence.recover_interrupted(db)
        updated = db.execute("UPDATE evidence SET state='queued', result=NULL WHERE id=? AND state='failed'", (key,))
        if not updated.rowcount:
            raise HTTPException(409, 'Only failed jobs can be retried')
    return dict(id=key, state='queued')


def _next_id():
    with evidence.inbox() as db:
        row = evidence.next_job(db)
        return row['id'] if row else None


def _consume(single):
    from polymer_mechanism_agent import calculations
    global _worker_error
    # Same atomic claim as the CLI. Disabling automation lets the current job finish.
    while not _shutdown.is_set() and (single or _automatic.is_set()):
        job = _next_id()
        if job:
            try:
                env = dict(calculations.environment(), POLYMER_UI_DATA=str(common.DATA),
                           PAGENT_DFT_PYTHON=os.getenv('PAGENT_DFT_PYTHON', sys.executable))
                proc = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', str(WORKER), 'work'],
                                      cwd=common.ROOT, env=env,
                                      creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                # A failed calculation already has a diagnostic on its own record.
                if proc.returncode and job == _next_id():
                    raise RuntimeError(f'Worker exit code {proc.returncode}')
            except (OSError, RuntimeError) as exc:
                _worker_error = str(exc)
                _automatic.clear()
                return
        if single or _shutdown.wait(4):
            break


@router.post('/calculations/run')
def configure(body: dict):
    global _worker, _worker_error
    mode = body.get('mode')
    if mode not in ('once', 'auto', 'off'):
        raise HTTPException(422, 'Expected once, auto or off')
    with _lock:
        if mode == 'off':
            _automatic.clear()
            return {'auto': False}
        if not available():
            raise HTTPException(409, 'Local PySCF environment unavailable')
        if mode == 'once' and (_automatic.is_set() or (_worker and _worker.is_alive())):
            raise HTTPException(409, 'Worker is already active')
        if mode == 'auto' and _worker and _worker.is_alive() and not _automatic.is_set():
            raise HTTPException(409, 'Wait for the current worker to finish')
        if mode == 'auto':
            _automatic.set()
        if not _worker or not _worker.is_alive():
            _worker_error = None
            _shutdown.clear()
            _worker = threading.Thread(target=_consume, args=(mode == 'once',), daemon=True)
            _worker.start()
        return {'auto': _automatic.is_set()}


def stop():
    _automatic.clear()
    _shutdown.set()
