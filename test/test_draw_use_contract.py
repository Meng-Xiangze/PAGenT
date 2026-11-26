import gzip
import hashlib
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from polymer_mechanism_agent import session
from polymer_mechanism_agent.store import digest, read, write


def drawing():
    def atom(identifier, element, x):
        return {'id': identifier, 'element': element, 'x': x, 'y': 120,
                'charge': 0, 'radical': 0, 'isotope': 0,
                'hydrogen_mode': 'auto', 'hydrogens': 0}
    return {'version': 'pagent-drawing-v1', 'name': '', 'mode': 'finite', 'notes': '',
            'atoms': [atom('a1', 'C', 100), atom('a2', 'C', 140), atom('a3', 'O', 180)],
            'bonds': [{'a': 'a1', 'b': 'a2', 'order': 1}, {'a': 'a2', 'b': 'a3', 'order': 1}],
            'connections': []}


def initial():
    doc = drawing()
    return {'schema': 'mechanism-generation-session-v1', 'api_calls': 0, 'journal': {},
            'messages': [], 'limits': {'max_api_calls': 6}, 'language': 'zh', 'question': None,
            'drawing_working_document': doc, 'drawing_assistance_document': doc}


def call(identifier, name, arguments):
    return {'role': 'assistant', 'content': '', 'tool_calls': [{'id': identifier, 'type': 'function',
            'function': {'name': name, 'arguments': json.dumps(arguments, ensure_ascii=False)}}]}


