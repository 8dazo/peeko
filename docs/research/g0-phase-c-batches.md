# Phase C · Multi-workload execution and reproducibility bundles

[ADR 0009](../decisions/0009-plaintext-batches.md) covers the remaining four Phase C features inside G0. Keep G0-07 paused. Use only local synthetic plaintext inputs, Python 3.10+ and the standard library. See the [workload policy](g0-phase-b.md) and [observation format](g0-phase-c.md). No benchmark or encrypted evidence is produced.

## Check several workloads

Use a new filename each time. The commands below use Bash from the repository root. Stop on any unexpected exit. Store the receipt separately from the bundle.

```bash
set -euo pipefail
python3 tools/check_gates.py --require-plaintext
mkdir -p build
bundle=build/example-batch.json
receipt=$(python3 -m tools.pico batch examples/phase-c/workloads.json --output "$bundle")
digest=$(python3 -c 'import json, sys; print(json.load(sys.stdin)["sha256"])' <<< "$receipt")
echo "$digest"
python3 -m tools.pico verify-bundle "$bundle" --sha256 "$digest" --format text
python3 -m tools.pico replay-bundle "$bundle" --sha256 "$digest" --format text
```

The [example group](../../examples/phase-c/workloads.json) contains two different synthetic fixtures. You can also supply individual workload files, including different policy versions. Use the default JSON output to retain evidence. Text output is a summary only.

```sh
python3 -m tools.pico batch examples/phase-b/single.json examples/phase-b/suite-v2.json --format text
```

To check results from other local synthetic calculations, put all workload paths first and all corresponding observation paths after `--observations`. Every job must receive an observation file. This example deliberately fails the second job. Both commands should return 1, even though replay reports MATCH. Run these negative controls separately from a shell configured to exit on errors.

```sh
spec=examples/phase-b/single.json
python3 -m tools.pico batch "$spec" "$spec" --observations examples/phase-c/passing.json examples/phase-c/failing.json --output build/negative.json
python3 -m tools.pico replay-bundle build/negative.json --observations examples/phase-c/passing.json examples/phase-c/failing.json --format text
```

## Inputs and limits

- Supply 1–16 regular local workload files of at most 4 KiB each, or one UTF-8 JSON group up to 64 KiB with exactly integer `version` 1 and an ordered `workloads` array of 1–16 inline workload objects. JSON cannot select paths or commands. Duplicate keys and extra fields fail. Group and bundle nesting is limited to 16 levels.
- Individual files retain their exact bytes. Inline workloads use Pico's canonical JSON (sorted keys, two-space indentation, ASCII escapes, final LF) before size checks and hashing. For observations tied to existing workload files, pass those files directly. Repeated workloads represent distinct positions and count separately.
- Each workload must satisfy its own policy. Total ceilings equal twice the reviewed v1 suite across all jobs, allowing a pair of full suites. The limits are 2,024 fixtures, 5,900,448 binary input bytes, 11,472 logical outputs and 625,224 scalar products. They bound work per invocation and make no prediction about memory, latency or cost.
- The CLI checks all policies before generating any fixtures. It reads each supplied observation file once (1 MiB maximum), checks its envelope and workload digest, then uses the in-memory snapshot. Structural vector defects and numerical failures retain their normal per-fixture diagnostics. No missing result falls back to a local calculation.
- Jobs execute sequentially. A completed failure does not hide later jobs. The existing atomic no-overwrite writer publishes only after the whole command succeeds in producing a result. A failure to read, validate or execute a job leaves no partial bundle.

## Exit codes

| Code | Batch | Verify or replay |
|---|---|---|
| 0 | All jobs PASS | Valid passing bundle, plus exact byte match for replay |
| 1 | Any FAIL, otherwise any INCOMPLETE, or BATCH_REFUSED before execution | Consistent nonpassing evidence or replay mismatch |
| 2 | Invalid arguments, malformed files, denied readiness, integrity error or unavailable output | Invalid bundle, wrong receipt, unavailable or changed required observations, or other input error |

