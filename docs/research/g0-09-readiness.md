# G0-09 · Founder review packet

> Historical packet, superseded by the [limited G0-09 decision](g0-09-decision.md) and [protocol revision 2](g0-protocol.md). The encrypted proposal remains on hold.

11 December 2026 · Prepared by Codex under the [gate review template](../templates/gate-review.md). **Recommendation: HOLD.** The founder paused G0-07. G0-09 remains pending. There is no founder verdict, reviewer approval or waiver. G0 has no predecessor.

## What the founder would be approving

Can an ML infrastructure engineer verify every score from a private input and public weights plus bias after changing the input shape or packing? Test the smallest existing implementation first. Reproduce the archived 32- and 50-coordinate cases on identical synthetic bytes through C++ and Python with the same OpenFHE 1.6.1 core. This would start G1-01. It would authorize neither a product launch nor a new compiler, service or cryptographic scheme.

| G0 evidence | Finding for the decision |
|---|---|
| [01 competition](../FOUNDER_PLAYBOOK.md), [02 public accounts](g0-public-evidence.md) | Existing tools compute the operation. Six accounts across four groups justify investigating verification. They establish neither demand nor savings. |
| [03 target, 04 workloads, 05 alternatives](g0-review.md) | Three workload descriptions support a narrow synthetic test. Prefer local computation when possible. Check upstream report coverage before writing custom reports. |
| [06 security](g0-security-review.md) | Synthetic only. Keep keys local. Separate classical and quantum targets. Unknown or disabled security fails. Independent assurance is outstanding. |
| [07 rights](g0-07-us-closure.md) | Blocked and paused. Internal name check complete. US execution rights and host dependencies remain unresolved. |
| [08 protocol](g0-protocol.md) | Reviewed specification. No measured fit to budget or verified implementation. |
| 09 decision | Pending. Record the actual decision, date, evidence, scope, budget, risks and stop rules separately when made. |

## Proposed limits and reasons to stop

One existing US host, offline measurement, one CPU job and one compute thread, zero paid spend, 8 GiB process-tree memory, 4 GiB scratch and six cumulative hours including builds and retries. Confirm the host can enforce these caps before starting. No outreach, customer inputs, distribution or remote execution. The reference harness requires separate review. External replication and partner review remain later G1 requirements and are outside current authorization.

The full protocol requires 1,000 baseline cases per interface and profile, exact rational and NumPy references, all outputs and padding checked, and separate cold and warm measurements. Reject a failing configuration. Retain missing coverage as incomplete. Stop on resource breach, uncertain custody or unsupported security. If an existing workflow meets the full requirement, document and reuse it. Recommend NO-GO if no permissible configuration can fit the limits.

**Measurement risk identified during source review.** The [64-bit default settings](https://github.com/openfheorg/openfhe-development/blob/b59e1f291965f14fbee5172cd83a20f5b856204f/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L49-L90) select REAL. The [decoder](https://github.com/openfheorg/openfhe-development/blob/b59e1f291965f14fbee5172cd83a20f5b856204f/src/pke/lib/encoding/ckkspackedencoding.cpp#L427-L479) explicitly clears imaginary values for security. Returned zeros cannot establish the protocol's imaginary residual bound. Before approving that protocol identify a supported, security-reviewed observation method for both interfaces or record an explicit protocol revision and re-review G0-08. Do not disable protections or count unavailable measurements as passes. The existing specification review remains historical evidence.

## Unlock sequence

1. While 07 is paused, review the proposed limits and measurement issue on paper. No design or implementation change is approved.
2. When reopened, complete [07 closure steps](g0-07-us-closure.md#evidence-required-to-close-g0-07) and attach verified evidence. The [US choice](../decisions/0005-us-first-experiment.md) alone cannot close 07.
3. With 01–08 verified, record the founder's written GO for the exact study in 09 and obtain named G0 approval with evidence in [signoffs](../../roadmap/signoffs.json). HOLD keeps it pending. A negative verdict stops the proposal under [ADR 0003](../decisions/0003-public-g0.md).
4. Require `python3 tools/check_gates.py --require G0` to exit 0 before implementation. The first implementation task is matched fixture replay. Later G1 acceptance tests are not prerequisites for starting G1.
