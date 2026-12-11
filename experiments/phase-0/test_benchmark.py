import unittest
from benchmark import run

class TestBenchmark(unittest.TestCase):
    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            run(features=0)
    def test_real_ckks_non_power_of_two(self):
        report = run(features=5, repetitions=3, warmup=1)
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["encryption"]["slots_used_for_reduction"], 8)
        self.assertGreater(report["memory"]["input_ciphertext_bytes"], 0)
        self.assertEqual(len(report["samples"]), 3)

if __name__ == "__main__":
    unittest.main()
