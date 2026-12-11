import math
import unittest
from fractions import Fraction

from tools.output_map import OutputMap


class OutputMapTests(unittest.TestCase):
    def setUp(self):
        self.layout = OutputMap(4, (2, 0), (1, 3))
        self.refs = (Fraction(1, 3), Fraction(-2))
        self.values = [(0, -2.0), (1, 0.0), (2, 1 / 3), (3, -0.0)]

    def test_noncontiguous_map_and_dense_map(self):
        self.layout.validate(self.values, self.refs)
        OutputMap(1, (0,), ()).validate([(0, 1.0)], (Fraction(1),))

    def test_synthetic_layouts_and_padding(self):
        refs = (Fraction(1), Fraction(-1), Fraction(1, 2))
        for kind, values, padding in [
            ("trailing", [1.0, -1.0, 0.5, 0.0], 3),
            ("interleaved", [1.0, 0.0, -1.0, 0.0, 0.5, 0.0], 3),
            ("reversed", [0.0, 0.5, -1.0, 1.0], 0),
        ]:
            layout = OutputMap.synthetic(3, kind)
            layout.validate(list(enumerate(values)), refs)
            with self.assertRaises(ValueError):
                layout.validate(list(enumerate(values)), refs[::-1])
            values[padding] = 0.25
            with self.assertRaises(ValueError):
                layout.validate(list(enumerate(values)), refs)
        self.assertEqual(OutputMap.synthetic(1024, "interleaved").slot_count, 2048)
        for rows, kind in [(True, "trailing"), (0, "reversed"), (1025, "trailing"), (1, "unknown")]:
            with self.assertRaises(ValueError):
                OutputMap.synthetic(rows, kind)

    def test_invalid_partition(self):
        for args in [(0, (), ()), (1, (), (0,)), (True, (0,), ()), (2, (0,), ()),
                     (2, (0, 0), ()), (3, (0,), (1, 1)), (2, (0,), (0,)),
                     (2, (0,), (2,)), (2, (-1,), (0,)), (1, (False,), ()),
                     (1, (0.0,), ()), (1, [0], ())]:
            with self.subTest(args=args), self.assertRaises((TypeError, ValueError)):
                OutputMap(*args)

    def test_missing_extra_duplicate_reordered_and_malformed(self):
        a, b, c, d = self.values
        for values in [[a, b, c], [a, b, c, d, (4, 0.0)], [a, b, c, b], [a, d, c, b],
                       [a, b, c, (4, 0.0)], [a, b, c, (3,)], [a, (True, 0.0), c, d]]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                self.layout.validate(values, self.refs)

    def test_every_output_and_padding_is_checked(self):
        for slot in range(4):
            for value in (0.25, math.inf, math.nan, 0j, False):
                values = self.values.copy()
                values[slot] = (slot, value)
                with self.subTest(slot=slot, value=value), self.assertRaises((TypeError, ValueError)):
                    self.layout.validate(values, self.refs)

    def test_reference_order_count_and_type(self):
        for refs in [self.refs[::-1], self.refs[:1], self.refs * 2, (1 / 3, Fraction(-2))]:
            with self.subTest(refs=refs), self.assertRaises((TypeError, ValueError)):
                self.layout.validate(self.values, refs)
