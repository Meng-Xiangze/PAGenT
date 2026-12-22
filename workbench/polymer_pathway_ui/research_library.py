"""Local-only research references and the same calculation inbox used by the agent."""
import csv
from functools import cache
import json
from pathlib import Path
import threading

from fastapi import APIRouter, HTTPException
from . import common
from .species_svg import step_sites, unpaired_sites
from polymer_mechanism_agent import evidence, expert_notes, facade, jobs, pathway

router = APIRouter(prefix='/api')
DB = common.ROOT / 'evidence'
WORKER = common.ROOT / 'scripts' / 'local_evidence.py'
_lock = threading.Lock()
_automatic = threading.Event()
_shutdown = threading.Event()
_worker = None
_worker_error = None


def session_info(state):
    snap = state.get('evidence') or {}
    notes = state.get('expert_notes') or {}
    actions, calculations = [], []
    for entry in state.get('journal', {}).values():
        if entry.get('tool') == 'evidence':
            result = entry.get('result') or {}
            key = result.get('id') or (entry.get('arguments') or {}).get('id')
            if key and (entry.get('arguments') or {}).get('action') in ('compute', 'paper', 'gap', 'read'):
                actions.append(key)
                if entry['arguments'].get('action') == 'compute':
                    calculations.append(key)
    supplies = [dict(step=op.get('n'), smiles=state.get('journal', {}).get(op['call_id'], {})
                     .get('arguments', {}).get('mapped_smiles'))
                for op in state.get('exploration_log', []) if op.get('kind') == 'supplement_pool']
    check = pathway.last_check(state)
    units = [{k: v for k, v in u.items() if k != 'tails'}
             for u in (state.get('material_pool') or {}).get('repeat_units', [])]
    setup = next((e['result'] for e in reversed(state.get('journal', {}).values())
                  if e.get('tool') == 'define_structure' and e.get('result', {}).get('status') == 'accepted'), {})
    from polymer_mechanism_agent.chemistry_drawing import pool_species
    original = setup.get('pool') or {}
    start = dict(name=setup.get('name'), written_smiles=setup.get('written_smiles'),
                 species=pool_species(original), unpaired=unpaired_sites(original),
                 repeats=original.get('repeat_units', [])) if original.get('established') else None
    return dict(start=start, confirmed=pathway.confirmed(state), endpoint=state.get('endpoint'),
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
                calculations=list(dict.fromkeys(calculations)),
                waiting_for=[job['id'] for job in state.get('pending_jobs', {}).values() if job['wait']],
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
                           scheme=accepted_step_scheme(receipt) or '', photo=receipt.get('photo'),
                           unpaired=step_sites(receipt),
                           verified=dict(reactants=view.get('before', []), products=view.get('after', []),
                                         reactantTerms=view.get('before_terms'), productTerms=view.get('after_terms'))
                           if view else None))
    return result


STUDIES = common.ROOT / 'cases' / 'deepseek-flash-low' / 'first-pass'


def _questions(batch):
    """Post hoc measurements never enter the recorded conversation."""
    from polymer_mechanism_agent.store import digest
    # A reader consumes the archive format. Exact source equality belongs to replay.
    if batch.get('schema') != 'pagent-first-answer/1' or not batch['snapshot'].get('version'):
        raise HTTPException(409, 'Unsupported study format')
    questions = (STUDIES.parent.parent / 'questions.jsonl').read_text(encoding='utf8')
    texts = {row['id']: row['question'] for row in map(json.loads, questions.splitlines())}
    if digest(texts) != batch['snapshot']['questions']:
        raise HTTPException(409, 'Changed question set')
    source = STUDIES.parent / 'metrics.csv'
    metrics = {}
    if source.exists():
        with source.open(newline='', encoding='utf-8-sig') as stream:
            rows = list(csv.DictReader(stream))
        if ([row.get('id') for row in rows] != sorted(batch['files']) or
                any(row.get('record_sha256') != batch['files'][row['id']]['record.json'] for row in rows)):
            raise HTTPException(409, 'Inconsistent study measurements')
        metrics = {row['id']: {k: row.get(k) for k in ('title', 'reference', 'chemical_steps', 'absorptions', 'attempts')}
                   for row in rows}
    return {n: dict(number=n, question=texts[n], metrics=metrics.get(n)) for n in sorted(batch['files'])}


