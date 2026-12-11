# ADR 0008 — Phase C synthetic observation checks inside G0

11 December 2026 · Base 0001366. The founder authorized the first four Phase C features and directed that G0-07 stay paused. Recorded before implementation. This extends [ADR 0007](0007-plaintext-foundations.md) and the limited [G0-09 decision](../research/g0-09-decision.md) only.

## Scope and rationale

A developer can already run Pico's local calculation. Allow a second local plaintext implementation to supply synthetic results for the same reviewed catalogue. Reuse the existing verifier, exact references, output maps, aggregate checks and CLI. Keep the Python standard library, zero spend and local files only. All prior exclusions remain. No customer data, external datasets, executable inputs, dependencies, HE, benchmarks, outreach, deployment, or later-gate work. Batch orchestration, bundles and CI expansion are outside this decision.

## Acceptance

1. Specify a bounded, versioned file tied to exact workload bytes and the v1 synthetic catalogue. Reject ambiguous, unknown or malformed input. Require explicit physical slots including trailing padding.
2. Check policy before generation. Validate supplied results against independently verified fixtures with the existing real tolerance. Never substitute local results. Only complete passing evidence can succeed.
3. Return aggregate coverage, approved fixture IDs and fixed diagnostic categories for missing, structurally invalid or inaccurate results. Keep values, arbitrary labels and paths out of output and errors.
4. Compare two compatible saved checks. Detect newly failed or missing fixtures even at unchanged counts, distinguish recoveries from lost evidence, and reject contradictory records. Preserve Phase B behavior and test all boundaries locally.

The observation producer is responsible for synthetic provenance. File hashes bind bytes but do not authenticate origin. Stop on unclear provenance, authorization or integrity. No rights determination, signoff, gate advancement or change to accuracy thresholds.
