"""Bounded ordered batches of the existing synthetic workload specifications."""

import re

from tools.observations import MODE
from tools.run_records import check_record, encode, sha
from tools.workload import WorkloadError, parse_workload, strict_json

BUNDLE_FORMAT = "pico-plaintext-bundle-v1"
MAX_BUNDLE_BYTES = 1024 * 1024
MAX_JOBS = 16
MAX_GROUP_BYTES = 65536
# At most two complete v1 suites worth of work across all jobs.
CAPS = {"fixtures": 2024, "input_bytes": 5900448, "outputs": 11472, "products": 625224}


def _bounded_json(raw):
    """Reject deep structures before canonical indentation can amplify their size."""
    def visit(value, depth):
        if depth > 16:
            raise ValueError("Batch nesting limit exceeded")
        if type(value) in (list, dict):
            for child in value.values() if type(value) is dict else value:
                visit(child, depth + 1)

    obj = strict_json(raw)
    visit(obj, 0)
    return obj


def workloads(inputs):
    """Accept explicit CLI files or one inline group. Never follow paths from JSON."""
    if len(inputs) == 1:
        obj = _bounded_json(inputs[0])
        if type(obj) is dict and "workloads" in obj:
            if (obj.keys() != {"version", "workloads"} or type(obj["version"]) is not int
                    or obj["version"] != 1 or type(obj["workloads"]) is not list
                    or not 1 <= len(obj["workloads"]) <= MAX_JOBS):
                raise WorkloadError("Use a v1 group of 1 to 16 inline workloads.")
            inputs = [encode(item) for item in obj["workloads"]]
    return parse_jobs(inputs)


def parse_jobs(inputs):
    if not 1 <= len(inputs) <= MAX_JOBS:
        raise WorkloadError("Supply 1 to 16 workloads.")
    return [(raw, parse_workload(raw)) for raw in inputs]


def preflight(jobs):
    totals = dict.fromkeys(CAPS, 0)
    checks = []
    for _, spec in jobs:
        plan = spec.plan()
        totals["fixtures"] += plan["fixture_count"]
        for key in ("input_bytes", "outputs", "products"):
            totals[key] += plan["required"][key]
        checks.append({"fixture": spec.fixture, "exceeded": plan["exceeded"],
                       "scope_allowed": plan.get("scope_allowed", True)})
    exceeded = [key for key, limit in CAPS.items() if totals[key] > limit]
    if exceeded or any(row["exceeded"] or not row["scope_allowed"] for row in checks):
        return {"decision": "BATCH_REFUSED", "checks": checks, "exceeded": exceeded,
                "required": totals, "limits": CAPS}
    return None


def _require(condition):
    if not condition:
        raise ValueError("Invalid synthetic bundle")


def bundle(jobs, records, digests):
    """Derive every summary and the ordered checksum from validated job evidence."""
    _require(type(digests) is list and len(digests) in (0, len(jobs)))
    _require(all(type(d) is str and re.fullmatch("[0-9a-f]{64}", d) for d in digests))
    entries = []
    counts = {"PASS": 0, "FAIL": 0, "INCOMPLETE": 0}
    environment = None
    for (raw, _), record in zip(jobs, records, strict=True):
        data = encode(record)
        check_record(data, workload=raw)
        _require(record["mode"] == (MODE if digests else "synthetic_plaintext"))
        current = tuple(record["manifest"][key] for key in
                        ("source_sha256", "python", "implementation", "os", "arch"))
        _require(environment is None or current == environment)
        environment = current
        counts[record["decision"]] += 1
        entries.append({"workload_json": raw.decode("utf-8"), "record": record,
                        "record_sha256": sha(data)})
    decision = "FAIL" if counts["FAIL"] else "INCOMPLETE" if counts["INCOMPLETE"] else "PASS"
    evidence = {"jobs": entries, "observation_sha256": digests}
    result = {"format": BUNDLE_FORMAT, "decision": decision, "counts": counts,
              "evidence_sha256": sha(encode(evidence)), **evidence}
    _require(len(encode(result)) <= MAX_BUNDLE_BYTES)
    return result


def verify(raw, expected_sha256=None):
    """Offline verification only. No filesystem references or numerical execution."""
    _require(0 < len(raw) <= MAX_BUNDLE_BYTES)
    if expected_sha256 is not None:
        _require(sha(raw) == expected_sha256)
    obj = _bounded_json(raw)
    _require(type(obj) is dict and obj.get("format") == BUNDLE_FORMAT)
    entries = obj["jobs"]
    _require(type(entries) is list and 1 <= len(entries) <= MAX_JOBS)
    _require(all(type(e) is dict and type(e.get("workload_json")) is str for e in entries))
    jobs = parse_jobs([e["workload_json"].encode("utf-8") for e in entries])
    _require(preflight(jobs) is None)
    expected = bundle(jobs, [e["record"] for e in entries], obj["observation_sha256"])
    _require(encode(expected) == raw)
    return expected, jobs
