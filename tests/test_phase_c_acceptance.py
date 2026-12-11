"""End-to-end acceptance for the bounded synthetic workflow and portable evidence."""

import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from tools import batches, pico
from tools.run_records import encode, sha

ROOT = Path(__file__).resolve().parents[1]
SINGLE = ROOT / "examples/phase-b/single.json"
SUITE = ROOT / "examples/phase-b/suite-v2.json"
GROUP = ROOT / "examples/phase-c/workloads.json"
PASS = ROOT / "examples/phase-c/passing.json"
FAIL = ROOT / "examples/phase-c/failing.json"


class BatchAcceptance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "PRIVATE"
        self.saved = self.root / "bundle.json"

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, "-m", "tools.pico", *map(str, args)],
                           cwd=ROOT, capture_output=True, timeout=90)
        self.assertEqual(p.returncode, code, p.stderr[:200])
        for secret in (b"PRIVATE", b"0.169908", b"1.169908", b"Traceback", b'"slots"'):
            self.assertNotIn(secret, p.stdout + p.stderr)
        if code == 2:
            self.assertTrue(p.stderr)
            self.assertFalse(p.stdout)
        else:
            self.assertFalse(p.stderr)
        return p.stdout

    def test_inline_group_receipt_and_replay(self):
        receipt = json.loads(self.cli("batch", GROUP, "--output", self.saved))
        data = self.saved.read_bytes()
        self.assertEqual(receipt, {"saved": True, "sha256": sha(data)})
        jobs = json.loads(data)["jobs"]
        self.assertEqual([j["record"]["plan"]["fixture"] for j in jobs],
                         ["d8-b1-signed-00", "d32-b1-bias-00"])
        self.assertEqual(data, self.cli("batch", GROUP))
        for command in ("verify-bundle", "replay-bundle"):
            self.cli(command, self.saved, "--sha256", receipt["sha256"])
            self.cli(command, self.saved, "--sha256", "0" * 64, code=2)
        self.cli("batch", GROUP, "--output", self.saved, code=2)
        self.assertEqual(data, self.saved.read_bytes())
        self.assertIn(b"2 workloads", self.cli("batch", GROUP, "--format=text"))
        self.cli("replay-bundle", self.saved, "--observations", PASS, PASS, code=2)

    def test_mixed_version_batch_and_suite(self):
        data = self.cli("batch", SINGLE, SUITE)
        self.saved.write_bytes(data)
        records = [entry["record"] for entry in json.loads(data)["jobs"]]
        self.assertEqual([r["version"] for r in records], [1, 2])
        self.assertEqual(records[1]["report"]["fixtures"]["passed"], 1012)
        self.assertEqual(records[1]["report"]["outputs"]["in_passing_fixtures"], 5736)
        self.cli("verify-bundle", self.saved, "--sha256", sha(data))
        self.cli("replay-bundle", self.saved, "--sha256", sha(data))

    def test_complete_observation_workflow(self):
        self.cli("validate", SINGLE)
        self.cli("plan", SINGLE)
        self.cli("check", SINGLE, PASS, "--output", self.root / "pass")
        self.cli("check", SINGLE, FAIL, "--output", self.root / "fail", code=1)
        delta = json.loads(self.cli("compare", self.root / "pass", self.root / "fail", code=1))
        self.assertTrue(delta["comparison"]["regression"])
        args = ("batch", SINGLE, SINGLE, "--observations", FAIL, PASS)
        self.cli(*args, "--output", self.saved, code=1)
        data = self.saved.read_bytes()
        self.assertEqual(json.loads(data)["counts"], {"PASS": 1, "FAIL": 1, "INCOMPLETE": 0})
        for entry, label in zip(json.loads(data)["jobs"], ["fail", "pass"], strict=True):
            self.assertEqual(entry["workload_json"].encode(), SINGLE.read_bytes())
            self.assertEqual(encode(entry["record"]), (self.root / label).read_bytes())
        self.assertTrue(json.loads(self.cli("verify-bundle", self.saved, code=1))["consistent"])
        self.cli("replay-bundle", self.saved, code=2)
        self.cli("replay-bundle", self.saved, "--observations", PASS, FAIL, code=2)
        self.assertTrue(json.loads(self.cli("replay-bundle", self.saved,
                                            "--observations", FAIL, PASS, code=1))["match"])
        self.path.write_bytes(PASS.read_bytes() + b" ")
        self.cli("replay-bundle", self.saved, "--observations", FAIL, self.path, code=2)
        self.cli("batch", SINGLE, SINGLE, "--observations", PASS, code=2)
        self.cli("batch", SINGLE, "--observations", PASS, "--observations", FAIL, code=2)

    def test_incomplete_and_empty_evidence_never_pass(self):
        self.path.write_bytes(encode(dict(json.loads(PASS.read_bytes()), observations=[])))
        data = self.cli("batch", SINGLE, SINGLE, "--observations", PASS, self.path, code=1)
        self.assertEqual(json.loads(data)["decision"], "INCOMPLETE")
        self.saved.write_bytes(data)
        self.cli("verify-bundle", self.saved, code=1)
        self.cli("replay-bundle", self.saved, "--observations", PASS, self.path, code=1)
        self.assertEqual(json.loads(self.cli("batch", SINGLE, SINGLE,
                                             "--observations", self.path, FAIL, code=1))["decision"], "FAIL")

    def test_preflight_and_no_partial_publication(self):
        bad = json.loads(SINGLE.read_bytes())
        bad["policy"]["max_outputs"] = 0
        self.path.write_bytes(encode(bad))
        with patch("tools.pico.export") as generate, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            def run(*args):
                return pico.main([*map(str, args), "--output", str(self.saved)])

            self.assertEqual(run("batch", SINGLE, self.path), 2)
            self.assertEqual(run("batch", SINGLE, SINGLE, "--observations", PASS, self.path), 2)
            self.assertFalse(self.saved.exists())
            bad["policy"].update(max_outputs=1, max_products=7)
            self.path.write_bytes(encode(bad))
            self.assertEqual(run("batch", SINGLE, self.path), 1)
            refusal = json.loads(self.saved.read_bytes())
            self.assertEqual(refusal["checks"][1]["exceeded"], ["products"])
            self.assertNotIn("jobs", refusal)
            generate.assert_not_called()
        self.cli("verify-bundle", self.saved, code=2)
        self.assertIn(b"no execution", self.cli("batch", SUITE, SUITE, SINGLE, "--format=text", code=1))
        scoped = dict(json.loads(SUITE.read_bytes()), fixture=bad["fixture"])
        self.path.write_bytes(encode(scoped))
        self.assertIn(b"scope", self.cli("batch", SINGLE, self.path, "--format=text", code=1))

    def test_group_and_bundle_boundaries(self):
        self.cli("batch", *([SINGLE] * 17), code=2)
        group = json.loads(GROUP.read_bytes())
        for value in (dict(group, version=True), dict(group, workloads=[]), dict(group, PRIVATE=1),
                      dict(group, workloads=["PRIVATE"]), dict(group, workloads=group["workloads"] * 9)):
            self.path.write_bytes(encode(value))
            self.cli("batch", self.path, code=2)
        self.path.write_bytes(b'{"version":1,' + GROUP.read_bytes()[1:])
        self.cli("batch", self.path, code=2)
        self.path.write_bytes(b"x" * (batches.MAX_BUNDLE_BYTES + 1))
        self.cli("batch", self.path, code=2)
        self.cli("verify-bundle", self.path, code=2)
        self.saved.symlink_to(GROUP)
        self.cli("batch", self.saved, code=2)
        accepted = self.cli("batch", *([SINGLE] * 16))
        self.assertEqual(len(json.loads(accepted)["jobs"]), 16)

    def test_offline_denial_and_late_failure(self):
        self.saved.write_bytes(self.cli("batch", GROUP))
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            with patch("tools.pico.export") as generate:
                self.assertEqual(pico.main(["verify-bundle", str(self.saved)]), 0)
                with patch("tools.pico.plaintext_ready", return_value=False):
                    for cmd in ("batch", "verify-bundle", "replay-bundle"):
                        self.assertEqual(pico.main([cmd, str(GROUP if cmd == "batch" else self.saved)]), 2)
                generate.assert_not_called()
            with patch("tools.pico._execute", side_effect=[{}, OSError("PRIVATE")]):
                self.assertEqual(pico.main(["batch", str(GROUP), "--output", str(self.path)]), 2)
            self.assertFalse(self.path.exists())

    def test_bundle_integrity_and_drift(self):
        raw = self.cli("batch", GROUP)
        original = json.loads(raw)
        for data in (raw + b" ", b'{"jobs":[],' + raw[1:], raw[:-4], b"{}", b"[]", b"[" * 18 + b"]" * 18):
            self.saved.write_bytes(data)
            self.cli("verify-bundle", self.saved, code=2)
        for path, value in [(("counts", "PASS"), True), (("decision",), "FAIL"),
                            (("jobs", 0, "record_sha256"), "0" * 64),
                            (("jobs", 0, "workload_json"), SINGLE.read_text()),
                            (("jobs", 1, "record", "report", "status"), "FAIL"),
                            (("jobs", 1, "record", "manifest", "os"), "Other"),
                            (("jobs",), original["jobs"][::-1]), (("observation_sha256",), ["x"]),
                            (("PRIVATE",), "PRIVATE")]:
            changed = deepcopy(original)
            node = changed
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = value
            self.saved.write_bytes(encode(changed))
            self.cli("verify-bundle", self.saved, code=2)
        # A consistent historical source still needs its original receipt for trust.
        for entry in original["jobs"]:
            entry["record"]["manifest"]["source_sha256"] = "a" * 64
            entry["record_sha256"] = sha(encode(entry["record"]))
        original["evidence_sha256"] = sha(encode({"jobs": original["jobs"], "observation_sha256": []}))
        self.saved.write_bytes(encode(original))
        self.assertFalse(json.loads(self.cli("verify-bundle", self.saved))["source_matches"])
        self.cli("verify-bundle", self.saved, "--sha256", sha(raw), code=2)
        self.assertFalse(json.loads(self.cli("replay-bundle", self.saved, code=1))["match"])
