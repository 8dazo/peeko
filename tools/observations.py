"""Bounded local v1 synthetic observations and value-free diagnostics."""

import math
from collections import Counter

from tools.fixtures import REVISION
from tools.workload import strict_json

MAX_BYTES = 1024 * 1024
MODE = "synthetic_observations_v1"
MISSING = "missing_fixture"
FAILURES = ("missing_slots", "extra_slots", "slot_order", "outside_tolerance")


class ObservationError(ValueError):
    """Only fixed messages may be returned by the CLI."""


def parse_observations(raw, workload, workload_sha256):
    """Check the envelope and IDs before converting JSON pairs to binary64."""
    if not 0 < len(raw) <= MAX_BYTES:
        raise ObservationError("Supply 1 to 1048576 bytes of synthetic observations.")
    try:
        data = strict_json(raw, allow_floats=True)
    except (ValueError, OverflowError, RecursionError):
        raise ObservationError("Use UTF-8 JSON with unique fields and finite numbers.") from None
    if (type(data) is not dict or data.keys() != {
            "version", "generator", "workload_sha256", "observations"}
            or type(data["version"]) is not int or data["version"] != 1
            or data["generator"] != REVISION):
        raise ObservationError("Use the v1 synthetic observation envelope and generator.")
    if data["workload_sha256"] != workload_sha256:
        raise ObservationError("Observation workload digest does not match.")
    records = data["observations"]
    sizes = {s.fixture_id: s.batch + 1 for s in workload.specs}
    if type(records) is not list or len(records) > len(sizes):
        raise ObservationError("Supply a bounded list of fixture records.")
    result = {}
    for item in records:
        if type(item) is not dict or item.keys() != {"fixture", "slots"}:
            raise ObservationError("Each observation requires only fixture and slots.")
        name, slots = item["fixture"], item["slots"]
        if type(name) is not str or name not in sizes or name in result:
            raise ObservationError("Use unique fixture IDs selected by this workload.")
        if type(slots) is not list or len(slots) > sizes[name] + 1:
            raise ObservationError("Supply a bounded list of physical slot pairs.")
        vector = []
        for pair in slots:
            if (type(pair) is not list or len(pair) != 2 or type(pair[0]) is not int
                    or type(pair[1]) not in (int, float)):
                raise ObservationError("Each slot needs an integer index and a real number.")
            try:
                value = float(pair[1])
            except OverflowError:
                raise ObservationError("Use finite binary64 observations.") from None
            if not math.isfinite(value):
                raise ObservationError("Use finite binary64 observations.")
            vector.append((pair[0], value))
        result[name] = vector
    return result


def diagnostics(workload, observations, report):
    """Classify the existing OutputMap verdict without making another accuracy decision."""
    failed = set(report["failed_fixture_ids"])
    issues = {}
    for spec in workload.specs:
        name = spec.fixture_id
        if name not in observations:
            issues[name] = MISSING
        elif name in failed:
            vector = observations[name]
            if len(vector) < spec.layout.slot_count:
                issues[name] = "missing_slots"
            elif len(vector) > spec.layout.slot_count:
                issues[name] = "extra_slots"
            elif any(slot != i for i, (slot, _) in enumerate(vector)):
                issues[name] = "slot_order"
            else:
                issues[name] = "outside_tolerance"
    validate_diagnostics(workload, issues, report)
    return issues


def validate_diagnostics(workload, issues, report):
    """Reconcile exact missing identities against every aggregate projection."""
    if type(issues) is not dict or not issues.keys() <= {s.fixture_id for s in workload.specs}:
        raise ValueError("Invalid diagnostic IDs")
    if any(reason not in (*FAILURES, MISSING) for reason in issues.values()):
        raise ValueError("Invalid diagnostic category")
    if sorted(k for k, v in issues.items() if v != MISSING) != report["failed_fixture_ids"]:
        raise ValueError("Inconsistent failures")
    missing = [s for s in workload.specs if issues.get(s.fixture_id) == MISSING]
    for axis, groups in report["coverage"].items():
        counts = Counter(str(getattr(s, axis)) for s in missing)
        if any(counts[key] != group["missing"] for key, group in groups.items()):
            raise ValueError("Inconsistent missing fixtures")
