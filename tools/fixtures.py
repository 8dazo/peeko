"""Generate canonical G0 plaintext fixtures. Run with python3 -m tools.fixtures."""

import argparse
import hashlib
import json
import math
import struct
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from tools.check_gates import load, plaintext_ready
from tools.output_map import OutputMap

DIMENSIONS = (8, 32, 50, 128)
CASES = ("sparse", "signed", "cancellation", "extrema", "bias")
BATCHES = (32, 128, 1024)
SEED = 42
REVISION = "pico-plaintext-v1"


@dataclass(frozen=True)
class Spec:
    dimension: int
    case: str
    index: int = 0
    batch: int = 1

    def __post_init__(self):
        if any(type(n) is not int for n in (self.dimension, self.index, self.batch)):
            raise TypeError("Shape and index must be integers")
        if self.dimension not in DIMENSIONS or type(self.case) is not str:
            raise ValueError("Invalid dimension or case")
        if self.batch == 1:
            if self.case not in CASES or not 0 <= self.index < 50:
                raise ValueError("Invalid baseline case or index")
        elif self.batch not in BATCHES or self.case != "batch" or self.index != 0:
            raise ValueError("Invalid batch specification")

    @property
    def fixture_id(self):
        return f"d{self.dimension}-b{self.batch}-{self.case}-{self.index:02d}"

    @property
    def layout(self):
        # One explicit trailing zero for a plaintext padding check.
        return OutputMap(self.batch + 1, tuple(range(self.batch)), (self.batch,))


def suite():
    for d in DIMENSIONS:
        for case in CASES:
            for index in range(50):
                yield Spec(d, case, index)
        for batch in BATCHES:
            yield Spec(d, "batch", batch=batch)


def _arrays(spec):
    d = spec.dimension
    domain = f"{REVISION}/{SEED}/{spec.fixture_id}".encode("ascii")
    count = d * (spec.batch + 1)
    stream = hashlib.shake_256(domain).digest(4 * count)
    values = [n / 2**31 for (n,) in struct.iter_unpack("<i", stream)]
    w, x = values[:d], values[d:]
    bias = 0.0
    if spec.case == "sparse":
        x = [0.0] * d
        if spec.index:
            x[spec.index % d] = spec.index / 64
    elif spec.case == "signed":
        x[:2] = [0.5, -0.5]
    elif spec.case == "cancellation":
        # Opposite large terms leave a known, alternating, nonzero residual.
        delta = (-1)**spec.index * (spec.index + 1) / 2**48
        x = [0.5, -0.5 + delta] + [0.0] * (d - 2)
        w[:2] = [1.0, 1.0]
    elif spec.case == "extrema":
        x[:2] = [1.0, -1.0]
        w[:2] = [1.0, -1.0]
    elif spec.case == "bias":
        bias = (-1)**spec.index * (spec.index + 1) / 64
    else:
        for row in range(spec.batch):
            x[row * d] = row / 1024
    return {"X": x, "W": w, "b": [bias]}


def _decode(data, count):
    if len(data) != count * 8:
        raise ValueError("Unexpected payload length")
    values = struct.unpack(f"<{count}d", data)
    if any(not math.isfinite(v) or abs(v) > 1 for v in values):
        raise ValueError("Invalid binary64 input")
    return values


def references(spec: Spec, x: bytes, w: bytes, b: bytes) -> tuple[Fraction, ...]:
    """Compute row scores from the actual supplied bytes without float accumulation."""
    d = spec.dimension
    inputs = _decode(x, d * spec.batch)
    weights = tuple(map(Fraction.from_float, _decode(w, d)))
    bias = Fraction.from_float(_decode(b, 1)[0])
    return tuple(
        sum((Fraction.from_float(inputs[start + j]) * weight
             for j, weight in enumerate(weights)), bias)
        for start in range(0, len(inputs), d)
    )


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def generate(spec: Spec) -> dict[str, bytes]:
    files = {name + ".bin": struct.pack(f"<{len(values)}d", *values)
             for name, values in _arrays(spec).items()}
    refs = references(spec, files["X.bin"], files["W.bin"], files["b.bin"])
    files["reference.txt"] = "".join(
        f"{r.numerator}/{r.denominator}\n" for r in refs
    ).encode("ascii")
    layout = spec.layout
    manifest = {
        "schema_version": 1, "fixture_id": spec.fixture_id, "case": spec.case,
        "D": spec.dimension, "B": spec.batch, "O": 1, "index": spec.index,
        "seed": SEED, "generator_revision": REVISION,
        "dtype": "binary64", "byte_order": "little", "layout": "row-major",
        "packing_revision": "logical-trailing-zero-v1", "slot_count": layout.slot_count,
        "output_slots": layout.output_slots, "unused_slots": layout.unused_slots,
        "files": {k: {"bytes": len(v), "sha256": _sha(v)} for k, v in files.items()},
    }
    files["manifest.json"] = (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n").encode()
    return files


def export(directory: Path, specs) -> str:
    """Write new directories only. Publish the index after verifying every file."""
    directory.mkdir(parents=True, exist_ok=False)
    lines = []
    for spec in specs:
        target = directory / spec.fixture_id
        target.mkdir()
        files = generate(spec)
        for name, data in files.items():
            path = target / name
            with path.open("xb") as f:
                f.write(data)
            if path.read_bytes() != data:
                raise OSError(f"Readback failed for {spec.fixture_id}/{name}")
        lines.append(f"{_sha(files['manifest.json'])}  {spec.fixture_id}/manifest.json\n")
    index = "".join(lines).encode("ascii")
    with (directory / "SHA256SUMS").open("xb") as f:
        f.write(index)
    return _sha(index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New local output directory")
    parser.add_argument("--all", action="store_true", help="Export all baseline and batch cases")
    parser.add_argument("--dimension", type=int, choices=DIMENSIONS)
    parser.add_argument("--case", choices=CASES + ("batch",))
    parser.add_argument("--index", type=int)
    parser.add_argument("--batch", type=int, choices=(1, *BATCHES))
    args = parser.parse_args()
    if not plaintext_ready(*load()):
        parser.error("G0 plaintext authorization unavailable")
    if args.all and any(v is not None for v in (args.dimension, args.case, args.index, args.batch)):
        parser.error("--all cannot be combined with individual fixture options")
    try:
        specs = suite() if args.all else [Spec(
            args.dimension or 8, args.case or "signed", args.index or 0, args.batch or 1
        )]
        digest = export(args.destination, specs)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"SHA256SUMS sha256={digest}")


if __name__ == "__main__":
    main()
