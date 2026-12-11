# Codex handoff — 2026-12-11

## Project identity
Pico, previously BlindBench. GitHub: https://github.com/8dazo/peeko (repo slug is unchanged). Goal: startup-grade confidential AI feasibility, optimization and verification; FHE first. Customer hypothesis: engineers with bounded ML models and real privacy/deployment constraints. The original brief is historical; the founder playbook and gate CSV supersede speculative old timelines.

## What exists
- Research: docs/FOUNDER_PLAYBOOK.md, docs/research/phase-0.md, docs/research/original-brief.md; primary links included.
- 56 criteria (G0–G6), canonical roadmap/checklist.csv; signoffs.json starts Pending. The old Excel copy is a snapshot with previous name, not canonical.
- Historical native C++ + Python OpenFHE 1.6.1 CKKS smoke in experiments/phase-0; 4×30 checks passed on synthetic 32/50 dimensions; maximum abs error 2.79e-9. See raw JSON and environment (hostname redacted). Original C++ executable name changed to pico-dot in build docs/CMake only; the renamed build has not yet been re-run.
- Both prototype paths use HEStd_128_classic, not quantum-target profile; independent security analysis not done. Different random generators; not a fair speed comparison. HEIR and M3 are not verified.
- Administrative scripts and tests, repo-local skills, templates, lightweight CI; no new encrypted inference implementation.

## Current gate: G0 HOLD (1/9 verified)
Desk competitor research verified as a research deliverable only. No actual customer interviews or commitments, license/name clearance or security review; no paid pilots. The G1 historical smoke is In progress, not Verified. All signoffs Pending.

## Next action sequence
1. Inspect current gate output; read AGENTS.md and founder playbook. Confirm scope and spend cap with founder.
2. Prepare first customer discovery list and interview questions; use public contacts only, do not send outreach without approval. Record consent/redacted evidence privately. 12 interviews, 3 representative workloads, 2 review commitments, one budget owner.
3. Compare three alternative customer workflows; pick narrow ICP, buyer and job.
4. Fill crypto/dependency inventory, name/rights checks, protocol and acceptance thresholds; consult qualified cryptographer before production.
5. Obtain explicit founder G0 signoff with evidence; only then implement G1 identical fixtures, benchmark harness integration and quantum-profile validation. Use existing artifacts rather than rebuild crypto. Review native Apple Silicon support and Linux CI.

## Copy into a new Codex session
> Read AGENTS.md, docs/HANDOFF.md, docs/FOUNDER_PLAYBOOK.md and roadmap/README.md. Run the gate checker and tests. Continue Pico from the first HOLD gate. Use repo-local agent skills, do not invent evidence, do not skip gates or expand scope. Propose and execute the smallest authorized task, preserve historical evidence, update handoff and roadmap with honest results.
