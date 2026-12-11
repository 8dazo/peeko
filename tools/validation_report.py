"""Aggregate local synthetic plaintext correctness without recording raw values."""

import argparse
import json
import math
import struct
import sys
from fractions import Fraction
from pathlib import Path

from tools.check_gates import load, plaintext_ready
from tools.output_map import OutputMap
from tools.report_checks import validate_report
from tools.verify_fixtures import verified_fixtures


def _plaintext(files, dimension, batch):
    weights = struct.unpack(f"<{dimension}d", files["W.bin"])
    bias, = struct.unpack("<d", files["b.bin"])
    rows = struct.iter_unpack(f"<{dimension}d", files["X.bin"])
    values = [(i, math.fsum(x * w for x, w in zip(row, weights, strict=True)) + bias)
              for i, row in enumerate(rows)]
    values.append((batch, 0.0))
    return values


def _counts():
    return {"expected": 0, "passed": 0, "failed": 0, "missing": 0}


_UNSET = object()


def _index_records(records, limit):
    """Index only after checking each ID, before any duplicate could overwrite a row."""
    if type(records) not in (list, tuple) or len(records) > limit:
        raise ValueError("Invalid observation collection")
    indexed = {}
    for record in records:
        if type(record) is not tuple or len(record) != 2:
            raise ValueError("Expected an ID and observation pair")
        name, values = record
        if type(name) is not str or not name or name in indexed:
            raise ValueError("Invalid or duplicate observation ID")
        indexed[name] = values
    return indexed


def build_report(directory: Path, *, single_index_sha256=None, observations=None,
                 observation_records=_UNSET):
    """Prefer ordered (fixture ID, vector) records for duplicate detection."""
    try:
        return _build_report(directory, single_index_sha256, observations, observation_records)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        # Suppress underlying paths, untrusted metadata and parser diagnostics.
        raise ValueError("Report unavailable. Check authorization, fixtures and observations.") from None


def _build_report(directory, single_index_sha256, observations, records):
    if not plaintext_ready(*load()):
        raise PermissionError("Plaintext authorization unavailable")
    if records is not _UNSET:
        if observations is not None:
            raise ValueError("Ambiguous observation sources")
        observations = _index_records(records, 1 if single_index_sha256 is not None else 1012)
    elif observations is not None:
        if type(observations) is not dict or any(type(k) is not str for k in observations):
            raise TypeError("Expected an observation dictionary with string IDs")
    totals = _counts()
    coverage = {"dimension": {}, "batch": {}, "case": {}}
    failed_ids = []
    outputs = {"expected": 0, "in_passing_fixtures": 0}
    fixtures = verified_fixtures(directory, single_index_sha256=single_index_sha256)
    single_id = None
    for name, d, batch, case, files in fixtures:
        if single_index_sha256 is not None:
            single_id = name
        outputs["expected"] += batch
        if observations is not None and name not in observations:
            result = "missing"
        else:
            values = _plaintext(files, d, batch) if observations is None else observations[name]
            refs = tuple(Fraction(line) for line in files["reference.txt"].decode("ascii").splitlines())
            layout = OutputMap.synthetic(batch)
            try:
                layout.validate(values, refs)
            except (TypeError, ValueError):
                result = "failed"
                failed_ids.append(name)
            else:
                result = "passed"
                outputs["in_passing_fixtures"] += batch
        totals["expected"] += 1
        totals[result] += 1
        for axis, key in (("dimension", str(d)), ("batch", str(batch)), ("case", case)):
            counts = coverage[axis].setdefault(key, _counts())
            counts["expected"] += 1
            counts[result] += 1

    if observations is not None and len(observations) != totals["expected"] - totals["missing"]:
        raise ValueError("Unexpected observation IDs")
    status = "FAIL" if failed_ids else "INCOMPLETE" if totals["missing"] else "PASS"
    report = {
        "schema_version": 1,
        "scope": "single" if single_index_sha256 is not None else "suite",
        "source": "local_fsum" if observations is None else "supplied_plaintext",
        "status": status,
        "fixtures": totals,
        "outputs": outputs,
        "coverage": coverage,
        "failed_fixture_ids": sorted(failed_ids),
    }
    validate_report(report, single_fixture_id=single_id)
    return report


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # Argparse normally echoes unknown arguments, including accidental input data.
        super().error("Invalid report arguments")


def main():
    parser = _Parser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--single-index-sha256", help="Independently trusted single-export index digest")
    args = parser.parse_args()
    try:
        report = build_report(args.directory, single_index_sha256=args.single_index_sha256)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
