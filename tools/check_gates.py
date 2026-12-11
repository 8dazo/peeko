"""Validate the roadmap record structure. Does not independently verify evidence."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATES = tuple(f"G{i}" for i in range(7))
COUNTS = dict(zip(GATES, (9, 10, 8, 7, 6, 8, 8)))
STATUSES = {"Pending", "In progress", "Blocked", "Verified"}
REVIEWS = {"Pending", "Approved", "Rejected"}
PLAINTEXT_DECISION = "docs/research/g0-09-decision.md"
PHASE_B_DECISION = "docs/decisions/0007-plaintext-foundations.md"
PHASE_C_DECISION = "docs/decisions/0008-synthetic-observations.md"
BATCH_DECISION = "docs/decisions/0009-plaintext-batches.md"


def evaluate(rows, signoffs):
    if set(signoffs) != set(GATES):
        raise ValueError("Unexpected or missing gate signoffs")
    expected = {f"{g}-{i:02d}" for g, n in COUNTS.items() for i in range(1, n + 1)}
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or set(ids) != expected:
        raise ValueError("Checklist IDs missing, duplicated, or changed; review scope")
    for r in rows:
        if r["gate"] != r["id"].split("-")[0] or r["status"] not in STATUSES:
            raise ValueError(f"Invalid gate/status: {r['id']}")
        if not all(r[k].strip() for k in ("feature", "reuse", "own", "acceptance")):
            raise ValueError(f"Incomplete specification: {r['id']}")
    prior = True
    result = {}
    for g in GATES:
        s = signoffs[g]
        if s["status"] not in REVIEWS:
            raise ValueError(f"Invalid review: {g}")
        items = [r for r in rows if r["gate"] == g]
        done = sum(r["status"] == "Verified" and bool(r["evidence"].strip()) for r in items)
        approved = s["status"] == "Approved" and bool(s["reviewer"].strip()) and bool(s["evidence"].strip())
        if g == "G0":
            go = s.get("encrypted_go", "")
            approved = (
                approved and isinstance(go, str) and bool(go.strip())
                and (ROOT / go.strip()).resolve() not in {
                    (ROOT / PLAINTEXT_DECISION).resolve(), (ROOT / PHASE_B_DECISION).resolve(),
                    (ROOT / PHASE_C_DECISION).resolve(), (ROOT / BATCH_DECISION).resolve(),
                    (ROOT / "docs/decisions/0006-plaintext-g0.md").resolve(),
                }
            )
        passed = prior and done == len(items) and approved
        result[g] = {"required": len(items), "verified": done, "decision": "PASS" if passed else "HOLD"}
        prior = passed
    return result


def plaintext_ready(rows, signoffs, root=ROOT):
    """Check only the limited authorization in ADRs 0006 through 0009, never a gate pass."""
    evaluate(rows, signoffs)
    root = root.resolve()
    items = {r["id"]: r for r in rows if r["gate"] == "G0"}
    return (
        signoffs["G0"]["status"] == "Pending"
        and (root / PHASE_B_DECISION).is_file()
        and (root / PHASE_C_DECISION).is_file()
        and (root / BATCH_DECISION).is_file()
        and items["G0-09"]["evidence"] == PLAINTEXT_DECISION
        and all(
            r["status"] == ("Blocked" if key == "G0-07" else "Verified")
            and bool(r["evidence"].strip())
            and (root / r["evidence"]).resolve().is_relative_to(root)
            and (root / r["evidence"]).is_file()
            for key, r in items.items()
        )
    )


def load(root=ROOT):
    with (root / "roadmap/checklist.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    signoffs = json.loads((root / "roadmap/signoffs.json").read_text(encoding="utf-8"))
    return rows, signoffs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--require", choices=GATES, help="Exit 1 unless this gate and predecessors pass")
    checks.add_argument("--require-plaintext", action="store_true", help="Check only the local plaintext scope")
    args = parser.parse_args()
    try:
        rows, signoffs = load()
        if args.require_plaintext:
            ready = plaintext_ready(rows, signoffs)
            print("G0 local synthetic plaintext only:", "READY" if ready else "HOLD")
            return int(not ready)
        result = evaluate(rows, signoffs)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(f"Invalid roadmap: {exc}")
        return 2
    for g, r in result.items():
        print(f"{g}: {r['verified']}/{r['required']} verified | {r['decision']}")
    return int(bool(args.require and result[args.require]["decision"] != "PASS"))


if __name__ == "__main__":
    raise SystemExit(main())
