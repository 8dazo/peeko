import hashlib
import io
import json
import math
import struct
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.fixtures import Spec, export, suite
from tools.verify_fixtures import SUITE_SHA256, main, verify


def sha(data):
    return hashlib.sha256(data).hexdigest()


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "single"
        spec = Spec(8, "signed")
        self.digest = export(self.root, [spec])
        self.folder = self.root / spec.fixture_id
        self.manifest = self.folder / "manifest.json"
        self.index = self.root / "SHA256SUMS"

    def check(self, digest):
        return verify(self.root, single_index_sha256=digest)

    def reindex(self, raw):
        # Supply a new root in negative tests to reach checks beneath the hash chain.
        self.manifest.write_bytes(raw)
        index = f"{sha(raw)}  {self.folder.name}/manifest.json\n".encode()
        self.index.write_bytes(index)
        return sha(index)

    def rewrite_payload(self, name, data):
        (self.folder / name).write_bytes(data)
        meta = json.loads(self.manifest.read_bytes())
        meta["files"][name] = {"bytes": len(data), "sha256": sha(data)}
        return self.reindex((json.dumps(meta, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def test_full_suite_and_single_are_distinct(self):
        root = self.root.parent / "all"
        self.assertEqual(export(root, suite()), SUITE_SHA256)
        self.assertEqual(verify(root), 1012)
        with self.assertRaises(ValueError):
            verify(root, single_index_sha256=SUITE_SHA256)
        with self.assertRaises(ValueError):
            verify(self.root)
        self.assertEqual(self.check(self.digest), 1)
        for digest in ("", "0" * 64, self.digest.upper()):
            with self.assertRaises(ValueError):
                self.check(digest)

    def test_does_not_call_generator_or_modify_export(self):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        with patch("tools.fixtures.generate", side_effect=AssertionError), \
                patch("tools.fixtures.references", side_effect=AssertionError):
            self.assertEqual(self.check(self.digest), 1)
        self.assertEqual(snapshot(), before)

    def test_tampering_at_each_layer(self):
        for path in [self.index, *self.folder.iterdir()]:
            original = path.read_bytes()
            path.write_bytes(bytes([original[0] ^ 1]) + original[1:])
            with self.subTest(path=path.name), self.assertRaises(ValueError):
                self.check(self.digest)
            path.write_bytes(original)
        self.rewrite_payload("reference.txt", b"0/1\n")
        with self.assertRaisesRegex(ValueError, "trusted digest"):
            self.check(self.digest)

    def test_index_syntax_and_paths(self):
        row = self.index.read_bytes()
        for data in (b"", row * 2, row.rstrip(), row.replace(b"  ", b" "),
                     row.replace(b"  d", b"  ../d"), row.replace(b"signed", b"batch"),
                     row.replace(b"manifest.json", b"other.json"), b"\xff\n"):
            self.index.write_bytes(data)
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.check(sha(data))

    def test_rehashed_noncanonical_metadata(self):
        raw = self.manifest.read_bytes()
        for old, new in [(b'{"B":1', b'{"B":1,"B":1'), (b'"bytes":8', b'"bytes":8,"bytes":8'),
                         (b'"output_slots":[0]', b'"output_slots":[1]'),
                         (b'"unused_slots":[1]', b'"unused_slots":[0]'),
                         (b'"seed":42', b'"seed":41'), (b'"B":1', b'"B":true'),
                         (b'"D":8', b'"D":32'), (b'"little"', b'"big"'),
                         (b'"X.bin"', b'"../X.bin"'), (b'\n', b'\r\n')]:
            changed = raw.replace(old, new, 1)
            self.assertNotEqual(changed, raw)
            with self.subTest(field=old), self.assertRaisesRegex(ValueError, "Noncanonical"):
                self.check(self.reindex(changed))

    def test_rehashed_bad_inputs_and_scores(self):
        for name in ("X.bin", "W.bin", "b.bin"):
            original = (self.folder / name).read_bytes()
            for data in (original[:-1], original + b"x", *(struct.pack("<d", v) + original[8:]
                         for v in (math.nan, math.inf, -1.1))):
                with self.subTest(file=name), self.assertRaises(ValueError):
                    self.check(self.rewrite_payload(name, data))
            self.rewrite_payload(name, original)
        for data in (b"0/1\n", b"1/0\n", b"", b"1/1\r\n"):
            with self.assertRaisesRegex(ValueError, "exact affine"):
                self.check(self.rewrite_payload("reference.txt", data))

    def test_missing_extra_and_symlinks(self):
        for parent in (self.root, self.folder):
            extra = parent / "unexpected"
            extra.touch()
            with self.assertRaises(ValueError):
                self.check(self.digest)
            extra.unlink()
        payload = self.folder / "b.bin"
        elsewhere = self.root.parent / "saved"
        payload.rename(elsewhere)
        with self.assertRaises(ValueError):
            self.check(self.digest)
        payload.symlink_to(elsewhere)
        with self.assertRaises(ValueError):
            self.check(self.digest)
        other = self.root.parent / "dir"
        self.folder.rename(other)
        self.folder.symlink_to(other, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.check(self.digest)

    def test_cli_authorization_and_invalid_bundle(self):
        argv = ["verify_fixtures", str(self.root), "--single-index-sha256", self.digest]
        with patch("sys.argv", argv), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            with patch("tools.verify_fixtures.plaintext_ready", return_value=False):
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
            with patch("tools.verify_fixtures.plaintext_ready", return_value=True):
                main()
                self.index.unlink()
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
