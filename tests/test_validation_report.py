import io
import json
import math
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import Spec, export, suite
from tools.validation_report import build_report, main


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "PRIVATE_PATH"
        self.spec = Spec(8, "sparse")
        self.name = self.spec.fixture_id
        self.digest = export(self.root, [self.spec])
        gate = patch("tools.validation_report.plaintext_ready", return_value=True)
        self.ready = gate.start()
        self.addCleanup(gate.stop)

    def report(self, observations=None):
        return build_report(self.root, single_index_sha256=self.digest, observations=observations)

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.argv", ["report", *args]), redirect_stdout(out), redirect_stderr(err):
            try:
                code = main()
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_single_replay_and_schema(self):
        report = self.report()
        self.assertEqual(report, {
            "schema_version": 1, "scope": "single", "source": "local_fsum", "status": "PASS",
            "fixtures": {"expected": 1, "passed": 1, "failed": 0, "missing": 0},
            "outputs": {"expected": 1, "in_passing_fixtures": 1},
            "coverage": {axis: {key: {"expected": 1, "passed": 1, "failed": 0, "missing": 0}}
                         for axis, key in (("dimension", "8"), ("batch", "1"), ("case", "sparse"))},
            "failed_fixture_ids": [],
        })
        args = (str(self.root), "--single-index-sha256", self.digest)
        code, out, err = self.cli(*args)
        self.assertEqual((code, json.loads(out), err), (0, report, ""))
        self.assertEqual(self.cli(*args), (code, out, err))

    def test_suite_coverage_and_mixed_results(self):
        root = self.root.parent / "suite"
        export(root, suite())
        report = build_report(root)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["fixtures"]["passed"], 1012)
        self.assertEqual(report["outputs"]["in_passing_fixtures"], 5736)
        for axis, counts in report["coverage"].items():
            self.assertEqual(sum(g["passed"] for g in counts.values()), 1012)
            self.assertEqual(sum(g["expected"] for g in counts.values()), 1012)
        self.assertEqual(report["coverage"]["batch"]["1"]["passed"], 1000)
        self.assertEqual(report["coverage"]["case"]["signed"]["passed"], 200)
        self.assertEqual(report["coverage"]["dimension"]["50"]["passed"], 253)
        bad = ["d32-b1-bias-00", "d128-b32-batch-00"]
        observed = {self.name: [(0, 0.0), (1, 0.0)], bad[0]: [], bad[1]: []}
        mixed = build_report(root, observations=observed)
        self.assertEqual(mixed["status"], "FAIL")
        self.assertEqual(mixed["failed_fixture_ids"], sorted(bad))
        self.assertEqual(mixed["fixtures"], {"expected": 1012, "passed": 1, "failed": 2, "missing": 1009})
        self.assertEqual(mixed["coverage"]["batch"]["32"]["failed"], 1)
        self.assertEqual(mixed["outputs"]["in_passing_fixtures"], 1)

    def test_missing_is_incomplete_not_pass(self):
        report = self.report({})
        self.assertEqual(report["status"], "INCOMPLETE")
        self.assertEqual(report["fixtures"]["missing"], 1)
        self.assertEqual(report["failed_fixture_ids"], [])
        self.assertEqual(report["source"], "supplied_plaintext")

    def test_bad_values_padding_and_malformed_slots_do_not_leak(self):
        for values in ([(0, 12345.6789), (1, 0.0)], [(0, 0.0), (1, 12345.6789)],
                       [(0, math.nan), (1, 0.0)], [(0, 0.0), (0, 0.0)],
                       [(0, "PRIVATE_VALUE"), (1, 0.0)], None, []):
            report = self.report({self.name: values})
            self.assertEqual(report["status"], "FAIL")
            self.assertEqual(report["failed_fixture_ids"], [self.name])
            self.assertEqual(report["fixtures"]["failed"], 1)
            self.assertNotRegex(json.dumps(report, allow_nan=False), r"12345|PRIVATE|NaN")
        self.assertEqual(self.report({self.name: [(0, 0.0), (1, 0.0)]})["status"], "PASS")

    def test_unknown_ids_are_never_reflected(self):
        for observations in ({"PRIVATE_ID": []}, {self.name: [], "PRIVATE_ID": []}, []):
            with self.assertRaises(ValueError) as caught:
                self.report(observations)
            self.assertNotIn("PRIVATE", str(caught.exception))

    def test_cli_failure_exit_and_redaction(self):
        args = (str(self.root), "--single-index-sha256", self.digest)
        with patch("tools.validation_report._plaintext", return_value=[(0, 12345.6789), (1, 0.0)]):
            code, out, err = self.cli(*args)
        self.assertEqual((code, err), (1, ""))
        self.assertEqual(json.loads(out)["failed_fixture_ids"], [self.name])
        self.assertNotRegex(out, "12345|PRIVATE")

    def test_integrity_error_or_denied_gate_produces_no_report(self):
        args = (str(self.root), "--single-index-sha256", self.digest)
        self.ready.return_value = False
        with patch("tools.validation_report.verified_fixtures") as read:
            self.assertEqual(self.cli(*args)[:2], (2, ""))
            read.assert_not_called()
        self.ready.return_value = True
        (self.root / self.name / "X.bin").write_bytes(b"PRIVATE_DATA")
        for request in (args, ("PRIVATE_PATH",), ("--PRIVATE_RAW",), (str(self.root),)):
            code, out, err = self.cli(*request)
            self.assertEqual((code, out), (2, ""))
            self.assertNotRegex(err, "PRIVATE|Traceback|" + self.digest)

    def test_late_failure_discards_earlier_results(self):
        from tools.verify_fixtures import verified_fixtures

        def interrupted():
            yield from verified_fixtures(self.root, single_index_sha256=self.digest)
            raise OSError("PRIVATE_DATA")

        with patch("tools.validation_report.verified_fixtures", return_value=interrupted()):
            code, out, err = self.cli(str(self.root))
        self.assertEqual((code, out), (2, ""))
        self.assertNotIn("PRIVATE", err)
