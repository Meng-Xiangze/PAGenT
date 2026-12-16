"""Replay retained Flash paths, from structure definition through the final pool. Offline only."""
import argparse
from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / part) for part in ('mechanism', 'mechanism_agent', 'workbench')]
from polymer_mechanism_agent import facade, session
from disk_backend.src.material_pool import pool_on
from flash_targets import targets, missing

LIVE = ROOT / 'cases' / 'live-cases'
BASE = 'deepseek-v4.1-flash_low'


def questions():
    text = (LIVE / 'README.md').read_text(encoding='utf-8')
    pairs = re.findall(r'^#### (\d\d)\s*\n\n?(.+)$', text, re.M)
    result = {int(n): q.strip() for n, q in pairs}
    if len(pairs) != 89 or set(result) != set(range(1, 90)):
        raise ValueError('Expected one question for each number 01–89')
    return result


def require(test, reason):
    if not test:
        raise ValueError(reason)


def protocol(archive, prompt, folder, operations):
    """Drive the real session with a scripted provider. Never read credentials or contact a model."""
    if archive['status'] == 'reported':
        for key, item in archive['step_summaries'].items():
            operations.append(('summarize_step', dict(step=int(key), title=item['title'], summary=item['summary'])))
        operations.append(('summarize_step', {'action': 'confirm'}))
    sequence = iter(enumerate(operations))

    def respond(client, config, messages, tools):
        for m in messages:
            if m['role'] == 'tool':
                receipt = json.loads(m['content'])
                require(receipt['ok'] and 'next_action' not in receipt, 'unexpected tool feedback')
                require('pool' not in receipt['result'], 'duplicate pool')
        i, op = next(sequence, (None, None))
        if op is None:
            return {'role': 'assistant', 'content': archive['report']}, {}
        name, args = op
        if name == 'decide_rearrangement':
            require(receipt['result'].get('after'), 'missing provisional product')
            require('"Complete pool"' in messages[-1]['content'], 'missing pool in final snapshot')
        call = {'id': f'offline_{i}', 'type': 'function',
                'function': {'name': name, 'arguments': json.dumps(args)}}
        return {'role': 'assistant', 'content': '', 'tool_calls': [call]}, {}

    settings = {'api_format': 'chat', 'base_url': 'https://offline.invalid'}
    with patch('openai.OpenAI'), \
            patch('polymer_mechanism_agent.connection.api_settings', return_value=(settings, 'offline')), \
            patch('polymer_mechanism_agent.provider.invoke', side_effect=respond) as provider:
        result = session.ask(prompt, folder, language='en', custom_rules=[], origin='research',
                             stop_requested=lambda: provider.call_count > len(operations) + 1)
    require(result['status'] == archive['status'], result.get('error', result['status']))
    state = json.loads((folder / 'session.json').read_text(encoding='utf-8'))
    require(bool(result.get('mechanism_confirmed')) == (archive['status'] == 'reported'), 'path confirmation')
    require(state.get('material_pool') == archive.get('material_pool'), 'protocol final pool differs')
    require(bool(state.get('summaries_confirmed')) == bool(archive.get('summaries_confirmed')), 'summary state')
    require(provider.call_count == len(operations) + int(result['status'] == 'reported'), 'unexpected turns')


