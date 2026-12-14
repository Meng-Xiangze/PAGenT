"""Expert Notes: the notes page API and the notes model.

The notes model only proposes changes; the page shows a draft and writes it
after the user confirms. Tools: web_search, web_fetch, list_sessions,
read_session, write_draft, and the main-dialogue define_structure,
check_steps and decide_rearrangement (trial only: in-memory pool, never
written to a saved case, the saved notes, or the working draft). A
literature item is checked against Crossref and its quote against the text
of pages fetched in the same turn.
"""
import difflib
import html
import io
import json
import os
import re
import ssl
import sys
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
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
RETURN_CHARS = 12000      # what the model sees per call
KEEP_CHARS = 600000       # what the server keeps for quote verification
SESSION_CHARS = 24000

MECH_TOOL_NAMES = frozenset({'define_structure', 'check_steps', 'decide_rearrangement'})


def _mech_schemas():
    from polymer_mechanism_agent.facade import (
        check_steps_schema, decide_rearrangement_schema, define_structure_schema,
    )
    return [
        define_structure_schema(),
        check_steps_schema(),
        decide_rearrangement_schema(),
    ]


def _notes_tools(language='zh'):
    from polymer_mechanism_agent.prompts import localized_tools
    return list(NOTES_TOOLS) + localized_tools(_mech_schemas(), language)


def _empty_trial(language='zh'):
    """In-memory exploration state for notes-module trials. Never written to disk."""
    return {
        'schema': 'mechanism-generation-session-v1',
        'n': 1,
        'journal': {},
        'messages': [],
        'exploration_log': [],
        'model_conditions': {},
        'language': 'zh' if language != 'en' else 'en',
    }


def run_mech_tool(trial, name, args, call_id):
    """Same define_structure / check_steps / decide_rearrangement path as the main dialogue.

    Mutates only the in-memory trial session. Does not touch saved case sessions,
    saved notes, or the working draft.
    """
    from pathlib import Path as _Path
    from polymer_mechanism_agent.facade import ToolProblems, schema_problems, translate
    from polymer_mechanism_agent.session import execute, model_tool_result, prepare_tool_arguments
    from polymer_mechanism_agent.tool_feedback import feedback
    from disk_backend.src.material_pool import pool_on

    schema = next(t['function']['parameters'] for t in _mech_schemas() if t['function']['name'] == name)
    try:
        arguments = prepare_tool_arguments(name, args if isinstance(args, dict) else {}, schema)
        problems = schema_problems(arguments, schema)
        if problems:
            raise ToolProblems(problems)
        internal, internal_args, notes = translate(trial, name, arguments)
        result = execute(_Path('.'), trial, internal, internal_args, call_id)
        if not isinstance(result, dict):
            result = {'status': 'rejected', 'message': str(result)}
        view = pool_on(trial).complete()
        if view.get('established'):
            result.setdefault('pool', view)
            result.setdefault('n', trial.get('n') or 1)
            result.setdefault('pool_established', True)
        result.pop('pool_store', None)
        entry = {'tool': internal, 'model_tool': name, 'result': result, 'model_notes': notes}
        model_view = model_tool_result(internal, result, 'en')
        if isinstance(model_view, dict):
            model_view.pop('pool_store', None)
        return feedback(entry, call_id, model_view)
    except ToolProblems as exc:
        view = pool_on(trial).complete()
        result = {
            'status': 'rejected',
            'problems': list(exc.problems),
            'message': '; '.join(p.get('message') or '' for p in exc.problems),
            'pool': view,
            'n': trial.get('n') or 1,
            'pool_established': view.get('established'),
        }
        entry = {'tool': name, 'model_tool': name, 'result': result, 'model_notes': {}}
        return feedback(entry, call_id, model_tool_result(name, result, 'en'))


