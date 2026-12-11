# Codex handoff — 2026-12-11

## Project identity
Pico, previously BlindBench. GitHub: https://github.com/8dazo/peeko (repo slug is unchanged). Goal: startup-grade confidential AI feasibility, optimization and verification; FHE first. Customer hypothesis: engineers with bounded ML models and real privacy/deployment constraints. The original brief is historical; the founder playbook and gate CSV supersede speculative old timelines.

## What exists
- Research: docs/FOUNDER_PLAYBOOK.md, docs/research/phase-0.md, docs/research/original-brief.md; primary links included.
- 56 criteria (G0–G6), canonical roadmap/checklist.csv; signoffs.json starts Pending. The old Excel copy is a snapshot with previous name, not canonical.
- Historical native C++ + Python OpenFHE 1.6.1 CKKS smoke in experiments/phase-0; 4×30 checks passed on synthetic 32/50 dimensions; maximum abs error 2.79e-9. See raw JSON and environment (hostname redacted). Original C++ executable name changed to pico-dot in build docs/CMake only; the renamed build has not yet been re-run.
- Both prototype paths use HEStd_128_classic, not quantum-target profile; independent security analysis not done. Different random generators; not a fair speed comparison. HEIR and M3 are not verified.
- Administrative scripts and tests, repo-local skills, templates, lightweight CI; no new encrypted inference implementation.

## Current gate: G0 HOLD (8/9 verified) · local plaintext work only
[ADR 0003](decisions/0003-public-g0.md) supersedes the historical discovery entries below. Public evidence only. No interviews or outreach. G0-01 through G0-05 cover desk research only. The [review](research/g0-review.md) supports investigating all-output verification for private inputs and public coefficients. It establishes no buyer, commercial demand or implementation advantage. [Security review](research/g0-security-review.md) and [protocol](research/g0-protocol.md) are verified desk deliverables only. The [working name](decisions/0004-working-name-and-dependencies.md) is settled. [G0-07](research/g0-07-us-closure.md) remains blocked on US rights and host dependency evidence. G0-07 is paused by founder direction. The [limited G0-09 decision](research/g0-09-decision.md) is verified under [ADR 0006](decisions/0006-plaintext-g0.md). Full encrypted GO and all gate signoffs remain pending.

## Historical · 2026-12-11 discovery preparation (base d0f4f5a)
G0-02 is In progress for preparation only. The [interview plan](research/g0-interviews.md) links six builder and six ML project sources, with screening questions and evidence rules for G0-02 through G0-05. Use the [interview template](templates/interview.md) outside Git. No outreach, interviews, workloads, commitments or buyer evidence recorded. No scope change, spend or signoff.

Local checks on Darwin arm64, Python 3.14.7:
- `python3 tools/check_gates.py` exited 0. G0 1/9, G1–G6 zero verified, all HOLD.
- `python3 tools/check_gates.py --require G0` exited 1 as expected for HOLD.
- `python3 -m unittest discover -s tests -v` passed all four tests, no skips.
- Plain `git diff --check` flagged the checklist's existing CRLF convention on the edited row. Preserve it and check with `git -c core.whitespace=cr-at-eol diff --check`.
- No encrypted runs or builds attempted during discovery. Historical results unchanged.

## Historical · 2026-12-11 public discovery update (supersedes outreach plan)
[Founder direction](decisions/0002-public-discovery.md) is public research only. No outreach or interviews. G0-02 is Blocked. G0-03 and G0-05 are In progress with [source notes, alternatives and a quantitative example](research/g0-public-evidence.md). Prioritize teams evaluating encrypted scoring against server-held data. Local-only search is a counterexample. No budget owner, workload commitments or purchasing evidence. All acceptance thresholds and signoffs remain unchanged. Repeated the local checks above after the public review with the same gate and test outcomes, using the CRLF-aware diff check.

## Revised G0 verification · 2026-12-11 · base d0f4f5a
On Darwin arm64 with Python 3.14.7, `python3 tools/check_gates.py` returned G0 5/9 HOLD, G1–G6 HOLD. `python3 tools/check_gates.py --require G0` exited 1 as expected. `python3 -m unittest discover -s tests -v` passed 4/4, no skips. CRLF-aware diff check passed. Compared CSV against HEAD and checked local links. All 56 IDs retained, later rows and signoffs unchanged. No encrypted tests or builds during G0.

## 2026-12-11 · G0-06 through G0-08 recommendation

