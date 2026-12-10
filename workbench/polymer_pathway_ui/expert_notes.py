"""Expert Notes: the notes page API and the notes model.

The notes model only proposes changes; the page shows a draft and writes it
after the user confirms. Tools: web_search, web_fetch, list_sessions,
read_session, at most 8 calls per turn. A literature item is checked against
Crossref and its quote against the text of pages fetched in the same turn.
"""
import difflib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

from polymer_mechanism_agent import expert_notes as notes_store

from . import common
from .worker import stamp_activity
from polymer_mechanism_agent.provider import emit, progress_sink

HERE = Path(__file__).resolve().parent
SYSTEM = (HERE / 'expert_notes_prompt.md').read_text(encoding='utf-8')
MAX_TOOL_CALLS = 8
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
RETURN_CHARS = 12000      # what the model sees per call
KEEP_CHARS = 600000       # what the server keeps for quote verification
SESSION_CHARS = 24000

TOOLS = [
    {'type': 'function', 'function': {'name': 'web_search', 'description': 'Search the web. Returns a list of results with title, url and snippet.',
        'parameters': {'type': 'object', 'properties': {'query': {'type': 'string'}}, 'required': ['query']}}},
    {'type': 'function', 'function': {'name': 'web_fetch', 'description': 'Download a web page or PDF and return its readable text (truncated; use start to read further).',
        'parameters': {'type': 'object', 'properties': {'url': {'type': 'string'}, 'start': {'type': 'integer', 'description': 'character offset to start from, default 0'}}, 'required': ['url']}}},
    {'type': 'function', 'function': {'name': 'list_sessions', 'description': 'List past research conversations in the conversation store. Optional query filters by words in the id, title or user prompt.',
        'parameters': {'type': 'object', 'properties': {'query': {'type': 'string'}}}}},
    {'type': 'function', 'function': {'name': 'read_session', 'description': 'Read one past research conversation: user prompt, ordered tool calls (rule_id, species, pass/reject and reason), final report. Use start to read further.',
        'parameters': {'type': 'object', 'properties': {'id': {'type': 'string'}, 'start': {'type': 'integer'}}, 'required': ['id']}}},
]


# ---- notes file

def load():
    return notes_store.load(common.DATA)


def save(body):
    if not isinstance(body, dict):
        raise ValueError('Notes must be an object')
    secs = body.get('secs')
    state = body.get('state')
    sentences = body.get('sentences')
    if not isinstance(secs, list) or not isinstance(state, dict) or not isinstance(sentences, dict):
        raise ValueError('Notes need secs, state and sentences')
    for sec in secs:
        if not isinstance(sec, dict) or not isinstance(sec.get('id'), str) or not isinstance(sec.get('h'), dict):
            raise ValueError('Malformed section')
        for i in state.get(sec['id'], []):
            if i not in sentences:
                raise ValueError('Unknown sentence ' + str(i))
    old = load()
    ids = {i for sec in secs for i in state.get(sec['id'], [])}
    notes = {'enabled': bool(body.get('enabled', True)), 'version': old.get('version', 0),
             'secs': [s for s in secs if state.get(s['id'])],
             'state': {s['id']: list(state[s['id']]) for s in secs if state.get(s['id'])},
             'sentences': {i: sentences[i] for i in ids}}
    if notes_store.digest(notes) != notes_store.digest(old) or json.dumps(notes['sentences'], sort_keys=True) != json.dumps(old.get('sentences'), sort_keys=True):
        notes['version'] = old.get('version', 0) + 1
    common.write(notes_store.notes_file(common.DATA), notes)
    return notes


# ---- model

def _effort():
    from polymer_mechanism_agent.connection import public_settings, reasoning_effort
    try:
        return reasoning_effort(public_settings())
    except (OSError, ValueError):
        return None


class _TurnEvents:
    """In-memory activity log of one notes turn, in the main conversation's model_events format.
    The dialog polls it; nothing is written to disk."""
    def __init__(self):
        self.events = []
        self.spans = {}
        self.lock = threading.Lock()
        self.done = False
        self.result = None
        self.error = None
        self.touched = time.time()

    def sink(self, event):
        with self.lock:
            now = time.time()
            event = stamp_activity(event, now, self.spans)
            self.events.append({'time': now, **event})
            self.touched = now


