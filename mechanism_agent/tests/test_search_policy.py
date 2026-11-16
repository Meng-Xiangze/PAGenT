import unittest
from polymer_mechanism_agent.search_policy import search_limits
class SearchStopTests(unittest.TestCase):
 def test_count_mode_depth_optional(self):
  p=search_limits(path_count=3);self.assertEqual(p['stop_after_paths'],3);self.assertEqual(p['depth'],12)
 def test_timeout_disabled_is_none(self):self.assertIsNone(search_limits(timeout_enabled=False,timeout_seconds=None)['time_budget_seconds'])
 def test_existing_timeout_default_preserved(self):self.assertEqual(search_limits()['time_budget_seconds'],120)
 def test_fixed_depth_does_not_stop_at_requested_count(self):
  p=search_limits(mode='fixed_depth',depth=4,path_count=2);self.assertEqual(p['depth'],4);self.assertGreater(p['stop_after_paths'],p['max_paths'])
 def test_missing_required_limits(self):
  with self.assertRaises(ValueError):search_limits(mode='fixed_depth')
  with self.assertRaises(ValueError):search_limits(timeout_enabled=True,timeout_seconds=None)
if __name__=='__main__':unittest.main()
