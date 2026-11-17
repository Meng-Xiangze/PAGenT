"""One additional fixed, independent real-model ordinary-question check."""
import hashlib, json, platform, time, uuid
from pathlib import Path
from copy import deepcopy

import drawing_live_reproduce as base
from polymer_mechanism_agent.connection import public_settings
from polymer_mechanism_agent.session import ask
from polymer_mechanism_agent.store import read, write
from polymer_pathway_ui.server import public_messages
import rdkit

QUESTION = '自由基和离子有什么区别？请用两三句话解释。'
ROOT = base.ROOT
OUTPUT = ROOT / 'work' / 'agent_release_live_20261117_concept_frozen12'
SOURCES = base.SOURCES + [Path(__file__).resolve()]

def hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES}

def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    folder = OUTPUT / ('ordinary_concept_zh_1_' + uuid.uuid4().hex[:8])
    folder.mkdir()
    config = public_settings()
    settings = {k: config.get(k) for k in ('base_url', 'api_format', 'model', 'thinking', 'reasoning_effort')}
    snapshot = hashes()
    for source in SOURCES:
        target = folder / 'source_snapshot' / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    manifest = {'case': 'ordinary_concept_zh_1', 'input': QUESTION,
        'expected': 'Correctly distinguish unpaired electrons from net charge, one API call, zero tools and zero searches; no chemical-state mutation.',
        'settings': settings, 'source_sha256': snapshot,
        'runtime': {'python': platform.python_version(), 'rdkit': rdkit.__version__}, 'started_unix': time.time()}
    write(folder / 'manifest.json', manifest)
    state = {'schema': 'mechanism-generation-session-v1', 'api_calls': 0, 'journal': {}, 'messages': [],
        'question': None, 'status': 'ready', 'limits': {'max_api_calls': 6}, 'language': 'zh'}
    before = deepcopy(state)
    write(folder / 'session.json', state)
    report = {'case': manifest['case'], 'status': 'error', 'checks': {}}
    try:
        if settings != {'base_url': 'https://api.deepseek.com', 'api_format': 'chat', 'model': 'deepseek-flash', 'thinking': True, 'reasoning_effort': 'max'}:
            raise ValueError('Saved model settings differ from requested live configuration')
        if hashes() != snapshot:
            raise RuntimeError('A recorded source changed before the run started')
        result = ask(QUESTION, folder, max_api_calls=6, language='zh')
        state = read(folder / 'session.json')
        tools = base.tools_since(state)
        answer = result.get('report', '') if result.get('status') == 'reported' else ''
        chem_keys = ('drawing_document', 'drawing_working_document', 'drawing_proposal', 'material_draft',
                     'job_path', 'result_path', 'search_directory', 'intent')
        visible = {m['content'] for m in public_messages(state) if m.get('role') == 'assistant'}
        hidden = [m.get('content') for m in state.get('messages', []) if m.get('role') == 'assistant' and m.get('tool_calls') and m.get('content')]
        report.update(answer=answer, api_calls=state['api_calls'], tools=tools,
            checks={'one_api': state['api_calls'] == 1, 'zero_tools': not tools,
                    'zero_searches': not any('search' in str(t.get('tool', '')).lower() for t in tools),
                    'answered': result.get('status') == 'reported' and bool(answer.strip()),
                    'answer_is_public': answer in visible,
                    'chemical_state_unchanged': all(state.get(k) == before.get(k) for k in chem_keys),
                    'tool_call_content_not_public': all(c not in visible for c in hidden),
                    'all_recorded_sources_unchanged_during_case': hashes() == snapshot})
        report['status'] = 'passed' if all(report['checks'].values()) else 'failed'
    except Exception as exc:
        report['error'] = str(exc)
    report['finished_unix'] = time.time()
    write(folder / 'report.json', report)
    print(json.dumps({'report': str(folder / 'report.json'), **report}, ensure_ascii=True))
    return 0 if report['status'] == 'passed' else 1

if __name__ == '__main__':
    raise SystemExit(main())
