import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from polymer_mechanism_agent.session import ask,tool_definitions,execute
from polymer_mechanism_agent.store import read
class Scope(unittest.TestCase):
 def test_semantic_gate(self):
  self.assertEqual(tool_definitions({'interpretation_needed':True}),tool_definitions({'interpretation_needed':False}))
 def test_build_task_ignores_a_stray_clarification_field(self):
  from jsonschema import validate
  from polymer_mechanism_agent.session import accepted_arguments
  spec=next(t['function'] for t in tool_definitions({}) if t['function']['name']=='build_search_task')
  raw={'material':None,'target_smiles':'C=C','thermal':True,'photons':0,'reactants':[],'research_scope':'other','clarification':'which end?'}
  cleaned=accepted_arguments('build_search_task', raw)
  validate(cleaned, spec['parameters'])
  self.assertNotIn('clarification', cleaned)
  self.assertEqual(raw['clarification'], 'which end?')
 def test_generation_tools_only(self):
  names={x['function']['name'] for x in tool_definitions({})}
  self.assertEqual(names,{'catalog','define_material','define_explicit_context','resolve_drawn_structure','propose_drawing_edit','use_drawn_structure','confirm_material','confirm_task','build_search_task','verify_step','submit_mechanism','search_gap','search_paths','continue_search','inspect_structure','inspect_current_mixture','inspect_tool_receipt','inspect_paths','review_paths','request_user_decision','report_infeasible','draw_chemistry','select_intermediate','propose_added_rule'})
 def test_question_blocks_side_effects(self):
  with self.assertRaisesRegex(ValueError,'Waiting'):execute('.',{'question':{'question':'请补充'}},'search_paths',{},'x')
 def test_model_question_waits_in_one_request_without_search(self):
  arguments={'question':'What process and product would you like to study?','options':[],
             'reason':'Research details missing','proposed_changes':{}}
  message={'role':'assistant','content':'','tool_calls':[{'id':'clarification','type':'function',
           'function':{'name':'request_user_decision','arguments':json.dumps(arguments)}}]}
  config={'api_format':'chat','base_url':'https://api.deepseek.com'}
  with tempfile.TemporaryDirectory() as temporary:
   with (patch('polymer_mechanism_agent.connection.api_settings',return_value=(config,'test-key')),
         patch('openai.OpenAI'),patch('polymer_mechanism_agent.provider.invoke',return_value=(message,{})) as invoke):
    result=ask('I want to study a polymer.',Path(temporary),language='en')
   state=read(Path(temporary)/'session.json')
   self.assertEqual(result['status'],'waiting_user');self.assertEqual(result['question']['question'],arguments['question'])
   self.assertEqual(state['api_calls'],1);invoke.assert_called_once()
   self.assertNotIn('job_path',state);self.assertNotIn('result_path',state)
 def test_model_calls_do_not_time_out_while_reading(self):
  from polymer_mechanism_agent.provider import model_client_kwargs
  options=model_client_kwargs()
  self.assertIsNone(options['timeout'].read)
  self.assertEqual(options['timeout'].connect,5.0)
  self.assertGreater(options['max_retries'],0)
if __name__=='__main__':unittest.main()
