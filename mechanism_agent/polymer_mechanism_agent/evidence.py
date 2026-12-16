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
    heading = ('计算资料。按参与官能团、成断键方向、电子态和介质匹配。只在一行对照内排序。'
               '类比时说明差异，不移植数值。无匹配时可继续提出假说。' if language == 'zh' else
               'Calculations. Match partners, functional groups, bond changes, state and medium. '
               'Rank only within one comparison. For analogies name the difference and omit numbers. '
               'Unmatched steps can be hypotheses.')
    return '\n\n' + heading + ''.join('\n' + k + ' ' + v[language] for k, v in snapshot['rows'].items())


def tool(schema):
    def text(limit):
        return {'type': 'string', 'minLength': 1, 'maxLength': limit, 'pattern': r'\S'}

    point = {'type': 'object', 'required': ['element', 'xyz'], 'additionalProperties': False,
             'properties': {'element': text(2), 'xyz': {'type': 'array', 'minItems': 3, 'maxItems': 3,
                             'items': {'type': 'number', 'minimum': -20, 'maximum': 20}}}}
    return schema('evidence', (
        'Optional, only for a consequential evidence gap. Use a functional reaction as template. '
        'Record gap plus question, or paper plus question and theory (computational source only, unverified). '
        'Compute queues a small gas-phase singlet model (3–18 atoms including H) for a separate local worker. '
        'Use smiles for a minimum, or explicit near-saddle geometry in angstrom and charge for a saddle. '
        'Do not invent coordinates. Continue without waiting. Read by id or exact template. '
        'No action changes the pool, verifies a mechanism or publishes evidence.'), {
        'action': {'type': 'string', 'enum': ['gap', 'paper', 'compute', 'read']},
        'template': text(120), 'question': text(400), 'id': text(20),
        'theory': {'type': 'object', 'properties': {
            'doi': {**text(160), 'pattern': r'^10\.\d{4,9}/\S+$'}, 'location': text(120),
            'method': text(240), 'system_conditions': text(400), 'finding_and_reference': text(600)},
            'required': ['doi', 'location', 'method', 'system_conditions', 'finding_and_reference'],
            'additionalProperties': False},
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
    if row['result'] and row['state'] != 'running':
        result['result'] = json.loads(row['result'])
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
            db.execute('''UPDATE evidence SET state='failed', result=?, updated=strftime('%s','now')
                          WHERE id=? AND state='running' AND result=?''',
                       (json.dumps({'error':'Local worker interrupted'}), row['id'], row['result']))


def handle(args, cards=None):
    """Called after the public tool schema check. Writes are idempotent across retries."""
    try:
        action = args['action']
        if action == 'read':
            if set(args) not in ({'action', 'id'}, {'action', 'template'}):
                raise ValueError('Read by id or template')
            if args.get('id') in (cards or {}).get('rows', {}):
                return {'status': 'returned', 'card': cards['rows'][args['id']]}
            matches = {k: r for k, r in (cards or {}).get('rows', {}).items()
                       if r['template'] == args.get('template')}
            with inbox() as db:
                template = args.get('template')
                rows = db.execute('''SELECT * FROM evidence WHERE id=? OR template=? OR
                                     id IN (SELECT id FROM related_requests WHERE template=?)
                                     ORDER BY updated DESC, rowid DESC LIMIT 3''',
                                  (args.get('id'), template, template))
                return {'status':'returned', 'records':[describe(row, db, template) for row in rows], 'cards':matches}
        base = {'action', 'template', 'question'}
        extra = {'gap': set(), 'paper': {'theory'}, 'compute':
                 {'smiles'} if 'smiles' in args else {'geometry', 'charge'}}[action]
        if set(args) != base | extra:
            raise ValueError('Expected fields ' + ', '.join(sorted(base | extra)))
        payload = {k: args[k].strip() for k in base}
        if action == 'paper':
            payload['theory'] = args['theory']
        if action == 'compute':
            from .calculations import calculation, METHOD, PROTOCOL
            payload['calculation'] = calculation(args)
            payload.update(method=METHOD, protocol=PROTOCOL)
            key = digest([PROTOCOL, METHOD, payload['calculation']])
        else:
            key = digest(payload)
        state = {'gap': 'open', 'paper': 'unverified_theory', 'compute': 'queued'}[action]
        with inbox() as db:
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
