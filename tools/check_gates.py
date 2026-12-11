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
        passed = prior and done == len(items) and approved
        result[g] = {"required": len(items), "verified": done, "decision": "PASS" if passed else "HOLD"}
        prior = passed
    return result


def load(root=ROOT):
    with (root / "roadmap/checklist.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    signoffs = json.loads((root / "roadmap/signoffs.json").read_text(encoding="utf-8"))
    return rows, signoffs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require", choices=GATES, help="Exit 1 unless this gate and predecessors pass")
    args = parser.parse_args()
    try:
        result = evaluate(*load())
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(f"Invalid roadmap: {exc}")
        return 2
    for g, r in result.items():
        print(f"{g}: {r['verified']}/{r['required']} verified | {r['decision']}")
    return int(bool(args.require and result[args.require]["decision"] != "PASS"))


if __name__ == "__main__":
    raise SystemExit(main())