@router.get('/studies')
def study_index():
    batch = common.read(STUDIES / 'manifest.json', {})
    if not batch.get('live'):
        raise HTTPException(404, 'Study not installed')
    items = list(_questions(batch).values())
    return dict(commit=batch['commit'], version=batch['snapshot']['version'], items=items)


@router.get('/studies/{number}')
def published(number: str):
    """A read-only projection. Never load a public case into the private research workspace."""
    import hashlib
    import re
    if not re.fullmatch('[0-9]{2}', number):
        raise HTTPException(404, 'Unknown study')
    batch = common.read(STUDIES / 'manifest.json', {})
    hashes = batch.get('files', {}).get(number)
    if not hashes or not batch.get('live'):
        raise HTTPException(404, 'Study not installed')

    def load(name):
        if name not in hashes or not re.fullmatch(r'record\.json|path\.svg|dft/\d+\.json', name):
            raise HTTPException(404, 'Unknown record')
        data = (STUDIES / number / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != hashes[name]:
            raise HTTPException(409, 'Changed study file')
        return data if name == 'path.svg' else json.loads(data)

    from polymer_mechanism_agent.store import digest
    article = _questions(batch)[number]
    case = load('record.json')
    if case.get('schema') != batch['schema'] or case.get('id') != number or digest(article['question']) != case['question_hash']:
        raise HTTPException(409, 'Inconsistent study record')
    schemes, unpaired = {}, {}
    if 'path.svg' in hashes:
        from xml.etree import ElementTree as svg
        svg.register_namespace('', 'http://www.w3.org/2000/svg')
        figure = svg.fromstring(load('path.svg'))
        for node in figure.iterfind('.//*[@data-unpaired]'):
            unpaired[node.attrib['data-event']] = json.loads(node.attrib['data-unpaired'])
        for node in figure.iterfind('.//*[@data-ts]'):
            schemes[node.attrib['data-ts']] = svg.tostring(node, encoding='unicode')
    results = []
    for attempt in case['dft']:
        item = load(attempt['file'])
        if item['state'] == 'computed':
            evidence.prepare_read(item['result'])
        results.append(dict(**item, id=item['job']))
    return dict(commit=batch['commit'], version=batch['snapshot']['version'], numbers=sorted(batch['files']), **article,
                record=case, calculations=results, schemes=schemes, unpaired=unpaired,
                initial_unpaired=unpaired_sites(case['start']['pool']))


@router.get('/research-library')
def library():
    from pagent_engine.rule_object import load_library
    from polymer_mechanism_agent.connection import public_settings, key_source
    from .model_login import signed_in
    try:
        model = public_settings()
        configured = signed_in() if model["api_format"]=="chatgpt" else bool(key_source(model["base_url"]))
    except (ValueError, OSError, TypeError):
        model = {}
        configured = False
    current = evidence.snapshot()
    shipped = common.read(Path(evidence.__file__).with_name('evidence_cards.json'))
    cards = current['rows'] if current else shipped
    notes = expert_notes.snapshot(common.DATA)
    return dict(cards=cards, enabled=bool(current), notes=bool(notes),
                configured=configured, model=model.get('model'), effort=model.get('reasoning_effort'),
                rule_count=len(load_library()['entries']),
                catalog=(DB / 'catalog.json').is_file(), studies=(STUDIES / 'manifest.json').is_file())


@router.get('/research-library/catalog')
def catalog():
    raw = common.read(DB / 'catalog.json', {})
    groups = {k: section['title'] for section in raw.get('sections', []) for k in section['ids']}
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
                             CASE WHEN state='running' THEN json_extract(result,'$.progress') END AS progress,
                             (SELECT max(started) FROM attempts a WHERE a.job=e.id) AS started,
                             (SELECT count(*) FROM related_requests r WHERE r.id=e.id) AS related
                             FROM evidence e ORDER BY updated DESC, rowid DESC''')
        return [dict(id=r['id'], state=r['state'], updated=r['updated'], template=r['template'], related=r['related'],
                     progress=json.loads(r['progress'] or '{}'), started=r['started'],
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
    global _worker_error
    # Same atomic claim as the CLI. Disabling automation lets the current job finish.
    while not _shutdown.is_set() and (single or _automatic.is_set()):
        job = _next_id()
        if job:
            try:
                proc = jobs.launch(job)
                if not proc:
                    raise RuntimeError('Local solver unavailable')
                code = proc.wait()
                if code and job == _next_id():
                    raise RuntimeError(f'Worker exit code {code}')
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
