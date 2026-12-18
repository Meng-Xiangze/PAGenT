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
from rdkit import Chem
from disk_backend.src.material_pool import pool_on, _is_neutral_o2
from flash_targets import targets, repeat_inputs, quoted_target
from polymer_mechanism_agent.endpoints import assess, graph

LIVE = ROOT / 'cases' / 'live-cases'
BASE = 'deepseek-v4.1-flash_low'


def questions():
    source = ROOT / 'cases' / 'questions.jsonl'
    rows = [json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    if [row['id'] for row in rows] != [f'{n:02}' for n in range(1, 90)]:
        raise ValueError('Expected one question for each number 01–89')
    return {int(row['id']): row['question'] for row in rows}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def physical(view):
    # Compare all fields available in the legacy format. Chiral frames are checked
    # against the original SMILES and the full session replay, never the old pool.
    if not view:
        return view
    bare = deepcopy(view)
    bare.pop('repeat_units', None)
    for m in bare['molecules']:
        for atom in m['atoms']:
            atom.pop('tetrahedral', None)
        for site in m['open_sites']:
            site.pop('boundary', None)
            site.pop('stereo_slot', None)
    return bare


def archived(view):
    """Upgrade absent free-O2 terms on the reference side. Keep every assigned term exact."""
    if not view:
        return view
    out = deepcopy(view)
    for mol in out['molecules']:
        if _is_neutral_o2(mol):
            mol.setdefault('electronic_state', 'unknown')
    return out


def check_stereo(smiles, molecules):
    """Check all tetrahedral inputs independently of the stereo-blind archive."""
    for written, stored in zip(Chem.GetMolFrags(Chem.MolFromSmiles(smiles), asMols=True), molecules, strict=True):
        if not any(a.GetChiralTag() for a in written.GetAtoms()):
            continue
        for atom in written.GetAtoms():
            atom.SetAtomMapNum(0)
        require(Chem.MolToSmiles(written) == Chem.MolToSmiles(graph(stored)), 'input stereo mismatch')


def protocol(archive, prompt, folder, operations, verdict, expected_pool):
    """Drive the real session with a scripted provider. Never read credentials or contact a model."""
    unmet = verdict['missing'] or verdict['unresolved']
    if archive['status'] == 'reported':
        operations.append(('confirm_path', {}))
    sequence = iter(enumerate(operations))

    def respond(client, config, messages, tools):
        for m in messages:
            if m['role'] == 'tool':
                receipt = json.loads(m['content'])
                if unmet and receipt['result'].get('reason_code') in ('endpoint_not_met', 'endpoint_context_unknown'):
                    require(not receipt['ok'], 'endpoint rejection')
                    continue
                require(receipt['ok'] and 'next_action' not in receipt, 'unexpected tool feedback')
                require('pool' not in receipt['result'], 'duplicate pool')
        i, op = next(sequence, (None, None))
        if op is None:
            return {'role': 'assistant', 'content': archive['report']}, {}
        name, args = op
        if name == 'decide_rearrangement':
            args = dict(args, check_id=receipt['call_id'])
            require(receipt['result'].get('after'), 'missing provisional product')
            require('"Complete pool"' in messages[-1]['content'], 'missing pool in final snapshot')
        if name == 'confirm_path':
            snap = messages[-1]['content']
            path = json.loads(snap[snap.index('{'):])['path']
            require(len(path['steps']) == archive['n'] - 1, 'retained step count')
            require(all(step['summary'] for step in path['steps']), 'missing engine caption')
            args = dict(path_id=path['path_id'])
        call = {'id': f'offline_{i}', 'type': 'function',
                'function': {'name': name, 'arguments': json.dumps(args)}}
        return {'role': 'assistant', 'content': '', 'tool_calls': [call]}, {}

    settings = {'api_format': 'chat', 'base_url': 'https://offline.invalid'}
    with patch('openai.OpenAI'), \
            patch('polymer_mechanism_agent.connection.api_settings', return_value=(settings, 'offline')), \
            patch('polymer_mechanism_agent.provider.invoke', side_effect=respond) as provider:
        result = session.ask(prompt, folder, language='en', custom_rules=[], origin='research',
                             stop_requested=lambda: provider.call_count > len(operations) + 1)
    expected = 'needs_attention' if unmet else archive['status']
    require(result['status'] == expected, result.get('error', result['status']))
    state = json.loads((folder / 'session.json').read_text(encoding='utf-8'))
    require(bool(result.get('mechanism_confirmed')) == (expected == 'reported'), 'path confirmation')
    require(state.get('material_pool') == expected_pool, 'protocol final pool differs')
    if unmet:
        last = list(state['journal'].values())[-1]['result']
        require(all(last.get(k) == v for k, v in verdict.items()) and 'report' not in state,
                'unmet target released or wrong diagnosis')
    elif expected == 'reported':
        require(result['endpoint_verified'] is (True if state['endpoint'] else None), 'endpoint verdict')
        require(state['path_confirmation']['across_units'] == verdict['across_units'], 'boundary matches')
    require(provider.call_count == len(operations) + int(archive['status'] == 'reported'), 'unexpected turns')
    return expected


def replay(archive, folder, prompt=None, target=None, repeats=False):
    """Only the retained operations are inputs. Never reset to an archived intermediate."""
    journal = archive['journal']
    operations = []
    source = prompt or archive['last_user_text']
    state = {'language': archive['language'], 'messages': [], 'journal': {}, 'enabled_added_rule_ids': [],
             'last_user_text': source}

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
        args = entry['arguments']
        if name == 'define_structure':
            # Archived fixtures have no phrase spans. Use their complete question as
            # provenance; replay only tests the protocol and predefined graph goals.
            args = dict(args, endpoint=quoted_target(target, source),
                        repeat_units=[] if '*' in args.get('mapped_smiles', '') else None)
        if '*' in args.get('mapped_smiles', '') and 'repeat_units' not in args:
            args = dict(args, repeat_units=[])  # No declared periodicity in legacy calls.
        if repeats and (name == 'define_structure' or args.get('kind') == 'another_chain'):
            initial = entry['result']['pool']['molecules']
            units = repeat_inputs(initial if name == 'define_structure' else initial[-1:])
            if units:
                args = dict(args, repeat_units=units)
        result = call(name, args, cid)
        state['journal'][cid] = {'result': result}
        if name == 'define_structure' and '@' in args.get('mapped_smiles', ''):
            check_stereo(args['mapped_smiles'], result['pool']['molecules'])
        require(physical(result['pool']) == archived(entry['result']['pool']), f'{name} pool differs')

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
        require(state['n'] == n and physical(state['material_pool']) == archived(op['pool_before']), f'input at step {n}')
        before = pool_on(state).complete()
        call('check_steps', {k: op[k] for k in ('rule_id', 'atom_roles')}, cid + '-check',
             'waiting_for_rearrangement_decision')
        require(pool_on(state).complete() == before and state['n'] == n, f'premature commit at {n}')
        args = {'decision': op['rearrangement_decision']}
        args.update({k: op[k] for k in ('reason', 'electron_rearrangement') if k in op})
        args['check_id'] = cid + '-check'
        result = call('decide_rearrangement', args, cid)
        require('expert_notes_review' not in result and result.get('step_facts'), f'receipt at {n}')
        require(physical(result['after']) == archived(journal[cid]['result']['after']), f'product at {n}')
        require(state['n'] == n + 1 and not state.get('pending_step'), f'commit at {n}')
        committed = state
        state = deepcopy(state)
        call('withdraw_steps', {'k': n}, cid + '-undo')
        require(pool_on(state).complete() == before and state['n'] == n, f'withdraw at {n}')
        state = committed
        count += 1
    require(physical(state.get('material_pool')) == archived(archive.get('material_pool')), 'final pool differs')
    if archive['status'] == 'not_achievable':
        refusals = [v for v in journal.values() if v.get('model_tool') == 'report_infeasible'
                    and v['result'].get('status') == 'not_achievable']
        require(refusals and refusals[-1]['arguments']['reason'].strip(), 'no reason')
        call('report_infeasible', refusals[-1]['arguments'], 'stop', 'not_achievable')
    else:
        require(archive['status'] == 'reported' and count and archive.get('summaries_confirmed')
                and archive.get('report'), 'incomplete report')
    pool = state.get('material_pool')
    verdict = {'missing': [], 'unresolved': [], 'across_units': []}
    if target and archive['status'] == 'reported':
        verdict = assess(state, target)
    row = {'steps': count, 'units': len((pool or {}).get('repeat_units', [])), **verdict}
    if prompt:
        row['session_status'] = protocol(archive, prompt, folder, operations, verdict, pool)
    return row


def run(directory, scratch, full=False, repeats=False):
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
            target = {key: value for key, value in checks[n].items() if key not in ('control', 'cases')}
            row.update(replay(archive, scratch / str(n), prompt if full else None, target or None, repeats))
            row['replay'] = 'scripted_session' if full else 'engine'
        except Exception as exc:
            row['error'] = f'{type(exc).__name__}: {exc}'
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directories', type=Path, nargs='*', default=[LIVE / BASE, LIVE / (BASE + '_no-notes')])
    parser.add_argument('--out', type=Path, help='Save per-case diagnostics, without messages or credentials')
    parser.add_argument('--protocol', action='store_true', help='Also exercise session.ask with scripted calls')
    parser.add_argument('--with-repeats', action='store_true', help='Declare matching test repeat units at pool setup')
    parser.add_argument('--strict', action='store_true', help='Also fail on status or endpoint mismatches')
    args = parser.parse_args()
    data = {}
    with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'POLYMER_UI_DATA': tmp}), \
            patch('polymer_mechanism_agent.provider.invoke', side_effect=AssertionError('offline')):
        for index, directory in enumerate(args.directories):
            rows = run(directory, Path(tmp) / str(index), args.protocol, args.with_repeats)
            if directory.name in data:
                parser.error('Use distinct archive directory names to keep reports separate')
            data[directory.name] = rows
            for label in ('missing', 'unresolved', 'across_units'):
                print(label, {r['case']: r[label] for r in rows if r.get(label)})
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
                   (args.strict and (not r['status_matches'] or r.get('missing') or r.get('unresolved')))
                   for rows in data.values() for r in rows))


if __name__ == '__main__':
    sys.exit(main())
