"""Inspect and run local synthetic plaintext workloads and check saved results."""

import argparse
import os
import platform
import stat
import sys
import tempfile
from pathlib import Path

from tools import batches
from tools.check_gates import load, plaintext_ready
from tools.cli_display import catalogue, summary
from tools.fixtures import BATCHES, CASES, DIMENSIONS, REVISION, export
from tools.observations import MAX_BYTES, MODE, ObservationError, diagnostics, parse_observations
from tools.replay import replay_result
from tools.report_checks import validate_report
from tools.validation_report import build_report
from tools.verify_fixtures import SUITE_SHA256
from tools.workload import WorkloadError, parse_workload
from tools.run_records import check_record, compare_saved, encode as _encode, sha as _sha


def _publish(path, data):
    """Link a complete private file into place without replacing an existing entry."""
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        source = Path(staging) / "result"
        with open(source, "xb", opener=lambda name, flags: os.open(name, flags, 0o600)) as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(source, path)


def _read(path, limit, *, workload=False):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Expected a regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if workload and (not data or len(data) > limit):
        raise WorkloadError("Supply a workload of 1 to 4096 bytes.")
    if not data or len(data) > limit:
        raise ValueError("Invalid file size")
    return data


def _source_digest():
    sources = ("accuracy", "batches", "check_gates", "cli_display", "fixtures", "observations",
               "output_map", "pico", "replay", "report_checks", "run_records",
               "validation_report", "verify_fixtures", "workload")
    return _sha(_encode({name: _sha(Path(__file__).with_name(name + ".py").read_bytes())
                         for name in sources}))


def _planned_record(raw, workload, supplied):
    return {"version": workload.version, "mode": MODE if supplied else "synthetic_plaintext",
            "workload_sha256": _sha(raw), "plan": workload.plan()}


def evaluate(raw: bytes, *, plan_only=False, observation_path=None):
    """Return only a bounded plan or a verified plaintext decision with provenance."""
    if not plaintext_ready(*load()):
        raise PermissionError("Plaintext work is on hold")
    workload = parse_workload(raw)
    supplied = observation_path is not None
    result = _planned_record(raw, workload, supplied)
    plan = result["plan"]
    if plan["exceeded"]:
        return dict(result, decision="LIMIT_EXCEEDED")
    if not plan.get("scope_allowed", True):
        return dict(result, decision="SCOPE_REJECTED")
    if plan_only:
        return dict(result, decision="WITHIN_LIMITS")

    observations = None
    if supplied:
        observations = parse_observations(_read(observation_path, MAX_BYTES), workload,
                                          result["workload_sha256"])
    return _execute(workload, result, observations)


def _execute(workload, result, observations):
    plan = result["plan"]
    supplied = observations is not None
    single = workload.fixture != "suite"
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp) / "fixtures"
        digest = export(directory, workload.specs)
        if not single and digest != SUITE_SHA256:
            raise ValueError("Suite identity changed")
        if single and not (directory / "SHA256SUMS").read_bytes().endswith(
                f"  {workload.fixture}/manifest.json\n".encode("ascii")):
            raise ValueError("Unexpected fixture identity")
        report = build_report(directory, single_index_sha256=digest if single else None,
                              observations=observations)
        validate_report(report, single_fixture_id=workload.fixture if single else None)
        source = "supplied_plaintext" if supplied else "local_fsum"
        if report["source"] != source or report["outputs"]["expected"] != plan["required"]["outputs"]:
            raise ValueError("Workload and report disagree")

    result["manifest"] = {
        "generator": REVISION, "index_sha256": digest, "report_sha256": _sha(_encode(report)),
        "source_sha256": _source_digest(), "python": platform.python_version(),
        "implementation": sys.implementation.name, "os": platform.system(), "arch": platform.machine(),
    }
    result["report"] = report
    if supplied:
        result["diagnostics"] = diagnostics(workload, observations, report)
        result["manifest"]["diagnostics_sha256"] = _sha(_encode(result["diagnostics"]))
    result["decision"] = report["status"]
    return result


def _batch(jobs, paths, *, expected_observations=None):
    if paths is not None and len(paths) != len(jobs):
        raise ObservationError("Supply one observation file per workload in order.")
    refusal = batches.preflight(jobs)
    if refusal:
        return refusal
    # Snapshot and validate every input before generating the first fixture.
    vectors = [None] * len(jobs)
    digests = []
    if paths is not None:
        for i, (raw, spec) in enumerate(jobs):
            data = _read(paths[i], MAX_BYTES)
            vectors[i] = parse_observations(data, spec, _sha(raw))
            digests.append(_sha(data))
    if expected_observations is not None and digests != expected_observations:
        raise ObservationError("Supply the original observation files in batch order.")
    records = []
    for (raw, spec), vector in zip(jobs, vectors, strict=True):
        result = _planned_record(raw, spec, vector is not None)
        records.append(_execute(spec, result, vector))
    return batches.bundle(jobs, records, digests)


class _Once(argparse.Action):
    """Never silently replace a preceding option, including --option=value."""

    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error("Repeated option")
        setattr(namespace, self.dest, values)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        super().error("Invalid arguments. Use --help for syntax.")


