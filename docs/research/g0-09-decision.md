# G0-09 · Decision for the first implementation

11 December 2026 · **GO for local synthetic plaintext tooling only. HOLD the encrypted study and G1.** [Founder direction and scope review](../decisions/0006-plaintext-g0.md) · [Earlier review packet](g0-09-readiness.md)

## Decision basis

[Competition](../FOUNDER_PLAYBOOK.md) and [G0-02–05](g0-review.md) support checking every output after changes to shape or layout. Libraries already compute the operation. Local processing can suffice. Six public accounts across four groups do not demonstrate demand. [G0-06](g0-security-review.md) requires custody and explicit security limits. [G0-08](g0-protocol.md) supplies an independently checkable real accuracy rule. [G0-07](g0-07-us-closure.md) remains paused with US rights and host evidence unresolved. Pico is an internal working name.

## Phase B expansion · 11 December 2026

[ADR 0007](../decisions/0007-plaintext-foundations.md) adds a local plaintext workload specification, static resource checks, an aggregate policy decision, a reproducibility manifest and a unified CLI for the existing synthetic fixtures. [ADR 0008](../decisions/0008-synthetic-observations.md) permits local synthetic observation files, checking, redacted diagnostics and compatible comparisons. [ADR 0009](../decisions/0009-plaintext-batches.md) adds bounded plaintext batches, local bundles, synthetic CI checks and end-to-end acceptance tests. These extend the original allowlist below. All exclusions and full advancement requirements remain in effect.

## Permitted work and budget

Use original code, synthetic non-sensitive data, existing local Python and its standard library only. Zero paid spend, local development and unit tests only. No benchmark budget is released. Run `python3 tools/check_gates.py --require-plaintext` before work. Start with a real-value accuracy predicate and unit tests. The original allowlist below applies alongside the Phase B and C expansions above.

| Allowed inside G0 | Boundary |
|---|---|
| Deterministic synthetic real arrays, manifest validation, byte counts and SHA-256 | No customer models, external datasets, downloads or scheme-specific packing. |
| Exact rational affine references from binary64 values and real output comparisons | Ordinary plaintext arithmetic only. No encrypted operation, noise simulation, key or parameter selection. |
| Logical output and padding maps, malformed-input tests, local validation summaries | Synthetic test values only. No backend integration, profiling, performance ranking or claims of G1 coverage. |

No OpenFHE or other HE imports, builds, adapters, execution, key generation, ciphertext processing, encrypted harnesses, archived smoke reruns, new dependencies, external services, distribution, deployment, outreach or interviews. No change to the seven-patent review. This scope avoids implementing the reviewed encrypted workflows. It makes no general patent-safety claim. [35 USC §271(a)](https://www.law.cornell.edu/uscode/text/35/271) includes US making and use. Private testing alone does not establish permission.

## Stop and review

Stop on scope ambiguity, a dependency or rights question, non-synthetic input, cost, data disclosure, or a failed readiness check. Reject invalid or incomplete data. A plaintext success supplies no evidence about encrypted accuracy, speed, security, legal rights or compatibility. If maintained software already answers the full decision, document and reuse it. Stop the study proposal if rights, security or resources make it infeasible.

Before any G1 work, resume 07 only on founder direction, satisfy the [closure record](g0-07-us-closure.md#evidence-required-to-close-g0-07), recheck the exact protocol and host, record a fresh written founder GO for that study and obtain named approval under ADR 0006. The [original proposed caps](g0-09-readiness.md) stay unapproved. No gate signoff is recorded here.
