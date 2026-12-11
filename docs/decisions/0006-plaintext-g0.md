# ADR 0006 — Start plaintext implementation within G0

11 December 2026 · Founder direction recorded before implementation. The founder requested a G0 revision to start implementation while keeping G0-07 paused, resolve accuracy and finalize G0-09. This is a **limited GO for plaintext work inside G0**. The detailed boundaries below are the conservative implementation of that direction. No full gate approval, legal opinion, reviewer signature or encrypted GO was supplied.

## Review of the change

[ADR 0003](0003-public-g0.md) previously allowed only discovery and specification before a full GO. Retain its public-only evidence rule, all nine IDs, 01–08 acceptance criteria, full gate sequence and later requirements. Split the decision into the [G0-09 limited decision](../research/g0-09-decision.md) and a separate future written founder GO for the encrypted study. This resolves the conflict between starting ordinary software work and an outstanding review of required encrypted operations. The full technical decision remains HOLD. [ADR 0005](0005-us-first-experiment.md) remains the future experiment location.

- G0-08 revision 2 defines observable accuracy for a real-valued interface. Preserve the original specification, quantitative bounds and the stricter complex requirement where applicable. Never infer hidden quantities from sanitized output.
- G0-09 now requires a documented founder direction and bounded decision covering evidence, permitted work, exclusions, budget, risks and stop rules. Verification establishes this limited decision only. G0-07 remains Blocked with its existing evidence. No G1 credit.
- Require the separate plaintext readiness check before scoped work. It checks 01–06, 08, the exact limited decision, a documented blocked 07 and a pending G0 review. A rejection stops work. A change in rights status requires review of the scope before continuing.
- Full G0 requires all nine evidenced items, a **separate** dated encrypted-study GO covering scope, budget, risks and stops referenced in the G0 signoff field `encrypted_go`, and named reviewer approval with evidence. Leave that field absent until real evidence exists. The limited decision cannot stand in for it. Require strict G0 PASS before G1. No other gate changes.

The checker validates records, not behavior, legal clearance or the truth of evidence. Review every change against the allowlist. An uncertain operation is outside scope until separately reviewed.