def _command(args):
    if args.command in ("verify-bundle", "replay-bundle"):
        data = _read(args.bundle, batches.MAX_BUNDLE_BYTES)
        bundle, jobs = batches.verify(data, args.sha256)
        if args.command == "verify-bundle":
            source = _source_digest()
            matches = all(e["record"]["manifest"]["source_sha256"] == source for e in bundle["jobs"])
            result = {"consistent": True, "decision": bundle["decision"], "source_matches": matches,
                      "digest_checked": args.sha256 is not None, "counts": bundle["counts"]}
            return result, bundle["decision"] == "PASS"
        current = _batch(jobs, args.observations, expected_observations=bundle["observation_sha256"])
        matched = _encode(current) == data
        result = {"match": matched, "current_decision": current["decision"]}
        return result, matched and current["decision"] == "PASS"
    if args.command == "batch":
        if len(args.workloads) > batches.MAX_JOBS:
            raise WorkloadError("Supply at most 16 workloads.")
        limit = batches.MAX_GROUP_BYTES if len(args.workloads) == 1 else 4096
        jobs = batches.workloads([_read(path, limit) for path in args.workloads])
        result = _batch(jobs, args.observations)
        return result, result["decision"] == "PASS"
    if args.command == "list":
        return catalogue(args.dimension, args.batch, args.case), True
    if args.command == "compare":
        result = compare_saved(_read(args.before, 131072), _read(args.after, 131072))
        return result, not result["comparison"]["regression"] and result["after_status"] == "PASS"

    raw = _read(args.workload, 4096, workload=True)
    if args.command == "validate":
        spec = parse_workload(raw)
        return {"valid": True, "version": spec.version, "fixture": spec.fixture}, True
    if args.command == "verify":
        record = check_record(_read(args.record, 131072), workload=raw, expected_sha256=args.sha256)
        matches = record["manifest"]["source_sha256"] == _source_digest()
        return {"consistent": True, "decision": record["decision"], "source_matches": matches,
                "digest_checked": args.sha256 is not None}, record["decision"] == "PASS"

    prior = _read(args.record, 131072) if args.command == "replay" else None
    result = evaluate(raw, plan_only=args.command == "plan",
                      observation_path=getattr(args, "observations", None))
    accepted = result["decision"] in ("PASS", "WITHIN_LIMITS")
    if prior is not None:
        result = replay_result(prior, result, _encode(result))
        accepted = result["match"] and accepted
    return result, accepted


def main(argv=None):
    parser = _Parser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    descriptions = {
        "verify-bundle": "Validate a saved batch without running workloads",
        "replay-bundle": "Reproduce a verified batch and compare its exact bytes",
        "batch": "Run an ordered batch of synthetic workloads and emit a JSON bundle",
        "list": "Browse approved synthetic fixtures without generating data",
        "validate": "Check the workload specification without executing",
        "verify": "Check a saved JSON run or observation check against its workload without executing",
        "check": "Check local synthetic observations against verified references",
        "compare": "Compare compatible suite reports, suite runs or observation checks",
        "plan": "Check resource and coverage limits before execution",
        "run": "Validate synthetic scores and return a run record",
        "replay": "Compare an earlier JSON run record byte for byte",
    }
    for command, description in descriptions.items():
        sub = commands.add_parser(command, help=description, allow_abbrev=False)
        sub.add_argument("--format", choices=("json", "text"), action=_Once,
                         help="Use default JSON to retain a machine-readable record")
        sub.add_argument("--output", type=Path, action=_Once, help="Publish to a new local file")
        if command in ("batch", "verify-bundle", "replay-bundle"):
            if command != "batch":
                sub.add_argument("bundle", type=Path)
                sub.add_argument("--sha256", action=_Once, help="Separately trusted bundle SHA-256")
            else:
                sub.add_argument("workloads", nargs="+", type=Path, help="Workload files or one v1 group")
            if command == "verify-bundle":
                continue
            sub.add_argument("--observations", nargs="+", type=Path, action=_Once,
                             help="One local observation file per workload, in order")
        elif command == "compare":
            sub.add_argument("before", type=Path)
            sub.add_argument("after", type=Path)
        elif command == "list":
            sub.add_argument("--dimension", action=_Once, type=int, choices=DIMENSIONS)
            sub.add_argument("--batch", action=_Once, type=int, choices=(1, *BATCHES))
            sub.add_argument("--case", action=_Once, choices=(*CASES, "batch"))
        else:
            sub.add_argument("workload", type=Path, help="Local v1 or v2 JSON specification")
            if command == "check":
                sub.add_argument("observations", type=Path, help="Local synthetic v1 observations")
            if command in ("replay", "verify"):
                sub.add_argument("record", type=Path, help="Original JSON record")
            if command == "verify":
                sub.add_argument("--sha256", action=_Once, help="Separately trusted run file SHA-256")
    args = parser.parse_args(argv)
    try:
        if not plaintext_ready(*load()):
            raise PermissionError("Plaintext work is on hold")
        if args.output is not None and os.path.lexists(args.output):
            raise FileExistsError()
        result, accepted = _command(args)
        data = (summary(result) + "\n").encode("utf-8") if args.format == "text" else _encode(result)
        if args.output is not None:
            _publish(args.output, data)
            output = "Saved SHA-256  " + _sha(data) + "\n" if args.format == "text" else (
                _encode({"saved": True, "sha256": _sha(data)}).decode("ascii"))
        else:
            output = data.decode("utf-8")
    except (WorkloadError, ObservationError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except FileExistsError:
        print("Choose an unused output filename.", file=sys.stderr)
        return 2
    except (ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError):
        print("Unavailable. Check plaintext authorization, workload, files and integrity.", file=sys.stderr)
        return 2
    sys.stdout.write(output)
    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
