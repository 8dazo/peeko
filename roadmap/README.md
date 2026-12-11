# Gated roadmap
Canonical: checklist.csv (56 required items) and signoffs.json (G0–G6). The legacy Excel workbook is a frozen research snapshot, with the former project name. Edit the CSV and JSON in Git, not the snapshot.

Statuses: Pending, In progress, Blocked, Verified. A verified item must include an evidence reference (e.g. repo-relative path or private evidence ID held by an authorized reviewer). The checker requires nonblank evidence, not an independent assertion of its validity. Signoffs use Pending, Approved, Rejected and include named reviewer + evidence when Approved. All previous gates must pass. Never use dummy evidence in actual records.

```sh
python3 tools/check_gates.py
python3 tools/check_gates.py --require G0
```
The second command exits nonzero until the specified gate and its predecessors pass. Repository CI checks structural validity, not commercial or security truth. Do not weaken the acceptance criteria. Document any proposed changes in a decision record, review before editing and retain history. Private customer evidence must remain outside this public repository.
