"""Exercise local observation checks with synthetic data only."""

import json
import struct
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import REVISION, generate, suite
from tools.observations import MAX_BYTES, ObservationError, parse_observations
from tools.pico import evaluate
from tools.run_records import check_record, compare_saved, encode, sha
from tools.workload import parse_workload

ROOT = Path(__file__).resolve().parents[1]
SINGLE = ROOT / "examples/phase-b/single.json"
SUITE = ROOT / "examples/phase-b/suite-v2.json"
PASS = ROOT / "examples/phase-c/passing.json"
FAIL = ROOT / "examples/phase-c/failing.json"
ID = "d8-b1-signed-00"


def calculate(spec):
    """Ordinary sum over exported binary64 inputs. Never read the reference outputs."""
    files = generate(spec)
    fmt = f"<{spec.dimension}d"
    weights = struct.unpack(fmt, files["W.bin"])
    bias, = struct.unpack("<d", files["b.bin"])
    rows = struct.iter_unpack(fmt, files["X.bin"])
    slots = [[i, sum(x * w for x, w in zip(row, weights, strict=True)) + bias]
             for i, row in enumerate(rows)]
    return {"fixture": spec.fixture_id, "slots": slots + [[spec.batch, 0]]}


class ObservationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "PRIVATE"
        self.example = json.loads(PASS.read_bytes())

    def cli(self, *args, code=0):
        proc = subprocess.run([sys.executable, "-m", "tools.pico", *map(str, args)],
                              capture_output=True, cwd=ROOT, timeout=90)
        self.assertEqual(proc.returncode, code, proc.stderr[:240])
        for secret in (b"PRIVATE", b"0.169908", b"1.169908", b"87654.321", b"Traceback"):
            self.assertNotIn(secret, proc.stdout + proc.stderr)
        if code == 2:
            self.assertFalse(proc.stdout)
            self.assertTrue(proc.stderr)
        else:
            self.assertFalse(proc.stderr)
        return proc.stdout

    def test_strict_envelope_and_pairs(self):
        raw = SINGLE.read_bytes()
        spec = parse_workload(raw)
        example = self.example
        row = example["observations"][0]
        bad = [dict(example, version=True), dict(example, version=1.0), dict(example, PRIVATE=1),
               dict(example, generator="PRIVATE"), dict(example, workload_sha256="0" * 64),
               dict(example, observations={}), dict(example, observations=[row, row])]
        for item in (dict(row, fixture="PRIVATE"), dict(row, fixture=[]), dict(row, PRIVATE=1),
                     dict(row, slots={}), dict(row, slots=[[0, 0]] * 4), None):
            bad.append(dict(example, observations=[item]))
        for pair in ([True, 0], [0.0, 0], [0, False], [0, None], [0, "PRIVATE"], [0], [0, 10**400]):
            bad.append(dict(example, observations=[dict(row, slots=[pair])]))
        for data in [encode(item) for item in bad] + [
                b"", b"\xff", b"x" * (MAX_BYTES + 1), b"[" * 2000,
                PASS.read_bytes().replace(b'"slots":', b'"slots": [], "slots":'),
                *(PASS.read_bytes().replace(b"0.16990857694759418", v)
                  for v in (b"NaN", b"Infinity", b"-Infinity", b"1e999"))]:
            with self.assertRaises(ObservationError):
                parse_observations(data, spec, sha(raw))
        # Duplicate ID with room remaining in the suite.
        duplicate = dict(example, observations=[row, row], workload_sha256=sha(SUITE.read_bytes()))
        with self.assertRaises(ObservationError):
            parse_observations(encode(duplicate), parse_workload(SUITE.read_bytes()),
                               sha(SUITE.read_bytes()))

    def test_rejection_before_export_or_local_fallback(self):
        raw = SINGLE.read_bytes()
        with patch("tools.pico.export") as export:
            with patch("tools.pico.plaintext_ready", return_value=False), self.assertRaises(PermissionError):
                evaluate(raw, observation_path=PASS)
            with self.assertRaises(ObservationError):
                evaluate(raw + b" ", observation_path=PASS)
            limited = raw.replace(b"136", b"135")
            self.assertEqual(evaluate(limited, observation_path=self.path)["decision"], "LIMIT_EXCEEDED")
            v2 = json.loads(SUITE.read_bytes())
            v2["fixture"] = ID
            self.assertEqual(evaluate(encode(v2), observation_path=self.path)["decision"], "SCOPE_REJECTED")
            export.assert_not_called()
        self.path.write_bytes(encode(dict(self.example, observations=[])))
        with patch("tools.validation_report._plaintext", side_effect=AssertionError):
            result = evaluate(raw, observation_path=self.path)
            self.assertEqual(result["decision"], "INCOMPLETE")
            self.assertEqual(result["diagnostics"], {ID: "missing_fixture"})
            self.assertEqual(evaluate(raw, observation_path=PASS)["decision"], "PASS")

    def test_output_and_padding_diagnostics(self):
        for slots, reason in [
                ([[0, 0]], "missing_slots"), ([[0, 0], [1, 0], [2, 0]], "extra_slots"),
                ([[0, 0], [0, 0]], "slot_order"), ([[1, 0], [0, 0]], "slot_order"),
                ([[0, 0.16990857694759418], [1, 87654.321]], "outside_tolerance")]:
            self.example["observations"][0]["slots"] = slots
            self.path.write_bytes(encode(self.example))
            result = json.loads(self.cli("check", SINGLE, self.path, code=1))
            self.assertEqual(result["diagnostics"], {ID: reason})
            self.assertEqual(result["report"]["failed_fixture_ids"], [ID])
            self.assertEqual(result["decision"], "FAIL")

    def test_cli_files_redaction_and_no_clobber(self):
        dest = self.root / "check"
        for data in (b'{"PRIVATE":87654.321}', b"z" * (MAX_BYTES + 1), b"", b'{"PRIVATE":NaN}'):
            self.path.write_bytes(data)
            self.cli("check", SINGLE, self.path, "--output", dest, code=2)
            self.assertFalse(dest.exists())
        link = self.root / "link"
        link.symlink_to(PASS)
        self.cli("check", SINGLE, link, code=2)
        self.cli("check", SINGLE, PASS, "--format=json", "--format=text", code=2)
        receipt = json.loads(self.cli("check", SINGLE, PASS, "--output", dest))
        self.cli("verify", SINGLE, dest, "--sha256", receipt["sha256"])
        self.cli("check", SINGLE, FAIL, "--output", dest, code=2)
        self.assertEqual(sha(dest.read_bytes()), receipt["sha256"])
        self.assertIn(b"outside_tolerance", self.cli("check", SINGLE, FAIL, "--format=text", code=1))
        failed = self.root / "failed"
        self.cli("check", SINGLE, FAIL, "--output", failed, code=1)
        self.cli("verify", SINGLE, failed, code=1)
        self.assertIn(b"New failures", self.cli("compare", dest, failed, "--format=text", code=1))
        recovered = json.loads(self.cli("compare", failed, dest))
        self.assertEqual(recovered["comparison"]["recovered_fixture_ids"], [ID])
        self.cli("compare", failed, failed, code=1)

    def test_fail_to_missing_is_not_recovery(self):
        self.path.write_bytes(encode(dict(self.example, observations=[])))
        missing = self.cli("check", SINGLE, self.path, code=1)
        failed = self.cli("check", SINGLE, FAIL, code=1)
        changes = compare_saved(failed, missing)["comparison"]
        self.assertEqual(changes["new_missing_fixture_ids"], [ID])
        self.assertEqual(changes["recovered_fixture_ids"], [])
        self.assertEqual(changes["changed_diagnostics"][ID], ["outside_tolerance", "missing_fixture"])
        self.assertTrue(changes["regression"])
        self.assertEqual(compare_saved(missing, failed)["comparison"]["new_failed_fixture_ids"], [ID])

    def test_tampering_and_incompatible_pairs(self):
        raw = SINGLE.read_bytes()
        record = evaluate(raw, observation_path=FAIL)
        original = encode(record)
        for issues in ({ID: "PRIVATE"}, {"PRIVATE": "missing_fixture"}, {},
                       {ID: "missing_fixture"}, {ID: "slot_order"}):
            changed = deepcopy(record)
            changed["diagnostics"] = issues
            if issues != {ID: "slot_order"}:
                changed["manifest"]["diagnostics_sha256"] = sha(encode(issues))
            with self.assertRaises(ValueError):
                check_record(encode(changed), workload=raw)
        for other in (encode(evaluate(raw)), encode(record["report"]),
                      encode(dict(record, workload_sha256="0" * 64)),
                      encode(dict(record, manifest=dict(record["manifest"], index_sha256="0" * 64)))):
            with self.assertRaises(ValueError):
                compare_saved(original, other)

    def test_full_suite_and_swapped_missing_ids(self):
        records = [calculate(s) for s in suite()]
        envelope = dict(version=1, generator=REVISION, workload_sha256=sha(SUITE.read_bytes()))

        def run(rows, code):
            self.path.write_bytes(encode(dict(envelope, observations=rows)))
            return self.cli("check", SUITE, self.path, code=code)

        passing = run(records[::-1], 0)
        report = json.loads(passing)["report"]
        self.assertEqual(report["fixtures"]["passed"], 1012)
        self.assertEqual(report["outputs"]["in_passing_fixtures"], 5736)
        before = run(records[1:], 1)
        after = run(records[:1] + records[2:], 1)
        change = compare_saved(before, after)["comparison"]
        self.assertTrue(change["coverage_loss"])
        self.assertTrue(change["regression"])
        self.assertEqual(change["fixture_deltas"]["missing"], 0)
        self.assertEqual(change["recovered_fixture_ids"], [records[0]["fixture"]])
        self.assertEqual(change["new_missing_fixture_ids"], [records[1]["fixture"]])
        altered = json.loads(before)
        altered["diagnostics"] = {ID: "missing_fixture"}
        altered["manifest"]["diagnostics_sha256"] = sha(encode(altered["diagnostics"]))
        with self.assertRaises(ValueError):
            compare_saved(passing, encode(altered))
