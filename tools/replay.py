"""Diagnose a byte mismatch without emitting untrusted record content."""

from tools.workload import strict_json


def _same(left, right):
    # JSON booleans compare equal to integers in Python. Keep the types distinct.
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(_same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


def _changes(prior, current):
    if "manifest" not in current:
        return ["current_refusal"]
    if (type(prior) is not dict or prior.keys() != current.keys()
            or type(prior["manifest"]) is not dict
            or prior["manifest"].keys() != current["manifest"].keys()
            or type(prior["plan"]) is not dict or type(prior["report"]) is not dict):
        return ["invalid_record"]
    changes = []
    if any(not _same(prior[k], current[k]) for k in ("version", "mode", "workload_sha256")):
        changes.append("specification")
    if not _same(prior["plan"], current["plan"]):
        changes.append("plan")
    old, new = prior["manifest"], current["manifest"]
    groups = {
        "source": ("source_sha256",),
        "environment": ("python", "implementation", "os", "arch"),
        "fixtures": ("generator", "index_sha256"),
        "report": ("report_sha256",),
    }
    for category, fields in groups.items():
        if any(not _same(old[k], new[k]) for k in fields):
            changes.append(category)
    if "report" not in changes and not _same(prior["report"], current["report"]):
        changes.append("report")
    if prior["decision"] != current["decision"]:
        changes.append("decision")
    return changes or ["serialization"]


def replay_result(raw, current, encoded):
    """Only exact original stdout for an actual run can match."""
    matched = raw == encoded and "manifest" in current
    result = {"match": matched, "current_decision": current["decision"]}
    if not matched:
        try:
            result["differences"] = _changes(strict_json(raw), current)
        except (ValueError, RecursionError, OverflowError):
            result["differences"] = ["invalid_record"]
    return result
