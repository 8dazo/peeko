import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.pico import evaluate, main
from tools.verify_fixtures import SUITE_SHA256
from tools.workload import parse_workload

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "phase-b"
SINGLE = (EXAMPLES / "single.json").read_bytes()
SUITE = (EXAMPLES / "suite.json").read_bytes()


class PhaseBTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.spec = self.directory / "PRIVATE_PATH"
        self.spec.write_bytes(SINGLE)
        for module in ("pico", "validation_report"):
            gate = patch(f"tools.{module}.plaintext_ready", return_value=True)
            gate.start()
            self.addCleanup(gate.stop)

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                status = main(list(map(str, args)))
            except SystemExit as exc:
                status = exc.code
        return status, out.getvalue(), err.getvalue()

    def test_strict_workload(self):
        for raw in (b"[]", b"{}", b"\xff", b" " * 4097, SINGLE + SINGLE,
                    SINGLE.replace(b'"version": 1', b'"version": true'),
                    SINGLE.replace(b'"version": 1', b'"version": 1,"version": 1'),
                    SINGLE.replace(b'"max_outputs": 1', b'"max_outputs": 1,"max_outputs": 1'),
                    SINGLE.replace(b'"version": 1', b'"version": 2'),
                    SINGLE.replace(b'"version": 1', b'"version": 1,"path":"PRIVATE"'),
                    SINGLE.replace(b"synthetic_affine", b"encrypted"),
                    SINGLE.replace(b"d8-b1-signed-00", b"../PRIVATE"),
                    SINGLE.replace(b"g0-real-v2", b"relaxed")):
            with self.assertRaises(ValueError):
                parse_workload(raw)
        for value in (0, -1, 1.0, True, "1", None, 2**63):
            data = json.loads(SINGLE)
            data["policy"]["max_outputs"] = value
            with self.assertRaises(ValueError):
                parse_workload(json.dumps(data).encode())

    def test_static_limits_before_generation(self):
        with patch("tools.pico.export") as export:
            plan = evaluate(SINGLE, plan_only=True)
            self.assertEqual(plan["decision"], "WITHIN_LIMITS")
            self.assertEqual(plan["plan"]["required"], {"input_bytes": 136, "products": 8, "outputs": 1})
            for metric in ("input_bytes", "products", "outputs"):
                spec = json.loads(SUITE)
                spec["policy"]["max_" + metric] = 1
                self.spec.write_text(json.dumps(spec))
                code, out, err = self.cli("run", self.spec)
                self.assertEqual((code, err), (1, ""))
                self.assertEqual(json.loads(out)["plan"]["exceeded"], [metric])
                self.assertNotIn("manifest", json.loads(out))
            export.assert_not_called()

    def test_exact_boundary_and_manifest(self):
        record = evaluate(SINGLE)
        self.assertEqual(record["decision"], "PASS")
        self.assertEqual(record["workload_sha256"], hashlib.sha256(SINGLE).hexdigest())
        self.assertEqual(record["manifest"]["index_sha256"],
                         "5b8e8f88b42b9a3b75bcedd16f0f96d0d30febf9fd47a3c2cb6753c76db23a72")
        expected = (json.dumps(record["report"], sort_keys=True, indent=2) + "\n").encode()
        self.assertEqual(record["manifest"]["report_sha256"], hashlib.sha256(expected).hexdigest())
        self.assertEqual(record["plan"]["limits"], record["plan"]["required"])

    def test_batch_workload(self):
        spec = json.loads(SUITE)
        spec["fixture"] = "d50-b32-batch-00"
        result = evaluate(json.dumps(spec).encode())
        self.assertEqual(result["plan"]["required"], {"input_bytes": 13208, "outputs": 32, "products": 1600})
        self.assertEqual(result["report"]["outputs"]["in_passing_fixtures"], 32)

    def test_suite_round_trip(self):
        code, out, err = self.cli("run", EXAMPLES / "suite.json")
        self.assertEqual((code, err), (0, ""))
        result = json.loads(out)
        self.assertEqual(result["manifest"]["index_sha256"], SUITE_SHA256)
        self.assertEqual(result["plan"]["required"], {"input_bytes": 2950224, "outputs": 5736, "products": 312612})
        self.assertEqual(result["report"]["fixtures"]["passed"], 1012)
        record = self.directory / "run.json"
        record.write_text(out)
        code, out, err = self.cli("replay", EXAMPLES / "suite.json", record)
        self.assertEqual((code, json.loads(out), err), (0, {"current_decision": "PASS", "match": True}, ""))

    def test_replay_rejects_changed_bytes_without_echo(self):
        record = self.directory / "run.json"
        _, original, _ = self.cli("run", self.spec)
        for workload, saved in [(SINGLE, original + "PRIVATE"), (SINGLE + b" ", original)]:
            self.spec.write_bytes(workload)
            record.write_text(saved)
            code, out, err = self.cli("replay", self.spec, record)
            self.assertEqual((code, json.loads(out)["match"], err), (1, False, ""))
            self.assertNotIn("PRIVATE", out)

    def test_fail_closed_and_redacted(self):
        with patch("tools.pico.plaintext_ready", return_value=False), patch("tools.pico.export") as export:
            self.assertEqual(self.cli("run", self.spec)[:2], (2, ""))
            export.assert_not_called()
        self.spec.write_bytes(b"PRIVATE_DATA")
        for request in (("run", self.spec), ("replay", self.spec), ("PRIVATE",), ("plan", "PRIVATE")):
            code, out, err = self.cli(*request)
            self.assertEqual((code, out), (2, ""))
            self.assertNotRegex(err, "PRIVATE|Traceback")
        with patch("tools.pico.build_report", side_effect=ValueError("PRIVATE")):
            code, out, err = self.cli("run", EXAMPLES / "single.json")
            self.assertEqual((code, out), (2, ""))
            self.assertNotIn("PRIVATE", err)

    def test_failed_accuracy_is_not_a_pass(self):
        with patch("tools.validation_report._plaintext", return_value=[(0, 12345.6789), (1, 0.0)]):
            code, out, err = self.cli("run", self.spec)
        self.assertEqual((code, json.loads(out)["decision"], err), (1, "FAIL", ""))
        self.assertNotRegex(out, "12345.6789|PRIVATE")
