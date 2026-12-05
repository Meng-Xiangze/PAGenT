"""Offline journal receipt and native Responses projection regressions."""
import json
import unittest
from pathlib import Path

from polymer_mechanism_agent.session import provider_messages
from polymer_mechanism_agent.tool_feedback import feedback


def call(call_id, name):
    return {"id": call_id, "type": "function",
            "function": {"name": name, "arguments": "{}"}}


def native(call_id, name):
    # Responses item identity and pairing identity are deliberately different.
    return {"type": "function_call", "id": "fc_" + call_id,
            "call_id": call_id, "name": name, "arguments": "{}"}


class ToolFeedbackTests(unittest.TestCase):
    def test_receipt_distinguishes_validated_rejected_and_failed(self):
        def receipt(result):
            value = feedback({"tool": "build_search_task",
                              "status": "complete", "result": result}, "s7")
            self.assertEqual(value["schema"], "pagent.tool-receipt.v2")
            self.assertIn("outcome", value)
            return value

        accepted = receipt({"validated": True, "task_digest": "abc"})
        rejected = receipt({"validated": False, "message": "no H source"})
        failed = receipt({"error": "invalid arguments"})
        self.assertNotEqual(accepted["outcome"], rejected["outcome"])
        self.assertNotEqual(accepted["outcome"], failed["outcome"])
        self.assertIn("abc", json.dumps(accepted))

    def test_native_calls_are_filtered_by_call_id_with_paired_result(self):
        known = {"role": "assistant", "content": "", "created_at": 20,
                 "tool_calls": [call("keep", "catalog"),
                                call("retire", "interpret_request")],
                 "provider_output": [native("keep", "catalog"),
                                     native("retire", "interpret_request")]}
        previous = {"role": "assistant", "content": "", "created_at": 1,
                    "tool_calls": [call("old", "catalog")],
                    "provider_output": [native("old", "catalog")]}
        messages = [previous, {"role": "tool", "tool_call_id": "old",
                               "content": "{}"}, known,
                    {"role": "tool", "tool_call_id": "retire", "content": "{}"},
                    {"role": "tool", "tool_call_id": "keep", "content": "{}"}]
        state = {"messages": messages, "language": "en", "turn_started": 10,
                 "journal": {"keep": {"tool": "catalog", "status": "complete",
                                      "result": {"materials": []}}}}
        projected = provider_messages(state)
        assistant = [m for m in projected if m["role"] == "assistant"]
        self.assertEqual(len(assistant), 1)
        self.assertEqual([c["id"] for c in assistant[0]["tool_calls"]], ["keep"])
        self.assertEqual([v["call_id"] for v in assistant[0]["provider_output"]
                          if v["type"] == "function_call"], ["keep"])
        outputs = [m for m in projected if m["role"] == "tool"]
        self.assertEqual([m["tool_call_id"] for m in outputs], ["keep"])
        self.assertIn("pagent.tool-receipt.v2", outputs[0]["content"])
        self.assertEqual(len(known["provider_output"]), 2)

