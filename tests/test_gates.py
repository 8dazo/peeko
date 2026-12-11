import copy
import unittest
from unittest.mock import patch
from tools.check_gates import (BATCH_DECISION, PHASE_B_DECISION, PHASE_C_DECISION, PLAINTEXT_DECISION,
                               evaluate, load, plaintext_ready)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.signoffs = load()

    def approve(self, gate):
        for r in self.rows:
            if r["gate"] == gate:
                r.update(status="Verified", evidence="synthetic-test-only")
        self.signoffs[gate].update(status="Approved", reviewer="test", evidence="synthetic-test-only")

        if gate == "G0":
            self.signoffs[gate]["encrypted_go"] = "synthetic-full-decision"

    def prepare_plaintext(self):
        self.signoffs["G0"].update(status="Pending", reviewer="", evidence="")
        for r in self.rows:
            if r["gate"] == "G0":
                r.update(status="Blocked" if r["id"] == "G0-07" else "Verified",
                         evidence=PLAINTEXT_DECISION if r["id"] == "G0-09" else "README.md")

    def test_plaintext_cannot_advance(self):
        self.prepare_plaintext()
        self.approve("G1")
        self.assertTrue(plaintext_ready(self.rows, self.signoffs))
        self.assertTrue(all(g["decision"] == "HOLD" for g in evaluate(self.rows, self.signoffs).values()))
        self.signoffs["G0"]["status"] = "Rejected"
        self.assertFalse(plaintext_ready(self.rows, self.signoffs))

    def test_plaintext_requires_exact_scope_and_evidence(self):
        self.prepare_plaintext()
        for r in self.rows:
            if r["gate"] != "G0":
                continue
            for field, value in [("status", "Pending"), ("evidence", ""), ("evidence", "missing-file")]:
                with self.subTest(item=r["id"], field=field, value=value):
                    original = r[field]
                    r[field] = value
                    self.assertFalse(plaintext_ready(self.rows, self.signoffs))
                    r[field] = original
        next(r for r in self.rows if r["id"] == "G0-09")["evidence"] = "README.md"
        self.assertFalse(plaintext_ready(self.rows, self.signoffs))

    def test_plaintext_requires_phase_b_record(self):
        self.prepare_plaintext()
        with patch("tools.check_gates.PHASE_B_DECISION", "missing-adr.md"):
            self.assertFalse(plaintext_ready(self.rows, self.signoffs))

    def test_plaintext_requires_phase_c_record(self):
        self.prepare_plaintext()
        with patch("tools.check_gates.PHASE_C_DECISION", "missing-adr.md"):
            self.assertFalse(plaintext_ready(self.rows, self.signoffs))

    def test_plaintext_requires_batch_record(self):
        self.prepare_plaintext()
        with patch("tools.check_gates.BATCH_DECISION", "missing-adr.md"):
            self.assertFalse(plaintext_ready(self.rows, self.signoffs))

    def test_full_gate_requires_distinct_go_and_rights(self):
        self.approve("G0")
        for go in ("", "  ", None, PLAINTEXT_DECISION, PHASE_B_DECISION, PHASE_C_DECISION,
                   BATCH_DECISION, "./" + PLAINTEXT_DECISION):
            self.signoffs["G0"]["encrypted_go"] = go
            self.assertEqual(evaluate(self.rows, self.signoffs)["G0"]["decision"], "HOLD")
        self.approve("G0")
        next(r for r in self.rows if r["id"] == "G0-07")["status"] = "Blocked"
        self.assertEqual(evaluate(self.rows, self.signoffs)["G0"]["decision"], "HOLD")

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