**HOLD. Do not start G1.** Public evidence supports a zero-paid-spend synthetic study in principle. G0-07 cannot clear the full dependency chain or name on current evidence. The Python wheel hash matches but the bundled runtime origin remains unresolved. Brevis already uses Pico. Keep the name provisional. The ML harness downloads MNIST. The synthetic similarity reference disables security for toy, requests classic otherwise and writes a secret key to disk. Neither is approved to run. No new implementation, outreach, purchases, encrypted tests or signoffs.

Public checks used GitHub source at linked commits and in-memory PyPI ZIP inspection via Python urllib, hashlib and zipfile. Direct sandbox DNS failed, then the approved public metadata check succeeded. No package installed. On Darwin arm64 with Python 3.14.7, reran the checks listed above. G0 7/9 HOLD, later gates HOLD, strict G0 exit 1, 4/4 administrative tests passed, no skips. Local references and CRLF-aware diff checked.

## 2026-12-11 · G0-07 follow-up (base d0f4f5a)

Founder keeps Pico as a working name only. Location undecided. [ADR 0004](decisions/0004-working-name-and-dependencies.md) and the [source register](research/g0-source-register.json) preserve 16 repository pins, license file identities and two archive hashes. Prefer one source-built OpenFHE shared core for both interfaces, OpenMP off. Exclude the archived OpenFHE wheel. Review the NumPy runtime separately. No code built, installed or distributed. The public patent lead is not a finding of infringement or clearance.

Verification on Darwin arm64, Python 3.14.7. GitHub checks resolved source revisions and read license evidence at each commit. In-memory PyPI ZIP inspection matched the NumPy SHA-256. Checked JSON uniqueness, 40-hex commit and blob fields, source URLs and 64-hex archive hashes. Local links resolved. `python3 tools/check_gates.py` returned G0 7/9 HOLD and all later gates HOLD. `python3 tools/check_gates.py --require G0` returned 1 as expected. `python3 -m unittest discover -s tests -v` passed four tests with no skips. `git -c core.whitespace=cr-at-eol diff --check` passed. No G1 build or cryptographic execution.

## 2026-12-11 · India and US patent comparison

[Public claim and jurisdiction review](research/g0-07-india-us.md) recommends India for the first clearance check. No site chosen and no execution authorized. Five US grants in three families screened. Scaling and decryption claims need closer review. No IN member shown in those family tables. InPASS required CAPTCHA, so the Indian register search is incomplete. Neither research exception is established for Pico. G0-07 remains blocked. No installation, experiment, outreach or signoff. Repeated the preceding Darwin arm64 administrative checks after the comparison. All four tests passed, no skips. G0 7/9 HOLD, strict exit 1 as expected. Local links and CRLF-aware diff passed.

## 2026-12-11 · US selected for first experiment

[ADR 0005](decisions/0005-us-first-experiment.md) supersedes all earlier location assumptions. The [closure record](research/g0-07-us-closure.md) includes seven US grant/application pairs and official confirmation of Indian grant 538161. InPASS CAPTCHA prevented full Indian registry review. Indian work remains separate unless activities cross borders. No encrypted run, paid service, outreach or approval.

Verification on Darwin arm64 with Python 3.14.7. The public journal download completed after sandbox DNS failure and a partial index read. Poppler extraction and page rendering confirmed row 139. Repeated the administrative commands above. Gate checker 7/9 HOLD, strict G0 exit 1 as expected, four tests passed without skips, local references and CRLF-aware diff passed. Later gates and signoffs unchanged.

## 2026-12-11 · G0-07 paused, G0-09 prepared · base d0f4f5a

