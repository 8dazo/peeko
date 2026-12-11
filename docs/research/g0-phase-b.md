# Phase B · Local synthetic plaintext workflow

11 December 2026 · Base b85215f · [ADR 0007](../decisions/0007-plaintext-foundations.md). The first implementation connects a strict workload specification, resource limits, accuracy checks, an aggregate JSON decision and exact replay. G0-07 remains deferred. This is a G0 plaintext development tool. It grants no G1 or G2 credit.

## Quick start

Use Python 3.10+ in the repository root. Keep run records local. The example creates a new directory so an existing record is preserved. Choose another directory on subsequent runs.

```sh
python3 tools/check_gates.py --require-plaintext
python3 -m tools.pico plan examples/phase-b/suite.json
mkdir -p build
mkdir build/my-replay && python3 -m tools.pico run examples/phase-b/suite.json > build/my-replay/run.json
python3 -m tools.pico replay examples/phase-b/suite.json build/my-replay/run.json
```

Use [single.json](../../examples/phase-b/single.json) for one case or [suite.json](../../examples/phase-b/suite.json) for full coverage. Check the exit code before consuming output. A shell redirect can leave an empty file after an error.

## Workload v1

The [parser](../../tools/workload.py) accepts a regular UTF-8 JSON file up to 4,096 bytes. The four required fields are integer version 1, operation `synthetic_affine`, fixture and policy. Duplicate keys, unknown fields, other operations, noninteger limits and arbitrary model or input paths are rejected.

- Fixture is `suite` or one exact [catalogue ID](g0-plaintext-fixtures.md#generator-v1). For example, `d50-b32-batch-00` selects 32 rows of dimension 50. The catalogue contains 1,000 single-row cases and 12 batches. Fixtures use seed 42, real binary64 inputs, one public coefficient vector and one bias.
- Policy requires `accuracy` equal to `g0-real-v2` and three integer caps from 1 through 2⁶³−1. Equality is permitted. The example limits are local planning choices. Missing or relaxed accuracy policies are rejected.
- For each fixture with B rows and D features, `max_input_bytes` covers 8 × (BD + D + 1) bytes of X, W and b. `max_outputs` covers B logical scores. `max_products` covers BD scalar multiplications. Sum each count across the request before generating any fixtures. These counts exclude padding, intermediate computation, files other than the three inputs, verifier work and Python overhead. They provide no time, disk quota or peak memory guarantee.
- The [CLI](../../tools/pico.py) checks plaintext readiness. A permitted run creates a temporary bundle with the existing generator. The independently pinned suite digest is mandatory for full runs. A new single export uses its own fresh index digest and checked ID. This detects corruption after export but cannot independently establish the generator's provenance. Use the [saved-bundle verifier](g0-plaintext-fixtures.md#verify-a-saved-export) for separately trusted inputs.

The [Phase A checks](g0-phase-a.md) verify the bundle, exact rational references, real output tolerance, logical padding and aggregate consistency. Every result must be finite and meet the inclusive 1e-5 + 1e-5 × |reference| bound. Coverage must be complete. Padding is locally constructed. No encrypted computation, independent NumPy comparison or hardware performance measurement is performed.

## Decisions and provenance

| Command | Exit 0 | Exit 1 |
|---|---|---|
| plan | WITHIN_LIMITS, no generation | LIMIT_EXCEEDED with the exceeded categories |
| run | PASS after all checks | LIMIT_EXCEEDED before generation or FAIL for failed accuracy |
| replay | Exact match and current PASS | Changed record, policy refusal or current failure |

Invalid arguments, denied authorization, malformed specifications, unavailable files and integrity errors exit 2 with a generic diagnostic and no result JSON. Run records include an aggregate [report](g0-validation-report.md), its SHA-256, the workload byte digest, generator revision, index digest, source digest and runtime identifiers. They omit raw values, command paths, usernames and hostnames. The source digest covers the named Python modules used by this workflow. The report digest uses sorted two-space-indented JSON with a final LF.

Replay regenerates the requested fixture data and compares the complete newly serialized record with the earlier stdout bytes (maximum 128 KiB). It never executes instructions from that record. A different workload formatting, platform, Python version or source change can cause a mismatch even when the numeric results agree. A matching failed run still exits 1. This local equality check does not authenticate the earlier run.

## Verification record

Darwin arm64, CPython 3.14.7, standard library only. No spend or network required by this workflow. Source digest `5042e4d343357079d4a202aee56fadec8a2f5ae4c52be584c7fc2b2abf5a7610`.

| Example | Input bytes | Products | Logical outputs | Result |
|---|---:|---:|---:|---|
| Single | 136 | 8 | 1 | PASS at all three exact limits, replay matched |
| Suite | 2,950,224 | 312,612 | 5,736 | 1,012 passed, zero failed or missing, replay matched |

Both example commands ran in separate processes with the CLI syntax above. Local records are in ignored `build/phase-b-single.json` and `build/phase-b-suite.json`. The suite report matched the earlier saved Phase A report. No run bundles or reports are committed.

- `python3 -m unittest discover -s tests -p test_pico.py -v` passed eight [focused tests](../../tests/test_pico.py), including altered replay bytes, invalid fields, exact limits, pre-generation refusal, redaction, gate denial, batch selection and numerical failure.
- `python3 -m unittest discover -s tests -v` passed 59/59. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed separately. The real CKKS test remained excluded. No other skips.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD and all subsequent gates HOLD. `--require-plaintext` returned READY. `--require G0` exited 1 as expected. The gate checks now require the Phase B record for plaintext readiness and reject the limited decisions as encrypted approval.