def replay(archive, folder, prompt=None):
    """Only the retained operations are inputs. Never reset to an archived intermediate."""
    journal = archive['journal']
    operations = []
    state = {'language': archive['language'], 'messages': [], 'journal': {}, 'enabled_added_rule_ids': []}

    def call(name, args, cid, expected='accepted'):
        if name != 'withdraw_steps':
            operations.append((name, args))
        internal, arguments, _ = facade.translate(state, name, args)
        result = session.execute(folder, state, internal, arguments, cid)
        require(result.get('status') == expected, f"{name} at {state.get('n')}: "
                f"{result.get('reason_code') or result.get('status')}")
        return result

    def restore(cid):
        entry = journal[cid]
        name = entry['model_tool']
        require(name in ('define_structure', 'supplement_pool', 'expand_chain'), 'unexpected operation')
        result = call(name, entry['arguments'], cid)
        require(result['pool'] == entry['result']['pool'], f'{name} pool differs')

    definitions = [k for k, v in journal.items() if v.get('model_tool') == 'define_structure'
                   and v['result'].get('status') == 'accepted']
    if definitions:
        restore(definitions[-1])
    count = 0
    for op in archive.get('exploration_log', []):
        cid = op['call_id']
        if op['kind'] != 'step':
            restore(cid)
            continue
        n = op['step']
        require(state['n'] == n and state['material_pool'] == op['pool_before'], f'input at step {n}')
        before = pool_on(state).complete()
        call('check_steps', {k: op[k] for k in ('rule_id', 'atom_roles')}, cid + '-check',
             'waiting_for_rearrangement_decision')
        require(pool_on(state).complete() == before and state['n'] == n, f'premature commit at {n}')
        args = {'decision': op['rearrangement_decision']}
        args.update({k: op[k] for k in ('reason', 'electron_rearrangement') if k in op})
        result = call('decide_rearrangement', args, cid)
        require('expert_notes_review' not in result and result.get('step_facts'), f'receipt at {n}')
        require(result['after'] == journal[cid]['result']['after'], f'product at {n}')
        require(state['n'] == n + 1 and not state.get('pending_step'), f'commit at {n}')
        committed = state
        state = deepcopy(state)
        call('withdraw_steps', {'k': n}, cid + '-undo')
        require(pool_on(state).complete() == before and state['n'] == n, f'withdraw at {n}')
        state = committed
        count += 1
    require(state.get('material_pool') == archive.get('material_pool'), 'final pool differs')
    if archive['status'] == 'not_achievable':
        refusals = [v for v in journal.values() if v.get('model_tool') == 'report_infeasible'
                    and v['result'].get('status') == 'not_achievable']
        require(refusals and refusals[-1]['arguments']['reason'].strip(), 'no reason')
        call('report_infeasible', refusals[-1]['arguments'], 'stop', 'not_achievable')
    else:
        require(archive['status'] == 'reported' and count and archive.get('summaries_confirmed')
                and archive.get('report'), 'incomplete report')
    if prompt:
        protocol(archive, prompt, folder, operations)
    return count


def run(directory, scratch, full=False):
    rows = []
    checks = targets()
    for n, prompt in sorted(questions().items()):
        row = {'case': n, 'expected': 'not_achievable' if checks[n].get('control') else 'reported'}
        try:
            path, = directory.glob(f'{n:02}-*/session.json')
            archive = json.loads(path.read_text(encoding='utf-8'))
            row['status'] = archive['status']
            row['status_matches'] = row['expected'] == row['status']
            row['same_question'] = prompt == archive['last_user_text'].strip()
            row['steps'] = replay(archive, scratch / str(n), prompt if full else None)
            row['replay'] = 'scripted_session' if full else 'engine'
            if row['status_matches'] and archive['status'] == 'reported':
                row['missing'] = missing(archive, checks[n])
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directories', type=Path, nargs='*', default=[LIVE / BASE, LIVE / (BASE + '_no-notes')])
    parser.add_argument('--out', type=Path, help='Save per-case diagnostics, without messages or credentials')
    parser.add_argument('--protocol', action='store_true', help='Also exercise session.ask with scripted calls')
    parser.add_argument('--strict', action='store_true', help='Also fail on status or endpoint mismatches')
    args = parser.parse_args()
    data = {}
    with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'POLYMER_UI_DATA': tmp}), \
            patch('polymer_mechanism_agent.provider.invoke', side_effect=AssertionError('offline')):
        for index, directory in enumerate(args.directories):
            rows = run(directory, Path(tmp) / str(index), args.protocol)
            if directory.name in data:
                parser.error('Use distinct archive directory names to keep reports separate')
            data[directory.name] = rows
            print('Endpoint probes for inspection', {r['case']: r['missing'] for r in rows if r.get('missing')})
            print(directory.name, 'offline', len(rows), 'steps', sum(r.get('steps', 0) for r in rows),
                  'statuses', dict(Counter(r.get('status') for r in rows)))
            for label in ('error', 'same_question', 'status_matches'):
                issues = [r for r in rows if (label in r if label == 'error' else r.get(label) is False)]
                print(label, [r['case'] for r in issues])
                if label == 'error':
                    for error, count in Counter(r['error'] for r in issues).most_common(8):
                        print(count, error)
    if args.out:
        args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return int(any('error' in r or not r.get('same_question') or
                   (args.strict and (not r['status_matches'] or r.get('missing')))
                   for rows in data.values() for r in rows))


if __name__ == '__main__':
    sys.exit(main())
