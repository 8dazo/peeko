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

## Catalogue and summaries

```sh
python3 -m tools.pico list --batch 32 --format text
python3 -m tools.pico list --dimension 50 --case cancellation
python3 -m tools.pico plan examples/phase-b/suite-v2.json --format text
python3 -m tools.pico run examples/phase-b/single.json --format text
```

[Catalogue listing and text output](../../tools/cli_display.py) use the existing synthetic fixtures. Unfiltered `list` returns 1,012 individually selectable IDs in generator order. Use `suite` to request all of them. Combine dimension (8, 32, 50, 128), batch (1, 32, 128, 1024) and case (sparse, signed, cancellation, extrema, bias, batch) filters. Valid filters with no intersection return an empty list. Each entry includes its shape, family, input bytes and product count. Listing checks plaintext authorization without generating payloads.

Every subcommand accepts `--format text` after the command. Text shows aggregate decisions, resource limits and counts or replay diagnostics. Failed IDs come only from checked fixtures. The default remains JSON. Save only the default output of `run` as a replay record. Text does not alter the verdict, gate or exit status.

## Workload v1

The [parser](../../tools/workload.py) accepts a regular UTF-8 JSON file up to 4,096 bytes. The four required fields are integer version 1, operation `synthetic_affine`, fixture and policy. Duplicate keys, unknown fields, other operations, noninteger limits and arbitrary model or input paths are rejected.

