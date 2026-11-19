import unittest
import json
from unittest.mock import patch
from polymer_mechanism_agent.search_policy import search_limits
class SearchStopTests(unittest.TestCase):
 def test_count_mode_depth_optional(self):
  p=search_limits(path_count=3);self.assertEqual(p['stop_after_paths'],3);self.assertEqual(p['depth'],12)
 def test_timeout_disabled_is_none(self):self.assertIsNone(search_limits(timeout_enabled=False,timeout_seconds=None)['time_budget_seconds'])
 def test_default_timeout_is_unset(self):self.assertIsNone(search_limits()['time_budget_seconds'])
 def test_default_stop_is_one_path(self):
  p=search_limits();self.assertEqual(p['stop_after_paths'],1);self.assertIsNone(p['time_budget_seconds'])
 def test_fixed_depth_does_not_stop_at_requested_count(self):
  p=search_limits(mode='fixed_depth',depth=4,path_count=2);self.assertEqual(p['depth'],4);self.assertGreater(p['stop_after_paths'],p['max_paths'])
 def test_missing_required_limits(self):
  with self.assertRaises(ValueError):search_limits(mode='fixed_depth')
  with self.assertRaises(ValueError):search_limits(timeout_enabled=True,timeout_seconds=None)

class GoalBranchSelectorTests(unittest.TestCase):
 def test_ranking_uses_only_offered_candidates_and_research_goal(self):
  from polymer_mechanism_agent.goal_selector import make_branch_selector
  selector=make_branch_selector('研究所给材料在光氧下的路径',client=object(),config={'model':'configured'})
  candidates=[{'id':'real-id-a','species':['A']},{'id':'real-id-b','species':['B']}]
  tool={'role':'assistant','tool_calls':[{'function':{'name':'rank_branches','arguments':json.dumps({'ranked':[{'candidate':2,'reason':'matches target'}]})}}]}
  with patch('polymer_mechanism_agent.goal_selector.invoke',return_value=(tool,{'model':'configured'})) as model:
   self.assertEqual(selector({'target':{'smiles':'C'}},candidates),['real-id-b'])
  sent=json.loads(model.call_args.args[2][1]['content'])
  self.assertEqual(sent['research_request'],'研究所给材料在光氧下的路径')
  self.assertEqual([c['id'] for c in sent['candidates']],[1,2])
  self.assertEqual(selector.selections[0]['selected'][0]['reason'],'matches target')
  self.assertEqual(selector.calls,1)
 def test_unoffered_candidate_is_rejected(self):
  from polymer_mechanism_agent.goal_selector import make_branch_selector
  selector=make_branch_selector(client=object(),config={'model':'configured'})
  tool={'role':'assistant','tool_calls':[{'function':{'name':'rank_branches','arguments':'{"ranked":[{"candidate":9,"reason":"x"}]}'}}]}
  with patch('polymer_mechanism_agent.goal_selector.invoke',return_value=(tool,{})):
   with self.assertRaisesRegex(ValueError,'outside'):selector({},[{'id':'offered'}])
 def test_selector_loads_credentials_only_when_called(self):
  from polymer_mechanism_agent.goal_selector import make_branch_selector
  with patch('polymer_mechanism_agent.goal_selector.api_settings',side_effect=RuntimeError('no key')) as settings:
   selector=make_branch_selector()
   self.assertEqual(selector({},[]),[])
   settings.assert_not_called()
   with self.assertRaisesRegex(RuntimeError,'no key'):selector({},[{'id':'one'}])
 def test_internal_model_events_do_not_leak_to_conversation(self):
  from polymer_mechanism_agent.goal_selector import make_branch_selector
  from polymer_mechanism_agent.provider import progress_sink,stop_check
  selector=make_branch_selector(client=object(),config={'model':'configured'},language='en')
  receiver=lambda event:None
  should_stop=lambda:False
  def model(client,config,messages,tools):
   self.assertIsNone(progress_sink.get());self.assertIs(stop_check.get(),should_stop)
   self.assertIn('Use English',messages[0]['content'])
   return {'role':'assistant','tool_calls':[{'function':{'name':'rank_branches','arguments':'{"ranked":[{"candidate":1,"reason":"target"}]}'}}]},{}
  sink=progress_sink.set(receiver);stop=stop_check.set(should_stop)
  try:
   with patch('polymer_mechanism_agent.goal_selector.invoke',side_effect=model):
    self.assertEqual(selector({},[{'id':'only'}]),['only'])
   self.assertIs(progress_sink.get(),receiver)
  finally:
   progress_sink.reset(sink);stop_check.reset(stop)
if __name__=='__main__':unittest.main()
