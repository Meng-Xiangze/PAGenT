"""No live model/API calls: structure parsing, receipts and ask() ordering."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import connection, provider, session
from polymer_mechanism_agent.tool_feedback import feedback, structure_preview


def chemical(smiles):
    return {'material': 'PTFE', 'target_smiles': smiles, 'thermal': True,
            'photons': 0, 'reactants': []}


def call(cid, tool, args):
    return {'id': cid, 'type': 'function',
            'function': {'name': tool, 'arguments': json.dumps(args)}}


class ToolFeedback(unittest.TestCase):
    def test_tfe_and_wrong_target(self):
        for smiles, formula, expected in (
            ('C=C(F)F', 'C2H2F2', [2, 0]),
            ('FC(F)=C(F)F', 'C2F4', [0, 0]),
        ):
            row, = structure_preview('build_search_task', chemical(smiles))
            self.assertEqual(row['formula'], formula)
            self.assertEqual([a['implicit_h'] for a in row['atoms']
                              if a['element'] == 'C'], expected)

    def test_radical_explicit_hydrogen_ports_and_query(self):
        radical, atom_h = structure_preview('verify_step', {'products': ['[CH3]', '[H:7][C:8]']})
        atom, = radical['atoms']
        self.assertEqual((atom['bracket_h'], atom['implicit_h'], atom['radical_electrons']), (3, 0, 1))
        hydrogen, carbon = atom_h['atoms']
        self.assertEqual((hydrogen['map'], carbon['adjacent_h_indices']), (7, [1]))
        repeat, = structure_preview('define_material', {'repeat_smiles': '[*:1]CC[*:2]'})
        ports = [a for a in repeat['atoms'] if a['attachment_port']]
        self.assertEqual([(a['map'], a['implicit_h']) for a in ports], [(1, 0), (2, 0)])
        self.assertNotIn('formula', repeat)
        query, = structure_preview('build_search_task', {'target_smarts': '[CH2]' })
        self.assertEqual(query['hydrogen_policy'], 'query_no_hydrogens_inferred')
        self.assertNotIn('atoms', query)

    def test_read_old_receipt_without_changing_session(self):
        s = {'journal': {'old': {'status': 'complete', 'tool': 'build_search_task',
                                 'arguments': chemical('C=C(F)F'),
                                 'result': {'validated': False, 'message': 'no H source'}}}}
        before = json.dumps(s)
        row, = session.execute('.', s, 'inspect_tool_receipt', {'call_id': 'old'}, 'audit')['receipts']
        self.assertEqual(row['outcome'], 'rejected')
        self.assertEqual(row['preview_source'], 'reparsed_from_recorded_arguments')
        self.assertEqual(row['chemical_input'][0]['formula'], 'C2H2F2')
        self.assertEqual(json.dumps(s), before)
        self.assertEqual(feedback({'tool': 'catalog', 'result': {'error': 'bad schema'}}, 'x')['outcome'], 'error')

    def test_ask_model_receipts_precede_competing_actions(self):
        wrong, right = chemical('C=C(F)F'), chemical('FC(F)=C(F)F')
        batches = iter([
            [call('preview', 'build_search_task', wrong), call('blind', 'search_paths', {})],
            [call('wrong', 'build_search_task', wrong)],
            [call('stale', 'search_paths', {})],
            [call('correct_preview', 'build_search_task', right)],
            [call('correct', 'build_search_task', right)],
            [call('search', 'search_paths', {})],
            [call('bad_schema', 'catalog', {'unknown': 'field'})],
            [],
        ])
        inferences, executions = [], []
        def invoke(client, cfg, messages, tools):
            inferences.append({m['tool_call_id']: json.loads(m['content'].split('\n', 1)[1])
                               for m in messages if m['role'] == 'tool'})
            calls = next(batches)
            return ({'role': 'assistant', 'tool_calls': calls} if calls else
                    {'role': 'assistant', 'content': 'done'}), {}
        def execute(root, s, tool, args, cid):
            executions.append(cid)
            if tool == 'search_paths':return {'path_count': 0}
            if args == wrong:return {'validated': False, 'message': 'no H source'}
            return {'validated': True, 'task_digest': 'correct'}
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(connection, 'api_settings', return_value=({'base_url': 'https://example.test', 'api_format': 'chat'}, 'fake-key')), \
             patch('openai.OpenAI'), patch.object(provider, 'invoke', side_effect=invoke), \
             patch.object(session, 'execute', side_effect=execute):
            answer = session.ask('Dry PTFE to tetrafluoroethylene', tmp)
            self.assertEqual(answer.get('report'), 'done', (answer, executions, inferences))
            journal = json.loads((Path(tmp) / 'session.json').read_text())['journal']
        self.assertEqual(executions, ['wrong', 'correct', 'search'])
        receipts = inferences[-1]
        for cid, expected in {'preview':'preview_required', 'blind':'deferred', 'wrong':'rejected',
                              'stale':'deferred', 'correct':'returned', 'search':'returned',
                              'bad_schema':'error'}.items():
            self.assertEqual(receipts[cid]['tool_receipt']['call_id'], cid)
            self.assertEqual(receipts[cid]['tool_receipt']['outcome'], expected)
        self.assertNotIn('tool_receipt', journal['correct']['result'])
