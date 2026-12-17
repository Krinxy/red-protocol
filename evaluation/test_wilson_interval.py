# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
import unittest

from evaluation.wilson_interval import WilsonInterval


class TestWilsonInterval(unittest.TestCase):
    def test_six_of_six_has_upper_bound_one_and_lower_bound_below_one(self):
        low, high = WilsonInterval(6, 6).bounds()
        self.assertAlmostEqual(low, 0.610, places=3)
        self.assertAlmostEqual(high, 1.0)

    def test_zero_hits_has_lower_bound_zero(self):
        low, high = WilsonInterval(0, 8).bounds()
        self.assertEqual((low, round(high, 3)), (0.0, 0.324))

    def test_single_trial_is_wide(self):
        low, high = WilsonInterval(1, 1).bounds()
        self.assertGreater(high - low, 0.7)

    def test_bounds_bracket_the_point_estimate(self):
        low, high = WilsonInterval(6, 8).bounds()
        self.assertTrue(low < 0.75 < high)


if __name__ == "__main__":
    unittest.main()