- Fixture is `suite` or one exact [catalogue ID](g0-plaintext-fixtures.md#generator-v1). For example, `d50-b32-batch-00` selects 32 rows of dimension 50. The catalogue contains 1,000 single-row cases and 12 batches. Fixtures use seed 42, real binary64 inputs, one public coefficient vector and one bias.
- Policy requires `accuracy` equal to `g0-real-v2` and three integer caps from 1 through 2⁶³−1. Equality is permitted. The example limits are local planning choices. Missing or relaxed accuracy policies are rejected.
- For each fixture with B rows and D features, `max_input_bytes` covers 8 × (BD + D + 1) bytes of X, W and b. `max_outputs` covers B logical scores. `max_products` covers BD scalar multiplications. Sum each count across the request before generating any fixtures. These counts exclude padding, intermediate computation, files other than the three inputs, verifier work and Python overhead. They provide no time, disk quota or peak memory guarantee.
- The [CLI](../../tools/pico.py) checks plaintext readiness. A permitted run creates a temporary bundle with the existing generator. The independently pinned suite digest is mandatory for full runs. A new single export uses its own fresh index digest and checked ID. This detects corruption after export but cannot independently establish the generator's provenance. Use the [saved-bundle verifier](g0-plaintext-fixtures.md#verify-a-saved-export) for separately trusted inputs.

The [Phase A checks](g0-phase-a.md) verify the bundle, exact rational references, real output tolerance, logical padding and aggregate consistency. Every result must be finite and meet the inclusive 1e-5 + 1e-5 × |reference| bound. Coverage must be complete. Padding is locally constructed. No encrypted computation, independent NumPy comparison or hardware performance measurement is performed.

## Workload v2

The founder requested expanded plaintext policy evaluation within [ADR 0007](../decisions/0007-plaintext-foundations.md). The [v2 example](../../examples/phase-b/suite-v2.json) retains all v1 requirements and adds five mandatory fields. This version keeps existing v1 parsing strict. Do not mix fields across versions. The output record version follows the specification version. The underlying fixture and aggregate accuracy report remain v1.

| Policy field | Applied to the entire selection before execution |
|---|---|
| max_fixtures | Total number of fixture records, counting a batch once |
| max_dimension | Largest feature dimension D |
| max_batch | Largest logical batch B |
| max_fixture_bytes | Largest single X, W and bias payload sum, 8 × (BD + D + 1) |
| require_suite | Boolean true refuses a single fixture. False allows either selection. |

All seven caps use the same inclusive positive integer rules. JSON `remaining` is limit minus requirement per metric. Negative values show shortfalls. The plan reports every exceeded metric and whether the scope is allowed. A cap violation takes precedence over a scope refusal. Both stop before generation. Even when single selection is allowed, every selected output and padding slot must pass. No time, peak memory or cryptographic claims follow from these counts.

## Decisions and provenance

| Command | Exit 0 | Exit 1 |
|---|---|---|
| list | Catalogue, including an empty result | — |
| plan | WITHIN_LIMITS, no generation | LIMIT_EXCEEDED or SCOPE_REJECTED |
| run | PASS after all checks | LIMIT_EXCEEDED or SCOPE_REJECTED before generation, or FAIL for failed accuracy |
| replay | Exact match and current PASS | Changed record, policy refusal or current failure |

Invalid arguments, denied authorization, malformed specifications, unavailable files and integrity errors exit 2 with a generic diagnostic and no result JSON. Run records include an aggregate [report](g0-validation-report.md), its SHA-256, the workload byte digest, generator revision, index digest, source digest and runtime identifiers. They omit raw values, command paths, usernames and hostnames. The source digest covers the named Python modules used by this workflow. The report digest uses sorted two-space-indented JSON with a final LF.

Replay regenerates the requested fixture data and compares the complete newly serialized record with the earlier stdout bytes (maximum 128 KiB). It never executes instructions from that record. A different workload formatting, platform, Python version or source change can cause a mismatch even when the numeric results agree. A matching failed run still exits 1. This local equality check does not authenticate the earlier run.

## Replay diagnostics

```sh
mkdir -p build
mkdir build/replay-v2 && python3 -m tools.pico run examples/phase-b/suite-v2.json > build/replay-v2/run.json
python3 -m tools.pico replay examples/phase-b/suite-v2.json build/replay-v2/run.json --format text
```

[Replay](../../tools/replay.py) compares bytes first. Only a mismatch adds the JSON `differences` list. The labels identify changed sections, not a proven cause. No previous file values, paths or arbitrary keys are echoed.

| Label | What to check |
|---|---|
| specification, plan | Workload bytes, format version, mode, selected shape or policy |
| source, environment | Tool source digest, Python runtime, operating system or architecture |
| fixtures, report, decision | Generator or index identity, report digest or body, and final decision |
| serialization | Same parsed fields but different bytes such as whitespace or ordering |
| invalid_record | Unparseable or unexpected record structure, duplicate keys or unsupported numbers |
| current_refusal | Current policy prevents an executable run |

A changed source digest is expected when replaying a record made before this update. Keep the earlier evidence. An exact match on a failed run still exits 1. A successful current run with changed evidence also exits 1. Unreadable, empty or oversized files fail input validation with exit 2.

## Verification record · original implementation

Darwin arm64, CPython 3.14.7, standard library only. No spend or network required by this workflow. Source digest `5042e4d343357079d4a202aee56fadec8a2f5ae4c52be584c7fc2b2abf5a7610`.

| Example | Input bytes | Products | Logical outputs | Result |
|---|---:|---:|---:|---|
| Single | 136 | 8 | 1 | PASS at all three exact limits, replay matched |
| Suite | 2,950,224 | 312,612 | 5,736 | 1,012 passed, zero failed or missing, replay matched |

Both example commands ran in separate processes with the CLI syntax above. Local records are in ignored `build/phase-b-single.json` and `build/phase-b-suite.json`. The suite report matched the earlier saved Phase A report. No run bundles or reports are committed.

- `python3 -m unittest discover -s tests -p test_pico.py -v` passed eight [focused tests](../../tests/test_pico.py), including altered replay bytes, invalid fields, exact limits, pre-generation refusal, redaction, gate denial, batch selection and numerical failure.
- `python3 -m unittest discover -s tests -v` passed 59/59. From experiments/phase-0, `python3 -m unittest -v test_benchmark.TestBenchmark.test_invalid_input` passed separately. The real CKKS test remained excluded. No other skips.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD and all subsequent gates HOLD. `--require-plaintext` returned READY. `--require G0` exited 1 as expected. The gate checks now require the Phase B record for plaintext readiness and reject the limited decisions as encrypted approval.

## Verification record · CLI and policy update

11 December 2026 · Base d9805b3 · Darwin arm64, CPython 3.14.7. Source digest `95715514ab55d330ecd72462d26cdf07d096e3e5720acf53bc3bc16fa96edd30`. No changes to G0-07, signoffs, workload families or encrypted work.

- `python3 -m unittest discover -s tests -p test_phase_b_cli.py -v` passed eight [new tests](../../tests/test_phase_b_cli.py). The eight original CLI tests also passed. Coverage includes catalogue order and filters, redaction, replay category changes, malformed records, exact limits, multiple violations, denied scope and unchanged failed runs.
- `python3 -m unittest discover -s tests` passed 67/67. The archived invalid-input command above passed separately. Only the real CKKS test remained excluded under the hold.
- The v2 suite plan reported 2,950,224 total input bytes, 5,736 logical outputs, 312,612 products and 1,049,608 bytes for the largest fixture. All 1,012 fixtures passed. Separate run and replay processes matched exactly using ignored `build/phase-b-suite-v2.json`. Its aggregate report equalled the prior v1 suite report. The archived v1 single record correctly produced a source mismatch with current PASS.
- `python3 tools/check_gates.py` returned G0 8/9 HOLD and G1–G6 HOLD. Plaintext readiness returned 0 and strict G0 returned 1 as expected.