NOTES_TOOLS = [
    {'type': 'function', 'function': {'name': 'web_search', 'description': 'Search scholarly works in the OpenAlex works API. Returns hits with title, authors, year, venue, DOI, abstract when available, and the open-access URL when OpenAlex names one. On failure the receipt states the error, with the HTTP status and Retry-After.',
        'parameters': {'type': 'object', 'properties': {'query': {'type': 'string'}}, 'required': ['query']}}},
    {'type': 'function', 'function': {'name': 'web_fetch', 'description': 'Read the open-access full text that OpenAlex names for a DOI (pass the DOI or its doi.org URL), for verbatim quotes (truncated; use start to read further). If OpenAlex names no open-access full text, or it cannot be read, the receipt states that and no text is returned.',
        'parameters': {'type': 'object', 'properties': {'url': {'type': 'string', 'description': 'DOI of the work, or its doi.org URL'}, 'start': {'type': 'integer', 'description': 'character offset to start from, default 0'}}, 'required': ['url']}}},
    {'type': 'function', 'function': {'name': 'list_sessions', 'description': 'List past research conversations in the conversation store. Optional query filters by words in the id, title or user prompt.',
        'parameters': {'type': 'object', 'properties': {'query': {'type': 'string'}}}}},
    {'type': 'function', 'function': {'name': 'write_draft', 'description': (
        'Replace the working draft of this dialog wholesale with a complete notes document. '
        'sections are in order; each section lists its sentences in order. '
        'A sentence given only by id keeps its current text and evidence. '
        'A sentence given by id with zh/en and unchanged text takes the evidence list given as its complete evidence (repeat the items to keep, leave out items to remove, list none to keep the current evidence); without an evidence field it keeps its evidence. '
        'A sentence left out of the document is removed from the draft. A sentence without id is new. '
        'Evidence of a rewritten or new sentence is exactly the evidence given, so list again the items you keep. '
        'Evidence already attached to a sentence is kept as it is and is not checked again; only evidence not already attached to that sentence is checked, and an attached item with "qok": false (quote not verified) is checked again when you list it, so web_fetch the DOI first and list the item with a quote copied verbatim from that text (the same quote, or a corrected one) to clear it. '
        'Literature evidence needs kind "lit", a DOI, a title, and a quote copied verbatim from a page opened with web_fetch in this turn. '
        'Personal evidence is kind "own" with body_zh and body_en. '
        'The tool layer checks the document shape, the evidence rules, DOI existence in Crossref, and verbatim quotes. '
        'A draft over the length limits (Chinese 10000 characters, English 10000 words, counted separately) is still written, '
        'and its receipt gives the counts against the limits. '
        'The receipt states accepted or rejected; a rejection lists every reason and leaves the draft unchanged. '
        'Every receipt carries the current draft with its counts against the limits, and the saved notes counts.'),
        'parameters': {'type': 'object', 'required': ['sections'], 'properties': {'sections': {'type': 'array', 'items': {'type': 'object', 'properties': {
            'id': {'type': 'string', 'description': 'existing section id; omit for a new section'},
            'zh': {'type': 'string'}, 'en': {'type': 'string'},
            'sentences': {'type': 'array', 'items': {'type': 'object', 'properties': {
                'id': {'type': 'string', 'description': 'existing sentence id; omit for a new sentence'},
                'zh': {'type': 'string'}, 'en': {'type': 'string'},
                'evidence': {'type': 'array', 'items': {'type': 'object'}}}}}}}}}}}},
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


def model_call(messages, tools=None):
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
        msg, receipt = invoke(client, c, messages, tools if tools is not None else _notes_tools())
    except Exception as exc:
        text = str(exc).lower()
        if any(k in text for k in ('context length', 'context_length', 'maximum context', 'context window', 'too many tokens', 'prompt is too long')):
            raise RuntimeError('上下文已满：' + str(exc)[:300]) from None
        raise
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
    saved = notes.get('sections', [])
    draft = p['draft'].get('sections', []) if isinstance(p.get('draft'), dict) else saved
    ctx = ('【已写入的笔记】中文版 %d / %d 字；英文版 %d / %d 词\n' % (draft_count(saved, 'zh'), CAPS['zh'], draft_count(saved, 'en'), CAPS['en']) +
           json.dumps(saved, ensure_ascii=False) +
           '\n【当前草稿】中文版 %d / %d 字；英文版 %d / %d 词\n' % (draft_count(draft, 'zh'), CAPS['zh'], draft_count(draft, 'en'), CAPS['en']) +
           json.dumps(draft, ensure_ascii=False) +
           '\n【当前选中的句子 id】' + str(p.get('selected') or '无') +
           '\n【界面语言】' + str(p.get('lang', 'zh')) +
           '\n【用户消息】\n' + str(p.get('text', '')))
    msgs.append({'role': 'user', 'content': ctx})
    return msgs, saved, draft


def run_tools(msgs, saved, draft, language='zh'):
    trace, fetched = [], []
    activity = []  # what the model produced, in order: reasoning, its text, and each tool call with its result
    usage_total = {'reasoning_tokens': 0, 'completion_tokens': 0}
    tools = _notes_tools(language)
    trial = _empty_trial(language)
    while True:
        d = model_call(msgs, tools)
        u = d.get('usage', {}) or {}
        usage_total['completion_tokens'] += u.get('completion_tokens') or 0
        usage_total['reasoning_tokens'] += (u.get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
        m = d['choices'][0]['message']
        tcs = m.get('tool_calls') or []
        if m.get('reasoning_content'):
            activity.append({'type': 'reasoning', 'text': m['reasoning_content']})
        if not tcs:
            return m, usage_total, trace, fetched, d, activity, draft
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
            cid = tc.get('id') or uuid.uuid4().hex[:12]
            emit('tool_start', tool=fn, call_id=cid, arguments=args)
            if fn == 'write_draft':
                if not isinstance(args.get('sections'), list):
                    reasons, checks, written = ['参数 sections 缺失或不是数组。'], [], draft
                else:
                    written = apply_draft(args, draft, saved)
                    reasons, checks = check_draft(written, fetched)
                if not reasons:
                    draft = written
                res = {'status': 'rejected' if reasons else 'accepted'}
                if reasons:
                    res['reasons'] = reasons
                if checks:
                    res['evidence_checks'] = checks
                res['draft'] = draft_state(strip_marks(draft))
                res['saved'] = {'count_zh': draft_count(saved, 'zh'), 'limit_zh': CAPS['zh'], 'count_en': draft_count(saved, 'en'), 'limit_en': CAPS['en']}
                draft = strip_marks(draft)
                trace.append({'tool': 'write_draft', 'status': res['status'], 'reasons': reasons})
            elif fn == 'web_search':
                r = web_search(str(args.get('query', '')))
                res = r
                trace.append({'tool': 'web_search', 'args': {'query': args.get('query')}, 'backend': r.get('backend'), 'n': len(r.get('results', [])),
                              'dois': [x['doi'] for x in r.get('results', [])], 'error': r.get('error')})
            elif fn == 'web_fetch':
                url = str(args.get('url', '')); start = int(args.get('start') or 0)
                f = fetch_full(url)
                if f['oa_text']:
                    fetched.append({'url': f['url'], 'req_url': url, 'text': f['text']})
                chunk = f['text'][start:start + RETURN_CHARS]
                res = {'doi': f.get('doi'), 'url': f['url'], 'status': f['status'], 'title': f['title'], 'via': f['via'], 'chars_total': len(f['text']), 'start': start, 'text': chunk}
                if f.get('error'):
                    res['error'] = f['error']
                trace.append({'tool': 'web_fetch', 'args': {'url': url}, 'final_url': f['url'], 'status': f['status'], 'chars': len(f['text']), 'via': f['via']})
            elif fn == 'list_sessions':
                res = list_sessions(args.get('query'))
                trace.append({'tool': 'list_sessions', 'args': {'query': args.get('query')}, 'n': res.get('count'), 'ids': [x['id'] for x in res.get('sessions', [])]})
            elif fn == 'read_session':
                res = read_session(str(args.get('id', '')), args.get('start') or 0)
                trace.append({'tool': 'read_session', 'args': {'id': args.get('id'), 'start': args.get('start') or 0}, 'id': res.get('id'), 'chars': res.get('chars_total'), 'error': res.get('error')})
            elif fn in MECH_TOOL_NAMES:
                res = run_mech_tool(trial, fn, args, cid)
                status = None
                if isinstance(res, dict):
                    body = res.get('result') if isinstance(res.get('result'), dict) else res
                    status = body.get('status') if isinstance(body, dict) else None
                    if status is None and 'ok' in res:
                        status = 'ok' if res.get('ok') else 'rejected'
                trace.append({'tool': fn, 'args': {k: args.get(k) for k in ('rule_id', 'atom_roles', 'decision', 'name', 'mapped_smiles') if k in args},
                              'status': status, 'ok': res.get('ok') if isinstance(res, dict) else None})
            else:
                res = {'error': 'unknown tool'}
            msgs.append({'role': 'tool', 'tool_call_id': tc['id'], 'content': json.dumps(res, ensure_ascii=False)})
            short = _short_result(fn, res)
            failure = isinstance(res, dict) and (res.get('error') or '；'.join(res.get('reasons') or []))
            if failure:
                emit('tool_error', tool=fn, call_id=cid, result=short, error=str(failure))
            else:
                emit('tool_end', tool=fn, call_id=cid, result=short)
            activity.append({'type': 'tool', 'tool': fn, 'args': args, 'result': short})
    return m, usage_total, trace, fetched, d, activity, draft


def _short_result(fn, res):
    """A short view of a tool result for the dialog; the model still receives the full result."""
    if not isinstance(res, dict):
        return res
    if res.get('error'):
        return {'error': res['error']}
    if fn == 'web_search':
        return {'count': len(res.get('results', [])),
                'results': [{'title': x.get('title', ''), 'doi': x.get('doi', '')} for x in res.get('results', [])[:5]]}
    if fn == 'web_fetch':
        return {k: res.get(k) for k in ('doi', 'url', 'status', 'title', 'via', 'chars_total', 'error') if k in res} | {'excerpt': (res.get('text') or '')[:300]}
    if fn == 'list_sessions':
        return {'count': res.get('count'),
                'sessions': [{'id': x.get('id'), 'title': x.get('title'), 'status': x.get('status')} for x in res.get('sessions', [])[:10]]}
    if fn == 'read_session':
        return {k: res.get(k) for k in ('id', 'chars_total') if k in res} | {'excerpt': (res.get('text') or '')[:300]}
    if fn == 'write_draft':
        d = res.get('draft') or {}
        return {k: res[k] for k in ('status', 'reasons', 'evidence_checks') if k in res} | {
            'draft': {k: d.get(k) for k in ('count_zh', 'limit_zh', 'count_en', 'limit_en')}, 'saved': res.get('saved')}
    if fn in MECH_TOOL_NAMES:
        body = res.get('result') if isinstance(res.get('result'), dict) else res
        if not isinstance(body, dict):
            return res
        out = {k: body[k] for k in ('status', 'rule_id', 'n', 'pool_established') if k in body}
        if 'ok' in res:
            out['ok'] = res['ok']
        if 'outcome' in res:
            out['outcome'] = res['outcome']
        probs = res.get('problems') or body.get('problems') or []
        if probs:
            out['problems'] = probs[:3]
        return out
    return res


def verify_quote(quote, fetched):
    q = norm(quote)
    if len(q) < 12:
        return {'status': 'unverified', 'reason': 'no_quote'}
    for f in fetched:
        if q in norm(f['text']):
            return {'status': 'verified', 'url': f['url']}
    return {'status': 'unverified', 'reason': 'not_found'}


# ---- working draft
# The dialog owns one working draft, sent with each turn. write_draft replaces it wholesale.
# The tool layer checks facts only: document shape, evidence rules, Crossref DOI existence,
# verbatim quotes. Length is reported, not rejected: every write_draft receipt
# carries the draft as it stands after the call, with its counts against the limits.

CAPS = {'zh': 10000, 'en': 10000}


def draft_count(sections, lg):
    out = []
    for sec in sections:
        if not sec['sentences']:
            continue
        out.append('## ' + sec[lg])
        out.append(('' if lg == 'zh' else ' ').join(x[lg] for x in sec['sentences']))
    txt = '\n'.join(out).replace('\n', '')
    if lg == 'en':
        return len([w for w in txt.strip().split() if w and w not in ('#', '##')])
    return len(txt)


def draft_state(sections):
    return {'sections': sections,
            'count_zh': draft_count(sections, 'zh'), 'limit_zh': CAPS['zh'],
            'count_en': draft_count(sections, 'en'), 'limit_en': CAPS['en']}


def _sentences(sections):
    return {x['id']: x for sec in sections for x in sec['sentences'] if x.get('id')}


def _ev_key(e):
    if e.get('kind') == 'lit':
        return 'lit|%s|%s' % (e.get('doi', ''), e.get('quote', ''))
    return 'own|%s' % (e.get('body', e.get('body_zh', '')),)


def _norm_evidence(e):
    """Evidence as the page stores it in the payload: lit doi/title/quote, own body."""
    if not isinstance(e, dict):
        return None
    if e.get('kind') == 'lit' and (e.get('doi') or e.get('title')):
        out = {'kind': 'lit', 'doi': str(e.get('doi') or ''), 'title': str(e.get('title') or ''), 'quote': str(e.get('quote') or '')}
        for k in ('check', 'quote_check', 'confirmed'):
            if k in e:
                out[k] = e[k]
        return out
    if e.get('kind') == 'own' and (e.get('body') or e.get('body_zh') or e.get('body_en')):
        return {'kind': 'own', 'body': str(e.get('body') or e.get('body_zh') or e.get('body_en')),
                'body_en': str(e.get('body_en') or e.get('body') or e.get('body_zh'))}
    return None


def _merge_evidence(given, old):
    """The evidence list a sentence ends with. An item already attached keeps its record, so it is not
    checked again, unless that record says its quote was not verified: then the item given is checked
    again, which is how a model clears an unverified quote. Any other item is new and is checked."""
    attached = {_ev_key(e): e for e in old}
    ev, new, recheck, seen = [], [], [], set()
    for e in given:
        key = _ev_key(e)
        if key in seen:
            continue
        seen.add(key)
        was = attached.get(key)
        if was is None:
            ev.append(e)
            new.append(e)
        elif was.get('kind') == 'lit' and was.get('qok') is False:
            ev.append(e)
            recheck.append(e)
        else:
            ev.append(was)
    return ev, new, recheck


def apply_draft(out, base, saved):
    """The draft after the model's full-document write_draft, with the page's own rules:
    an id-only sentence keeps its text and evidence; an unchanged sentence takes the evidence
    list given as its complete evidence, or keeps its evidence when none is given; a changed
    or new sentence takes the evidence given."""
    known_secs = {s['id']: s for s in list(base) + list(saved)}
    known = dict(_sentences(saved), **_sentences(base))
    used_s, used_x, sections = set(), set(), []
    for os_ in out.get('sections') or []:
        if not isinstance(os_, dict):
            continue
        sid = os_.get('id') if isinstance(os_.get('id'), str) and os_['id'] not in used_s and os_['id'] in known_secs else None
        old = known_secs.get(sid) if sid else None
        zh = str(os_['zh']) if os_.get('zh') not in (None, '') else (old['zh'] if old else '')
        en = str(os_['en']) if os_.get('en') not in (None, '') else (old['en'] if old else '')
        if not sid:
            m = next((s for s in list(base) + list(saved) if s['id'] not in used_s and ((zh and s['zh'] == zh) or (en and s['en'] == en))), None)
            sid = m['id'] if m else 'x' + uuid.uuid4().hex[:8]
        used_s.add(sid)
        sents = []
        for x in os_.get('sentences') or []:
            if not isinstance(x, dict):
                continue
            k = known.get(x.get('id')) if isinstance(x.get('id'), str) and x.get('id') not in used_x else None
            evs = [e for e in (_norm_evidence(e) for e in (x.get('evidence') or []) if isinstance(x.get('evidence'), list)) if e]
            if k:
                zh_x = str(x['zh']) if x.get('zh') is not None else k['zh']
                en_x = str(x['en']) if x.get('en') is not None else k['en']
                changed = zh_x.strip() != (k['zh'] or '').strip() or en_x.strip() != (k['en'] or '').strip()
                # A changed sentence takes exactly the evidence given; an unchanged one keeps its own
                # unless the model lists evidence for it, which is then its complete list.
                ev, new, recheck = _merge_evidence(evs, k.get('evidence') or []) if (changed or evs) else (list(k.get('evidence') or []), [], [])
                s = {'id': k['id'], 'zh': zh_x if changed else k['zh'], 'en': en_x if changed else k['en'],
                     'evidence': ev, '_new_evidence': new, '_recheck': recheck}
                used_x.add(k['id'])
            elif x.get('zh') or x.get('en'):
                ev, new, recheck = _merge_evidence(evs, [])
                s = {'id': 'n' + uuid.uuid4().hex[:8], 'zh': str(x.get('zh') or x.get('en')), 'en': str(x.get('en') or x.get('zh')),
                     'evidence': ev, '_new_evidence': new, '_recheck': recheck}
            else:
                continue
            sents.append(s)
        if sents:
            sections.append({'id': sid, 'zh': zh, 'en': en, 'sentences': sents})
    return sections


def check_draft(sections, fetched):
    """Every factual problem in the new evidence of a written draft, and the checks made.
    An attached item whose quote was unverified is checked again; it can end verified, but a
    failed re-check is not a reason to reject the draft."""
    reasons, checks = [], []
    for sec in sections:
        for x in sec['sentences']:
            new = x.get('_new_evidence', [])
            kinds = {e.get('kind') for e in x.get('evidence') or []}
            if 'lit' in kinds and 'own' in kinds and new:
                reasons.append('句子 %s：同一句同时挂了文献依据和个人依据；有文献依据时不挂个人依据。' % x['id'])
            for e in new + x.get('_recheck', []):
                if e.get('kind') != 'lit':
                    continue
                fresh = any(e is n for n in new)
                e['doi'] = re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', e['doi'].strip(), flags=re.I)
                c = crossref(e['doi'])
                q = verify_quote(e['quote'], fetched)
                e['check'], e['quote_check'], e['qok'] = c, q, q.get('status') == 'verified'
                checks.append({'sentence': x['id'], 'doi': e['doi'], 'crossref': c, 'quote_check': q})
                if not fresh:
                    continue
                if c.get('status') == 'no_doi':
                    reasons.append('句子 %s：文献依据没有给出 DOI。' % x['id'])
                elif c.get('status') == 'bad_format':
                    reasons.append('句子 %s：DOI %s 格式不对。' % (x['id'], e['doi']))
                elif c.get('status') == 'not_found':
                    reasons.append('句子 %s：Crossref 未查到 DOI %s。' % (x['id'], e['doi']))
                if q.get('status') != 'verified':
                    reasons.append('句子 %s：文献依据的原句%s。' % (x['id'], '为空或太短' if q.get('reason') == 'no_quote' else '未在本轮读取的开放获取全文中找到'))
    return reasons, checks


def _page_evidence(e):
    if e.get('kind') == 'own':
        return {'kind': 'own', 'body_zh': e.get('body_zh') or e.get('body') or '', 'body_en': e.get('body_en') or e.get('body') or ''}
    return e


def strip_marks(sections):
    out = []
    for sec in sections:
        sents = []
        for x in sec['sentences']:
            y = {k: v for k, v in x.items() if not k.startswith('_')}
            y['evidence'] = [_page_evidence(e) for e in x.get('evidence') or []]
            sents.append(y)
        out.append({**sec, 'sentences': sents})
    return out


def chat(p):
    t0 = time.time()
    msgs, saved, draft = build_messages(p)
    before = json.dumps(draft, ensure_ascii=False, sort_keys=True)
    m, usage, trace, fetched, d, activity, draft = run_tools(msgs, saved, draft, language=str(p.get('lang') or 'zh'))
    out = {'reply': (m.get('content') or '').strip()}
    if json.dumps(draft, ensure_ascii=False, sort_keys=True) != before:
        out['draft'] = {'sections': draft}
    writes = [x for x in trace if x.get('tool') == 'write_draft']
    out['_meta'] = {'model': d.get('model'), 'effort': _effort(), 'seconds': round(time.time() - t0, 2),
                    'reasoning_tokens': usage['reasoning_tokens'], 'completion_tokens': usage['completion_tokens'],
                    'tool_calls': len(trace), 'draft_writes': len(writes)}
    out['_trace'] = trace
    out['_activity'] = activity
    return out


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
            elif name == 'summarize_step':
                line += '  action=%s  step=%s  title=%s  summary=%s' % (args.get('action') or 'set', args.get('step'), args.get('title'), str(args.get('summary'))[:400])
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


def _ssl_context():
    """Default verification plus the Windows certificate stores, which this Python does not load by itself."""
    ctx = ssl.create_default_context()
    if sys.platform == 'win32':
        for store in ('ROOT', 'CA'):
            for cert, enc, _trust in ssl.enum_certificates(store):
                if enc == 'x509_asn':
                    try:
                        ctx.load_verify_locations(cadata=ssl.DER_cert_to_PEM_cert(cert))
                    except ssl.SSLError:
                        pass
    return ctx


_SSL = None


def _http(url):
    global _SSL
    if _SSL is None:
        _SSL = _ssl_context()
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,application/pdf,*/*;q=0.8', 'Accept-Language': 'en-US,en;q=0.9'})
    with urllib.request.urlopen(req, timeout=25, context=_SSL) as r:
        data = r.read(6_000_000)
        return r.status, r.geturl(), (r.headers.get('Content-Type') or '').lower(), data


def _pdf_text(data):
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    return '\n'.join(page.extract_text() or '' for page in reader.pages)


def fetch_http(url):
    """Plain HTTP read of url. Any failure is recorded in 'failure' with the URL tried."""
    status, final, title, text, via, failure = 0, url, '', '', 'http', ''
    try:
        status, final, ctype, data = _http(url)
        if 'pdf' in ctype or data[:4] == b'%PDF':
            via = 'http+pdf'
            text = _pdf_text(data)
        else:
            title, text = html_to_text(data.decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        status = e.code
        failure = 'HTTP %d %s from %s' % (e.code, e.reason, url)
    except Exception as e:
        reason = getattr(e, 'reason', None)
        failure = '%s: %s' % (type(e).__name__, reason if reason is not None else e)
        if status:
            failure = 'HTTP %d from %s, then %s' % (status, final, failure)
    return {'status': status, 'url': final, 'requested_url': url, 'title': title, 'text': re.sub(r'[ \t]+', ' ', text)[:KEEP_CHARS], 'via': via,
            **({'failure': failure} if failure else {})}


def fetch_full(target):
    """Read the open-access full text that OpenAlex names for a DOI (best_oa_location, else oa_url)."""
    doi = _doi_clean(target)
    w, err = api_json('https://api.openalex.org/works/doi:%s?mailto=%s' % (urllib.parse.quote(doi, safe='/'), MAILTO))
    if err:
        return {'doi': doi, 'status': 0, 'url': '', 'title': '', 'text': '', 'via': 'openalex', 'oa_text': False, 'error': 'OpenAlex: ' + err}
    best = w.get('best_oa_location') or {}
    url = best.get('pdf_url') or best.get('landing_page_url') or (w.get('open_access') or {}).get('oa_url') or ''
    if not url:
        return {'doi': doi, 'status': 0, 'url': '', 'title': w.get('title') or '', 'text': '', 'via': 'openalex', 'oa_text': False,
                'error': 'OpenAlex names no open-access full text for DOI %s' % doi}
    f = fetch_http(url)
    ok = bool(f['status']) and f['status'] < 400 and len(f['text']) >= 300
    return {**f, 'doi': doi, 'via': 'openalex-oa', 'oa_text': ok,
            **({} if ok else {'error': 'The OpenAlex open-access URL %s returned status %s with %d characters of text%s' % (
                url, f['status'], len(f['text']), '; ' + f['failure'] if f.get('failure') else '')})}


def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'(\w)-\n\s*(\w)', r'\1\2', s)  # words split by a line-break hyphen in PDF text
    s = s.replace('\u00ad', '').replace('\u2010', '-').replace('\u2011', '-').replace('\u2012', '-').replace('\u2013', '-').replace('\u2014', '-')
    s = s.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).strip().lower()


# ---- scholarly sources
# Search uses the OpenAlex works API. The verbatim-quote text is the open-access full text OpenAlex names.

MAILTO = 'mengxiangze@scienco.cn'
API_UA = 'PAGenT-expert-notes/0.1 (mailto:%s)' % MAILTO


def api_json(url):
    """GET a JSON API. HTTP 429 is retried once after the Retry-After it names (at most 10 s)."""
    for attempt in (0, 1):
        req = urllib.request.Request(url, headers={'User-Agent': API_UA, 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt == 0:
                try:
                    wait = float(e.headers.get('Retry-After') or 2)
                except ValueError:
                    wait = 2
                time.sleep(min(max(wait, 0), 10))
                continue
            retry = e.headers.get('Retry-After') if e.code == 429 else None
            return None, 'HTTP %d%s' % (e.code, ' Retry-After: %s' % retry if retry else '')
        except Exception as e:
            return None, '%s: %s' % (type(e).__name__, str(e)[:160])
    return None, 'HTTP 429'


def _openalex_abstract(inv):
    if not isinstance(inv, dict):
        return ''
    pos = sorted((i, w) for w, ii in inv.items() for i in ii)
    return ' '.join(w for _, w in pos)


def _doi_clean(doi):
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', (doi or '').strip(), flags=re.I)


def web_search(query):
    d, err = api_json('https://api.openalex.org/works?search=%s&per-page=8&mailto=%s' % (urllib.parse.quote(query), MAILTO))
    if err:
        return {'results': [], 'error': 'OpenAlex: ' + err}
    out = []
    for w in d.get('results', []):
        src = ((w.get('primary_location') or {}).get('source') or {})
        out.append({'title': w.get('title') or w.get('display_name') or '',
                    'authors': [(a.get('author') or {}).get('display_name', '') for a in w.get('authorships') or []],
                    'year': w.get('publication_year'), 'venue': src.get('display_name') or '',
                    'doi': _doi_clean(w.get('doi')), 'abstract': _openalex_abstract(w.get('abstract_inverted_index'))[:1500],
                    'oa_url': (w.get('best_oa_location') or {}).get('pdf_url') or (w.get('open_access') or {}).get('oa_url') or ''})
    return {'results': out}