The founder paused 07 without waiving it. Saved the partial seven-grant status and source screen in the [US record](research/g0-07-us-closure.md#paused-us-review--11-december-2026). USPTO fee access required an account. Host and rights evidence remain incomplete. No further patent or dependency work until resumed.

Cancelled the supplementary PyPI wheel read during connection after the pause. No new ELF results, installs, builds or encrypted runs. On Darwin arm64 with Python 3.14.7, `python3 tools/check_gates.py` returned 7/9 HOLD, strict `--require G0` exited 1 as expected, and `python3 -m unittest discover -s tests -v` passed 4/4 without skips. Local links, 56 checklist rows, unchanged later gates and signoffs, and `git -c core.whitespace=cr-at-eol diff --check` passed.

## 2026-12-11 · Limited implementation decision · base d0f4f5a

Founder directed a G0 revision while keeping 07 paused. ADR 0006 permits original local synthetic plaintext tooling only. G0-09 records this scope. No signoff, patent clearance, dependency change or G1 credit. [Protocol revision 2](research/g0-protocol.md) and [security review](research/g0-security-review.md) now require complete observable REAL output and padding checks. Sanitized imaginary residuals are unavailable. Hidden or complex requirements stay excluded. [Scalar predicate](../tools/accuracy.py) and [tests](../tests/test_accuracy.py) compare binary64 values to exact rational references. No full vector validation or encrypted evidence yet.

Verification on Darwin arm64, Python 3.14.7. `python3 tools/check_gates.py --require-plaintext` returned READY (0). `python3 tools/check_gates.py` returned G0 8/9 HOLD and G1–G6 HOLD. `--require G0` exited 1 as expected. Combining both checks was rejected (2). `python3 -m unittest discover -s tests -v` passed all 11 tests without skips, including four scalar accuracy tests. Local links, 56 IDs, unchanged G1–G6 rows and signoffs, and `git -c core.whitespace=cr-at-eol diff --check` passed. No installs, benchmarks, builds or encrypted tests.

## 2026-12-11 · Plaintext output maps and deterministic fixtures · base d0f4f5a

[Implementation and replay record](research/g0-plaintext-fixtures.md) supersedes the scalar-only status above. [OutputMap](../tools/output_map.py) checks complete ordered synthetic observations, logical references and explicit padding. [Fixture generation](../tools/fixtures.py) covers 1,000 single-row cases and 12 batches. Two independent exports matched across all 5,061 files. The current local copy is under ignored `build/g0-plaintext-v1/`. The record preserves the index digest and cancellation fix.

Darwin arm64, Python 3.14.7. `python3 -m unittest discover -s tests -v` passed 22/22. The archived invalid-input test passed separately. Excluded the archived real CKKS test under ADR 0006. No other skips. Regular checker 8/9 HOLD, scoped READY, strict G0 exit 1 as expected. No roadmap, signoff or rights changes.

## 2026-12-11 · Independent saved fixture verification · base a73d521

[Verifier and replay instructions](research/g0-plaintext-fixtures.md#verify-a-saved-export) cover the pinned suite and trusted single-export index digests. The validator checks canonical metadata, payload hashes, layout and recomputed exact reference bytes without calling the generator. No change to the v1 generator, roadmap or signoffs.

Darwin arm64, Python 3.14.7. `python3 -m tools.verify_fixtures build/g0-plaintext-v1` verified all 1,012 fixtures. A single export also passed. `python3 -m unittest discover -s tests -v` passed 30/30 including eight integrity tests. The archived invalid-input test passed separately. Only the real CKKS test was excluded under ADR 0006. G0 remains 8/9 HOLD, strict G0 exit 1, plaintext READY. No encrypted work.

## 2026-12-11 · Plaintext validation report · base 608d2bd

[Usage, privacy limits and evidence](research/g0-validation-report.md). The reporter consumes the verifier's checked bytes, compares local synthetic float scores with exact references and uses the existing output map. Two runs of `python3 -m tools.validation_report build/g0-plaintext-v1` produced identical JSON. All 1,012 fixtures passed, covering 5,736 outputs with zero missing or failed fixtures. Only aggregate counts and failed IDs are reported. The ignored local copy is `build/g0-validation-report.json`.

Darwin arm64, Python 3.14.7. Eight focused report tests passed. `python3 -m unittest discover -s tests` passed 38/38 plus the separate archived invalid-input test. The real CKKS test was excluded under ADR 0006. Gate checks returned READY for plaintext, G0 8/9 HOLD and strict G0 exit 1. No gate, rights or signoff changes.

## 2026-12-11 · Phase A complete · base 8563233

[Phase A record](research/g0-phase-a.md) documents all six plaintext reliability tasks. Prefer observation_records for duplicate detection. Use report checks before comparing compatible full suites. On Darwin arm64 with Python 3.14.7, 50 repository tests and the archived invalid-input test passed. Only the real CKKS test was excluded. The saved suite report remained byte-identical across 1,012 fixtures and 5,736 outputs. The injected missing record and padding error were detected. No raw report data committed. Scoped READY, strict G0 HOLD at 8/9.

## 2026-12-11 · Phase B first implementation · base b85215f

[ADR 0007](decisions/0007-plaintext-foundations.md) records the founder's plaintext scope expansion. See [Phase B instructions and evidence](research/g0-phase-b.md). Use `python3 -m tools.pico plan examples/phase-b/single.json` after checking readiness. The CLI plans, runs and replays synthetic affine specifications. Static counts cannot establish performance or actual resource consumption. No new dependencies or encrypted work.

On Darwin arm64 and Python 3.14.7, 59 repository tests and the isolated archived invalid-input test passed. Excluded only the archived real CKKS test. Both example records replayed exactly, and the full suite matched the Phase A report across 1,012 fixtures and 5,736 logical outputs. The plaintext check returned READY. G0 remains 8/9 HOLD, strict exit 1. No checklist or signoff changes.

## 2026-12-11 · Phase B CLI and policy update · base d9805b3

[Current guide and evidence](research/g0-phase-b.md) cover filtered catalogue discovery, text summaries, fixed replay mismatch categories and strict v2 limits. JSON stays the default. The [v2 example](../examples/phase-b/suite-v2.json) requires the full suite. No dependency, threshold, gate or signoff changes.

Darwin arm64 and Python 3.14.7. All 67 repository tests and the separate archived invalid-input test passed. Only the archived CKKS run was excluded. The v2 suite passed all 1,012 fixtures and 5,736 outputs, matched its own replay exactly and retained the Phase A report. Old single-run JSON showed only a source mismatch. Local record at `build/phase-b-suite-v2.json`. Plaintext READY, G0 8/9 HOLD, strict exit 1.

## 2026-12-11 · Phase B reliability · base 564e6cf

All six requested tasks are complete. The [guide and evidence](research/g0-phase-b.md#verification-record--six-reliability-tasks) cover repeated option rejection, offline verification, workload validation, suite comparisons, atomic no-clobber export and subprocess tests. Preserve receipts separately. Verification alone cannot authenticate a run or reproduce the calculation.

Darwin arm64 and CPython 3.14.7. All 74 repository tests and the separate archived invalid-input test passed. The real CKKS test remained excluded. The local v2 run at `build/phase-b-reliability.json` verified against its receipt, replayed exactly and matched the prior aggregate report across 1,012 fixtures and 5,736 outputs. Plaintext READY, G0 8/9 HOLD, strict exit 1. No gate or signoff changes.

## 2026-12-11 · Phase C synthetic observations · base 0001366

[ADR 0008](decisions/0008-synthetic-observations.md) records founder scope before implementation. The first four features are complete. See [format, examples, CLI and evidence](research/g0-phase-c.md), [observation checks](../tools/observations.py) and [regression tests](../tests/test_phase_c.py). Use `check`, then `verify` with an independently retained receipt and `compare` on two compatible complete records. Keep observations local. To reproduce supplied results repeat `check` with the original observations. Exact Phase B replay of historical runs can report a source change.

Darwin arm64, CPython 3.14.7. All 82 repository tests and archived invalid-input test passed. Real CKKS excluded. Synthetic sum passed 1,012 fixtures and 5,736 logical outputs. Swapped missing IDs were detected at equal counts. Passing and deliberately failing example records verified in ignored `build/phase-c/`. G0 8/9 HOLD, plaintext READY, strict G0 exit 1. No signoff, rights or threshold changes.

## 2026-12-11 · Phase C completion · base 9267ff1

[ADR 0009](decisions/0009-plaintext-batches.md) records the remaining scope before implementation. All eight requested Phase C features are implemented. See [batch format, verification evidence and CI](research/g0-phase-c-batches.md) and [acceptance tests](../tests/test_phase_c_acceptance.py). The default JSON from an executed batch is a self-contained workload and report bundle. Observation replay also requires the original files in order. Retain trusted receipts separately. Prior sources may differ on exact replay.

Darwin arm64, CPython 3.14.7. All 91 repository tests and the separate invalid-input test passed. Real CKKS remained excluded. The local CI example at ignored `build/phase-c-final/pico-batch.json` verified and replayed exactly. Local gate checks returned plaintext READY, strict G0 exit 1 and G0 8/9 HOLD. Hosted status is available in the commit's Repository checks run. No rights, signoff or checklist changes.

## Next action sequence
1. Recheck gates and use `python3 -m tools.pico batch examples/phase-c/workloads.json --format text` for local maintenance. Preserve existing evidence and receipts. Further scope expansion requires a recorded founder decision.
2. Founder direction is to leave G0-07 indefinitely deferred. Do not schedule or resume rights research unless explicitly reopened. Preserve prior evidence. The hold still prevents encrypted work and later-gate advancement under ADR 0006.

## Copy into a new Codex session
> Read AGENTS.md, docs/HANDOFF.md, docs/FOUNDER_PLAYBOOK.md and roadmap/README.md. Run the gate checker and tests. Follow ADR 0006 and check plaintext readiness. Keep G0-07 paused. Work only within the documented G0 plaintext scope. No outreach, interviews or encrypted runs. Preserve research and update the handoff.
