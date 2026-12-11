# ADR 0007 — Phase B local plaintext foundations within G0

11 December 2026 · Founder instruction to proceed with Phase B, document the expansion and keep G0-07 on hold. Recorded before implementation at base b85215f. This extends the [limited G0-09 decision](../research/g0-09-decision.md) under [ADR 0006](0006-plaintext-g0.md). It grants no full gate approval, patent clearance or reviewer signoff.

## Scope and rationale

Phase A checks synthetic plaintext results. The next question is whether a developer can describe one allowed workload, check its constraints before running it, and reproduce an aggregate verdict from one local command. The founder authorized plaintext product foundations. The following first slice and limits are implementation choices.

- Allow versioned local JSON specifications for the existing synthetic real affine fixtures, a static resource and accuracy policy, a standard-library CLI, a local reproducibility manifest, aggregate decision reports and replay tests. Reuse the existing suite, verifier, exact references and report checks. Keep the original v1 fixture bytes and acceptance thresholds.
- Require explicit positive limits on binary input bytes, logical outputs and scalar products. Count before generation. Refuse requests exceeding a limit. Require the existing accuracy rule and complete coverage. Never infer elapsed time, peak memory, deployment feasibility or security from static counts.
- Retain zero paid spend, local Python standard library, synthetic inputs only, no network in the workflow, no new dependencies, no raw values in reports and no arbitrary executable or model inputs. Use temporary generated bundles and keep run artifacts local.
- Exclude HE, key or noise simulation, parameter selection, ONNX or compiler integration, external datasets, remote services, performance measurement, commercial claims, outreach and deployments. Stop when authorization, data provenance or required validation is uncertain.

## Acceptance and gate effect

Require plaintext readiness before use. Reject unknown fields, malformed or unsupported workloads, relaxed policies and ambiguous inputs. Check single and full-suite replay, refusal before generation, tampered results, failure redaction and unchanged Phase A tests. Treat malformed or incomplete evidence as unavailable for a positive decision. Version any future schema change. The initial catalogue stays within the four reviewed dimensions and original synthetic families.

No checklist item or later gate is waived. Keep G0-07 indefinitely deferred until explicitly resumed. Full G0 still needs verified rights evidence, a separate encrypted-study GO and named approval. No G1 or G2 credit. This decision is limited to the local plaintext scope.
