"""Numerical policy only. The production agent never imports the DFT solver."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock, call

checked_point = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'dft/stationary.py'))['checked_point']


def solution(*frequencies):
    return {'frequencies_cm1': list(frequencies)}, 'optimized', 'hessian'


class ModeTests(unittest.TestCase):
    def test_extra_soft_modes_trigger_one_tighter_solve_at_the_last_geometry(self):
        for ts in (True, False):
            keep = [-600] if ts else []
            solve = Mock(side_effect=[solution(*keep, -13, -2, 100), solution(*keep, 25, 55, 101)])
            point, _, _ = checked_point(solve, 'start', ts)
            self.assertEqual(solve.call_args_list, [call('start', ts, False), call('optimized', ts, True)])
            self.assertEqual(point['refinement']['initial_negative_cm1'], keep + [-13, -2])
            self.assertEqual(point['frequencies_cm1'], keep + [25, 55, 101])

    def test_no_sign_flip_or_unbounded_retries(self):
        for modes, count in [([-800, -200, 12], 1), ([-700, -2, 12], 2), ([-8, 9, 25], 2),
                             ([1, 20, 300], 1), ([0, 12, 20], 1), ([float('nan')], 1)]:
            with self.subTest(modes=modes):
                solve = Mock(return_value=solution(*modes))
                with self.assertRaises(RuntimeError):
                    checked_point(solve, 'start', ts=True)
                self.assertEqual(solve.call_count, count)

    def test_single_irc_instability_is_preserved_for_two_sided_descent(self):
        solve = Mock(return_value=solution(-8, 20, 90))
        point, _, _ = checked_point(solve, 'start', endpoint=True)
        self.assertEqual(point['frequencies_cm1'][0], -8)
        solve.assert_called_once()
        with self.assertRaises(RuntimeError):
            checked_point(solve, 'start')
