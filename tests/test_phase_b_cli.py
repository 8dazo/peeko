import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import suite
from tools.pico import evaluate, main
from tools.workload import parse_workload

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "phase-b"
SINGLE = EXAMPLES / "single.json"
V2 = (EXAMPLES / "suite-v2.json").read_bytes()


class ExtendedCliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / "PRIVATE"
        for module in ("pico", "validation_report"):
            gate = patch(f"tools.{module}.plaintext_ready", return_value=True)
            gate.start()
            self.addCleanup(gate.stop)

    def cli(self, *args, expected=0):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = main(list(map(str, args)))
            except SystemExit as exc:
                code = exc.code
        self.assertEqual(code, expected)
        self.assertNotRegex(out.getvalue() + err.getvalue(), "PRIVATE|Traceback|12345[.]6789")
        if code == 2:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue())
        else:
            self.assertEqual(err.getvalue(), "")
        return out.getvalue()

    def test_catalogue_matches_generator_without_execution(self):
        with patch("tools.pico.export") as export:
            data = json.loads(self.cli("list"))
            self.assertEqual(data["total"], 1012)
            self.assertEqual([f["fixture"] for f in data["fixtures"]], [s.fixture_id for s in suite()])
            self.assertEqual(len({f["fixture"] for f in data["fixtures"]}), 1012)
            filtered = self.cli("list", "--dimension", 50, "--batch", 32, "--case", "batch")
            self.assertEqual(json.loads(filtered)["fixtures"], [{
                "fixture": "d50-b32-batch-00", "case": "batch", "dimension": 50,
                "batch": 32, "input_bytes": 13208, "products": 1600}])
            self.assertEqual(json.loads(self.cli("list", "--case", "bias", "--batch", 32))["total"], 0)
            self.assertIn("d8-b32-batch-00", self.cli("list", "--batch", 32, "--format", "text"))
            export.assert_not_called()

    def test_duplicate_options_never_override(self):
        with patch("tools.pico.export") as export:
            for option, first, last in (("--dimension", 8, 50), ("--batch", 32, 128),
                                        ("--case", "bias", "signed"), ("--format", "json", "text")):
                for repeat in (first, last):
                    self.cli("list", option, first, f"{option}={repeat}", expected=2)
            self.cli("run", SINGLE, "--format=json", "--format", "text", expected=2)
            export.assert_not_called()

    def test_command_boundaries(self):
        for args in (("list", "--dimension", 9), ("list", "--case", "PRIVATE"),
                     ("run", SINGLE, "--format", "PRIVATE"), ("plan", SINGLE, "--case", "bias")):
            self.cli(*args, expected=2)
        with patch("tools.pico.plaintext_ready", return_value=False):
            self.cli("list", expected=2)

    def test_human_summary_and_failure_redaction(self):
        self.assertIn("No fixtures executed", self.cli("plan", SINGLE, "--format", "text"))
        text = self.cli("run", SINGLE, "--format", "text")
        self.assertIn("1 passed, 0 failed, 0 missing", text)
        self.assertNotIn("sha256", text)
        with patch("tools.validation_report._plaintext", return_value=[(0, 12345.6789), (1, 0.0)]):
            failure = self.cli("run", SINGLE, "--format", "text", expected=1)
            self.assertIn("Failed IDs  d8-b1-signed-00", failure)
            self.file.write_text(self.cli("run", SINGLE, expected=1))
            self.assertIn("MATCH | current decision FAIL",
                          self.cli("replay", SINGLE, self.file, "--format", "text", expected=1))

    def test_replay_categories_and_multiple_changes(self):
        raw = self.cli("run", SINGLE)
        self.file.write_text(raw)
        self.assertIn("Replay MATCH", self.cli("replay", SINGLE, self.file, "--format", "text"))
        for key, category in (("source_sha256", "source"), ("os", "environment"),
                              ("generator", "fixtures"), ("report_sha256", "report"),
                              ("index_sha256", "fixtures")):
            old = json.loads(raw)
            old["manifest"][key] = "PRIVATE"
            self.file.write_text(json.dumps(old))
            result = json.loads(self.cli("replay", SINGLE, self.file, expected=1))
            self.assertEqual(result["differences"], [category])
        old = json.loads(raw)
        old["workload_sha256"] = "PRIVATE"
        old["plan"]["fixture_count"] = True
        old["report"]["status"] = "PRIVATE"
        old["decision"] = "PRIVATE"
        self.file.write_text(json.dumps(old))
        summary = self.cli("replay", SINGLE, self.file, "--format", "text", expected=1)
        self.assertIn("specification, plan, report, decision", summary)

    def test_replay_never_accepts_noncanonical_or_invalid_record(self):
        raw = self.cli("run", SINGLE).encode()
        for data, category in [(raw + b" ", "serialization"), (b"PRIVATE", "invalid_record"),
                               (b"null", "invalid_record"), (b"\xff", "invalid_record"),
                               (raw.replace(b"{", b'{"mode":"PRIVATE",', 1), "invalid_record"),
                               (b'{"x":NaN}', "invalid_record"), (b"[" * 2000, "invalid_record")]:
            self.file.write_bytes(data)
            result = json.loads(self.cli("replay", SINGLE, self.file, expected=1))
            self.assertEqual(result["differences"], [category])
            self.assertFalse(result["match"])

    def test_all_v2_metrics_at_boundary_and_over_budget(self):
        data = json.loads(V2)
        metrics = {"input_bytes": 2950224, "outputs": 5736, "products": 312612,
                   "fixtures": 1012, "dimension": 128, "batch": 1024, "fixture_bytes": 1049608}
        with patch("tools.pico.export") as export:
            for metric, required in metrics.items():
                data["policy"]["max_" + metric] = required
            plan = evaluate(json.dumps(data).encode(), plan_only=True)["plan"]
            self.assertEqual(plan["required"], metrics)
            self.assertTrue(all(n == 0 for n in plan["remaining"].values()))
            for metric in metrics:
                data["policy"]["max_" + metric] -= 1
            self.file.write_text(json.dumps(data))
            result = json.loads(self.cli("run", self.file, expected=1))
            self.assertEqual(result["decision"], "LIMIT_EXCEEDED")
            self.assertEqual(result["plan"]["exceeded"], list(metrics))
            self.assertTrue(all(n == -1 for n in result["plan"]["remaining"].values()))
            export.assert_not_called()

    def test_v2_coverage_refusal_and_single_opt_in(self):
        data = json.loads(V2)
        data["fixture"] = "d50-b32-batch-00"
        self.file.write_text(json.dumps(data))
        with patch("tools.pico.export") as export:
            self.assertIn("SCOPE_REJECTED", self.cli("run", self.file, "--format", "text", expected=1))
            refused = json.loads(self.cli("replay", self.file, SINGLE, expected=1))
            self.assertEqual(refused["differences"], ["current_refusal"])
            export.assert_not_called()
        data["policy"]["require_suite"] = False
        result = evaluate(json.dumps(data).encode())
        self.assertEqual(result["version"], 2)
        self.assertEqual(result["decision"], "PASS")
        self.assertEqual(result["report"]["outputs"]["expected"], 32)

    def test_versions_are_strict(self):
        for key in json.loads(V2)["policy"]:
            data = json.loads(V2)
            del data["policy"][key]
            with self.assertRaises(ValueError):
                parse_workload(json.dumps(data).encode())
        for raw in (V2.replace(b"true", b"1"), V2.replace(b"1024", b"false"),
                    V2.replace(b"1024", b"0"), V2.replace(b"128", b"1.5"),
                    V2.replace(b'"version": 2', b'"version": 1'),
                    V2.replace(b"g0-real-v2", b"relaxed")):
            with self.assertRaises(ValueError):
                parse_workload(raw)
