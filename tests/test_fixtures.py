import hashlib
import json
import math
import struct
import tempfile
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

from tools.fixtures import Spec, export, generate, references, suite
from tools.output_map import OutputMap


def sha(data):
    return hashlib.sha256(data).hexdigest()


class FixtureTests(unittest.TestCase):
    def test_known_manifest_and_replay(self):
        spec = Spec(8, "signed")
        files = generate(spec)
        self.assertEqual(sha(files["manifest.json"]),
                         "49a7819ff466d1bca2005741ed913937b642da641a30fe90ecf433158d190130")
        generate(Spec(32, "bias", 49))
        self.assertEqual(files, generate(spec))

    def test_suite_coverage_and_integrity(self):
        ids, payloads, groups = set(), set(), Counter()
        index = hashlib.sha256()
        for spec in suite():
            with self.subTest(fixture=spec.fixture_id):
                d, batch = spec.dimension, spec.batch
                files = generate(spec)
                manifest = json.loads(files["manifest.json"])
                index.update(f"{sha(files['manifest.json'])}  {spec.fixture_id}/manifest.json\n".encode())
                self.assertEqual(manifest["fixture_id"], spec.fixture_id)
                ids.add(spec.fixture_id)
                groups[d, batch, spec.case] += 1
                self.assertEqual((manifest["D"], manifest["B"], manifest["O"]), (d, batch, 1))
                self.assertEqual(manifest["seed"], 42)
                self.assertEqual(set(manifest["files"]), {"X.bin", "W.bin", "b.bin", "reference.txt"})
                for name, meta in manifest["files"].items():
                    self.assertEqual(meta, {"bytes": len(files[name]), "sha256": sha(files[name])})
                x, w, b = (files[n + ".bin"] for n in ("X", "W", "b"))
                self.assertEqual((len(x), len(w), len(b)), (8*d*batch, 8*d, 8))
                payloads.add(sha(x + w + b))
                rows = {x[i:i+8*d] for i in range(0, len(x), 8*d)}
                self.assertEqual(len(rows), batch)
                refs = tuple(Fraction(line) for line in files["reference.txt"].decode("ascii").splitlines())
                self.assertEqual(len(refs), batch)
                self.assertEqual(files["reference.txt"], "".join(
                    f"{r.numerator}/{r.denominator}\n" for r in refs).encode("ascii"))
                layout = OutputMap(manifest["slot_count"], tuple(manifest["output_slots"]),
                                   tuple(manifest["unused_slots"]))
                self.assertEqual(layout, spec.layout)
                # Independent float calculation for the synthetic validator only.
                weights = struct.unpack(f"<{d}d", w)
                bias, = struct.unpack("<d", b)
                observations = [(i, math.fsum(a*c for a, c in zip(row, weights)) + bias)
                                for i, row in enumerate(struct.iter_unpack(f"<{d}d", x))]
                layout.validate(observations + [(batch, 0.0)], refs)
        self.assertEqual((len(ids), len(payloads)), (1012, 1012))
        self.assertEqual(index.hexdigest(),
                         "da31cb37aca230e991e01d19813d262f7812db3bbefbc100bffac3d0a51b7a6e")
        for d in (8, 32, 50, 128):
            for case in ("sparse", "signed", "cancellation", "extrema", "bias"):
                self.assertEqual(groups[d, 1, case], 50)
            for batch in (32, 128, 1024):
                self.assertEqual(groups[d, batch, "batch"], 1)

    def test_case_semantics(self):
        for i in range(50):
            def vector(case):
                return struct.unpack("<8d", generate(Spec(8, case, i))["X.bin"])
            self.assertEqual(sum(v != 0 for v in vector("sparse")), int(i != 0))
            self.assertLess(min(vector("signed")), 0)
            self.assertGreater(max(vector("signed")), 0)
            self.assertEqual(vector("extrema")[:2], (1.0, -1.0))
            self.assertNotEqual(struct.unpack("<d", generate(Spec(8, "bias", i))["b.bin"])[0], 0)
            ref = generate(Spec(8, "cancellation", i))["reference.txt"]
            self.assertEqual(Fraction(ref.decode()), Fraction((-1)**i * (i + 1), 2**48))

    def test_exact_oracle_and_invalid_payloads(self):
        spec = Spec(8, "bias")
        x = struct.pack("<8d", 1, 2**-54, -1, 0, 0, 0, 0, 0)
        w = struct.pack("<8d", *([1] * 8))
        b = struct.pack("<d", 0.5)
        self.assertEqual(references(spec, x, w, b), (Fraction(1, 2) + Fraction(1, 2**54),))
        for i, data in enumerate((x, w, b)):
            for bad in [data[:-1], data + b"x", *(struct.pack("<d", v) + data[8:]
                        for v in (math.nan, math.inf, -1.01, 1.01))]:
                args = [x, w, b]
                args[i] = bad
                with self.assertRaises(ValueError):
                    references(spec, *args)

    def test_invalid_spec(self):
        for args in [(7, "bias"), (8, "bias", -1), (8, "sparse", 50), (8, "unknown"),
                     (8, "signed", True), (8, "batch"), (8, "bias", 0, 32),
                     (8, "batch", 1, 32), (8, "batch", 0, 33), (8.0, "signed")]:
            with self.subTest(args=args), self.assertRaises((TypeError, ValueError)):
                Spec(*args)

    def test_export_and_refuse_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "new"
            spec = Spec(50, "extrema", 4)
            digest = export(root, [spec])
            index = (root / "SHA256SUMS").read_bytes()
            self.assertEqual(digest, sha(index))
            files = generate(spec)
            self.assertEqual(index, f"{sha(files['manifest.json'])}  {spec.fixture_id}/manifest.json\n".encode())
            for name, data in files.items():
                self.assertEqual((root / spec.fixture_id / name).read_bytes(), data)
            with self.assertRaises(FileExistsError):
                export(root, [spec])
