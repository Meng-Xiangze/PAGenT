"""Shared inputs for a single serial study. No test key or assessment module is imported."""
from contextlib import contextmanager
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import os
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / part) for part in ('', 'mechanism', 'mechanism_agent')]
from polymer_mechanism_agent import __version__, evidence, expert_notes
from polymer_mechanism_agent.store import digest, read, write

QUESTIONS = ROOT / 'cases/questions.jsonl'
BUNDLED = ROOT / 'evidence/self-computed'
MODEL = 'deepseek-flash'
EFFORT = 'low'


def questions():
    rows = list(map(json.loads, QUESTIONS.read_text(encoding='utf8').splitlines()))
    if any(set(row) != {'id', 'question'} or not row['question'].strip() for row in rows):
        raise ValueError('Only original questions belong in this file')
    if [r['id'] for r in rows] != [f'{i:02d}' for i in range(1,90)]:
        raise ValueError('Expected exactly 89 ordered questions')
    return {r['id']:r['question'] for r in rows}


def fingerprint():
    """Bind a study to the source tree, independent of Git and generated assets."""
    files = [QUESTIONS, ROOT/'docs/rule-standard.md', ROOT/'requirements.txt',
             ROOT/'PAGenT.py', ROOT/'CITATION.cff']
    files += list((ROOT/'scripts').glob('*.py'))
    # Seal evaluation inputs as bytes. Neither their contents nor the evaluator
    # enter the model request, and no assessment code runs in a study.
    files += [ROOT/'test'/name for name in ('flash_targets.json', 'flash_targets.py',
                                            'assess_cases.py', 'validate_dft.py')]
    for name in ('mechanism', 'mechanism_agent/polymer_mechanism_agent', 'dft', 'evidence'):
        files += [p for p in (ROOT/name).rglob('*') if p.is_file() and p.suffix in ('.py','.json','.txt')]
    ui = ROOT/'workbench'
    files += list((ui/'polymer_pathway_ui').glob('*.py')) + [ui/'polymer_pathway_ui/expert_notes_prompt.md']
    web = ui/'frontend'
    files += [web/f for f in ('index.html', 'package.json', 'package-lock.json', 'vite.config.ts', 'tsconfig.json')]
    files += [p for p in (web/'src').rglob('*') if p.is_file() and p.suffix in ('.ts','.tsx','.css','.json')]
    files += [p for p in (web/'public').rglob('*') if p.is_file()]
    hashes = {}
    for p in sorted(files):
        key = p.relative_to(ROOT).as_posix()
        payload = p.read_bytes()
        if p.suffix not in ('.woff2', '.ico'):
            payload = payload.replace(b'\r\n',b'\n')
        hashes[key] = hashlib.sha256(payload).hexdigest()
    return hashes


@contextmanager
def isolated(folder):
    """A study owns its own evidence, settings, custom rules and session."""
    folder = folder.resolve()
    env = dict(POLYMER_UI_DATA=str(folder), POLYMER_KERNEL=str(ROOT/'mechanism'), PAGENT_EVIDENCE='on')
    old = {key:os.getenv(key) for key in env}
    try:
        os.environ.update(env)
        if expert_notes.notes_file().is_file() or (folder/'added_rules.json').exists():
            raise ValueError('Unexpected per-study overrides')
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def baseline():
    """Only the published small calculations. No private inbox or prior case results."""
    for p in sorted(BUNDLED.glob('*.json')):
        row = read(p)
        if p.stem != row['id']:
            raise ValueError('Unexpected bundled id')
        data = row['result']
        model = row['request']['calculation'] if 'request' in row else row['calculation']
        template = row.get('request', {}).get('template') or data.get('entry',{}).get('reaction') or model['smiles']
        request = dict(action='compute', protocol=data['protocol'], method=data['method'], calculation=model,
                       template=template, question='')
        yield (p.stem, template, json.dumps(request), 'computed', json.dumps(data), 0)


def seed():
    with evidence.inbox() as db:
        if db.execute('SELECT count(*) FROM evidence').fetchone()[0]:
            raise ValueError('Evidence inbox not empty')
        db.executemany('INSERT INTO evidence VALUES (?,?,?,?,?,?)', baseline())
        return database_hash(db)


def database_hash(db):
    return digest([tuple(r) for r in db.execute('SELECT * FROM evidence ORDER BY id')])


def initial_snapshot():
    from pagent_engine.rule_object import load_library
    return dict(version=__version__, model=MODEL, effort=EFFORT, api_format='chat', thinking='enabled',
                questions=digest(questions()), rules=digest(load_library()),
                notes=digest(expert_notes.snapshot()), cards=digest(evidence.snapshot()),
                evidence=digest(list(baseline())), files=fingerprint())


def public_input(messages, tools, question):
    """Audit the research input without putting hidden model tokens in a public record."""
    users = [m['content'] for m in messages if m.get('role')=='user' and not m.get('internal')]
    unavailable = {'web_search','read_source','request_user_decision','propose_added_rule'}
    if users != [question] or unavailable.intersection(t['function']['name'] for t in tools):
        raise ValueError('Unexpected question or tools in a blind request')
    visible = [{k:m[k] for k in ('role','content','tool_calls','tool_call_id') if k in m} for m in messages]
    return digest([visible, tools])


def rows(file):
    return [json.loads(line) for line in file.read_text(encoding='utf8').splitlines()] if file.exists() else []


def append(file, event, **fields):
    obj = dict(at=time.time(), event=event, **fields)
    with file.open('a', encoding='utf8', newline='\n') as stream:
        stream.write(json.dumps(obj, allow_nan=False, ensure_ascii=False)+'\n')
        stream.flush()
        os.fsync(stream.fileno())
    return obj


def usage_counts(u):
    total, prompt, output = (u[k] for k in ('total_tokens','prompt_tokens','completion_tokens'))
    hit = u.get('prompt_cache_hit_tokens') or 0
    if not all(type(n) is int and n >= 0 for n in (total,prompt,output,hit)) or hit > prompt or total != prompt+output:
        raise ValueError('Invalid usage data')
    return dict(input=prompt, output=output, cached=hit)


def peak_cost(tokens):
    """Conservative CNY at published peak rates. Detailed receipt includes actual balance deltas."""
    return (Decimal('0.04')*tokens['cached'] + 2*(tokens['input']-tokens['cached']) + 8*tokens['output'])/1000000
