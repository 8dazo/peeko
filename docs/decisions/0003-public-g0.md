# ADR 0003 — Decide whether to fund a technical test from public evidence

2026-12-11 · Founder directed a public-only G0 in this session. This supersedes the interview requirements retained in [ADR 0002](0002-public-discovery.md). The founder authorized the method change. The thresholds below are the working operational definition selected for this revision. No gate approval or spending authorization was given.

## Scope review before changing the checklist

The previous question included demand validation. Public reports can justify a bounded reproducibility study but cannot validate demand. Limit a GO to G1 synthetic research under the reviewed budget. No interviews, outreach, private evidence or partner commitments are needed for G0. Never infer purchases, consent, rights, budget ownership or paid intent. Preserve later commercial and external review gates. Any later contact still needs separate authorization.

| ID | Prior requirement at d0f4f5a | Replacement and rationale |
|---|---|---|
| G0-02 | 12 consented interviews, six builders and six ML teams | At least six linked primary accounts from four independent projects or communities, spanning builders and applications. Date the review, record limitations, include a counterexample and deduplicate related sources. This tests breadth, not prevalence. |
| G0-03 | One ICP and budget owner with repeated pain | One target role and decision supported by two independent sources, a disqualifier and a falsifiable stop rule. Buyer and willingness to pay stay unknown. |
| G0-04 | Three distinct-team workloads and two review commitments | Three public workload descriptions from distinct teams. Record shape, input and weight visibility, output, fit, rights boundary and a synthetic analogue. At least one must match the core operation. No performance inference from incompatible examples. |
| G0-05 | Three alternatives with customer choice reasons | Compare at least three documented workflows by task, trust assumptions, tradeoffs and reuse decision. Include a case where existing tools suffice. |
| G0-09 | Written decision and approved MVP scope | Written founder decision on scope, budget, evidence, risks and stopping conditions for a technical test. No commercial or MVP approval implied. |

G0-01 and G0-06 through G0-08 retain their wording. The nine IDs, sequential checker, reviewer signoff and G1–G6 remain unchanged. Historical interview materials are retained for provenance only.

## Decision rule

- **NO-GO** if the problem lacks independent evidence, existing tools already answer the full question, or the proposed test cannot satisfy security, rights or budget constraints. Record why and stop. A completed negative review never authorizes G1.
- **HOLD** if evidence, reviews or approval are missing. Record the smallest unresolved check.
- **GO** only after G0-01 through G0-08 are verified, the founder explicitly approves the bounded test in G0-09 and the named reviewer records Approved with evidence in signoffs.json. For a negative decision use Rejected. A scope change requires another recorded review.
