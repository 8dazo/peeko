"""List, plan, run or exactly replay a local synthetic plaintext workload."""

import argparse
import hashlib
import json
import platform
import stat
import sys
import tempfile
from pathlib import Path

from tools.check_gates import load, plaintext_ready
from tools.cli_display import catalogue, summary
from tools.fixtures import BATCHES, CASES, DIMENSIONS, REVISION, export
from tools.replay import replay_result
from tools.report_checks import validate_report
from tools.validation_report import build_report
from tools.verify_fixtures import SUITE_SHA256
from tools.workload import parse_workload


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")


def _read(path, limit):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Expected a regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError("Invalid file size")
    return data


def _source_digest():
    sources = ("accuracy", "check_gates", "cli_display", "fixtures", "output_map", "pico",
               "replay", "report_checks",
               "validation_report", "verify_fixtures", "workload")
    return _sha(_encode({name: _sha(Path(__file__).with_name(name + ".py").read_bytes())
                         for name in sources}))


def evaluate(raw: bytes, *, plan_only=False):
    """Return only a bounded plan or a verified plaintext decision with provenance."""
    if not plaintext_ready(*load()):
        raise PermissionError("Plaintext work is on hold")
    workload = parse_workload(raw)
    plan = workload.plan()
    result = {"version": workload.version, "mode": "synthetic_plaintext",
              "workload_sha256": _sha(raw), "plan": plan}
    if plan["exceeded"]:
        return dict(result, decision="LIMIT_EXCEEDED")
    if not plan.get("scope_allowed", True):
        return dict(result, decision="SCOPE_REJECTED")
    if plan_only:
        return dict(result, decision="WITHIN_LIMITS")

    single = workload.fixture != "suite"
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / "fixtures"
        digest = export(directory, workload.specs)
        if not single and digest != SUITE_SHA256:
            raise ValueError("Suite identity changed")
        if single and not (directory / "SHA256SUMS").read_bytes().endswith(
                f"  {workload.fixture}/manifest.json\n".encode("ascii")):
            raise ValueError("Unexpected fixture identity")
        report = build_report(directory, single_index_sha256=digest if single else None)
        validate_report(report, single_fixture_id=workload.fixture if single else None)
        if report["source"] != "local_fsum" or report["outputs"]["expected"] != plan["required"]["outputs"]:
            raise ValueError("Workload and report disagree")

    result["manifest"] = {
        "generator": REVISION, "index_sha256": digest, "report_sha256": _sha(_encode(report)),
        "source_sha256": _source_digest(), "python": platform.python_version(),
        "implementation": sys.implementation.name, "os": platform.system(), "arch": platform.machine(),
    }
    result["report"] = report
    result["decision"] = "PASS" if report["status"] == "PASS" else "FAIL"
    return result


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error("Invalid arguments. Use --help for syntax.")


def main(argv=None):
    parser = _Parser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    descriptions = {
        "list": "Browse approved synthetic fixtures without generating data",
        "plan": "Check resource and coverage limits before execution",
        "run": "Validate synthetic scores and return a run record",
        "replay": "Compare an earlier JSON run record byte for byte",
    }
    for command, description in descriptions.items():
        sub = commands.add_parser(command, help=description, allow_abbrev=False)
        sub.add_argument("--format", choices=("json", "text"), default="json",
                         help="Only JSON run output can be replayed")
        if command == "list":
            sub.add_argument("--dimension", type=int, choices=DIMENSIONS)
            sub.add_argument("--batch", type=int, choices=(1, *BATCHES))
            sub.add_argument("--case", choices=(*CASES, "batch"))
        else:
            sub.add_argument("workload", type=Path, help="Local v1 or v2 JSON specification")
            if command == "replay":
                sub.add_argument("record", type=Path, help="Exact earlier JSON run stdout")
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            if not plaintext_ready(*load()):
                raise PermissionError("Plaintext work is on hold")
            result = catalogue(args.dimension, args.batch, args.case)
            accepted = True
        else:
            raw = _read(args.workload, 4096)
            prior = _read(args.record, 131072) if args.command == "replay" else None
            result = evaluate(raw, plan_only=args.command == "plan")
            accepted = result["decision"] in ("PASS", "WITHIN_LIMITS")
            if prior is not None:
                result = replay_result(prior, result, _encode(result))
                accepted = result["match"] and accepted
        output = summary(result) + "\n" if args.format == "text" else _encode(result).decode("ascii")
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError):
        print("Unavailable. Check plaintext authorization, workload, files and integrity.", file=sys.stderr)
        return 2
    sys.stdout.write(output)
    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
