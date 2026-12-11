# ADR 0009 — Complete the Phase C plaintext workflow inside G0

11 December 2026 · Base 9267ff1. Recorded before implementation. The founder requested the remaining four Phase C features and directed that G0-07 stay paused. This extends [ADR 0008](0008-synthetic-observations.md) and the bounded [G0-09 decision](../research/g0-09-decision.md) only.

## Scope and acceptance

1. Run a bounded ordered set of existing synthetic workloads locally. Validate every workload and static budget before generation. Accept local calculations or explicitly provided synthetic observations for the entire batch. Never substitute missing observations. Preserve per-job verdicts. Require complete success for a passing batch.
2. Save a versioned local reproducibility bundle with exact workload specifications, aggregate records, manifests and checksums. Verify it offline and reproduce it using the original synthetic inputs. Reject tampering, incompatible evidence and partial publication. Exclude raw observations, paths and user labels.
3. Extend existing read-only repository CI to check plaintext readiness and exercise the CLI with public synthetic examples. No new services, paid spend, uploaded evidence, deployment, private inputs, repository secrets or encrypted operations.
4. Exercise the complete workflow in independent processes with passing, failing, incomplete, malformed, denied, mismatched and altered evidence. Run all permitted tests, keep prior evidence and document commands and limitations.

Use the existing standard-library CLI, catalogue, exact oracle, static policies, validation and atomic export. Bounds are implementation safeguards for this local workflow. Keep existing accuracy and security requirements unchanged. Stop on authorization or provenance uncertainty. No HE, new dependencies, external datasets, benchmarks, commercial claims or later-gate work. This limited decision grants no encrypted GO, rights clearance, checklist credit or signoff.
