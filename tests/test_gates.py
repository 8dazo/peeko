import copy
import unittest
from tools.check_gates import evaluate, load


class GateTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.signoffs = load()

    def approve(self, gate):
        for r in self.rows:
            if r["gate"] == gate:
                r.update(status="Verified", evidence="synthetic-test-only")
        self.signoffs[gate].update(status="Approved", reviewer="test", evidence="synthetic-test-only")

    def test_initial_state(self):
        # Use an explicit future-proof synthetic pending state.
        for r in self.rows:
            r.update(status="Pending", evidence="")
        for s in self.signoffs.values():
            s.update(status="Pending", reviewer="", evidence="")
        self.assertTrue(all(r["decision"] == "HOLD" for r in evaluate(self.rows, self.signoffs).values()))

    def test_sequential_gate(self):
        for r in self.rows:
            if r["gate"] == "G0":
                r.update(status="Pending", evidence="")
        self.approve("G1")
        self.assertEqual(evaluate(self.rows, self.signoffs)["G1"]["decision"], "HOLD")
        self.approve("G0")
        self.assertEqual(evaluate(self.rows, self.signoffs)["G1"]["decision"], "PASS")

    def test_missing_evidence_and_signoff(self):
        self.approve("G0")
        self.rows[0]["evidence"] = ""
        self.assertEqual(evaluate(self.rows, self.signoffs)["G0"]["decision"], "HOLD")
        self.approve("G0")
        self.signoffs["G0"]["reviewer"] = ""
        self.assertEqual(evaluate(self.rows, self.signoffs)["G0"]["decision"], "HOLD")

    def test_missing_or_duplicate_ids(self):
        with self.assertRaises(ValueError):
            evaluate(self.rows[:-1], self.signoffs)
        with self.assertRaises(ValueError):
            evaluate(self.rows + [copy.deepcopy(self.rows[0])], self.signoffs)


if __name__ == "__main__":
    unittest.main()
