import math
import unittest
from fractions import Fraction

from tools.accuracy import within_tolerance


class AccuracyTests(unittest.TestCase):
    def test_inclusive_boundary_and_next_float(self):
        # 1 - r = (1 + r) / 100000 exactly.
        for sign in (-1, 1):
            reference = sign * Fraction(99999, 100001)
            observed = float(sign)
            self.assertTrue(within_tolerance(observed, reference))
            self.assertFalse(within_tolerance(math.nextafter(observed, sign * math.inf), reference))

    def test_zero_and_padding(self):
        for sign in (-1, 1):
            self.assertTrue(within_tolerance(sign * 0.0, Fraction(0)))
            # The nearest binary64 to 1e-5 is slightly above the exact decimal bound.
            self.assertFalse(within_tolerance(sign * 1e-5, Fraction(0)))
            self.assertTrue(within_tolerance(math.nextafter(sign * 1e-5, 0.0), Fraction(0)))

    def test_relative_term_and_cancellation(self):
        self.assertTrue(within_tolerance(-100.001, Fraction(-100)))
        self.assertFalse(within_tolerance(-100.002, Fraction(-100)))
        self.assertTrue(within_tolerance(0.0, Fraction(1, 2**54)))

    def test_rounding_both_sides_at_largest_affine_magnitude(self):
        # |x|, |w| and |b| <= 1, D <= 128, so |score| <= 129.
        for sign in (-1, 1):
            reference = Fraction(sign * 129)
            for direction in (-1, 1):
                bound = reference + direction * Fraction(130, 100000)
                rounded = float(bound)
                inside = math.nextafter(rounded, float(reference))
                outside = math.nextafter(rounded, direction * math.inf)
                self.assertTrue(within_tolerance(inside, reference))
                self.assertFalse(within_tolerance(outside, reference))

    def test_subnormal_and_halfway_rounding(self):
        tiny = math.ulp(0.0)
        self.assertTrue(within_tolerance(-tiny, Fraction(tiny)))
        midpoint = Fraction(1) + Fraction(1, 2**53)
        for value in (1.0, math.nextafter(1.0, math.inf)):
            self.assertTrue(within_tolerance(value, midpoint))

    def test_nonfinite_and_wrong_types(self):
        for value in (math.inf, -math.inf, math.nan):
            self.assertFalse(within_tolerance(value, Fraction(0)))
        for value in (True, 0, None, 0j):
            with self.assertRaises(TypeError):
                within_tolerance(value, Fraction(0))
        with self.assertRaises(TypeError):
            within_tolerance(0.0, 0.0)