_turns = {}
_turns_lock = threading.Lock()


def _turn(tid):
    with _turns_lock:
        for k in [k for k, t in _turns.items() if t.done and time.time() - t.touched > 1800]:
            _turns.pop(k, None)
        return _turns.get(tid)


def start_chat(p):
    tid = uuid.uuid4().hex[:12]
    turn = _TurnEvents()
    with _turns_lock:
        _turns[tid] = turn

    def run():
        token = progress_sink.set(turn.sink)
        try:
            turn.result = chat(p)
        except Exception as exc:
            turn.error = '%s: %s' % (type(exc).__name__, str(exc)[:200])
        finally:
            progress_sink.reset(token)
            turn.done = True
            turn.touched = time.time()
    threading.Thread(target=run, daemon=True).start()
    return {'id': tid}


def poll_chat(tid, start=0):
    turn = _turn(tid)
    if turn is None:
        return None
    with turn.lock:
        events = list(turn.events)
    start = max(0, int(start or 0))
    return {'events': events[start:], 'next': len(events), 'done': turn.done, 'result': turn.result if turn.done else None, 'error': turn.error}


class _NoToolsClient:
    """Wraps the client so a request that must not call tools is sent without a tools field."""
    def __init__(self, client):
        self._client = client
        self.chat = _NoToolsChat(client.chat)

    def close(self):
        pass


class _NoToolsChat:
    def __init__(self, chat):
        self.completions = _NoToolsCompletions(chat.completions)


class _NoToolsCompletions:
    def __init__(self, completions):
        self._completions = completions

    def create(self, **kwargs):
        kwargs.pop('tools', None)
        return self._completions.create(**kwargs)


def model_call(messages, use_tools=True):
    # The workbench model settings, as typed: model, extra request parameters, reasoning_effort.
    # Same streaming transport as the main conversation, so reasoning arrives as it is produced.
    from openai import OpenAI
    from polymer_mechanism_agent.connection import api_settings
    from polymer_mechanism_agent.provider import invoke, model_client_kwargs
    c, key = api_settings()
    if c.get('api_format') != 'chat':
        raise RuntimeError('Expert Notes needs the chat API format')
    client = OpenAI(api_key=key, base_url=c['base_url'], **model_client_kwargs())
    try:
        msg, receipt = invoke(_NoToolsClient(client) if not use_tools else client, c, messages, TOOLS)
    finally:
        client.close()
    usage = receipt.get('usage') or {}
    return {'choices': [{'message': msg}], 'usage': usage, 'model': receipt.get('model')}


def crossref(doi):
    doi = (doi or '').strip()
    doi = re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', doi, flags=re.I)
    if not doi:
        return {'status': 'no_doi'}
    if not re.match(r'^10\.\d{4,9}/\S+$', doi):
        return {'status': 'bad_format'}
    try:
        req = urllib.request.Request('https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/'),
                                     headers={'User-Agent': 'PAGenT-expert-notes/0.1'})
        with urllib.request.urlopen(req, timeout=12) as r:
            m = json.load(r)['message']
        return {'status': 'found', 'title': (m.get('title') or [''])[0], 'year': ((m.get('issued') or {}).get('date-parts') or [[None]])[0][0]}
    except urllib.error.HTTPError as e:
        return {'status': 'not_found' if e.code == 404 else 'unreachable'}
    except Exception:
        return {'status': 'unreachable'}