class ChemistryAndDispatchTests(unittest.TestCase):
    def test_one_schema_for_unrelated_structures(self):
        from rdkit import Chem
        from polymer_mechanism_agent.tool_feedback import molecule_facts, target_facts
        for smiles, count, formula in [('CC(=O)[O-]', 3, 'C2H3O2-'), ('[CH3]', 3, 'CH3'),
                                       ('C=C(F)F', 2, 'C2H2F2'), ('FC(F)=C(F)F', 0, 'C2F4')]:
            view = molecule_facts(Chem.MolFromSmiles(smiles))
            self.assertEqual(view['formula'], formula)
            self.assertEqual(sum(a['implicit_h'] + a['bracket_h'] for a in view['atoms']), count)
        options = Chem.SmilesParserParams()
        options.removeHs = False
        view = molecule_facts(Chem.MolFromSmiles('[H:7][C:8]', options))
        self.assertEqual(view['atoms'][1]['explicit_h_neighbors'], [1])
        self.assertEqual(view['atoms'][0]['map'], 7)
        fragment = molecule_facts(Chem.MolFromSmiles('[*:1]CC[*:2]'), scope='polymer_fragment')
        self.assertIsNone(fragment['formula'])
        self.assertEqual([a['map'] for a in fragment['atoms'] if a['attachment_port']], [1, 2])
        self.assertNotIn('atoms', target_facts({'scope': 'fragment', 'smarts': '[CH2]'}))

    def test_inventory_distinguishes_proven_missing_from_unseen(self):
        from polymer_mechanism_agent.session import target_element_problem
        def node(element):
            return {'attrs': {'element': element}}
        context = {'snapshot': {'nodes': [node('C'), node('F')],
                                'open_ports': [{'external_id': 'tail'}]}}
        facts = {}
        self.assertIsNone(target_element_problem({'contexts': [context]}, 'C=C(F)F', facts=facts))
        self.assertEqual(facts['element_inventory']['status'], 'unknown_outside_window')
        context['provider'] = {'content': {'kind': 'repeating_chain',
                              'templates': [{'graph': {'nodes': [node('C'), node('F')]}}]}}
        self.assertIn('no H source', target_element_problem({'contexts': [context]}, 'C=C(F)F', facts=facts))
        self.assertEqual(facts['target_structure']['formula'], 'C2H2F2')
        self.assertIsNone(target_element_problem({'contexts': [context]}, 'FC(F)=C(F)F'))
        context['provider'] = {'content': {'kind': 'static', 'blocks': [
            {'external_id': 'tail', 'graph': {'nodes': [node('Cl')]}}]}}
        self.assertIsNone(target_element_problem({'contexts': [context]},
                                                  {'smarts': '[Cl]', 'scope': 'fragment'}))

    def test_independent_calls_run_once_and_only_real_task_dependency_waits(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from polymer_mechanism_agent import connection, provider, session
        def request(cid, name, args):
            item = call(cid, name)
            item['function']['arguments'] = json.dumps(args)
            return item
        args = {'name': 'PTFE', 'mapped_smiles': '[*:1][C:3](F)(F)[C:4](F)(F)[*:2]', 'attach': None, 'assumptions': [],
                'targets': [{'mode': 'formed', 'smiles': 'FC(F)=C(F)F'}], 'photons': 0}
        batches = iter([
            [request('catalog', 'inspect', {'what': 'receipt', 'call_id': None, 'tool': None}), request('read', 'inspect', {'what': 'receipt', 'call_id': None, 'tool': None}),
             request('build', 'define_structure', args), request('early', 'search', {'scope': 'task'})],
            [request('step', 'check_steps', {'submit': False, 'start_from': 'start', 'steps': [{'products': ['FC(F)=C(F)F']}]})],
            [request('current', 'search', {'scope': 'task'})],
            []])
        ran, seen = [], {}
        def invoke(client, cfg, messages, tools):
            seen.update({m['tool_call_id']: json.loads(m['content']) for m in messages if m['role'] == 'tool'})
            calls = next(batches)
            return ({'role': 'assistant', 'tool_calls': calls} if calls else
                    {'role': 'assistant', 'content': 'done'}), {}
        def execute(root, state, name, args, cid):
            ran.append(cid)
            if name == 'define_structure':
                job = Path(root) / 'job.json'
                session.write(job, {'target': {'smiles': 'FC(F)=C(F)F'}, 'search': {'depth': 12}})
                state.update(task_digest='new', job_path=str(job))
                return {'status': 'structure_ready', 'validated': True, 'task_digest': 'new'}
            if name == 'verify_step':
                state['verified_signatures'] = ['mapped accepted step']
                return {'status': 'accepted', 'step_kind': 'chemical'}
            return {}
        with TemporaryDirectory() as tmp, patch.object(connection, 'api_settings', return_value=(
                {'base_url': 'https://example.test', 'api_format': 'chat'}, 'test-key')), patch('openai.OpenAI'), \
                patch.object(provider, 'invoke', side_effect=invoke), patch.object(session, 'execute', side_effect=execute):
            result = session.ask('Dry PTFE to tetrafluoroethylene', tmp)
        self.assertEqual(result.get('report'), 'done', result)
        self.assertEqual(ran, ['catalog', 'read', 'build', 'step', 'current'])
        self.assertEqual(seen['early']['outcome'], 'deferred')
        self.assertEqual(seen['current']['result']['task_used'], 'new')


    def test_valid_negative_step_receipts_do_not_trip_failure_guard(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from polymer_mechanism_agent import connection, provider, session
        args = {'submit': False, 'steps': [{'products': ['CC']}]}
        statuses = iter(['rejected', 'ambiguous', 'rejected'])
        seen = []
        batches = iter(range(3))
        def invoke(client, cfg, messages, tools):
            seen[:] = [json.loads(m['content'])['outcome'] for m in messages if m['role'] == 'tool']
            n = next(batches, None)
            if n is None:
                return {'role': 'assistant', 'content': 'handled'}, {}
            item = call('step'+str(n), 'check_steps')
            item['function']['arguments'] = json.dumps(args)
            return {'role': 'assistant', 'tool_calls': [item]}, {}
        def execute(root, state, name, args, cid):
            return {'status': next(statuses), 'reason': 'normal chemical feedback'}
        with TemporaryDirectory() as tmp, patch.object(connection, 'api_settings', return_value=(
                {'base_url': 'https://example.test', 'api_format': 'chat'}, 'test-key')), patch('openai.OpenAI'), \
                patch.object(provider, 'invoke', side_effect=invoke), patch.object(session, 'execute', side_effect=execute):
            result = session.ask('Check candidate steps', tmp)
        self.assertEqual(result.get('report'), 'handled', result)
        self.assertEqual(seen, ['rejected', 'ambiguous', 'rejected'])


if __name__ == "__main__":
    unittest.main()
