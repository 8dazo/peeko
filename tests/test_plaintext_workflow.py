import io
import json
import struct
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import Spec, export, suite
from tools.validation_report import build_report
from tools.verify_fixtures import verify


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "export"
        gate = patch("tools.validation_report.plaintext_ready", return_value=True)
        gate.start()
        self.addCleanup(gate.stop)
        self.name = Spec(8, "sparse").fixture_id
        self.good = [(0, 0.0), (1, 0.0)]

    def test_duplicate_cannot_overwrite_good_or_bad_vector(self):
        # Use suite mode so the length guard cannot mask a duplicate.
        good = (self.name, self.good)
        bad = (self.name, [(0, 12345.6789), (1, 0.0)])
        with patch("tools.validation_report.verified_fixtures") as read:
            for records in ([good, bad], [bad, good], [good, good], [good, ("other", []), bad]):
                with self.assertRaises(ValueError) as error:
                    build_report(self.root, observation_records=records)
                self.assertNotIn(self.name, str(error.exception))
            read.assert_not_called()

    def test_bad_record_envelopes_and_ambiguous_sources(self):
        for records in (None, {}, "PRIVATE", [None], [(self.name,)], [("PRIVATE", [], [])],
                        [(False, [])], [([], [])], [("", [])], [(self.name, [])] * 1013):
            with self.assertRaises(ValueError) as error:
                build_report(self.root, observation_records=records)
            self.assertNotIn("PRIVATE", str(error.exception))
        with self.assertRaises(ValueError):
            build_report(self.root, observations={}, observation_records=[])

    def test_single_missing_malformed_unknown_and_corrupt(self):
        digest = export(self.root, [Spec(8, "sparse")])

        def report(records):
            return build_report(self.root, observation_records=records, single_index_sha256=digest)

        self.assertEqual(report([])["status"], "INCOMPLETE")
        self.assertEqual(report([(self.name, self.good)])["status"], "PASS")
        for values in (None, [], [(0, 0.0), (1, 1.0)], [(1, 0.0), (0, 0.0)]):
            failed = report([(self.name, values)])
            self.assertEqual(failed["failed_fixture_ids"], [self.name])
        with self.assertRaises(ValueError):
            report([("PRIVATE", self.good)])
        (self.root / self.name / "X.bin").write_bytes(b"PRIVATE")
        with self.assertRaises(ValueError) as error:
            report([(self.name, self.good)])
        self.assertNotIn("PRIVATE", str(error.exception))

    def test_full_export_verify_observe_and_report(self):
        export(self.root, suite())
        self.assertEqual(verify(self.root), 1012)
        # Independent ordinary binary64 sum, no reference.txt or reporter arithmetic.
        records = []
        for spec in suite():
            folder = self.root / spec.fixture_id
            fmt = f"<{spec.dimension}d"
            weights = struct.unpack(fmt, (folder / "W.bin").read_bytes())
            bias, = struct.unpack("<d", (folder / "b.bin").read_bytes())
            rows = struct.iter_unpack(fmt, (folder / "X.bin").read_bytes())
            values = [(i, sum(a*b for a, b in zip(row, weights, strict=True)) + bias)
                      for i, row in enumerate(rows)]
            records.append((spec.fixture_id, values + [(spec.batch, 0.0)]))
        records.reverse()
        passed = build_report(self.root, observation_records=records)
        self.assertEqual(passed["status"], "PASS")
        self.assertEqual(passed["outputs"]["in_passing_fixtures"], 5736)
        records.pop()
        name, vector = records[0]
        vector[-1] = (1024, 12345.6789)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            failed = build_report(self.root, observation_records=records)
        self.assertEqual(failed["fixtures"], {"expected": 1012, "passed": 1010, "failed": 1, "missing": 1})
        self.assertEqual(failed["failed_fixture_ids"], [name])
        self.assertEqual(failed["outputs"]["in_passing_fixtures"], 4711)
        self.assertEqual(out.getvalue() + err.getvalue(), "")
        self.assertNotIn("12345", json.dumps(failed))
