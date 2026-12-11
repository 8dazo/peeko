"""Read-only verification of Pico v1 synthetic plaintext exports."""

import argparse
import hashlib
import json
import math
import re
import stat
import struct
from fractions import Fraction
from pathlib import Path

from tools.check_gates import load, plaintext_ready

# Reviewed full export in docs/research/g0-plaintext-fixtures.md, independent of the input.
SUITE_SHA256 = "da31cb37aca230e991e01d19813d262f7812db3bbefbc100bffac3d0a51b7a6e"
INDEX_ROW = re.compile(
    r"([0-9a-f]{64})  (d(8|32|50|128)-b(1|32|128|1024)-"
    r"(sparse|signed|cancellation|extrema|bias|batch)-([0-4][0-9]))/manifest\.json"
)
PAYLOADS = {"X.bin", "W.bin", "b.bin", "reference.txt"}


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _directory(path):
    if not stat.S_ISDIR(path.lstat().st_mode):
        raise ValueError("Expected a directory without symlinks")


def _members(path, expected):
    missing = set(expected)
    for child in path.iterdir():
        if child.name not in missing:
            raise ValueError("Unexpected directory entry")
        missing.remove(child.name)
    if missing:
        raise ValueError("Missing directory entry")


def _read(path, limit):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise ValueError(f"Invalid file type or size for {path.name}")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) != info.st_size:
        raise ValueError(f"File size changed for {path.name}")
    return data


def _numbers(data, count):
    if len(data) != 8 * count:
        raise ValueError("Incorrect binary64 payload length")
    values = struct.unpack(f"<{count}d", data)
    if any(not math.isfinite(v) or abs(v) > 1 for v in values):
        raise ValueError("Invalid binary64 input")
    return values


def _check_scores(files, d, batch):
    x = _numbers(files["X.bin"], d * batch)
    weights = tuple(map(Fraction, _numbers(files["W.bin"], d)))
    bias = Fraction(_numbers(files["b.bin"], 1)[0])
    expected = bytearray()
    for start in range(0, len(x), d):
        score = bias
        for value, weight in zip(x[start:start + d], weights, strict=True):
            score += Fraction(value) * weight
        expected.extend(f"{score.numerator}/{score.denominator}\n".encode("ascii"))
    if expected != files["reference.txt"]:
        raise ValueError("Reference bytes disagree with exact affine scores")


def _verify_fixture(folder, digest, d, batch, case, index):
    _directory(folder)
    _members(folder, PAYLOADS | {"manifest.json"})
    manifest = _read(folder / "manifest.json", 16_384)
    if _digest(manifest) != digest:
        raise ValueError("Manifest checksum mismatch")
    limits = {"X.bin": 8 * d * batch, "W.bin": 8 * d, "b.bin": 8, "reference.txt": 128 * batch}
    files = {name: _read(folder / name, limit) for name, limit in limits.items()}

    # Reconstruct the only legal v1 serialization from the index and actual files.
    # Exact equality also rejects duplicate JSON keys, type coercions and extra fields.
    expected = {
        "schema_version": 1, "fixture_id": folder.name, "case": case, "index": index,
        "D": d, "B": batch, "O": 1, "seed": 42, "generator_revision": "pico-plaintext-v1",
        "dtype": "binary64", "byte_order": "little", "layout": "row-major",
        "packing_revision": "logical-trailing-zero-v1", "slot_count": batch + 1,
        "output_slots": list(range(batch)), "unused_slots": [batch],
        "files": {name: {"bytes": len(data), "sha256": _digest(data)}
                  for name, data in files.items()},
    }
    canonical = json.dumps(expected, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    if manifest != canonical:
        raise ValueError("Noncanonical manifest, invalid layout or payload mismatch")
    _check_scores(files, d, batch)
    return files


def verified_fixtures(directory: Path, *, single_index_sha256: str | None = None):
    """Yield checked metadata and payloads in memory. Exhaust before publishing any result."""
    _directory(directory)
    single = single_index_sha256 is not None
    trusted = single_index_sha256 if single else SUITE_SHA256
    if not isinstance(trusted, str) or not re.fullmatch("[0-9a-f]{64}", trusted):
        raise ValueError("Expected a trusted lowercase SHA-256 digest")
    raw = _read(directory / "SHA256SUMS", 128 if single else 128 * 1012)
    if _digest(raw) != trusted:
        raise ValueError("Index does not match the trusted digest")
    lines = raw.decode("ascii").split("\n")
    if lines.pop() != "" or len(lines) != (1 if single else 1012):
        raise ValueError("Invalid index length or termination")
    entries = {}
    for line in lines:
        match = INDEX_ROW.fullmatch(line)
        if not match:
            raise ValueError("Invalid index entry")
        digest, name, d, batch, case, index = match.groups()
        if name in entries or (case == "batch") != (batch != "1") or (case == "batch" and index != "00"):
            raise ValueError("Duplicate or inconsistent fixture ID")
        entries[name] = (digest, int(d), int(batch), case, int(index))
    _members(directory, set(entries) | {"SHA256SUMS"})
    for name, entry in entries.items():
        try:
            files = _verify_fixture(directory / name, *entry)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
        _, d, batch, case, _ = entry
        yield name, d, batch, case, files


def verify(directory: Path, *, single_index_sha256: str | None = None) -> int:
    """Return the verified fixture count or raise ValueError/OSError on failure."""
    return sum(1 for _ in verified_fixtures(directory, single_index_sha256=single_index_sha256))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--single-index-sha256", help="Trusted SHA256SUMS digest for one fixture only")
    args = parser.parse_args()
    try:
        if not plaintext_ready(*load()):
            parser.error("G0 plaintext authorization unavailable")
        count = verify(args.directory, single_index_sha256=args.single_index_sha256)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"Verified {count} synthetic plaintext fixture(s)")


if __name__ == "__main__":
    main()
