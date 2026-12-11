import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import Spec, export, suite
from tools.report_checks import compare_reports, validate_report
from tools.validation_report import build_report


class ReportCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        root = Path(tmp.name) / "suite"
        export(root, suite())
        single = root.parent / "single"
        spec = Spec(8, "sparse")
        cls.name = spec.fixture_id
        digest = export(single, [spec])
        with patch("tools.validation_report.plaintext_ready", return_value=True):
            cls.baseline = build_report(root)
            cls.single = build_report(single, single_index_sha256=digest)
            cls.partial = build_report(root, observation_records=[
                (cls.name, [(0, 0.0), (1, 0.0)]), ("d8-b32-batch-00", [])])

    def test_reject_inconsistent_or_disclosing_fields(self):
        for path, value in [
            (("schema_version",), True), (("source",), "PRIVATE"), (("status",), "FAIL"),
            (("raw",), [12345.678]), (("fixtures", "passed"), 1011),
            (("outputs", "expected"), 0), (("outputs", "in_passing_fixtures"), 5735),
            (("coverage", "dimension", "8", "failed"), False),
            (("coverage", "batch", "1", "missing"), -1),
            (("coverage", "case", "bias", "expected"), 201),
            (("coverage", "case", "bias", "scores"), [12345]),
            (("failed_fixture_ids",), ["PRIVATE"]),
        ]:
            report = deepcopy(self.baseline)
            obj = report
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError) as error:
                validate_report(report)
            self.assertNotIn("PRIVATE", str(error.exception))

    def test_failure_ids_and_impossible_margins(self):
        for ids in ([], ["d8-b32-batch-00"] * 2, ["d32-b32-batch-00"], ["PRIVATE"]):
            with self.assertRaises(ValueError):
                validate_report(dict(self.partial, failed_fixture_ids=ids))
        # The only d8/b32 fixture already failed. It cannot also be the sole pass.
        impossible = deepcopy(self.partial)
        for axis, old, new in [("batch", "1", "32"), ("case", "sparse", "batch")]:
            groups = impossible["coverage"][axis]
            groups[old]["passed"] -= 1
            groups[old]["missing"] += 1
            groups[new]["passed"] += 1
            groups[new]["missing"] -= 1
        impossible["outputs"]["in_passing_fixtures"] = 32
        with self.assertRaises(ValueError):
            validate_report(impossible)

    def test_single_scope_and_sources_cannot_be_mixed(self):
        validate_report(self.single, single_fixture_id=self.name)
        with self.assertRaises(ValueError):
            validate_report(self.single, single_fixture_id="d8-b1-bias-00")
        with self.assertRaises(ValueError):
            compare_reports(self.single, self.single)
        with self.assertRaises(ValueError):
            compare_reports(self.baseline, self.partial)
        with self.assertRaises(ValueError):
            compare_reports(self.baseline, dict(self.baseline, status="FAIL"))

    def test_regression_recovery_and_unchanged(self):
        before = dict(self.baseline, source="supplied_plaintext")
        result = compare_reports(before, self.partial)
        self.assertTrue(result["regression"])
        self.assertTrue(result["coverage_loss"])
        self.assertEqual(result["new_failed_fixture_ids"], ["d8-b32-batch-00"])
        self.assertEqual(result["fixture_deltas"], {"passed": -1011, "failed": 1, "missing": 1010})
        self.assertEqual(result["passing_output_delta"], -5735)
        reverse = compare_reports(self.partial, before)
        self.assertFalse(reverse["regression"])
        self.assertEqual(reverse["no_longer_failed_fixture_ids"], ["d8-b32-batch-00"])
        self.assertFalse(compare_reports(self.partial, self.partial)["regression"])

    def test_coverage_loss_even_if_failure_disappears(self):
        current = deepcopy(self.partial)
        current["status"] = "INCOMPLETE"
        current["failed_fixture_ids"] = []
        for group in [current["fixtures"], current["coverage"]["dimension"]["8"],
                      current["coverage"]["batch"]["32"], current["coverage"]["case"]["batch"]]:
            group.update(failed=0, missing=group["missing"] + 1)
        result = compare_reports(self.partial, current)
        self.assertTrue(result["regression"])
        self.assertTrue(result["coverage_loss"])
        self.assertEqual(result["new_failed_fixture_ids"], [])
