"""Exercise the installed Python interpreter and actual CLI boundaries."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tools import pico
from tools.run_records import encode

ROOT = Path(__file__).resolve().parents[1]
SINGLE = ROOT / "examples/phase-b/single.json"
SUITE = ROOT / "examples/phase-b/suite-v2.json"


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.record = self.root / "PRIVATE.json"

    def cli(self, *args, code=0):
        process = subprocess.run([sys.executable, "-m", "tools.pico", *map(str, args)],
                                 cwd=ROOT, capture_output=True, timeout=60)
        self.assertEqual(process.returncode, code, process.stderr[:300])
        self.assertNotIn(b"PRIVATE", process.stdout + process.stderr)
        if code == 2:
            self.assertEqual(process.stdout, b"")
            self.assertTrue(process.stderr)
            return process.stderr
        self.assertEqual(process.stderr, b"")
        return process.stdout

    def test_validate_is_separate_from_planning(self):
        self.assertIn(b"Valid v2", self.cli("validate", SUITE, "--format=text"))
        spec = json.loads(SINGLE.read_bytes())
        spec["policy"]["max_products"] = 1
        self.record.write_bytes(encode(spec))
        self.assertTrue(json.loads(self.cli("validate", self.record))["valid"])
        self.assertIn(b"LIMIT_EXCEEDED", self.cli("plan", self.record, code=1))
        for bad, hint in [(b"x" * 4097, b"4096"), (b'{"PRIVATE":1,"PRIVATE":2}', b"duplicate"),
                          (b'{"PRIVATE":NaN}', b"integer"), (b'\xff', b"UTF-8"),
                          (SINGLE.read_bytes().replace(b"136", b"false"), b"max_input_bytes"),
                          (SINGLE.read_bytes().replace(b"d8-b1-signed-00", b"PRIVATE"), b"list")]:
            self.record.write_bytes(bad)
            self.assertIn(hint, self.cli("validate", self.record, code=2))

    def test_export_verify_and_replay(self):
        receipt = json.loads(self.cli("run", SINGLE, "--output", self.record))
        data = self.record.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        self.assertEqual(receipt, {"saved": True, "sha256": digest})
        self.assertEqual(self.record.stat().st_mode & 0o077, 0)
        verify = ("verify", SINGLE, self.record, "--sha256", digest)
        self.assertEqual(json.loads(self.cli(*verify)), {
            "consistent": True, "digest_checked": True, "source_matches": True, "decision": "PASS"})
        self.cli(*verify, "--sha256=" + digest, code=2)
        self.cli("verify", SUITE, self.record, code=2)
        self.assertTrue(json.loads(self.cli("replay", SINGLE, self.record))["match"])
        self.cli("compare", self.record, self.record, code=2)
        old = json.loads(data)
        old["manifest"]["source_sha256"] = "0" * 64
        self.record.write_bytes(encode(old))
        self.cli(*verify, code=2)
        self.assertIn(b"source differs", self.cli("verify", SINGLE, self.record, "--format=text"))
        self.assertIn(b"source", self.cli("replay", SINGLE, self.record, code=1))

    def test_record_corruption_without_external_digest(self):
        data = self.cli("run", SINGLE)
        for section, key, value in [
                ("manifest", "generator", "PRIVATE"), ("manifest", "report_sha256", "a" * 64),
                ("manifest", "index_sha256", "bad"), ("manifest", "os", "PRIVATE/path"),
                ("plan", "fixture_count", True), (None, "decision", "FAIL"),
                (None, "version", True), (None, "PRIVATE", 1), ("report", "PRIVATE", 1)]:
            obj = json.loads(data)
            (obj[section] if section else obj)[key] = value
            if section == "report":
                obj["manifest"]["report_sha256"] = hashlib.sha256(encode(obj["report"])).hexdigest()
            self.record.write_bytes(encode(obj))
            with self.subTest(key=key):
                self.cli("verify", SINGLE, self.record, code=2)
        for malformed in (data + b" ", b'{"version":1,' + data[1:], b"x" * 131073):
            self.record.write_bytes(malformed)
            self.cli("verify", SINGLE, self.record, code=2)

    def test_no_generation_and_gate_denial(self):
        self.record.write_bytes(self.cli("run", SINGLE))
        with patch("tools.pico.export") as generate, patch("tools.pico.build_report") as report, \
                redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            for args in (["verify", str(SINGLE), str(self.record)], ["validate", str(SINGLE)]):
                self.assertEqual(pico.main(args), 0)
                with patch("tools.pico.plaintext_ready", return_value=False):
                    self.assertEqual(pico.main(args), 2)
            generate.assert_not_called()
            report.assert_not_called()

    def test_no_clobber_and_no_partial_results(self):
        other = self.root / "other"
        args = ("validate", SINGLE, "--output", self.record)
        self.cli(*args, "--output=" + str(other), code=2)
        self.assertFalse(list(self.root.iterdir()))
        self.record.symlink_to(other)
        self.cli(*args, code=2)
        self.assertTrue(self.record.is_symlink())
        self.assertFalse(other.exists())
        self.record.unlink()
        for function in ("fsync", "link"):
            with patch("tools.pico.os." + function, side_effect=OSError("PRIVATE")), \
                    self.assertRaises(OSError):
                pico._publish(self.record, b"data")
            self.assertFalse(list(self.root.iterdir()))
        self.cli(*args, "--format=text")
        saved = self.record.read_bytes()
        self.assertIn(b"Valid v1", saved)
        self.cli(*args, code=2)
        with self.assertRaises(FileExistsError):
            pico._publish(self.record, b"replacement")
        self.assertEqual(self.record.read_bytes(), saved)
        self.assertEqual(list(self.root.iterdir()), [self.record])

    def test_suite_comparison_and_regression(self):
        self.cli("run", SUITE, "--output", self.record)
        self.cli("verify", SUITE, self.record)
        after = self.root / "after"
        obj = json.loads(self.record.read_bytes())
        report = obj["report"]
        before = self.root / "before"
        before.write_bytes(encode(report))
        self.cli("compare", before, self.record, code=2)
        self.assertIn(b"Regression  no", self.cli("compare", self.record, self.record, "--format=text"))
        for field in ("index_sha256", "report_sha256"):
            changed = json.loads(self.record.read_bytes())
            changed["manifest"][field] = "0" * 64
            after.write_bytes(encode(changed))
            self.cli("compare", self.record, after, code=2)
        changed = json.loads(self.record.read_bytes())
        changed["plan"]["limits"]["outputs"] += 1
        changed["plan"]["remaining"]["outputs"] += 1
        after.write_bytes(encode(changed))
        self.cli("compare", self.record, after, code=2)
        obj["decision"] = report["status"] = "FAIL"
        report["failed_fixture_ids"] = ["d8-b1-sparse-00"]
        report["outputs"]["in_passing_fixtures"] -= 1
        groups = report["coverage"]
        for counts in (report["fixtures"], groups["dimension"]["8"],
                       groups["batch"]["1"], groups["case"]["sparse"]):
            counts["passed"] -= 1
            counts["failed"] += 1
        obj["manifest"]["report_sha256"] = hashlib.sha256(encode(report)).hexdigest()
        after.write_bytes(encode(obj))
        self.cli("verify", SUITE, after, code=1)
        delta = json.loads(self.cli("compare", self.record, after, code=1))["comparison"]
        self.assertTrue(delta["regression"])
        self.assertEqual(delta["new_failed_fixture_ids"], report["failed_fixture_ids"])
        after.write_bytes(encode(report))
        self.assertIn(b"d8-b1-sparse-00", self.cli("compare", before, after, "--format=text", code=1))
        self.cli("compare", after, before)
        self.cli("compare", after, after, code=1)
