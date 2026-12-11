"""Offline structural checks for saved plaintext records. Never generate fixtures."""

import hashlib
import json
import re

from tools.fixtures import REVISION
from tools.report_checks import compare_reports, validate_report
from tools.verify_fixtures import SUITE_SHA256
from tools.workload import parse_workload, strict_json


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")


def _check(condition):
    if not condition:
        raise ValueError("Invalid plaintext record")


def check_record(raw, *, workload=None, expected_sha256=None):
    """Bind to the original spec and/or an external digest when supplied."""
    if expected_sha256 is not None:
        _check(sha(raw) == expected_sha256)
    record = strict_json(raw)
    _check(type(record) is dict and record.keys() == {
        "version", "mode", "workload_sha256", "plan", "manifest", "report", "decision"
    })
    _check(record["mode"] == "synthetic_plaintext" and encode(record) == raw)
    manifest = record["manifest"]
    _check(type(manifest) is dict and manifest.keys() == {
        "generator", "index_sha256", "report_sha256", "source_sha256",
        "python", "implementation", "os", "arch",
    })
    _check(manifest["generator"] == REVISION)
    for digest in (record["workload_sha256"], manifest["index_sha256"],
                   manifest["report_sha256"], manifest["source_sha256"]):
        _check(type(digest) is str and re.fullmatch("[0-9a-f]{64}", digest))
    for field in ("implementation", "os", "arch"):
        value = manifest[field]
        _check(type(value) is str and re.fullmatch("[A-Za-z0-9_.-]{1,64}", value))
    _check(type(manifest["python"]) is str and re.fullmatch(
        r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}(?:(?:a|b|rc)[0-9]+)?", manifest["python"]))

    plan = record["plan"]
    _check(type(plan) is dict and type(plan.get("limits")) is dict)
    if workload is None:
        # Comparisons have no original workload bytes. Rebuild the declared plan.
        policy = {"max_" + key: value for key, value in plan["limits"].items()}
        policy["accuracy"] = plan["accuracy"]
        if record["version"] == 2:
            policy["require_suite"] = plan["require_suite"]
        workload = encode({"version": record["version"], "operation": plan["operation"],
                           "fixture": plan["fixture"], "policy": policy})
    else:
        _check(record["workload_sha256"] == sha(workload))
    spec = parse_workload(workload)
    _check(type(record["version"]) is int and record["version"] == spec.version)
    _check(encode(plan) == encode(spec.plan()))
    _check(not plan["exceeded"] and plan.get("scope_allowed", True))
    single = spec.fixture != "suite"
    if not single:
        _check(manifest["index_sha256"] == SUITE_SHA256)
    report = record["report"]
    _check(sha(encode(report)) == manifest["report_sha256"])
    validate_report(report, single_fixture_id=spec.fixture if single else None)
    _check(report["source"] == "local_fsum" and report["status"] == record["decision"])
    _check(record["decision"] in ("PASS", "FAIL"))
    return record


def compare_saved(before, after):
    """Accept two full-suite reports or two records with the same declared policy."""
    left, right = strict_json(before), strict_json(after)
    _check(type(left) is dict and type(right) is dict)
    if "manifest" in left or "manifest" in right:
        a, b = check_record(before), check_record(after)
        _check(encode(a["plan"]) == encode(b["plan"]))
        left, right = a["report"], b["report"]
    changes = compare_reports(left, right)
    return {"comparison": changes, "before_status": left["status"], "after_status": right["status"]}
