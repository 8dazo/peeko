# Gated roadmap
Canonical: checklist.csv (56 required items) and signoffs.json (G0–G6). The legacy Excel workbook is a frozen research snapshot, with the former project name. Edit the CSV and JSON in Git, not the snapshot.

G0 uses [ADR 0003](../docs/decisions/0003-public-g0.md) and the [public review](../docs/research/g0-review.md). No interviews, outreach or partner commitments are required for this gate. The limited G0-09 GO under [ADR 0006](../docs/decisions/0006-plaintext-g0.md) permits only [local synthetic plaintext work](../docs/research/g0-09-decision.md) inside G0. [ADR 0007](../docs/decisions/0007-plaintext-foundations.md) extends that scope to the Phase B plaintext CLI, workload policy and local replay records. [ADR 0008](../docs/decisions/0008-synthetic-observations.md) permits local synthetic observation files, checking, redacted diagnostics and compatible comparisons. Keep G0-07 blocked and paused. Before any such work run `python3 tools/check_gates.py --require-plaintext`. READY is a scope check only. It grants no G1 credit. For full G0 also require a separate written founder GO for the encrypted study referenced by `encrypted_go` on the G0 signoff, with all nine criteria verified and named reviewer approval. The checker does not authenticate evidence or prevent execution. NO-GO maps to Rejected and keeps advancement locked. HOLD leaves the review pending. Later gates retain their original evidence requirements.

Statuses: Pending, In progress, Blocked, Verified. A verified item must include an evidence reference (e.g. repo-relative path or private evidence ID held by an authorized reviewer). The checker requires nonblank evidence, not an independent assertion of its validity. Signoffs use Pending, Approved, Rejected and include named reviewer + evidence when Approved. All previous gates must pass. Never use dummy evidence in actual records.

```sh
python3 tools/check_gates.py
python3 tools/check_gates.py --require G0
```
The second command exits nonzero until the specified gate and its predecessors pass. Repository CI checks structural validity, not commercial or security truth. Do not weaken the acceptance criteria. Document any proposed changes in a decision record, review before editing and retain history. Private customer evidence must remain outside this public repository.