class DrawingUseContract(unittest.TestCase):
    def test_drawing_entry_reaches_model_and_updates_canvas_on_first_turn(self):
        from polymer_pathway_ui import server, worker

        for lang, text, label in (
            ('en', 'Ethene', 'This turn came from the Drawing Assistant'),
            ('zh', '乙烯', '本轮来自绘图助手'),
        ):
            with self.subTest(language=lang), tempfile.TemporaryDirectory() as tmp:
                def local_launch(root, action, request):
                    write(root / 'request.json', request)
                    worker.run(root, action)
                    return root

                blank = {**drawing(), 'atoms': [], 'bonds': []}
                proposal = call('edit', 'propose_drawing_edit', {
                    'kind': 'replace', 'mode': 'finite', 'mapped_smiles': 'C=C',
                    'explanation': 'Ethene.'})
                reply = {'role': 'assistant', 'content': 'Plain answer.'}
                with (patch.object(server, 'DATA', Path(tmp)),
                      patch.object(server, 'launch', side_effect=local_launch),
                      patch('polymer_mechanism_agent.connection.api_settings', return_value=(
                          {'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                      patch('openai.OpenAI'),
                      patch('polymer_mechanism_agent.provider.invoke', side_effect=[(proposal, {}), (reply, {})]) as invoke):
                    root = server.assist_structure({'text': text, 'language': lang, 'document': blank})
                    first_request = invoke.call_args.args[2]
                    self.assertIn(label, first_request[0]['content'])
                    self.assertEqual(first_request[1]['content'], text)
                    self.assertEqual(invoke.call_count, 1)
                    result = read(root / 'response.json')
                    self.assertEqual(result['status'], 'drawing_working')
                    self.assertEqual(len(result['document']['atoms']), 2)
                    self.assertEqual(result['document']['bonds'][0]['order'], 2)
                    self.assertEqual(read(root / 'session.json')['drawing_working_document'], result['document'])
                    server.message(root.name, {'text': 'What is ethene?', 'language': 'en'})
                    self.assertNotIn('This turn came from the Drawing Assistant', invoke.call_args.args[2][0]['content'])
                    self.assertEqual(read(root / 'response.json')['status'], 'reported')

    def test_drawing_turn_can_ask_for_missing_connectivity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root / 'session.json', initial())
            question = call('clarify', 'request_user_decision', {
                'question': 'Which curing agent links the epoxy groups?',
                'reason': 'The curing agent determines the network connectivity.',
                'proposed_changes': {},
                'options': [],
            })
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=(
                      {'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'),
                  patch('polymer_mechanism_agent.provider.invoke', return_value=(question, {})) as invoke):
                result = session.ask('Epoxy segment in resin network', root, language='en', origin='drawing')
            self.assertEqual(result['status'], 'waiting_user')
            self.assertIn('missing fact would change the connectivity', invoke.call_args.args[2][0]['content'])
            self.assertEqual(read(root / 'session.json')['drawing_working_document'], drawing())
            invoke.assert_called_once()

    def test_research_after_confirming_canvas_defers_a_redraw_and_uses_saved_graph(self):
        from polymer_mechanism_agent.drawing import save_drawing, stage_assistance

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = initial()
            confirmed = drawing()
            save_drawing(state, confirmed)
            session.confirm_material(state, state['material_draft']['structure_sha256'], source='drawing_use_button')
            saved = state['drawing_document']
            later_sketch = drawing()
            later_sketch['atoms'][2]['element'] = 'N'
            stage_assistance(state, later_sketch)
            write(root / 'session.json', state)
            redraw = call('redraw', 'propose_drawing_edit', {
                'kind': 'replace', 'mode': 'finite', 'mapped_smiles': 'CCO', 'explanation': 'Redraw.'})
            task = call('build', 'build_search_task', {
                'material': 'CURRENT', 'target_smiles': 'O=C=O',
                'research_scope': 'aging_mechanism', 'target_quote': 'CO2', 'user_target_affirmed': True,
                'thermal': True, 'photons': 24, 'min_photons': 1,
                'reactants': [{'smiles': 'O=O', 'count': 2, 'role': 'oxidant', 'oxygen_term': 'X3Sigma_g-'}]})
            answer = {'role': 'assistant', 'content': '任务已准备。'}
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=(
                      {'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'),
                  patch('polymer_mechanism_agent.provider.invoke', side_effect=[(redraw, {}), (task, {}), (answer, {})]) as invoke):
                session.ask('Find one photo-oxidative pathway to CO2.', root, language='zh')
            state = read(root / 'session.json')
            prompt = invoke.call_args_list[0].args[2][0]['content']
            self.assertIn('采用已确认版本', prompt)
            self.assertIn('当前使用中文', prompt)
            self.assertEqual(state['journal']['redraw']['result']['reason'], 'confirmed_canvas_edit_not_requested')
            self.assertEqual(state['journal']['build']['result']['structure_source'], 'current_drawing')
            self.assertEqual(state['search_structure']['drawing_document'], saved)
            self.assertEqual(state['drawing_working_document'], later_sketch)
            self.assertNotIn('drawing_edit_history', state)

    def test_confirmed_canvas_can_still_be_edited_on_current_explicit_request(self):
        from polymer_mechanism_agent.drawing import save_drawing

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = initial()
            save_drawing(state, drawing())
            session.confirm_material(state, state['material_draft']['structure_sha256'], source='drawing_use_button')
            write(root / 'session.json', state)
            text = '请把画布改成乙烯。'
            edit = call('edit', 'propose_drawing_edit', {
                'kind': 'replace', 'mode': 'finite', 'mapped_smiles': 'C=C',
                'explanation': '乙烯', 'edit_request_quote': text, 'edit_requested': True})
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=(
                      {'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'),
                  patch('polymer_mechanism_agent.provider.invoke', return_value=(edit, {})) as invoke):
                result = session.ask(text, root, language='zh')
            self.assertEqual(result['status'], 'drawing_working')
            self.assertEqual(result['document']['bonds'][0]['order'], 2)
            invoke.assert_called_once()

    def test_natural_save_only_finishes_after_one_model_request(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); state = initial(); write(root / 'session.json', state)
            message = call('save', 'use_drawn_structure', {'reference': digest(drawing()), 'after_save': 'finish'})
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'), patch('polymer_mechanism_agent.provider.invoke', return_value=(message, {})) as invoke):
                result = session.ask('保存当前结构。', root)
            saved = read(root / 'session.json')
            self.assertEqual(result['status'], 'structure_confirmed'); invoke.assert_called_once()
            self.assertNotIn('job_path', saved); self.assertNotIn('result_path', saved)
            self.assertEqual(result['receipt']['after_save'], 'finish')

    def test_save_then_prepare_continues_to_task_without_search(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); state = initial(); write(root / 'session.json', state)
            save = call('save', 'use_drawn_structure', {'reference': digest(drawing()), 'after_save': 'prepare'})
            build = call('build', 'build_search_task', {'material': 'CURRENT', 'target_smiles': 'O=C=O', 'research_scope': 'other',
                'thermal': True, 'photons': 0, 'reactants': [{'smiles': 'O=O', 'count': 2,
                'role': 'oxidant', 'oxygen_term': 'a1Delta_g'}]})
            final = {'role': 'assistant', 'content': '任务已准备。'}
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'), patch('polymer_mechanism_agent.provider.invoke', side_effect=[(save, {}), (build, {}), (final, {})]) as invoke):
                result = session.ask('用当前结构只准备生成二氧化碳的任务，提供两个单线态氧。', root)
            saved = read(root / 'session.json'); job = read(saved['job_path'])
            self.assertEqual(result['status'], 'reported'); self.assertEqual(invoke.call_count, 3)
            self.assertNotIn('result_path', saved)
            self.assertEqual(saved['journal']['save']['result']['after_save'], 'prepare')
            self.assertIn('继续准备',saved['journal']['save']['result']['next_action'])
            self.assertTrue(any(x.get('oxygen_term') == 'a1Delta_g' and x['count'] == 2 for x in job['reactants']))
            self.assertFalse(any(x.get('tool') == 'search_paths' for x in saved['journal'].values()))

    def test_pending_historical_boolean_confirmation_replays_without_model(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); state = initial(); text = '使用当前结构。'
            old = call('old-save', 'use_drawn_structure', {'reference': digest(drawing()),
                       'authorization_quote': text, 'continue_research': False})
            state.update(status='paused', last_user_text=text,
                         messages=[{'role': 'user', 'content': text}, old])
            write(root / 'session.json', state)
            with (patch('polymer_mechanism_agent.connection.api_settings', return_value=({'api_format': 'chat', 'base_url': 'http://unused'}, 'test')),
                  patch('openai.OpenAI'), patch('polymer_mechanism_agent.provider.invoke') as invoke):
                result = session.ask('', root)
            saved = read(root / 'session.json')
            self.assertEqual(result['status'], 'structure_confirmed'); invoke.assert_not_called()
            self.assertEqual(saved['journal']['old-save']['result']['after_save'], 'finish')
            self.assertFalse(saved['journal']['old-save']['result']['continue_research'])
            self.assertNotIn('job_path', saved)

    def test_committed_historical_receipt_is_reused_without_model_or_resave(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); state = initial(); text = '使用当前结构。'
            state['last_user_text']=text
            arguments={'reference':digest(drawing()),'authorization_quote':text,'continue_research':False}
            receipt=session.execute(root,state,'use_drawn_structure',arguments,'old-save')
            receipt.pop('after_save')  # Receipt written by the earlier version.
            actions=len(state['action_records']);old=call('old-save','use_drawn_structure',arguments)
            state.update(status='paused',turn_started=time.time()-1,
                         messages=[{'role':'user','content':text},old],
                         journal={'old-save':{'status':'complete','tool':'use_drawn_structure',
                                              'result':receipt,'completed_at':time.time()}})
            write(root/'session.json',state)
            with (patch('polymer_mechanism_agent.connection.api_settings',return_value=({'api_format':'chat','base_url':'http://unused'},'test')),
                  patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke') as invoke):
                result=session.ask('',root)
            saved=read(root/'session.json')
            self.assertEqual(result['status'],'structure_confirmed');invoke.assert_not_called()
            self.assertEqual(len(saved['action_records']),actions)
            self.assertEqual(sum(m.get('tool_call_id')=='old-save' for m in saved['messages']),1)

    def test_saved_result_keeps_its_research_structure_after_new_canvas(self):
        fixture=session.root_kernel()/'reports/agent_release_20261117/publication/pmma_dark_mma.result.json.gz'
        with gzip.open(fixture,'rt',encoding='utf-8') as stream: data=json.load(stream)
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);state=initial();job_path=root/'job.json';result_path=root/'result.json'
            write(job_path,data['job']);write(result_path,data)
            original=hashlib.sha256(result_path.read_bytes()).hexdigest()
            api=session.load_kernel();verification=api.verify_result(data)
            self.assertEqual(verification['status'],'passed')
            state.update(last_user_text='保存当前图。',job_path=str(job_path),result_path=str(result_path),
                         intent={'material':'PMMA','path_count':1},
                         inspection={'result_sha256':digest(data),'verified_at':time.time(),'verification':verification})
            session.execute(root,state,'use_drawn_structure',{'reference':digest(drawing()),'after_save':'finish'},'save')
            snapshot=session.model_state(state)
            self.assertEqual(snapshot['已用于研究的结构']['mapped_smiles'],data['job']['polymer_definition']['repeat_smiles'])
            self.assertNotEqual(snapshot['当前可见画布']['mapped_smiles'],snapshot['已用于研究的结构']['mapped_smiles'])
            inspected=session.execute(root,state,'inspect_structure',{'focus':'summary','atom_ids':[]},'inspect')
            self.assertEqual(inspected['facts']['canonical_smiles'],'CCO')
            self.assertEqual(state['result_path'],str(result_path))
            self.assertEqual(hashlib.sha256(result_path.read_bytes()).hexdigest(),original)
            self.assertEqual(api.verify_result(read(result_path))['status'],'passed')

    def test_new_save_preserves_existing_research_and_proceed_instruction(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); state = initial()
            old_job=root/'old-job.json';old_result=root/'old-result.json'
            write(old_job,{'existing':'job'});write(old_result,{'existing':'result'})
            state.update(last_user_text='使用当前图继续研究。',job_path=str(old_job),
                         result_path=str(old_result),search_summary={'path_count':1},
                         task_history=[{'result_path':'older'}])
            receipt=session.execute(root,state,'use_drawn_structure',
                                    {'reference':digest(drawing()),'after_save':'proceed'},'save')
            self.assertEqual(receipt['after_save'],'proceed');self.assertTrue(receipt['continue_research'])
            self.assertIn('继续执行',receipt['next_action'])
            self.assertEqual(state['job_path'],str(old_job));self.assertEqual(state['result_path'],str(old_result))
            self.assertEqual(state['task_history'],[{'result_path':'older'}])
            self.assertEqual(read(old_result),{'existing':'result'})


if __name__ == '__main__':
    unittest.main()