A refusal describes exceeded group limits and per-workload policy checks. It is not a completed bundle. Invalid input and integrity errors do not echo arbitrary paths, labels or scores. For automation, check both the process exit status and the expected result type.

## What is saved and verified

[Bundle code](../../tools/batches.py) uses a single canonical UTF-8 JSON document up to 1 MiB with format `pico-plaintext-bundle-v1`. Each ordered job embeds its validated `workload_json` string, the complete aggregate `record` and a checksum of that record. The record includes the workload digest, static plan, fixture index, source and runtime manifest, report, decision and any redacted observation diagnostics. A single batch uses one source and runtime. Counts refer to jobs. The overall decision gives FAIL precedence over INCOMPLETE.

The `observation_sha256` array is empty for local calculations or contains one digest per original observation file in order. No raw observation vectors, fixture payloads, filenames or executable inputs are bundled. Keep bundles local. Hashes can reveal equality between inputs. Retain original observation files separately for replay.

- `evidence_sha256` covers canonical JSON containing just `jobs` and `observation_sha256`. The separate save receipt covers every byte of the complete document.
- `verify-bundle` checks each record against its embedded workload with the existing record validator. It checks policies, source consistency, checksums, count and decision derivation, and canonical bytes without generating fixtures. It reports source drift separately. The full suite has a pinned index. Single-fixture index digests have no external catalogue pin.
- `replay-bundle` first verifies the bundle, requires the original observations by digest when applicable, reruns the jobs and compares every byte. The program reads only explicit CLI paths. Changes to Python, platform or source may cause a mismatch even if the decisions agree.
- Internal consistency cannot prove provenance or detect a coordinated rewrite of all checksums. Use `--sha256` from a separately trusted receipt. Even an exact replay establishes no security, rights, customer demand or performance claim.

## CI and local evidence

[Repository checks](../../.github/workflows/repository-check.yml) runs on pushes and pull requests with read-only contents access and no persisted checkout credentials. It checks gates and plaintext readiness, creates a temporary synthetic bundle, verifies its receipt, replays it and runs unittest discovery including the [acceptance suite](../../tests/test_phase_c_acceptance.py). No evidence upload or deployment step is included. Keep the full G0 check separate because strict advancement is expected to fail during this hold.

11 December 2026 · Base 9267ff1 · Darwin arm64 · CPython 3.14.7.

- `python3 -m unittest discover -s tests -p test_gates.py` passed 10/10. Missing ADR 0009 blocks plaintext readiness and the limited decision cannot authorize encrypted work.
- `python3 -m unittest discover -s tests -p test_phase_c_acceptance.py -v` passed 8/8. Cases include mixed v1/v2 exact replay with the 1,012-fixture suite and its 5,736 logical outputs, wrong or missing observations, unchanged failures, incomplete coverage, bad digests, changed source, malformed files, no-clobber export, late failure, policy refusal and denied authorization.
- Final `python3 -m unittest discover -s tests` passed 91/91. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed. The archived real CKKS test was excluded under G0-07. No other skips.
- Ran the CI shell block locally using python3 and ignored `build/phase-c-final/` for the temporary directory. Both workloads passed, the receipt and source matched, and exact replay returned MATCH.
- `python3 tools/check_gates.py` reported G0 8/9 HOLD and G1–G6 HOLD. `--require-plaintext` returned READY. `--require G0` returned 1 as expected. No checklist or signoff changes.

| Local example | SHA-256 |
|---|---|
| Bundle receipt | `09d4e8e687a86fc7a2a73def44f9fa326d7ac0e9ff09f9f5ddc9ca6e468072a6` |
| Ordered evidence | `fe17fb660ea705ed42c679806dc3a3ee398e95653bfc6f6e82a34aec9af7cde5` |
| Source | `33f304cc9fbb6de43c969efffe82ff56ccd6086da0432c2ce3fa4205ea0943e3` |
