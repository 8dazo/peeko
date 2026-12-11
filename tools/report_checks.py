"""Check in-memory plaintext summaries and compare compatible pinned suites."""

from collections import Counter
from itertools import combinations

from tools.fixtures import suite

_FIELDS = {"schema_version", "scope", "source", "status", "fixtures", "outputs",
           "coverage", "failed_fixture_ids"}
_COUNTS = {"expected", "passed", "failed", "missing"}
_AXES = ("dimension", "batch", "case")


def _require(condition):
    if not condition:
        raise ValueError("Inconsistent plaintext report")


def _keys(obj, expected):
    _require(type(obj) is dict and obj.keys() == expected)


def _counts(obj, keys):
    _keys(obj, keys)
    _require(all(type(n) is int and n >= 0 for n in obj.values()))


def _check_missing(coverage, available):
    # Missing IDs are private. Check that the two sets of margins can coexist.
    # Each remaining fixture occupies one dimension and one case (or batch size).
    dims = coverage["dimension"]
    groups = {k: v for k, v in coverage["case"].items() if k != "batch"}
    groups.update({k: v for k, v in coverage["batch"].items() if k != "1"})
    for size in range(1, len(dims) + 1):
        for subset in combinations(dims, size):
            missing = sum(dims[d]["missing"] for d in subset)
            capacity = sum(min(counts["missing"], sum(available[d, group] for d in subset))
                           for group, counts in groups.items())
            _require(missing <= capacity)


def validate_report(report, *, single_fixture_id=None):
    """Reject malformed or contradictory aggregates. Single scope needs a trusted ID."""
    _keys(report, _FIELDS)
    _require(type(report["schema_version"]) is int and report["schema_version"] == 1)
    _require(report["source"] in ("local_fsum", "supplied_plaintext"))
    _require(report["scope"] == ("suite" if single_fixture_id is None else "single"))
    selected = [spec for spec in suite()
                if single_fixture_id is None or spec.fixture_id == single_fixture_id]
    _require(bool(selected))
    ids = report["failed_fixture_ids"]
    _require(type(ids) is list and all(type(name) is str for name in ids))
    _require(ids == sorted(set(ids)))
    failed = set(ids)
    _require(failed <= {spec.fixture_id for spec in selected})

    totals = report["fixtures"]
    _counts(totals, _COUNTS)
    _require(totals["expected"] == len(selected) and totals["failed"] == len(failed))
    _require(report["source"] != "local_fsum" or totals["missing"] == 0)
    verdict = "FAIL" if failed else "INCOMPLETE" if totals["missing"] else "PASS"
    _require(report["status"] == verdict)
    coverage = report["coverage"]
    _keys(coverage, set(_AXES))
    expected = {axis: Counter() for axis in _AXES}
    failures = {axis: Counter() for axis in _AXES}
    available = Counter()
    for spec in selected:
        dim, batch = str(spec.dimension), str(spec.batch)
        for axis, key in zip(_AXES, (dim, batch, spec.case), strict=True):
            expected[axis][key] += 1
            if spec.fixture_id in failed:
                failures[axis][key] += 1
        if spec.fixture_id not in failed:
            available[dim, spec.case if batch == "1" else batch] += 1

    for axis, groups in coverage.items():
        _keys(groups, expected[axis].keys())
        for key, counts in groups.items():
            _counts(counts, _COUNTS)
            _require(counts["expected"] == expected[axis][key])
            _require(counts["failed"] == failures[axis][key])
            _require(counts["passed"] + counts["failed"] + counts["missing"] == counts["expected"])
        for field in _COUNTS:
            _require(sum(c[field] for c in groups.values()) == totals[field])

    batches = coverage["batch"]
    for field in _COUNTS:
        _require(coverage["case"].get("batch", {}).get(field, 0)
                 == sum(c[field] for k, c in batches.items() if k != "1"))
    _check_missing(coverage, available)
    outputs = report["outputs"]
    _counts(outputs, {"expected", "in_passing_fixtures"})
    _require(outputs["expected"] == sum(spec.batch for spec in selected))
    _require(outputs["in_passing_fixtures"] == sum(int(k) * c["passed"] for k, c in batches.items()))


def compare_reports(before, after, *, single_fixture_id=None):
    """Single comparisons need a common validated fixture ID. A disappeared failure may now be missing."""
    validate_report(before, single_fixture_id=single_fixture_id)
    validate_report(after, single_fixture_id=single_fixture_id)
    if before["source"] != after["source"]:
        raise ValueError("Incompatible plaintext sources")
    old, new = (set(r["failed_fixture_ids"]) for r in (before, after))
    changes = {field: after["fixtures"][field] - before["fixtures"][field]
               for field in ("passed", "failed", "missing")}
    lost_coverage = any(
        counts["missing"] > before["coverage"][axis][key]["missing"]
        for axis, groups in after["coverage"].items() for key, counts in groups.items()
    )
    return {
        "regression": bool(new - old) or lost_coverage,
        "coverage_loss": lost_coverage,
        "fixture_deltas": changes,
        "passing_output_delta": (after["outputs"]["in_passing_fixtures"]
                                 - before["outputs"]["in_passing_fixtures"]),
        "new_failed_fixture_ids": sorted(new - old),
        "no_longer_failed_fixture_ids": sorted(old - new),
    }
