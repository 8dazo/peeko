"""Text views for trusted, aggregate CLI output."""

from tools.fixtures import suite
from tools.workload import input_bytes


def catalogue(dimension=None, batch=None, case=None):
    rows = [
        {"fixture": s.fixture_id, "dimension": s.dimension, "batch": s.batch,
         "case": s.case, "input_bytes": input_bytes(s), "products": s.dimension * s.batch}
        for s in suite()
        if (dimension is None or s.dimension == dimension)
        and (batch is None or s.batch == batch)
        and (case is None or s.case == case)
    ]
    return {"version": 1, "mode": "synthetic_plaintext", "total": len(rows), "fixtures": rows}


def summary(result):
    if result.get("decision") == "BATCH_REFUSED":
        lines = ["Batch refused | no execution"]
        if result["exceeded"]:
            lines.append("Batch limits exceeded  " + ", ".join(result["exceeded"]))
        for index, row in enumerate(result["checks"], 1):
            issues = row["exceeded"] + ([] if row["scope_allowed"] else ["scope"])
            if issues:
                lines.append(f"{index}  {row['fixture']}  " + ", ".join(issues))
        return "\n".join(lines)
    if "jobs" in result:
        lines = [f"Batch {result['decision']} | {len(result['jobs'])} workloads"]
        for index, entry in enumerate(result["jobs"], 1):
            record = entry["record"]
            lines.append(f"{index}  {record['plan']['fixture']}  {record['decision']}")
        return "\n".join(lines)
    if "valid" in result:
        return f"Valid v{result['version']} workload | {result['fixture']} | no execution"
    if "consistent" in result:
        digest = "checked" if result["digest_checked"] else "not supplied"
        source = "matches" if result["source_matches"] else "differs"
        kind = "bundle" if "counts" in result else "record"
        return (f"Consistent {kind} | decision {result['decision']} | source {source} | "
                f"external digest {digest}")
    if "comparison" in result:
        changes = result["comparison"]
        delta = changes["fixture_deltas"]
        scope = "Observation check" if "new_missing_fixture_ids" in changes else "Suite"
        lines = [f"{scope} {result['before_status']} -> {result['after_status']}",
                 "Regression  " + ("yes" if changes["regression"] else "no"),
                 "Coverage loss  " + ("yes" if changes["coverage_loss"] else "no"),
                 f"Fixture changes  {delta['passed']:+} passed, {delta['failed']:+} failed, "
                 f"{delta['missing']:+} missing",
                 f"Change in passing outputs  {changes['passing_output_delta']:+}"]
        for key, label in (("new_failed_fixture_ids", "New failures"),
                           ("no_longer_failed_fixture_ids", "No longer listed as failed"),
                           ("new_missing_fixture_ids", "Newly missing"),
                           ("recovered_fixture_ids", "Now passing")):
            if changes.get(key):
                lines.append(label + "  " + ", ".join(changes[key]))
        for name, (old, new) in changes.get("changed_diagnostics", {}).items():
            lines.append(f"{name}  {old} -> {new}")
        return "\n".join(lines)
    if "match" in result:
        status = "MATCH" if result["match"] else "MISMATCH"
        lines = [f"Replay {status} | current decision {result['current_decision']}"]
        if "differences" in result:
            lines.append("Differences  " + ", ".join(result["differences"]))
        return "\n".join(lines)
    if "fixtures" in result:
        lines = [f"Synthetic plaintext | {result['total']:,} fixtures",
                 f"{'Fixture':<30} {'D':>4} {'Batch':>6} {'Input bytes':>13} {'Products':>10}"]
        for row in result["fixtures"]:
            lines.append(f"{row['fixture']:<30} {row['dimension']:>4} {row['batch']:>6} "
                         f"{row['input_bytes']:>13,} {row['products']:>10,}")
        return "\n".join(lines)

    plan = result["plan"]
    count = plan["fixture_count"]
    noun = "fixture" if count == 1 else "fixtures"
    lines = [f"Synthetic plaintext | {plan['fixture']} | {result['decision']}",
             f"{count:,} {noun} | accuracy {plan['accuracy']}"]
    if plan.get("require_suite"):
        lines.append("Full suite required  " + ("met" if plan["scope_allowed"] else "NOT MET"))
    lines.append(f"{'Static resource':<20} {'Required':>12} {'Limit':>12}")
    for metric, required in plan["required"].items():
        flag = "  EXCEEDED" if metric in plan["exceeded"] else ""
        lines.append(f"{metric.replace('_', ' '):<20} {required:>12,} {plan['limits'][metric]:>12,}{flag}")
    if "report" in result:
        report = result["report"]
        counts = report["fixtures"]
        outputs = report["outputs"]
        lines.append(f"Fixtures  {counts['passed']:,} passed, {counts['failed']:,} failed, "
                     f"{counts['missing']:,} missing")
        lines.append(f"Outputs in passing fixtures  {outputs['in_passing_fixtures']:,}/{outputs['expected']:,}")
        if "diagnostics" in result:
            lines.append("Source  supplied synthetic observations")
            lines.extend(f"{name}  {reason}" for name, reason in sorted(result["diagnostics"].items()))
        elif report["failed_fixture_ids"]:
            lines.append("Failed IDs  " + ", ".join(report["failed_fixture_ids"]))
    else:
        lines.append("No fixtures executed.")
    return "\n".join(lines)
