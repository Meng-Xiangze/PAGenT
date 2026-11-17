import unittest
from polymer_mechanism_agent.session import tool_definitions,execute
class Scope(unittest.TestCase):
 def test_semantic_gate(self):
  self.assertEqual(tool_definitions({'interpretation_needed':True}),tool_definitions({'interpretation_needed':False}))
 def test_generation_tools_only(self):
  names={x['function']['name'] for x in tool_definitions({})}
  self.assertEqual(names,{'catalog','define_material','resolve_drawn_structure','propose_drawing_edit','use_drawn_structure','confirm_material','confirm_task','build_search_task','search_paths','continue_search','inspect_structure','inspect_paths','review_paths','request_user_decision'})
 def test_question_blocks_side_effects(self):
  with self.assertRaisesRegex(ValueError,'Waiting'):execute('.',{'question':{'question':'请补充'}},'search_paths',{},'x')
if __name__=='__main__':unittest.main()
