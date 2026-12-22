"""No network, secrets, model or computation. Run actual session transitions in temporary directories."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ('mechanism', 'mechanism_agent', 'workbench', 'scripts')]
from pagent_engine import rule_intake
from polymer_mechanism_agent import evidence, expert_notes, session, step_facts
from polymer_mechanism_agent.pool_step import check_written_step, rules_for_verification
from polymer_pathway_ui import research_library as ui
import local_evidence


START = ('define_structure', dict(name='PEO', endpoint=None, mapped_smiles='[*]CCOCCOCCO[*]', repeat_units=[],
                                  assumptions=['Inert atmosphere.']))
CHECK = ('check_steps', dict(rule_id='primitive.homolysis_recombination', atom_roles=dict(a=3, b=4)))
DECIDE = ('commit_step', dict(reason='Two radical fragments.'))
CONFIRM = ('confirm_path', {})


def quoted_target(target, source):
    """Scripted fixtures use the complete question. They do not test intent parsing."""
    return {field: source if field == 'same' else [
        {'quote': source, ('smiles' if field in ('free', 'present') else 'pattern'): value} for value in items]
        for field, items in target.items()} if target is not None else {'open': dict(quote=source, reason='No fixture target.')}


def snapshot(messages):
    text = messages[-1]['content']
    return json.loads(text[text.index('{'):])


def simulate(root, operations, *, raw_targets=False, question='Test', **options):
    """Complete one turn using only scripted tool calls and a final text response."""
    calls, seq = [], iter(operations)
    def invoke(client, config, messages, tools):
        calls.append(messages)
        op = next(seq, None)
        if op is None:
            return {'role': 'assistant', 'content': 'Done.'}, {}
        name, args = op
        if name == 'define_structure' and 'endpoint' in args and not raw_targets:
            args = dict(args, endpoint=quoted_target(args['endpoint'], question))
        if name == 'commit_step' and 'check_id' not in args:
            args = dict(args, check_id=snapshot(messages)['check_id'] or 'absent')
        if name == 'confirm_path' and 'path_id' not in args:
            args = dict(args, path_id=snapshot(messages)['path']['path_id'] or 'absent')
        call = dict(id=root.name + str(len(calls)), type='function',
                    function=dict(name=name, arguments=json.dumps(args)))
        return dict(role='assistant', content='', tool_calls=[call]), {}

    settings = dict(base_url='https://offline.invalid', api_format='chat')
    with patch('openai.OpenAI'), patch('polymer_mechanism_agent.connection.api_settings',
                                      return_value=(settings, 'offline')), \
            patch('polymer_mechanism_agent.provider.invoke', side_effect=invoke):
        result = session.ask(question, root, language='en', origin='research',
                             stop_requested=lambda: len(calls) > len(operations) + 1, **options)
    return result, json.loads((root / 'session.json').read_text(encoding='utf-8')), calls


class SessionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, dict(POLYMER_UI_DATA=tmp.name, PAGENT_EVIDENCE='on',
                                           POLYMER_MECHANISM_CONNECTION=str(self.root / 'offline.json')))
        env.start()
        self.addCleanup(env.stop)

    def test_single_path_and_small_receipts(self):
        with patch.object(rule_intake, 'standard_document', side_effect=AssertionError('editor loaded')), \
                patch.object(step_facts, 'step_facts', wraps=step_facts.step_facts) as facts:
            result, state, calls = simulate(self.root / 'ok', [
                START, CHECK, DECIDE, CONFIRM, ('inspect', {'what': 'receipt'})])
        self.assertEqual(result['status'], 'reported', result)
        self.assertEqual(facts.call_count, 1)
        self.assertTrue(session.mechanism_confirmed(state))
        self.assertNotIn('pending_step', state)
        self.assertIn('pool', state['journal']['ok3']['result'])
        last = json.loads(calls[-1][-2]['content'])['result']['receipts']
        self.assertTrue(last)
        self.assertFalse(any('pool' in r['result'] for r in last))
        with self.assertRaises(ValueError):
            session._resolve_call(state, 'search_paths', {})

    def test_no_alternative_rule_in_real_failure(self):
        _, _, calls = simulate(self.root / 'advice', [
            (START[0], dict(START[1], mapped_smiles='[CH3].CO', repeat_units=None)),
            ('check_steps', dict(rule_id='primitive.polar_3center_relay', atom_roles=dict(a=1, b=2, c=3)))])
        receipt = json.loads(calls[-1][-2]['content'])
        self.assertFalse(receipt['ok'])
        self.assertIn('radical', receipt['problems'][0]['message'])
        self.assertNotIn('primitive.radical_3center_relay', json.dumps(receipt))

    def test_finish_requires_current_confirmation_for_research_only(self):
        for i, actions in enumerate(([START, CHECK], [START, CHECK, DECIDE],
                                    [START, CHECK, ('report_infeasible', dict(reason='Test'))],
                                    [START, CHECK, DECIDE, ('confirm_path', dict(path_id='stale'))],
                                    [START, CHECK, DECIDE, ('summarize_step', dict(action='confirm'))])):
            result, state, _ = simulate(self.root / str(i), actions)
            self.assertEqual(result['status'], 'needs_attention', result)
            self.assertFalse(state.get('exploration_handed_back'))
        self.assertEqual(simulate(self.root / 'plain', [])[0]['status'], 'reported')
        self.assertEqual(simulate(self.root / 'stop', [('report_infeasible', dict(reason='Test'))])[0]
                         ['status'], 'not_achievable')

    def test_energy_transfer_changes_the_oxygen_term(self):
        start = ('define_structure', dict(START[1], mapped_smiles='[CH2][CH2].O=O', repeat_units=None,
                                         endpoint=dict(formed=['C=C'])))
        energy = ('check_steps', dict(rule_id='primitive.energy_transfer',
                                      atom_roles=dict(d1=1, d2=2, a1=3, a2=4)))
        result, state, _ = simulate(self.root / 'energy', [start, energy, DECIDE, CONFIRM], custom_rules=[])
        self.assertTrue(result['endpoint_verified'])
        donor, oxygen = state['material_pool']['molecules']
        self.assertEqual(oxygen['electronic_state'], 'a1Delta_g')
        self.assertEqual([a['unpaired_electrons'] for a in donor['atoms'] + oxygen['atoms']], [0] * 4)

    def test_enabled_template_matches_only_its_mapped_atoms(self):
        template = dict(id='user.split', reactant_smarts=['[C:1]-[O:2]'],
                        bond_edits=[dict(labels=[1, 2], before=1, after=0)],
                        atom_edits=[dict(label=i, field='radicals', before=0, after=1) for i in (1, 2)])
        check = lambda a, b: ('check_steps', dict(rule_id='user.split', atom_roles={'1': a, '2': b}))
        result, state, _ = simulate(self.root / 'custom', [START, check(1, 2), check(2, 3), DECIDE, CONFIRM],
                                     custom_rules=[template])
        self.assertEqual(state['journal']['custom2']['result']['status'], 'rejected')
        self.assertTrue(result['mechanism_confirmed'])
        self.assertEqual([m['atoms'][0]['number'] for m in state['material_pool']['molecules']], [1, 3])

    def test_rejections_do_not_bypass_turn_limit(self):
        bad = ('check_steps', dict(CHECK[1], atom_roles=dict(a=3, b=98765)))
        result, state, calls = simulate(self.root / 'bounded', [START] + [bad] * 5, max_calls=4)
        self.assertEqual((result['status'], len(calls), state['api_calls']), ('needs_attention', 4, 4))
        self.assertEqual(state['journal']['bounded4']['result']['reason_code'], 'atom_not_in_pool')

    def test_frozen_empty_settings_and_bad_file(self):
        path = expert_notes.notes_file()
        path.write_text('{"enabled":false}', encoding='utf-8')
        _, state, _ = simulate(self.root / 'pin', [], custom_rules=[])
        self.assertIsNone(state['expert_notes'])
        path.write_text(expert_notes.DEFAULT.read_text(encoding='utf-8'), encoding='utf-8')
        with patch.object(rule_intake, 'enabled_engine_rules', return_value=[{'id':'user.other'}]):
            _, again, _ = simulate(self.root / 'pin', [])
            self.assertEqual(rules_for_verification(again), [])
            self.assertIsNone(again['expert_notes'])
        path.write_text('{', encoding='utf-8')
        with self.assertRaises(ValueError):
            expert_notes.snapshot()

    def test_historical_bridges_are_observations(self):
        for item in json.loads((ROOT / 'test/fixtures/bridges.json').read_text(encoding='utf8')):
            args = item.pop('proposal')
            result = check_written_step(item, args)
            self.assertEqual(result['status'], 'accepted')
            self.assertIn('bridged', str(result['step_facts']))

    def test_one_job_preserves_each_question(self):
        base = dict(action='compute', smiles='C=O')
        first = evidence.handle(dict(base, template='A', question='First'))
        second = evidence.handle(dict(base, template='B', question='Second'))
        self.assertEqual(first['id'], second['id'])
        self.assertEqual(len(ui.records()), 1)
        for key, question in [('A', 'First'), ('B', 'Second')]:
            rows = evidence.handle(dict(action='read', template=key))['records']
            self.assertEqual([r['request']['question'] for r in rows], [question])
        self.assertEqual(len(ui.record(first['id'])['requests']), 2)


    def test_interruption_recovery_respects_live_processes(self):
        from fastapi import HTTPException
        import psutil
        first = evidence.handle(dict(action='compute', template='A', question='q1', smiles='C=O'))
        second = evidence.handle(dict(action='compute', template='B', question='q2', smiles='CC=O'))
        self.assertEqual(local_evidence.claim(1)['id'], first['id'])
        self.assertIsNone(local_evidence.claim(900000))
        with self.assertRaises(HTTPException):
            ui.retry(first['id'])
        def owner(data):
            with evidence.inbox() as db:
                db.execute('UPDATE evidence SET result=? WHERE id=?',
                           (json.dumps({'owners':data}), first['id']))
        expired = (os.getpid(), 0)
        owner([expired, (os.getpid(), psutil.Process().create_time())])
        self.assertIsNone(local_evidence.claim(900001))
        owner([expired])
        self.assertEqual(local_evidence.claim(900002)['id'], second['id'])
        self.assertEqual(ui.record(first['id'])['state'], 'failed')
        self.assertEqual(ui.retry(first['id'])['state'], 'queued')

    def test_supply_audit_only_lists_retained_additions(self):
        supplement = ('supplement_pool', {'kind':'another_allowed_molecule','mapped_smiles':'O=O'})
        _, state, _ = simulate(self.root / 'supply', [START, CHECK, DECIDE, supplement])
        self.assertEqual(ui.session_info(state)['supplies'], [dict(step=2, smiles='O=O')])
        session.execute(self.root, state, 'withdraw_steps', {'k':1}, 'undo')
        self.assertEqual(ui.session_info(state)['supplies'], [])


    def test_withdraw_provisional_step_never_commits(self):
        result, state, _ = simulate(self.root / 'cancel', [
            START, CHECK, ('withdraw_steps', dict(k=1)), ('report_infeasible', dict(reason='Test'))])
        self.assertEqual(result['status'], 'not_achievable')
        self.assertNotIn('pending_step', state)
        self.assertFalse(session.mechanism_confirmed(state))
        self.assertFalse(state.get('exploration_log'))
        self.assertEqual(state['n'], 1)
        self.assertEqual(state['journal']['cancel1']['result']['pool'], state['journal']['cancel3']['result']['pool'])
        self.assertIn('withdrawn', state['journal']['cancel2'])

    def test_editor_and_ordinary_chat_are_separate(self):
        tools = session.tool_definitions(dict(rule_intake=True))
        self.assertNotIn('check_steps', [t['function']['name'] for t in tools])
        prompt = session.provider_messages(dict(messages=[], rule_intake=True))[0]['content']
        self.assertNotIn('check_steps', prompt)
        self.assertIn('propose_added_rule', prompt)
        result, state, _ = simulate(self.root / 'plain', [])
        self.assertFalse(result['mechanism_confirmed'])
        with self.assertRaises(ValueError):
            session._resolve_call(state, 'propose_added_rule', {})

    def test_commit_requires_a_basis_for_the_whole_step(self):
        _, state, _ = simulate(self.root / 'basis', [START, CHECK])
        pending = state['pending_step']['call_id']
        tools = {t['function']['name']: t['function'] for t in session.tool_definitions(state)}
        self.assertNotIn('decide_rearrangement', tools)
        params = tools['commit_step']['parameters']
        self.assertEqual(set(params['required']), {'check_id', 'reason'})
        self.assertEqual(set(params['properties']), {'check_id', 'reason', 'electron_rearrangement'})
        for bad in ({}, {'reason': '  '}, {'reason': 'ok', 'decision': 'none_needed'}):
            with self.assertRaises(ValueError):
                session._resolve_call(state, 'commit_step', dict(check_id=pending, **bad))
        self.assertEqual(state['pending_step']['call_id'], pending)
        self.assertFalse(state['exploration_log'])

    def test_failed_optional_edit_preserves_proposal_for_plain_commit(self):
        bad = ('commit_step', dict(reason='Test an edit outside the affected atoms.',
                                   electron_rearrangement=dict(atoms=[dict(atom=999, formal_charge=1)])))
        keep = ('commit_step', dict(reason='  Homolysis gives the two unpaired chain ends.  '))
        _, state, _ = simulate(self.root / 'retry', [START, CHECK, bad, keep])
        before, failed, done = (state['journal'][f'retry{i}']['result'] for i in (2, 3, 4))
        self.assertTrue(failed['step_still_waiting'])
        self.assertEqual(failed['pool'], before['pool'])
        self.assertNotIn('commit_reason', failed)
        self.assertEqual(done['rule_checked_call_id'], 'retry2')
        self.assertEqual(done['commit_reason'], keep[1]['reason'].strip())
        self.assertNotIn('electron_rearrangement', done)
        self.assertNotIn('rearrangement_decision', done)
        self.assertNotIn('pending_step', state)
        self.assertEqual(state['n'], 2)
        step, = state['exploration_log']
        self.assertEqual(step['reason'], done['commit_reason'])

    def test_commit_must_follow_an_observed_product(self):
        result, state, _ = simulate(self.root / 'unpaired', [START, DECIDE])
        self.assertEqual(result['status'], 'needs_attention')
        self.assertEqual(state['n'], 1)
        self.assertFalse(state.get('exploration_log'))
