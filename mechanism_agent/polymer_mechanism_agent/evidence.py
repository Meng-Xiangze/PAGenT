"""One optional agent entry. The evidence inbox is never injected into the prompt."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3

from .expert_notes import notes_file


def digest(data):
    raw = json.dumps(data, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()[:20]


def snapshot():
    """Freeze only the curated comparisons, including their citations, on new sessions."""
    if os.getenv('PAGENT_EVIDENCE') == 'off':
        return None
    rows = json.loads(Path(__file__).with_name('evidence_cards.json').read_text(encoding='utf-8'))
    return {'hash': digest(rows), 'rows': rows}


def render(snapshot, language):
    if not snapshot:
        return ''
    heading = ('按反应物、成断键、电子态和介质核对计算资料。只在同一对照内排序，类比需说明差异，不移植数值。'
               '选择路线时，先想什么观测会让你改变选择。若现有资料不足，判断一个保真的小原型能否区分这些解释。'
               '可在提交步骤前用 evidence 预览，自行决定是否做本机 DFT、是否等待。把未解决的疑点保留为假设。'
               if language == 'zh' else
               'Match reactants, bond changes, state and medium. Rank only within a comparison. '
               'For analogies name the difference and omit numbers. When choosing a route, consider what '
               'observation would change your choice. If evidence is insufficient, could a faithful small '
               'model distinguish the alternatives? You may preview with evidence before committing. '
               'Decide whether to run local DFT and whether to wait. Qualify unresolved assumptions.')
    return '\n\n' + heading + ''.join('\n' + k + ' ' + v[language] for k, v in snapshot['rows'].items())


def tool(schema):
    from .facade import ATOM_NUMBERS

    def text(limit):
        return {'type': 'string', 'minLength': 1, 'maxLength': limit, 'pattern': r'\S'}

    point = {'type': 'object', 'required': ['element', 'xyz'], 'additionalProperties': False,
             'properties': {'element': text(2), 'xyz': {'type': 'array', 'minItems': 3, 'maxItems': 3,
                             'items': {'type': 'number', 'minimum': -20, 'maximum': 20}}}}
    return schema('evidence', (
        'Local evidence and optional DFT. preview alone shows the pending check (or specify check_id or a committed step). '
        'No job. Check both mapped sides and H caps. keep adds heavy atom numbers to preserve. '
        'compute with preview id and question (what would change your choice). wait=true returns the result without polling. '
        'read by job id (optional wait), rule_id for local paths, or exact template. '
        'Use the smallest faithful model, prefer ≤12 atoms with H, explain 13–18. Paths require one conserved closed-shell singlet '
        '(charge 0 or ±1) or neutral doublet. Include reacting water explicitly. scan=true samples a single interfragment bond. '
        'A failed saddle leaves the barrier unresolved. No excited states or crossings. '
        'For an independent calculation use model. For gap or paper give template and question, plus theory for a computational paper.'), {
        'action': {'type': 'string', 'enum': ['preview', 'compute', 'read', 'gap', 'paper']},
        'id': text(20), 'question': text(400), 'wait': {'type': 'boolean'},
        'check_id': text(200), 'step': {'type': 'integer', 'minimum': 1}, 'keep': ATOM_NUMBERS,
        'scan': {'type': 'boolean'}, 'medium': {'type': 'string', 'enum': ['gas', 'water']},
        'rule_id': text(100), 'template': text(120),
        'theory': {'type': 'object', 'description': 'Reported conditions and verification. Only sourced absolute energies (Eh) and dimensionless ZPE scale. Omit unknowns.', 'properties': {
            'doi': {**text(160), 'pattern': r'^10\.\d{4,9}/\S+$'}, 'location': text(120),
            'method': text(240), 'system_conditions': text(800), 'finding_and_reference': text(600),
            'energies': {'type': 'array', 'minItems': 1, 'maxItems': 24, 'items': {
                'type': 'object', 'additionalProperties': False, 'required': ['point'],
                'properties': {'point': text(120), 'single_point_Eh': {'type': 'number'},
                               'u_Eh': {'type': 'number'}, 'h_Eh': {'type': 'number'}, 'g_Eh': {'type': 'number'},
                               'zpe_Eh': {'type': 'number', 'minimum': 0},
                               'zpe_scale': {'type': 'number', 'exclusiveMinimum': 0},
                               'corrected_Eh': {'type': 'number'}}}}},
            'required': ['doi', 'location', 'method', 'system_conditions', 'finding_and_reference'],
            'additionalProperties': False},
        'mapped_smiles': text(240),
        'atom_roles': {'type': 'object', 'minProperties': 1, 'additionalProperties': {
            'anyOf': [{'type': 'integer', 'minimum': 1}, {'type': 'string', 'pattern': '^H@[0-9]+$'}]}},
        'multiplicity': {'type': 'integer', 'enum': [1, 2, 3]},
        'smiles': text(160), 'charge': {'type': 'integer', 'minimum': -1, 'maximum': 1},
        'geometry': {'type': 'array', 'minItems': 3, 'maxItems': 18, 'items': point},
    }, required=('action',))


@contextmanager
def inbox():
    path = notes_file().parent / 'evidence.sqlite3'
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute('''CREATE TABLE IF NOT EXISTS evidence (
                id TEXT PRIMARY KEY, template TEXT NOT NULL, request TEXT NOT NULL,
                state TEXT NOT NULL, result TEXT, updated INTEGER NOT NULL)''')
            # The original question stays with the job. Existing inboxes need no rewrite.
            db.execute('''CREATE TABLE IF NOT EXISTS related_requests (
                id TEXT NOT NULL REFERENCES evidence(id), template TEXT NOT NULL,
                question TEXT NOT NULL, PRIMARY KEY (id, template, question))''')
            db.execute('''CREATE TABLE IF NOT EXISTS attempts (
                job TEXT NOT NULL REFERENCES evidence(id), sequence INTEGER NOT NULL,
                started REAL NOT NULL, finished REAL, state TEXT NOT NULL,
                detail TEXT, trace BLOB, PRIMARY KEY (job, sequence))''')
            yield db
    finally:
        db.close()


def describe(row, db=None, template=None):
    request = json.loads(row['request'])
    result = dict(id=row['id'], state=row['state'], request=request)
    if db is not None and request['action'] == 'compute':
        queries = [dict(template=row['template'], question=request['question'])]
        queries.extend(dict(x) for x in db.execute(
            'SELECT template, question FROM related_requests WHERE id=? ORDER BY rowid', (row['id'],)))
        result['requests'] = queries
        if template:
            request.update(next(q for q in queries if q['template'] == template))
    if row['result'] and row['state'] == 'running':
        result['progress'] = json.loads(row['result']).get('progress', {})
    if row['result'] and row['state'] != 'running':
        result['result'] = json.loads(row['result'])
        if row['state'] == 'computed':
            prepare_read(result['result'])
    return result


def recover_interrupted(db):
    """Clear an interrupted owner only when neither worker nor compute child is alive."""
    import psutil
    for row in db.execute("SELECT id, result FROM evidence WHERE state='running' AND result IS NOT NULL"):
        owners = json.loads(row['result'])['owners']
        for pid, created in owners:
            try:
                if psutil.Process(pid).create_time() == created:
                    break
            except psutil.NoSuchProcess:
                continue
            except psutil.AccessDenied:
                break
        else:
            db.execute("""UPDATE attempts SET state='failed',finished=strftime('%s','now'),
                       detail=? WHERE job=? AND state='running'""",
                       (json.dumps({'error': 'Local worker interrupted'}), row['id']))
            db.execute('''UPDATE evidence SET state='failed', result=?, updated=strftime('%s','now')
                          WHERE id=? AND state='running' AND result=?''',
                       (json.dumps({'error':'Local worker interrupted'}), row['id'], row['result']))


def next_job(db, key=None):
    """The GUI may peek. Only the worker claims, under BEGIN IMMEDIATE."""
    recover_interrupted(db)
    return db.execute("""SELECT * FROM evidence WHERE state='queued' AND (? IS NULL OR id=?)
                         AND NOT EXISTS (SELECT 1 FROM evidence WHERE state='running')
                         ORDER BY rowid LIMIT 1""", (key, key)).fetchone()


def prepare_read(result):
    """Project a fresh decode for the GUI, CLI and model. Never rewrite the stored job."""
    if result.get('kind') == 'scan':
        return
    if 'thermochemistry' not in result:
        from .calculations import annotate
        annotate(result)
    if 'entry' in result:
        result['entry'] = _reaction_summary(result)


def _reaction_summary(result):
    from .calculations import reaction_differences
    # Omit the previously rounded storage fields and their old reference text.
    entry = {k: v for k, v in result['entry'].items() if not k.endswith('_kJ_mol') and k != 'reference'}
    entry.update(reaction_differences(result['energies'], entry['reaction']))
    entry['optimized_endpoint_lowest_frequency_cm1'] = {
        p['side']: round(min(p['frequencies_cm1']), 2) for p in result['endpoints']}
    for relaxation in entry.get('endpoint_relaxations', {}).values():
        selected, alternative = relaxation.pop('minima_cm1')
        relaxation['selected_minimum_lowest_frequency_cm1'] = selected
        relaxation['alternative_minimum_lowest_frequency_cm1'] = alternative
    return entry


def _public(row):
    """Keep free text, run history and raw coordinates out of model retrieval."""
    item = dict(id=row['id'], state=row['state'])
    if row['state'] == 'computed':
        result = describe(row)['result']
        if result.get('kind') == 'scan':
            return dict(**item, method=result['method'], conditions=result['conditions'], profile=result['profile'])
        item.update(energies=result['energies'], conditions=result['conditions'])
        item['scf_stability'] = result.get('scf_stability')
        if 'spin_check' in result:
            item.update(spin_check=result['spin_check'], smiles=json.loads(row['request'])['calculation']['smiles'])
        if 'thermochemistry' in result:
            item['thermochemistry'] = result['thermochemistry']
        if 'entry' in result:
            item['entry'] = result['entry']
        else:
            item.update(method=result['method'], scope=result['scope'])
            if result['kind'] == 'minimum':
                item['minimum_Eh'] = result['stationary']['energy_Eh']
    elif row['state'] == 'failed':
        failure = json.loads(row['result'])
        item['result'] = {k: failure[k] for k in ('error', 'stage', 'observation') if k in failure}
    return item


def handle(args, cards=None, *, session=None):
    """Called after the public tool schema check. Writes are idempotent across retries."""
    try:
        action = args['action']
        if 'wait' in args:
            if action != 'compute' and not (action == 'read' and args.get('id')):
                raise ValueError('Wait only on compute or a record id')
            args = {k: v for k, v in args.items() if k != 'wait'}
        if action == 'read':
            # Template and question describe a request. They are not filters on an indexed lookup.
            keys = set(args) - {'action', 'template', 'question'}
            if keys == {'rule_id'}:
                with inbox() as db:
                    rows = db.execute("""SELECT * FROM evidence WHERE state='computed'
                                         AND COALESCE(json_extract(result,'$.entry.rule_id'),json_extract(result,'$.profile.rule_id'))=?
                                         ORDER BY updated DESC, rowid DESC LIMIT 12""", (args['rule_id'],))
                    return {'status': 'returned', 'records': [_public(row) for row in rows]}
            if keys not in (set(), {'id'}) or not (args.get('id') or args.get('template')):
                raise ValueError('Read by id, template or rule_id')
            template = None if 'id' in args else args['template']
            if args.get('id') in (cards or {}).get('rows', {}):
                return {'status': 'returned', 'card': cards['rows'][args['id']]}
            matches = {k: r for k, r in (cards or {}).get('rows', {}).items()
                       if r['template'] == template}
            with inbox() as db:
                recover_interrupted(db)
                rows = db.execute('''SELECT * FROM evidence WHERE id=? OR template=? OR
                                     id IN (SELECT id FROM related_requests WHERE template=?)
                                     ORDER BY updated DESC, rowid DESC LIMIT 3''',
                                  (args.get('id'), template, template))
                records = [_public(row) if session is not None else describe(row, db, template) for row in rows]
                return {'status': 'returned', 'records': records, 'cards': matches}
        base = {'action', 'template', 'question'}
        if action in ('compute', 'preview'):
            from .calculations import job
            request = args
            if action == 'preview':
                if args.keys() - {'check_id', 'step', 'keep', 'scan', 'medium', 'action'}:
                    raise ValueError('Preview a pending check or committed step with optional keep, scan and medium')
            elif 'id' in args:
                if args.keys() - {'action', 'id', 'question'} or not args.get('question', '').strip():
                    raise ValueError('Compute a preview with id and question only, optionally wait')
                request = next((e['arguments'] for e in (session or {}).get('journal', {}).values()
                                if e.get('tool') == 'evidence' and e.get('arguments', {}).get('action') == 'preview'
                                and e.get('result', {}).get('id') == args['id']), None)
                if not request:
                    raise ValueError('Unknown prototype preview in this session')
            elif 'keep' in args:
                raise ValueError('keep is a preview selection')
            payload = job(request, session or {})
            if 'prototype' in payload:
                preview = payload.pop('prototype')
                token = digest([preview, payload])
                if action == 'preview':
                    return dict(status='returned', id=token, prototype=preview, method=payload['method'])
                if args['id'] != token:
                    raise ValueError('The active step or prototype has changed')
            payload.update(action=action, question=args.get('question', '').strip())
            key = digest([payload[k] for k in ('protocol', 'method', 'calculation')])
        else:
            expected = base | ({'theory'} if action == 'paper' else set())
            if set(args) != expected:
                raise ValueError('Expected fields ' + ', '.join(sorted(expected)))
            payload = {k: args[k].strip() for k in base}
            if action == 'paper':
                payload['theory'] = args['theory']
            key = digest(payload)
        state = {'gap': 'open', 'paper': 'unverified_theory', 'compute': 'queued'}[action]
        with inbox() as db:
            if action == 'compute':
                recover_interrupted(db)
                size = len(payload['calculation'].get('elements', []))
                if size > 12 and not payload['question'] and not db.execute(
                        'SELECT 1 FROM evidence WHERE id=?', (key,)).fetchone():
                    raise ValueError(f'{size} atoms including H. For 13–18 atoms include the question and why a smaller model would change the test.')
            db.execute('INSERT OR IGNORE INTO evidence VALUES (?,?,?,?,NULL,strftime("%s","now"))',
                       (key, payload['template'], json.dumps(payload, allow_nan=False), state))
            row = db.execute('SELECT * FROM evidence WHERE id=?', (key,)).fetchone()
            if action == 'compute' and (row['template'] != payload['template'] or
                                        json.loads(row['request'])['question'] != payload['question']):
                db.execute('INSERT OR IGNORE INTO related_requests VALUES (?,?,?)',
                           (key, payload['template'], payload['question']))
            return {'status': 'returned', 'id': key, 'state': row['state']}
    except (ValueError, KeyError, TypeError, OverflowError) as exc:
        return {'status': 'rejected', 'reason': str(exc)}