def build_messages(p):
    notes = p.get('notes') or {}
    hist = p.get('history') or []
    msgs = [{'role': 'system', 'content': SYSTEM}]
    for h in hist[-10:]:
        msgs.append({'role': 'user' if h.get('role') == 'user' else 'assistant', 'content': str(h.get('text', ''))[:3000]})
    draft = p.get('draft') if isinstance(p.get('draft'), dict) else notes
    ctx = ('【已写入的笔记 JSON】\n' + json.dumps(notes.get('sections', []), ensure_ascii=False) +
           '\n【当前草稿 JSON】\n' + json.dumps(draft.get('sections', []), ensure_ascii=False) +
           '\n【当前字数】中文版 %s / 1500 字；英文版 %s / 1000 词' % (notes.get('count_zh', 0), notes.get('count_en', 0)) +
           '\n【当前选中的句子 id】' + str(p.get('selected') or '无') +
           '\n【界面语言】' + str(p.get('lang', 'zh')) +
           '\n【用户消息】\n' + str(p.get('text', '')))
    msgs.append({'role': 'user', 'content': ctx})
    return msgs


def run_tools(msgs):
    trace, fetched, calls = [], [], 0
    activity = []  # what the model produced, in order: reasoning, its text, and each tool call with its result
    usage_total = {'reasoning_tokens': 0, 'completion_tokens': 0}
    nudged = False
    nudge = {'role': 'user', 'content': '（本轮工具调用次数已用完，不能再调用工具。请只根据已有内容，按规定的 JSON 格式给出最终回答。）'}
    for _ in range(MAX_TOOL_CALLS + 4):
        if calls >= MAX_TOOL_CALLS and not nudged:
            msgs.append(nudge); nudged = True
        d = model_call(msgs, use_tools=calls < MAX_TOOL_CALLS)
        u = d.get('usage', {}) or {}
        usage_total['completion_tokens'] += u.get('completion_tokens') or 0
        usage_total['reasoning_tokens'] += (u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
        m = d['choices'][0]['message']
        tcs = m.get('tool_calls') or []
        if m.get('reasoning_content'):
            activity.append({'type': 'reasoning', 'text': m['reasoning_content']})
        if not tcs:
            if 'DSML' in (m.get('content') or '') and not nudged:
                msgs.append(nudge); nudged = True; calls = MAX_TOOL_CALLS
                continue
            return m, usage_total, trace, fetched, d, activity
        am = {'role': 'assistant', 'content': m.get('content') or '', 'tool_calls': tcs}
        if m.get('reasoning_content') is not None:
            am['reasoning_content'] = m['reasoning_content']
        msgs.append(am)
        if m.get('content'):
            activity.append({'type': 'text', 'text': m['content']})
        for tc in tcs:
            fn = tc['function']['name']
            try:
                args = json.loads(tc['function'].get('arguments') or '{}')
            except Exception:
                args = {}
            calls += 1
            cid = tc.get('id') or uuid.uuid4().hex[:12]
            emit('tool_start', tool=fn, call_id=cid, arguments=args)
            if calls > MAX_TOOL_CALLS:
                res = {'error': 'tool call limit reached for this turn (%d); answer with what you have' % MAX_TOOL_CALLS}
                trace.append({'tool': fn, 'args': args, 'skipped': True})
            elif fn == 'web_search':
                r = web_search(str(args.get('query', '')))
                res = r
                trace.append({'tool': 'web_search', 'args': {'query': args.get('query')}, 'backend': r.get('backend'), 'n': len(r.get('results', [])),
                              'urls': [x['url'] for x in r.get('results', [])], 'error': r.get('error')})
            elif fn == 'web_fetch':
                url = str(args.get('url', '')); start = int(args.get('start') or 0)
                f = fetch_full(url)
                fetched.append({'url': f['url'], 'req_url': url, 'text': f['text']})
                chunk = f['text'][start:start + RETURN_CHARS]
                res = {'url': f['url'], 'status': f['status'], 'title': f['title'], 'chars_total': len(f['text']), 'start': start, 'text': chunk}
                trace.append({'tool': 'web_fetch', 'args': {'url': url}, 'final_url': f['url'], 'status': f['status'], 'chars': len(f['text']), 'via': f['via']})
            elif fn == 'list_sessions':
                res = list_sessions(args.get('query'))
                trace.append({'tool': 'list_sessions', 'args': {'query': args.get('query')}, 'n': res.get('count'), 'ids': [x['id'] for x in res.get('sessions', [])]})
            elif fn == 'read_session':
                res = read_session(str(args.get('id', '')), args.get('start') or 0)
                trace.append({'tool': 'read_session', 'args': {'id': args.get('id'), 'start': args.get('start') or 0}, 'id': res.get('id'), 'chars': res.get('chars_total'), 'error': res.get('error')})
            else:
                res = {'error': 'unknown tool'}
            msgs.append({'role': 'tool', 'tool_call_id': tc['id'], 'content': json.dumps(res, ensure_ascii=False)})
            short = _short_result(fn, res)
            if isinstance(res, dict) and res.get('error'):
                emit('tool_error', tool=fn, call_id=cid, result=short, error=str(res.get('error')))
            else:
                emit('tool_end', tool=fn, call_id=cid, result=short)
            activity.append({'type': 'tool', 'tool': fn, 'args': args, 'result': short})
    return m, usage_total, trace, fetched, d, activity


def _short_result(fn, res):
    """A short view of a tool result for the dialog; the model still receives the full result."""
    if not isinstance(res, dict):
        return res
    if res.get('error'):
        return {'error': res['error']}
    if fn == 'web_search':
        return {'count': len(res.get('results', [])),
                'results': [{'title': x.get('title', ''), 'url': x.get('url', '')} for x in res.get('results', [])[:5]]}
    if fn == 'web_fetch':
        return {k: res.get(k) for k in ('url', 'status', 'title', 'chars_total') if k in res} | {'excerpt': (res.get('text') or '')[:300]}
    if fn == 'list_sessions':
        return {'count': res.get('count'),
                'sessions': [{'id': x.get('id'), 'title': x.get('title'), 'status': x.get('status')} for x in res.get('sessions', [])[:10]]}
    if fn == 'read_session':
        return {k: res.get(k) for k in ('id', 'chars_total') if k in res} | {'excerpt': (res.get('text') or '')[:300]}
    return res


def verify_quote(quote, fetched):
    q = norm(quote)
    if len(q) < 12:
        return {'status': 'unverified', 'reason': 'no_quote'}
    for f in fetched:
        if q in norm(f['text']):
            return {'status': 'verified', 'url': f['url']}
    return {'status': 'unverified', 'reason': 'not_found'}


def extract_json(raw):
    rs = (raw or '').strip()
    rs = re.sub(r'^```(?:json)?\s*|\s*```$', '', rs)
    objs, dec, i = [], json.JSONDecoder(), 0
    while i < len(rs):
        j = rs.find('{', i)
        if j < 0:
            break
        try:
            o, k = dec.raw_decode(rs, j); objs.append(o); i = k
        except ValueError:
            i = j + 1
    return [o for o in objs if isinstance(o, dict)]



def _doc_index(doc):
    """id -> (zh, en) and id -> section id for a notes document in the client payload shape."""
    txt, where = {}, {}
    for sec in (doc or {}).get('sections') or []:
        if not isinstance(sec, dict):
            continue
        for x in sec.get('sentences') or []:
            if isinstance(x, dict) and x.get('id'):
                txt[x['id']] = (str(x.get('zh') or '').strip(), str(x.get('en') or '').strip())
                where[x['id']] = sec.get('id')
    return txt, where


def _doc_evidence(notes, p):
    """Evidence of new or textually changed sentences in the model's full-document output.
    A sentence that only reuses an id, or keeps its text, keeps its evidence and is not re-checked."""
    if not isinstance(notes, dict):
        return []
    base = p.get('draft') if isinstance(p.get('draft'), dict) else (p.get('notes') or {})
    known, _ = _doc_index(base)
    saved, _ = _doc_index(p.get('notes') or {})
    known = dict(saved, **known)
    out = []
    for sec in notes.get('sections') or []:
        if not isinstance(sec, dict):
            continue
        for x in sec.get('sentences') or []:
            if not isinstance(x, dict):
                continue
            old = known.get(x.get('id')) if x.get('id') else None
            if old is not None:
                zh = str(x['zh']).strip() if x.get('zh') is not None else old[0]
                en = str(x['en']).strip() if x.get('en') is not None else old[1]
                if (zh, en) == old:
                    continue
            for e in x.get('evidence') or []:
                out.append(e)
    return out

def chat(p):
    t0 = time.time()
    msgs = build_messages(p)
    m, usage, trace, fetched, d, activity = run_tools(msgs)
    raw = m.get('content') or ''
    multi = False
    try:
        objs = extract_json(raw)
        if not objs:
            raise ValueError
        # Plain prose may contain braces; only an object in the output format is a proposal.
        objs = [o for o in objs if 'reply' in o or isinstance(o.get('notes'), dict)]
        if not objs:
            raise ValueError
        multi = len(objs) > 1
        out = next((o for o in reversed(objs) if isinstance(o.get('notes'), dict)), objs[-1])
        out.setdefault('reply', '')
        if not isinstance(out.get('notes'), dict) or not isinstance(out['notes'].get('sections'), list):
            out.pop('notes', None)
    except Exception:
        out = {'reply': raw.strip()[:1500]}
    for e in _doc_evidence(out.get('notes'), p):
        if isinstance(e, dict):
            for k in ('file', 'path', 'attachment', 'file_path'):
                e.pop(k, None)
        if isinstance(e, dict) and e.get('kind') == 'lit':
            e['doi'] = str(e.get('doi') or '')
            e['quote'] = str(e.get('quote') or '')
            e['quote_check'] = verify_quote(e['quote'], fetched)
            e['check'] = crossref(e.get('doi'))
            if e['check'].get('status') == 'found' and e.get('title'):
                a = re.sub(r'\W+', ' ', str(e['title']).lower()).strip()
                b2 = re.sub(r'\W+', ' ', (e['check'].get('title') or '').lower()).strip()
                e['check']['match'] = difflib.SequenceMatcher(None, a, b2).ratio() >= 0.6
    out['_meta'] = {'model': d.get('model'), 'effort': _effort(), 'seconds': round(time.time() - t0, 2),
                    'reasoning_tokens': usage['reasoning_tokens'], 'completion_tokens': usage['completion_tokens'], 'multi_json': multi,
                    'tool_calls': len([x for x in trace if not x.get('skipped')])}
    out['_trace'] = trace
    out['_activity'] = activity
    return out


# ---- conversation store: the workbench's own research conversations

def _tasks():
    root = common.DATA / 'tasks'
    if not root.is_dir():
        return []
    return [p.parent for p in sorted(root.glob('*/task.json'))]


def _user_prompt(s):
    for m in s.get('messages', []):
        if m.get('role') == 'user':
            c = m.get('content')
            return c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
    lu = s.get('last_user_text')
    return lu if isinstance(lu, str) else ''


def _title(p, s):
    try:
        meta = common.conversation_meta(p)
    except Exception:
        meta = {}
    return meta.get('title') or ((s.get('title_context') or {}).get('current_title')) or '', meta.get('status') or s.get('status')


def list_sessions(query=None):
    q = (query or '').strip().lower()
    terms = [t for t in re.split(r'\s+', q) if t]
    rows = []
    for p in _tasks():
        try:
            s = common.read(p / 'session.json', {}) or {}
        except Exception:
            continue
        title, status = _title(p, s)
        prompt = _user_prompt(s)
        hay = ' '.join([p.name, title, prompt]).lower()
        if terms and not all(t in hay for t in terms):
            continue
        rows.append({'id': p.name, 'title': title,
                     'first_user_prompt': prompt.splitlines()[0][:300] if prompt else '', 'status': status})
    return {'sessions': rows, 'count': len(rows)}


def _species(pool):
    out = []
    for mol in (pool or {}).get('molecules', []) or []:
        atoms = []
        for a in mol.get('atoms', []):
            t = '%s%d' % (a.get('element'), a.get('number'))
            fc = a.get('formal_charge') or 0
            ue = a.get('unpaired_electrons') or 0
            if fc: t += '(%+d)' % fc
            if ue: t += '(' + '•' * ue + ')'
            atoms.append(t)
        bonds = []
        for b in mol.get('bonds', []):
            o = b.get('order')
            bonds.append('%s-%s%s' % (b['atoms'][0], b['atoms'][1], '' if o == 1 else '(order %s)' % o))
        opens = [o.get('atom') for o in mol.get('open_sites', []) or []]
        d = mol.get('mol_id', '') + ': atoms ' + ', '.join(atoms)
        if bonds: d += '; bonds ' + ', '.join(bonds)
        if opens: d += '; open sites on ' + ', '.join(str(x) for x in opens)
        out.append(d)
    return out


def read_session(sid, start=0):
    """Exact id only. An id that is not in the store is a plain not-found error."""
    sid = (sid or '').strip()
    p = common.DATA / 'tasks' / sid
    if not re.fullmatch(r'[a-f0-9]{12}', sid) or not (p / 'task.json').is_file():
        return {'error': 'no such session in the conversation store'}
    s = common.read(p / 'session.json', {}) or {}
    title, status = _title(p, s)
    L = []
    L.append('SESSION %s   status: %s   title: %s' % (sid, status, title))
    L.append('')
    L.append('USER PROMPT:')
    L.append(_user_prompt(s))
    L.append('')
    L.append('TOOL CALLS (in order):')
    k = 0
    msgs = s.get('messages', [])
    results = {}
    for m in msgs:
        if m.get('role') == 'tool' and m.get('tool_call_id'):
            results[m['tool_call_id']] = m.get('content')
    for m in msgs:
        if m.get('role') != 'assistant':
            continue
        txt = (m.get('content') or '').strip()
        if txt and m is not msgs[-1]:
            L.append('  [model note] ' + txt[:600])
        for tc in m.get('tool_calls') or []:
            k += 1
            name = tc['function']['name']
            try:
                args = json.loads(tc['function'].get('arguments') or '{}')
            except Exception:
                args = {}
            res = results.get(tc.get('id'))
            try:
                r = json.loads(res) if isinstance(res, str) else (res or {})
            except Exception:
                r = {}
            if not isinstance(r, dict):
                r = {}
            line = '%d. %s' % (k, name)
            if name == 'check_steps':
                line += '  rule_id=%s  atom_roles=%s' % (args.get('rule_id'), json.dumps(args.get('atom_roles'), ensure_ascii=False))
            elif name == 'decide_rearrangement':
                line += '  decision=%s' % args.get('decision')
                if args.get('electron_rearrangement'):
                    line += '  electron_rearrangement=%s' % json.dumps(args['electron_rearrangement'], ensure_ascii=False)
                if args.get('reason'):
                    line += '  reason=%s' % str(args['reason'])[:400]
            elif name == 'define_structure':
                line += '  name=%s  smiles=%s' % (args.get('name'), args.get('mapped_smiles') or args.get('smiles'))
            elif name == 'draw':
                line += '  reactants=%s  products=%s  caption=%s' % (json.dumps(args.get('reactants'), ensure_ascii=False), json.dumps(args.get('products'), ensure_ascii=False), args.get('caption'))
            elif name == 'withdraw_steps':
                line += '  k=%s' % args.get('k')
            else:
                line += '  args=%s' % json.dumps(args, ensure_ascii=False)[:300]
            st = r.get('status') or ('error' if r.get('error') else '')
            line += '\n   -> result: %s' % st
            if r.get('rule_id') and name != 'check_steps':
                line += '  rule_id=%s' % r['rule_id']
            if r.get('rearrangement_decision'):
                line += '  rearrangement_decision=%s' % r['rearrangement_decision']
            reason = r.get('reason') or r.get('error') or r.get('message')
            if reason and st not in ('accepted', 'drawn', 'updated'):
                line += '  reason=%s' % str(reason)[:500]
            if r.get('problems') and st not in ('accepted', 'drawn'):
                line += '  problems=%s' % json.dumps(r['problems'], ensure_ascii=False)[:500]
            if name in ('check_steps', 'decide_rearrangement') and isinstance(r.get('after'), dict):
                sp = _species(r['after'])
                if sp:
                    line += '\n   product species: ' + ' | '.join(sp)
            L.append(line)
    L.append('')
    L.append('FINAL REPORT:')
    rep = s.get('report')
    if not isinstance(rep, str) or not rep.strip():
        last = [m for m in msgs if m.get('role') == 'assistant']
        rep = (last[-1].get('content') or '') if last else ''
    L.append(rep)
    text = '\n'.join(L)
    start = int(start or 0)
    return {'id': sid, 'chars_total': len(text), 'start': start, 'text': text[start:start + SESSION_CHARS]}


# ---- web tools

class _Text(HTMLParser):
    SKIP = {'script', 'style', 'noscript', 'nav', 'footer', 'header', 'svg', 'form'}
    BLOCK = {'p', 'div', 'br', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'article', 'table', 'td', 'th'}

    def __init__(self):
        super().__init__(); self.out = []; self.skip = 0; self.title = ''; self._t = False

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP: self.skip += 1
        if tag == 'title': self._t = True
        if tag in self.BLOCK: self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip: self.skip -= 1
        if tag == 'title': self._t = False
        if tag in self.BLOCK: self.out.append('\n')

    def handle_data(self, d):
        if self._t: self.title += d
        if not self.skip: self.out.append(d)


def html_to_text(raw):
    p = _Text()
    try:
        p.feed(raw)
    except Exception:
        pass
    txt = html.unescape(''.join(p.out))
    txt = re.sub(r'[ \t\r\f\v]+', ' ', txt); txt = re.sub(r'\n\s*\n+', '\n', txt)
    return p.title.strip(), txt.strip()


def _browser(*args):
    r = subprocess.run([sys.executable, str(HERE / 'expert_notes_browser.py'), *args], capture_output=True, text=True, encoding='utf-8', timeout=90)
    return json.loads(r.stdout.strip().splitlines()[-1])


def web_search(query):
    try:
        d = _browser('search', query)
    except Exception as e:
        return {'error': 'search failed: %s' % type(e).__name__, 'results': []}
    return {'backend': d.get('backend'), 'results': d.get('results', []), **({'error': d['error']} if d.get('error') else {})}


def _http(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,application/pdf,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read(6_000_000)
        return r.status, r.geturl(), (r.headers.get('Content-Type') or '').lower(), data


def _pdf_text(data):
    f = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
    try:
        f.write(data); f.close()
        r = subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True, encoding='utf-8', timeout=60)
        return r.stdout
    finally:
        try:
            os.unlink(f.name)
        except OSError:
            pass


BLOCKED = re.compile(r'just a moment|verify(ing)? you are (a )?human|security verification|access denied|are you a robot|captcha', re.I)


def fetch_full(url):
    status, final, title, text, via = 0, url, '', '', 'http'
    try:
        status, final, ctype, data = _http(url)
        if 'pdf' in ctype or data[:4] == b'%PDF':
            text = _pdf_text(data); via = 'http+pdf'
        else:
            title, text = html_to_text(data.decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception:
        status = 0
    if status >= 400 or status == 0 or len(text) < 300 or BLOCKED.search(title + ' ' + text[:400]):
        try:
            d = _browser('fetch', url)
            if not d.get('error') and not BLOCKED.search((d.get('title') or '') + ' ' + (d.get('text') or '')[:400]):
                status, final, title, text, via = d.get('status', 0), d.get('url', url), d.get('title', ''), d.get('text', ''), 'chromium'
            elif d.get('text'):
                status, final, title, text, via = d.get('status', status), d.get('url', url), d.get('title', ''), d.get('text', ''), 'chromium(blocked)'
        except Exception:
            pass
    return {'status': status, 'url': final, 'title': title, 'text': re.sub(r'[ \t]+', ' ', text)[:KEEP_CHARS], 'via': via}


def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = s.replace('\u00ad', '').replace('\u2010', '-').replace('\u2011', '-').replace('\u2012', '-').replace('\u2013', '-').replace('\u2014', '-')
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip().lower()
